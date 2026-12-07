"""
Módulo de Auditoría de Calidad de Horarios.
Evalúa las 20 reglas organizativas, pedagógicas y laborales
tanto para grupos como para profesores y aulas.
"""

from typing import Dict, List, Any, Set
from collections import defaultdict, Counter
import re

from backend.config_parametros import (
    obtener_guardias_fila_tabla,
    obtener_horas_lectivas_estandar_tabla,
    obtener_permanencia_maxima_tabla,
    obtener_reduccion_guardias_tutor_fp,
)


SIGLAS_FP_MODULOS = {
    "1709": "IPE I",
    "1710": "IPE II",
    "1708": "Sostenibilidad",
    "1713": "Digitalización",
    "0437": "CEAC",
    "0438": "OACV",
    "0439": "OARH",
    "0440": "OAGT",
    "0441": "Técnica Contable",
    "0442": "TDC",
    "0443": "TII",
    "0446": "Empresa en el Aula",
    "0156": "Inglés (GM)",
    "0179": "Inglés (GS)",
    "0180": "Segunda Lengua (GS)",
    "0221": "MME",
    "0222": "SOM",
    "0223": "Aplicaciones Ofimáticas",
    "0224": "SOR",
    "0225": "Redes Locales",
    "0226": "Seguridad Informática",
    "0227": "Servicios en Red",
    "0228": "Aplicaciones Web",
    "0483": "Sistemas Informáticos",
    "0484": "Bases de Datos",
    "0485": "Programación",
    "0486": "LMSGI",
    "0487": "Entornos Desarrollo",
    "0488": "Acceso a Datos",
    "0489": "Desarrollo Interfaces",
    "0490": "PMDM",
    "0491": "PSP",
    "0492": "SGE",
    "0612": "DWEC",
    "0613": "DWES",
    "0614": "DAW",
    "0615": "DIW",
    "0647": "GDJE",
    "0648": "RHRSC",
    "0649": "OPI",
    "0650": "PIAC",
    "0651": "CAC",
    "0652": "GRH",
    "0653": "Gestión Financiera",
    "0654": "Contabilidad y Fiscalidad",
    "0655": "GLC",
    "0656": "Simulación Empresarial",
    "0369": "Implantación de SO",
    "0370": "Planificación Redes",
    "0371": "Gestión de BD",
    "0372": "Lenguajes de Marcas",
    "0373": "Admin. de SO",
    "0374": "Servicios de Red",
    "0375": "Implantación Apps Web",
    "0376": "Admin. de SGBD",
    "0377": "Seguridad y Alta Disp.",
    "0378": "Proyecto ASIR",
    "0417": "Marketing Digital",
    "0418": "Investigación Comercial",
    "0419": "Políticas de Marketing",
    "0420": "Lanzamiento de Productos",
    "0421": "Medios de Comunicación",
    "0422": "Gestión de Ferias",
    "0423": "Trabajo de Campo",
    "0621": "Gestión Económica",
    "0622": "Transporte Internacional",
    "0623": "Comercio Internacional",
    "0624": "Logística de Almacenamiento",
    "0625": "Gestión Adm. Comercio",
    "0116": "PME",
    "0163": "Prog. Producción",
    "0165": "Calidad y PRL",
    "0303": "Pastas Cerámicas",
    "0304": "Fritas y Pigmentos",
    "0305": "Productos Cerámicos",
    "0306": "Fab. Pastas Cerámicas",
    "0307": "Fab. Fritas y Esmaltes",
    "0308": "Fab. Prod. Cerámicos",
    "5066": "IA y Big Data",
    "5067": "Big Data Aplicado",
    "5167": "Despliegue Contenedores",
    "5168": "Orquestación Contenedores",
    "5169": "Operaciones DevOps"
}


def resolver_nombre_materia(raw_mat: str, materias_def: Dict[str, Any] = None) -> str:
    """
    Convierte códigos técnicos de materias y módulos (ej. '0441-5-1CFM,472143,GM,001'
    o 'DT1LOMLOE-4-1BAC,BAC') a nombres humanamente legibles, utilizando siglas oficiales
    para módulos de FP si son extensos.
    """
    if not raw_mat:
        return "Sin materia"

    code_prefix = raw_mat.split("-")[0].strip()
    if code_prefix in SIGLAS_FP_MODULOS:
        return SIGLAS_FP_MODULOS[code_prefix]

    if code_prefix.startswith("TU0") or "TUT" in code_prefix:
        return "Tutoría"

    if isinstance(materias_def, list):
        materias_dict = {m.get("id", m.get("nombre", "")): m for m in materias_def if isinstance(m, dict)}
    elif isinstance(materias_def, dict):
        materias_dict = materias_def
    else:
        materias_dict = {}

    info = materias_dict.get(raw_mat, {})
    full = info.get("nombreCompleto", "")
    abrev = info.get("abreviatura", "")

    # Limpiar sufijos técnicos de GHC (-FP-..., -ESO-..., -BAC-...)
    clean = re.sub(r"-(FP|ESO|BAC|BAH|GM|GS)-.*$", "", full).strip()
    clean = re.sub(r"-(FP|ESO|BAC|BAH|GM|GS)$", "", clean).strip()

    if clean.startswith("EESO - "):
        clean = clean[7:].strip()

    if not clean or clean == raw_mat:
        clean = abrev or raw_mat

    # En FP con códigos de 4 dígitos, si el nombre supera los 28 caracteres, generar siglas
    if len(clean) > 28 and len(code_prefix) == 4 and code_prefix.isdigit():
        stop_words = {"de", "la", "el", "y", "en", "para", "al", "del", "los", "las", "i", "a", "dels"}
        words = [w for w in clean.split() if w.lower() not in stop_words]
        if len(words) >= 3:
            siglas = "".join(w[0].upper() for w in words[:5])
            clean = f"{siglas} ({clean[:22]}...)"

    return clean


def auditar_calidad(datos_horario: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Ejecuta el conjunto completo de reglas de calidad.
    Devuelve la lista clasificada de incidencias y métricas resumen.
    """
    incidencias = []

    profes_def = {p["id"]: p for p in datos_horario.get("profesores", [])}
    grupos_def = {g["nombre"]: g for g in datos_horario.get("grupos", [])}
    aulas_def = {a["id"]: a for a in datos_horario.get("aulas", [])}
    tramos_horario = datos_horario.get("horario", [])

    # Parámetros (lectura unificada desde 'horas_permanencia')
    max_h_dia = params.get("max_horas_lectivas_dia", 5)
    min_h_dia = params.get("min_horas_lectivas_dia", 2)
    lectivas_estandar = obtener_horas_lectivas_estandar_tabla(params)
    aulas_sede = params.get("aulas_sede", {})
    aulas_ref_map = params.get("aulas_referencia_grupos", {})
    computar_hueco_rdd = params.get("computar_hueco_reunion_dpto", False)

    # Identificar tramos de recreo y de mañana/tarde
    # En el marco A típico:
    # Mañana: índices 0 a 8 (08:00 a 15:00)
    # Tarde: índices 10 a 16 (15:00 a 20:55)
    # Recreos: 3 (10:45), 7 (13:55), 13 (17:45)
    # Franja tutoría: índice 8 (14:05 a 15:00)
    indices_recreo = {3, 7, 13}
    indice_tutoria_bach_fp = 8

    # Indexación de actividades por profesor y por grupo
    # prof_dia_tramo[p_id][dia][indice] = list of activities
    prof_dia_tramo = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    # grupo_dia_tramo[g_nom][dia][indice] = list of classes
    grupo_dia_tramo = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    # sesiones por materia y grupo para alternancia
    materia_grupo_dias = defaultdict(lambda: defaultdict(set))
    # optativas aulas
    optativas_aulas = defaultdict(lambda: defaultdict(set))

    for tramo in tramos_horario:
        dia = tramo.get("dia")
        indice = tramo.get("indice")

        # 1. Clases
        for c in tramo.get("clases", []):
            p_id = c.get("profesor")
            g_nom = c.get("grupo")
            aula_id = c.get("aula")
            materia = c.get("materia", "")
            ses_id = c.get("sesionId", "")

            item = {
                "tipo": "clase",
                "aula": aula_id,
                "grupo": g_nom,
                "materia": materia,
                "sesionId": ses_id,
                "dia": dia,
                "indice": indice
            }
            if p_id:
                prof_dia_tramo[p_id][dia][indice].append(item)
            if g_nom:
                grupo_dia_tramo[g_nom][dia][indice].append(item)
                if materia:
                    materia_grupo_dias[g_nom][materia].add(dia)
                if "OPT" in materia.upper() or "OPTI" in materia.upper():
                    optativas_aulas[g_nom][materia].add(aula_id)

        # 2. Guardias
        for g in tramo.get("guardias", []):
            p_id = g.get("profesor")
            if p_id:
                prof_dia_tramo[p_id][dia][indice].append({
                    "tipo": "guardia",
                    "nombre": g.get("nombre", "Guardia"),
                    "enRecreos": g.get("enRecreos", False),
                    "dia": dia,
                    "indice": indice
                })

        # 3. Reuniones
        for r in tramo.get("reuniones", []):
            r_nom = r.get("nombre", "")
            for p_id in r.get("profesores", []):
                prof_dia_tramo[p_id][dia][indice].append({
                    "tipo": "reunion",
                    "nombre": r_nom,
                    "esRDD": "RDD" in r_nom.upper() or "DEPART" in r_nom.upper(),
                    "dia": dia,
                    "indice": indice
                })

        # 4. Complementarias
        for comp in tramo.get("complementarias", []):
            p_id = comp.get("profesor")
            if p_id:
                prof_dia_tramo[p_id][dia][indice].append({
                    "tipo": "complementaria",
                    "tarea": comp.get("tarea", ""),
                    "lectiva": comp.get("lectiva", False),
                    "dia": dia,
                    "indice": indice
                })

    # =========================================================================
    # REGLAS DE GRUPOS
    # =========================================================================

    for g_nom, g_info in grupos_def.items():
        abrev = g_info.get("abreviatura", g_nom)
        etapa = g_info.get("etapa", "OTROS")
        turno_esperado = g_info.get("turnoSugerido", "mañana")
        aula_ref = aulas_ref_map.get(g_nom)

        dias_con_clase = grupo_dia_tramo[g_nom]

        # REGLA GRP_TURNO: mañanas solo mañanas, tardes solo tardes
        for dia, tramos_dia in dias_con_clase.items():
            for idx, items in tramos_dia.items():
                if idx in indices_recreo:
                    continue
                if turno_esperado == "mañana" and idx >= 10:
                    incidencias.append({
                        "reglaId": "GRP_TURNO",
                        "reglaNombre": "Grupo fuera de turno",
                        "tipo": "grupo",
                        "entidadId": g_nom,
                        "entidadNombre": abrev,
                        "severidad": "CRITICO",
                        "descripcion": f"Grupo de mañana {abrev} tiene clase en turno de tarde (Día {dia+1}, tramo {idx})",
                        "detalles": {"dia": dia, "indice": idx}
                    })
                elif turno_esperado == "tarde" and idx <= 8:
                    incidencias.append({
                        "reglaId": "GRP_TURNO",
                        "reglaNombre": "Grupo fuera de turno",
                        "tipo": "grupo",
                        "entidadId": g_nom,
                        "entidadNombre": abrev,
                        "severidad": "CRITICO",
                        "descripcion": f"Grupo de tarde {abrev} tiene clase en turno de mañana (Día {dia+1}, tramo {idx})",
                        "detalles": {"dia": dia, "indice": idx}
                    })

        # REGLA GRP_TUT_HORA: Tutorías fuera de horario de BACH y Ciclos en franja 14:05-15:00 (índice 8)
        if etapa in ["1BACH", "2BACH", "GM", "GS"]:
            for dia, tramos_dia in dias_con_clase.items():
                for idx, items in tramos_dia.items():
                    for it in items:
                        materia = (it.get("materia") or "").upper()
                        if "TUT" in materia:
                            if idx != indice_tutoria_bach_fp and idx > 8:
                                incidencias.append({
                                    "reglaId": "GRP_TUT_HORA",
                                    "reglaNombre": "Tutoría fuera de franja oficial",
                                    "tipo": "grupo",
                                    "entidadId": g_nom,
                                    "entidadNombre": abrev,
                                    "severidad": "ADVERTENCIA",
                                    "descripcion": f"Tutoría de {abrev} ({it.get('materia')}) fuera del tramo 14:05-15:00 (tramo actual: {idx})",
                                    "detalles": {"dia": dia, "indice": idx, "materia": it.get("materia")}
                                })

        # REGLA GRP_ALT_MAT: Alternancia de asignaturas en la semana
        # 2 sesiones en la semana -> al menos 1 día libre intermedio.
        # 3 sesiones en la semana -> al menos 2 días libres intermedios.
        # Consideramos días 0..4 (Lunes a Viernes). Lunes y Viernes son contiguos en fin de semana.
        for mat, dias_set in materia_grupo_dias[g_nom].items():
            n_dias = len(dias_set)
            sorted_dias = sorted(list(dias_set))
            if n_dias == 2:
                d1, d2 = sorted_dias[0], sorted_dias[1]
                # Si son días consecutivos (ej: Lun-Mar, Mar-Mie, Mie-Jue, Jue-Vie) o Vie-Lun
                if (d2 - d1 == 1) or (d1 == 0 and d2 == 4):
                    incidencias.append({
                        "reglaId": "GRP_ALT_MAT",
                        "reglaNombre": "Falta de alternancia semanal",
                        "tipo": "grupo",
                        "entidadId": g_nom,
                        "entidadNombre": abrev,
                        "severidad": "ADVERTENCIA",
                        "descripcion": f"La materia {mat} se imparte 2 días sin día de separación entre ellos ({d1+1} y {d2+1})",
                        "detalles": {"materia": mat, "dias": sorted_dias}
                    })

        # REGLA GRP_AULA_OPT: Consistencia de aula en materias optativas
        for mat, aulas_set in optativas_aulas[g_nom].items():
            if len(aulas_set) > 1:
                incidencias.append({
                    "reglaId": "GRP_AULA_OPT",
                    "reglaNombre": "Optativa cambia de aula",
                    "tipo": "grupo",
                    "entidadId": g_nom,
                    "entidadNombre": abrev,
                    "severidad": "INFO",
                    "descripcion": f"La optativa {mat} se imparte en distintas aulas a lo largo de la semana: {', '.join(aulas_set)}",
                    "detalles": {"materia": mat, "aulas": list(aulas_set)}
                })

    # =========================================================================
    # REGLAS DE PROFESORES
    # =========================================================================

    for p_id, p_info in profes_def.items():
        abrev = p_info.get("abreviatura", p_id)
        nom_comp = p_info.get("nombreCompleto", abrev)
        dias_profe = prof_dia_tramo[p_id]

        total_lectivas = 0
        total_guardias = 0
        dias_con_actividad = 0
        huecos_semana = 0
        sesiones_por_dia = {}
        guardias_por_dia = defaultdict(int)
        sedes_por_dia = defaultdict(lambda: defaultdict(list))

        salida_dia = {}
        entrada_dia = {}

        for dia in range(5):
            tramos_dia = dias_profe.get(dia, {})
            indices_activos = sorted([idx for idx, acts in tramos_dia.items() if acts])
            if not indices_activos:
                continue

            dias_con_actividad += 1
            min_idx = indices_activos[0]
            max_idx = indices_activos[-1]
            entrada_dia[dia] = min_idx
            salida_dia[dia] = max_idx

            lectivas_dia = 0
            for idx in indices_activos:
                for act in tramos_dia[idx]:
                    if act["tipo"] == "clase":
                        lectivas_dia += 1
                        total_lectivas += 1
                        # Registrar sede del aula
                        aula = act.get("aula", "")
                        sede = aulas_sede.get(aula, "Sede B" if aula.startswith("B") else "Sede A")
                        sedes_por_dia[dia][sede].append(idx)
                    elif act["tipo"] == "guardia":
                        total_guardias += 1
                        guardias_por_dia[dia] += 1

            sesiones_por_dia[dia] = lectivas_dia

            # REGLA PRF_MAX_GUARD: Máximo 1 guardia por día
            if guardias_por_dia[dia] > 1:
                incidencias.append({
                    "reglaId": "PRF_MAX_GUARD",
                    "reglaNombre": "Múltiples guardias el mismo día",
                    "tipo": "profesor",
                    "entidadId": p_id,
                    "entidadNombre": f"{abrev} - {nom_comp}",
                    "severidad": "ADVERTENCIA",
                    "descripcion": f"El profesor tiene {guardias_por_dia[dia]} guardias el Día {dia+1}",
                    "detalles": {"dia": dia, "cantidad": guardias_por_dia[dia]}
                })

            # REGLA PRF_HUECO_REC: Guardia de recreo debe tener tramo adyacente libre
            for idx in indices_activos:
                for act in tramos_dia[idx]:
                    if act["tipo"] == "guardia" and (idx in indices_recreo or act.get("enRecreos")):
                        ant_ocupado = (idx - 1) in tramos_dia and len(tramos_dia[idx - 1]) > 0
                        post_ocupado = (idx + 1) in tramos_dia and len(tramos_dia[idx + 1]) > 0
                        if ant_ocupado and post_ocupado:
                            incidencias.append({
                                "reglaId": "PRF_HUECO_REC",
                                "reglaNombre": "Guardia de recreo sin tramo libre contiguo",
                                "tipo": "profesor",
                                "entidadId": p_id,
                                "entidadNombre": f"{abrev} - {nom_comp}",
                                "severidad": "ADVERTENCIA",
                                "descripcion": f"Guardia de recreo (Día {dia+1}, tramo {idx}) con sesiones contiguas ocupadas antes y después",
                                "detalles": {"dia": dia, "indice": idx}
                            })

            # Conteo de huecos en el día (sesión vacía entre primera y última actividad)
            for idx_h in range(min_idx, max_idx + 1):
                if idx_h not in indices_activos and idx_h not in indices_recreo:
                    # Comprobar si es hueco con RDD
                    es_hueco_rdd = False
                    for a in tramos_dia.get(min_idx, []) + tramos_dia.get(max_idx, []):
                        if a.get("tipo") == "reunion" and a.get("esRDD"):
                            es_hueco_rdd = True
                    if not es_hueco_rdd or computar_hueco_rdd:
                        huecos_semana += 1

            # REGLA PRF_SEDES_MOV: Profesor en 2 sedes el mismo día
            sedes_distintas = list(sedes_por_dia[dia].keys())
            if len(sedes_distintas) > 1:
                # Comprobar si hay vaivén o si hay recreo/tiempo de traslado
                # Para simplificar: avisar si imparte en más de una sede en el mismo día
                incidencias.append({
                    "reglaId": "PRF_SEDES_MOV",
                    "reglaNombre": "Docencia en dos sedes el mismo día",
                    "tipo": "profesor",
                    "entidadId": p_id,
                    "entidadNombre": f"{abrev} - {nom_comp}",
                    "severidad": "CRITICO",
                    "descripcion": f"El profesor imparte docencia en {', '.join(sedes_distintas)} el Día {dia+1}",
                    "detalles": {"dia": dia, "sedes": sedes_distintas}
                })

        # REGLA PRF_DESC_NOCT: Salida última hora (16) y entrada primera hora (0) al día siguiente
        for d in range(4):
            if salida_dia.get(d) == 16 and entrada_dia.get(d + 1) == 0:
                incidencias.append({
                    "reglaId": "PRF_DESC_NOCT",
                    "reglaNombre": "Descanso insuficiente entre jornadas",
                    "tipo": "profesor",
                    "entidadId": p_id,
                    "entidadNombre": f"{abrev} - {nom_comp}",
                    "severidad": "CRITICO",
                    "descripcion": f"Termina a última hora el Día {d+1} (20:55) y comienza a primera hora el Día {d+2} (08:00)",
                    "detalles": {"diaSalida": d, "diaEntrada": d + 1}
                })

        # REGLA PRF_MAX_MIN_D: Máximo 5h y mínimo 2h lectivas al día (para completos >=18h)
        if total_lectivas >= lectivas_estandar:
            for dia, n_lec in sesiones_por_dia.items():
                if n_lec > max_h_dia:
                    incidencias.append({
                        "reglaId": "PRF_MAX_MIN_D",
                        "reglaNombre": "Exceso de horas lectivas diarias",
                        "tipo": "profesor",
                        "entidadId": p_id,
                        "entidadNombre": f"{abrev} - {nom_comp}",
                        "severidad": "CRITICO",
                        "descripcion": f"Tiene {n_lec}h lectivas el Día {dia+1} (máximo permitido: {max_h_dia}h)",
                        "detalles": {"dia": dia, "horasLectivas": n_lec}
                    })
                elif n_lec < min_h_dia and n_lec > 0:
                    incidencias.append({
                        "reglaId": "PRF_MAX_MIN_D",
                        "reglaNombre": "Menos de 2h lectivas en día con docencia",
                        "tipo": "profesor",
                        "entidadId": p_id,
                        "entidadNombre": f"{abrev} - {nom_comp}",
                        "severidad": "ADVERTENCIA",
                        "descripcion": f"Tiene solo {n_lec}h lectiva el Día {dia+1} (mínimo recomendado: {min_h_dia}h)",
                        "detalles": {"dia": dia, "horasLectivas": n_lec}
                    })

        # REGLA PRF_PARCIAL_D: Profesores a tiempo parcial (<18h) deben compactar días
        if 0 < total_lectivas < lectivas_estandar:
            # Días ideales: aprox ceil(total_lectivas / 4)
            dias_ideales = min(5, (total_lectivas + 3) // 4)
            if dias_con_actividad > dias_ideales + 1:
                incidencias.append({
                    "reglaId": "PRF_PARCIAL_D",
                    "reglaNombre": "Jornada parcial dispersa en demasiados días",
                    "tipo": "profesor",
                    "entidadId": p_id,
                    "entidadNombre": f"{abrev} - {nom_comp}",
                    "severidad": "INFO",
                    "descripcion": f"Profesor a tiempo parcial ({total_lectivas}h lectivas) repartido en {dias_con_actividad} días de la semana",
                    "detalles": {"horasLectivas": total_lectivas, "dias": dias_con_actividad}
                })

        # REGLA PRF_PERM_25: Permanencia máxima 25h en el centro (incluyendo huecos)
        permanencia_estimada = total_lectivas + total_guardias + huecos_semana
        if permanencia_estimada > 25 and total_lectivas >= lectivas_estandar:
            incidencias.append({
                "reglaId": "PRF_PERM_25",
                "reglaNombre": "Permanencia excesiva por huecos en horario",
                "tipo": "profesor",
                "entidadId": p_id,
                "entidadNombre": f"{abrev} - {nom_comp}",
                "severidad": "ADVERTENCIA",
                "descripcion": f"Permanencia estimada de {permanencia_estimada}h con {huecos_semana} huecos libres entre clases",
                "detalles": {"huecos": huecos_semana, "permanencia": permanencia_estimada}
            })

    # Consulta 1: Grupos - Distribución
    consulta_distribucion = auditar_consulta_grupos_distribucion(datos_horario, params)
    # Consulta 2: Tutorías - Franja 14:05 a 15:00 (FP y Bachillerato)
    consulta_tutorias = auditar_consulta_tutorias_fp_bach(datos_horario, params)
    # Consulta 3: Grupos - Aula de Referencia
    consulta_aula_ref = auditar_consulta_grupos_aula_referencia(datos_horario, params)
    # Consulta 4: Grupos - Alternancia
    consulta_alternancia = auditar_consulta_grupos_alternancia(datos_horario, params)
    # Consulta 5: Materias - Aulas
    consulta_materias_aulas = auditar_consulta_materias_aulas(datos_horario, params)
    # Consulta 6: Grupos - Distribución semi
    consulta_distribucion_semi = auditar_consulta_grupos_distribucion_semi(datos_horario, params)
    consultas_grupos = [
        consulta_distribucion,
        consulta_tutorias,
        consulta_aula_ref,
        consulta_alternancia,
        consulta_materias_aulas,
        consulta_distribucion_semi
    ]

    # Consultas de Calidad de Profesores
    # Consulta 1 Profesores: Permanencia máxima
    consulta_permanencia_profes = auditar_consulta_profesores_permanencia_maxima(datos_horario, params)
    # Consulta 2 Profesores: H. Salida - H. Entrada incompatibles
    consulta_horario_incompatible = auditar_consulta_profesores_horario_incompatible(datos_horario, params)
    # Consulta 3 Profesores: Guardias mismo día
    consulta_guardias_mismo_dia = auditar_consulta_profesores_guardias_mismo_dia(datos_horario, params)
    # Consulta 4 Profesores: Guardias Patio
    consulta_guardias_patio = auditar_consulta_profesores_guardias_patio(datos_horario, params)
    # Consulta 5 Profesores: Compensación de guardias
    consulta_compensacion_guardias = auditar_consulta_profesores_compensacion_guardias(datos_horario, params)
    # Consulta 6 Profesores: Max y min lectivas
    consulta_max_min_lectivas = auditar_consulta_profesores_max_min_lectivas(datos_horario, params)
    # Consulta 7 Profesores: Doble turno
    consulta_doble_turno = auditar_consulta_profesores_doble_turno(datos_horario, params)
    consultas_profesores = [
        consulta_permanencia_profes,
        consulta_horario_incompatible,
        consulta_guardias_mismo_dia,
        consulta_guardias_patio,
        consulta_compensacion_guardias,
        consulta_max_min_lectivas,
        consulta_doble_turno
    ]

    consultas = consultas_grupos + consultas_profesores

    # Añadir incidencias de las consultas al listado general para trazabilidad
    for elem in consulta_distribucion["elementos"]:
        incidencias.append({
            "reglaId": "GRP_DISTRIB",
            "reglaNombre": "Grupos - Distribución",
            "tipo": "grupo",
            "entidadId": elem["grupo"],
            "entidadNombre": f"{elem['abreviatura']} ({elem['turno'].capitalize()})",
            "severidad": "ADVERTENCIA",
            "descripcion": "; ".join(elem["fallos"][:2]),
            "detalles": elem
        })

    for elem in consulta_tutorias["elementos"]:
        incidencias.append({
            "reglaId": "TUT_FRANJA",
            "reglaNombre": "Tutorías - Franja 14:05 a 15:00",
            "tipo": "grupo",
            "entidadId": elem["grupo"],
            "entidadNombre": f"{elem['abreviatura']} ({elem['nivel']})",
            "severidad": "ADVERTENCIA",
            "descripcion": "; ".join(elem["fallos"][:2]),
            "detalles": elem
        })

    for elem in consulta_aula_ref["elementos"]:
        incidencias.append({
            "reglaId": "GRP_AULA_REF",
            "reglaNombre": "Grupos - Aula de Referencia",
            "tipo": "grupo",
            "entidadId": elem["grupo"],
            "entidadNombre": f"{elem['abreviatura']} ({elem['aulaReferencia']})",
            "severidad": "ADVERTENCIA",
            "descripcion": f"{elem['horasFuera']}h fuera de aula de referencia {elem['aulaReferencia']}: {'; '.join(elem['fallos'][:2])}",
            "detalles": elem
        })

    for elem in consulta_alternancia["elementos"]:
        incidencias.append({
            "reglaId": "GRP_ALTERNANCIA",
            "reglaNombre": "Grupos - Alternancia",
            "tipo": "grupo",
            "entidadId": elem["grupo"],
            "entidadNombre": f"{elem['abreviatura']} ({len(elem['fallos'])} materias)",
            "severidad": "ADVERTENCIA",
            "descripcion": f"{len(elem['fallos'])} materias sin alternancia: {'; '.join(elem['fallos'][:2])}",
            "detalles": elem
        })

    for elem in consulta_materias_aulas["elementos"]:
        incidencias.append({
            "reglaId": "MAT_AULAS",
            "reglaNombre": "Materias - Aulas",
            "tipo": "grupo",
            "entidadId": elem["grupo"],
            "entidadNombre": f"{elem['abreviatura']} ({len(elem['fallos'])} materias con cambio de aula)",
            "severidad": "ADVERTENCIA",
            "descripcion": f"{len(elem['fallos'])} materias en distintas aulas: {'; '.join(elem['fallos'][:2])}",
            "detalles": elem
        })

    for elem in consulta_distribucion_semi["elementos"]:
        if elem["score"] < 70.0:
            incidencias.append({
                "reglaId": "GRP_DISTRIB_SEMI",
                "reglaNombre": "Grupos - Distribución semi",
                "tipo": "grupo",
                "entidadId": elem["grupo"],
                "entidadNombre": f"{elem['abreviatura']} ({elem['score']}% equidad)",
                "severidad": "ADVERTENCIA",
                "descripcion": f"Distribución con {elem['score']}% de equidad ({elem['horasManana']}h M / {elem['horasTarde']}h T)",
                "detalles": elem
            })

    for elem in consulta_permanencia_profes["elementos"]:
        incidencias.append({
            "reglaId": "PRF_PERM_MAX",
            "reglaNombre": "Permanencia máxima superada",
            "tipo": "profesor",
            "entidadId": elem["id"],
            "entidadNombre": f"{elem['abreviatura']} - {elem['nombre']}",
            "severidad": "ADVERTENCIA",
            "descripcion": f"Permanencia semanal de {elem['permanencia']}h supera el umbral de {elem['umbral']}h (+{elem['exceso']}h de exceso, {elem['huecos']}h de huecos)",
            "detalles": elem
        })

    for elem in consulta_horario_incompatible["elementos"]:
        incidencias.append({
            "reglaId": "PRF_HOR_INCOMP",
            "reglaNombre": "H. Salida - H. Entrada incompatibles",
            "tipo": "profesor",
            "entidadId": elem["id"],
            "entidadNombre": f"{elem['abreviatura']} - {elem['nombre']}",
            "severidad": "CRITICO",
            "descripcion": f"Descanso obligatorio insuficiente ({len(elem['transiciones'])} días con <12h descanso): {'; '.join(elem['fallos'][:2])}",
            "detalles": elem
        })

    for elem in consulta_guardias_mismo_dia["elementos"]:
        incidencias.append({
            "reglaId": "PRF_GUARD_DIA",
            "reglaNombre": "Guardias mismo día",
            "tipo": "profesor",
            "entidadId": elem["id"],
            "entidadNombre": f"{elem['abreviatura']} - {elem['nombre']}",
            "severidad": "ADVERTENCIA",
            "descripcion": f"{elem['totalDiasMultiplesGuardias']} día(s) con más de una guardia asignada: {'; '.join(elem['fallos'][:2])}",
            "detalles": elem
        })

    for elem in consulta_guardias_patio["elementos"]:
        incidencias.append({
            "reglaId": "PRF_GUARD_PATIO",
            "reglaNombre": "Guardias Patio",
            "tipo": "profesor",
            "entidadId": elem["id"],
            "entidadNombre": f"{elem['abreviatura']} - {elem['nombre']}",
            "severidad": "ADVERTENCIA",
            "descripcion": f"{elem['totalInfracciones']} guardia(s) de patio con sesiones anterior y posterior ocupadas: {'; '.join(elem['fallos'][:2])}",
            "detalles": elem
        })

    for elem in consulta_compensacion_guardias["elementos"]:
        if not elem["cumple"]:
            incidencias.append({
                "reglaId": "PRF_COMP_GUARD",
                "reglaNombre": "Compensación de guardias insuficiente",
                "tipo": "profesor",
                "entidadId": elem["id"],
                "entidadNombre": f"{elem['abreviatura']} - {elem['nombre']}",
                "severidad": "ADVERTENCIA",
                "descripcion": f"Sobrecarga lectiva ({elem['horasLectivas']}h) sin compensación de guardias: tiene {elem['guardiasAsignadas']} guardias (máx. {elem['guardiasMaximasPermitidas']})",
                "detalles": elem
            })

    for elem in consulta_max_min_lectivas["elementos"]:
        incidencias.append({
            "reglaId": "PRF_MAX_MIN_D",
            "reglaNombre": "Max y min lectivas",
            "tipo": "profesor",
            "entidadId": elem["id"],
            "entidadNombre": f"{elem['abreviatura']} - {elem['nombre']}",
            "severidad": "ADVERTENCIA",
            "descripcion": "; ".join(elem["fallos"][:2]),
            "detalles": elem
        })

    for elem in consulta_doble_turno["elementos"]:
        incidencias.append({
            "reglaId": "PRF_DOBLE_TURNO",
            "reglaNombre": "Doble turno",
            "tipo": "profesor",
            "entidadId": elem["id"],
            "entidadNombre": f"{elem['abreviatura']} - {elem['nombre']}",
            "severidad": "ADVERTENCIA",
            "descripcion": f"{elem['totalDiasDobleTurno']} día(s) con doble turno: {'; '.join(elem['fallos'][:2])}",
            "detalles": elem
        })

    # Resumen de calidad
    criticos = sum(1 for i in incidencias if i["severidad"] == "CRITICO")
    advertencias = sum(1 for i in incidencias if i["severidad"] == "ADVERTENCIA")
    infos = sum(1 for i in incidencias if i["severidad"] == "INFO")

    return {
        "resumen": {
            "totalIncidencias": len(incidencias),
            "criticos": criticos,
            "advertencias": advertencias,
            "informativos": infos,
            "totalConsultas": len(consultas),
            "consultasConIncidencias": sum(1 for c in consultas if c["totalAfectados"] > 0),
            "totalEntidadesAfectadas": sum(c["totalAfectados"] for c in consultas),
            "totalGruposAfectados": sum(c["totalAfectados"] for c in consultas_grupos),
            "totalProfesoresAfectados": sum(c["totalAfectados"] for c in consultas_profesores)
        },
        "consultas": consultas,
        "consultasGrupos": consultas_grupos,
        "consultasProfesores": consultas_profesores,
        "incidencias": incidencias
    }


def auditar_consulta_grupos_distribucion(datos_horario: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Consulta de Calidad: 'Grupos - Distribución'.
    - Grupos de Mañana: Solo deben cursar clases en turno de mañana (< hora_corte_tarde).
    - Grupos de Tarde: Solo deben cursar clases en turno de tarde (>= hora_corte_tarde).
    - Grupos de Distancia: Cada módulo debe repartir sus horas al 50% entre mañana y tarde (+-1 si es impar).
    """
    hora_corte_tarde = params.get("hora_corte_tarde", "15:00:00")
    tut_ini = params.get("franja_tutoria_inicio", "14:05:00")
    tut_fin = params.get("franja_tutoria_fin", "15:00:00")
    grupos = datos_horario.get("grupos", [])

    # Mapa de tramos para horaEntrada
    tramos_dict = {}
    for m in datos_horario.get("marcos", []):
        mid = m.get("id", "A")
        for t in m.get("tramos", []):
            dia = int(t.get("dia", 0))
            idx = int(t.get("indice", 0))
            tramos_dict[(mid, dia, idx)] = t.get("horaEntrada", "00:00:00")

    materias_def = datos_horario.get("materias", {})

    dias_semana = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes"]

    # Indexar clases por grupo
    grp_clases = defaultdict(list)
    grp_modulos = defaultdict(lambda: defaultdict(lambda: {"M": 0, "T": 0, "horas": []}))

    for tr in datos_horario.get("horario", []):
        dia = int(tr.get("dia", 0))
        idx = int(tr.get("indice", 0))
        marco = tr.get("marco", "A")
        h_in = tramos_dict.get((marco, dia, idx), "00:00:00")
        es_tarde = h_in >= hora_corte_tarde
        dia_nombre = dias_semana[dia] if 0 <= dia < len(dias_semana) else f"Día {dia+1}"

        for cl in tr.get("clases", []):
            mat_raw = cl.get("materia", "")
            mat = resolver_nombre_materia(mat_raw, materias_def)
            grps = cl.get("grupos", [cl.get("grupo", "")])
            prof = cl.get("profesor", "")
            aula = cl.get("aula", "")
            for g in grps:
                if not g:
                    continue
                info_clase = {
                    "dia": dia,
                    "diaNombre": dia_nombre,
                    "indice": idx,
                    "horaEntrada": h_in,
                    "esTarde": es_tarde,
                    "materia": mat,
                    "materiaCodigo": mat_raw,
                    "profesor": prof,
                    "aula": aula
                }
                grp_clases[g].append(info_clase)
                if es_tarde:
                    grp_modulos[g][mat]["T"] += 1
                else:
                    grp_modulos[g][mat]["M"] += 1
                grp_modulos[g][mat]["horas"].append(info_clase)

    elementos_afectados = []

    for g_obj in sorted(grupos, key=lambda x: x.get("abreviatura", x.get("nombre", ""))):
        g_nom = g_obj.get("nombre", "")
        abrev = g_obj.get("abreviatura", g_nom)
        turno = g_obj.get("turno") or g_obj.get("turnoSugerido", "mañana")
        mod = g_obj.get("modalidad", "Presencial")
        nivel = g_obj.get("nivel", "")
        curso = g_obj.get("cursoNombreCompleto", "")

        clases = grp_clases.get(g_nom, [])
        mods = grp_modulos.get(g_nom, {})
        fallos = []
        detalles_desglose = []

        es_fp_presencial = (mod == "Presencial" and (nivel in ["CFGM", "CFGS", "FPB"] or "FP" in g_obj.get("etapa", "")))

        if turno == "mañana":
            tarde_clases = [c for c in clases if c["esTarde"]]
            if tarde_clases:
                for c in tarde_clases:
                    fallos.append(f"{c['diaNombre']} {c['horaEntrada'][:5]}h: {c['materia']} (Turno de tarde en grupo de mañana)")
                detalles_desglose.append({
                    "tipo": "clases_fuera_de_turno",
                    "esperado": f"Solo Mañana (< {hora_corte_tarde[:5]})",
                    "encontrado": f"{len(tarde_clases)}h en Tarde",
                    "clases": tarde_clases
                })

        elif turno == "tarde":
            manana_clases = []
            for c in clases:
                if not c["esTarde"]:
                    # Los grupos de FP presenciales tienen la hora de tutoría de 14:05 a 15:00h (es normal, no se considera incidencia)
                    es_tutoria_fp = (
                        es_fp_presencial and
                        c["horaEntrada"] >= tut_ini and
                        c["horaEntrada"] < tut_fin and
                        ("TU" in c["materia"].upper() or "TUTOR" in c["materia"].upper())
                    )
                    if not es_tutoria_fp:
                        manana_clases.append(c)

            if manana_clases:
                for c in manana_clases:
                    fallos.append(f"{c['diaNombre']} {c['horaEntrada'][:5]}h: {c['materia']} (Turno de mañana en grupo de tarde)")
                detalles_desglose.append({
                    "tipo": "clases_fuera_de_turno",
                    "esperado": f"Solo Tarde (>= {hora_corte_tarde[:5]})",
                    "encontrado": f"{len(manana_clases)}h en Mañana",
                    "clases": manana_clases
                })

        elif turno == "distancia":
            for mat, cnts in mods.items():
                m = cnts["M"]
                t = cnts["T"]
                tot = m + t
                min_req = tot // 2
                if m < min_req or t < min_req:
                    fallos.append(f"Módulo {mat} ({tot}h): {m}h mañana y {t}h tarde (descompensado, mín {min_req}h por franja)")
                    detalles_desglose.append({
                        "tipo": "modulo_descompensado",
                        "materia": mat,
                        "totalHoras": tot,
                        "horasManana": m,
                        "horasTarde": t,
                        "minRequerido": min_req
                    })

        if fallos:
            h_m = sum(1 for c in clases if not c["esTarde"])
            h_t = sum(1 for c in clases if c["esTarde"])
            elementos_afectados.append({
                "grupo": g_nom,
                "abreviatura": abrev,
                "turno": turno,
                "modalidad": mod,
                "nivel": nivel,
                "curso": curso,
                "totalHoras": len(clases),
                "horasManana": h_m,
                "horasTarde": h_t,
                "totalFallos": len(fallos),
                "fallos": fallos,
                "detalles": detalles_desglose
            })

    return {
        "id": "grupos_distribucion",
        "nombre": "Grupos - Distribución",
        "categoria": "Grupos",
        "tipoEntidad": "grupo",
        "icono": "fa-solid fa-clock-rotate-left",
        "descripcion": f"Comprueba que los grupos de mañana solo tengan clases de mañana y los de tarde solo de tarde (corte a las {hora_corte_tarde[:5]}h; tutoría de FP de {tut_ini[:5]} a {tut_fin[:5]}h permitida). En distancia, cada módulo debe repartir sus horas al 50% entre ambas franjas.",
        "totalAfectados": len(elementos_afectados),
        "totalEvaluados": len(grupos),
        "estado": "DESCUADRE" if len(elementos_afectados) > 0 else "OK",
        "elementos": elementos_afectados
    }


def auditar_consulta_tutorias_fp_bach(datos_horario: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Consulta de Calidad: 'Tutorías - Franja 14:05 a 15:00'.
    Comprueba que las sesiones de tutoría de ciclos formativos de grado medio (CFGM),
    grado superior (CFGS) y bachillerato (1BACH, 2BACH) presenciales caigan todas
    en la franja de 14:05 a 15:00h.
    Detecta grupos que no tengan tutoría asignada o que la tengan fuera de esa franja.
    """
    tut_ini = params.get("franja_tutoria_inicio", "14:05:00")
    tut_fin = params.get("franja_tutoria_fin", "15:00:00")
    hora_corte_tarde = params.get("hora_corte_tarde", "15:00:00")
    grupos = datos_horario.get("grupos", [])

    # Mapa de tramos para horaEntrada y horaSalida
    tramos_dict = {}
    for m in datos_horario.get("marcos", []):
        mid = m.get("id", "A")
        for t in m.get("tramos", []):
            dia = int(t.get("dia", 0))
            idx = int(t.get("indice", 0))
            tramos_dict[(mid, dia, idx)] = (t.get("horaEntrada", "00:00:00"), t.get("horaSalida", "00:00:00"))

    dias_semana = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes"]

    # Indexar clases y tutorías por grupo
    grp_clases = defaultdict(list)
    grp_tutorias = defaultdict(list)

    for tr in datos_horario.get("horario", []):
        dia = int(tr.get("dia", 0))
        idx = int(tr.get("indice", 0))
        marco = tr.get("marco", "A")
        h_in, h_out = tramos_dict.get((marco, dia, idx), ("00:00:00", "00:00:00"))
        es_tarde = h_in >= hora_corte_tarde
        dia_nombre = dias_semana[dia] if 0 <= dia < len(dias_semana) else f"Día {dia+1}"

        for cl in tr.get("clases", []):
            mat = cl.get("materia", "")
            grps = cl.get("grupos", [cl.get("grupo", "")])
            prof = cl.get("profesor", "")
            aula = cl.get("aula", "")
            for g in grps:
                if not g:
                    continue
                info_clase = {
                    "dia": dia,
                    "diaNombre": dia_nombre,
                    "indice": idx,
                    "horaEntrada": h_in,
                    "horaSalida": h_out,
                    "esTarde": es_tarde,
                    "materia": mat,
                    "profesor": prof,
                    "aula": aula
                }
                grp_clases[g].append(info_clase)
                if "TU" in mat.upper() or "TUTOR" in mat.upper():
                    grp_tutorias[g].append(info_clase)

    elementos_afectados = []
    total_evaluados = 0

    for g_obj in sorted(grupos, key=lambda x: x.get("abreviatura", x.get("nombre", ""))):
        g_nom = g_obj.get("nombre", "")
        abrev = g_obj.get("abreviatura", g_nom)
        turno = g_obj.get("turno") or g_obj.get("turnoSugerido", "mañana")
        mod = g_obj.get("modalidad", "Presencial")
        nivel = g_obj.get("nivel", "")
        etapa = g_obj.get("etapa", "")
        curso = g_obj.get("cursoNombreCompleto", "")

        # Target: Ciclos Formativos (CFGM, CFGS) y Bachillerato (1BACH, 2BACH) presenciales
        es_target = (mod == "Presencial" and (nivel in ["CFGM", "CFGS", "1BACH", "2BACH"] or etapa in ["GM", "GS", "BACH", "1BACH", "2BACH"]))
        if not es_target:
            continue

        total_evaluados += 1
        clases = grp_clases.get(g_nom, [])
        tuts = grp_tutorias.get(g_nom, [])
        fallos = []
        detalles_desglose = []

        if not tuts:
            fallos.append("No tiene asignada ninguna sesión de tutoría en su horario semanal")
            detalles_desglose.append({
                "tipo": "falta_tutoria",
                "esperado": f"1 sesión semanal entre {tut_ini[:5]} y {tut_fin[:5]}h",
                "encontrado": "0 sesiones de tutoría"
            })
        else:
            for t in tuts:
                h_in = t["horaEntrada"]
                if h_in < tut_ini or h_in >= tut_fin:
                    fallos.append(f"{t['diaNombre']} {h_in[:5]}h: {t['materia']} (Tutoría fuera de franja {tut_ini[:5]}-{tut_fin[:5]}h)")
                    detalles_desglose.append({
                        "tipo": "tutoria_fuera_franja",
                        "esperado": f"{tut_ini[:5]} a {tut_fin[:5]}h",
                        "encontrado": f"{t['diaNombre']} a las {h_in[:5]}h",
                        "materia": t["materia"],
                        "profesor": t["profesor"],
                        "aula": t["aula"]
                    })

        if fallos:
            h_m = sum(1 for c in clases if not c["esTarde"])
            h_t = sum(1 for c in clases if c["esTarde"])
            elementos_afectados.append({
                "grupo": g_nom,
                "abreviatura": abrev,
                "turno": turno,
                "modalidad": mod,
                "nivel": nivel,
                "curso": curso,
                "totalHoras": len(clases),
                "horasManana": h_m,
                "horasTarde": h_t,
                "totalFallos": len(fallos),
                "fallos": fallos,
                "detalles": detalles_desglose
            })

    return {
        "id": "tutorias_horario",
        "nombre": "Tutorías - Franja 14:05 a 15:00",
        "categoria": "Tutorías",
        "tipoEntidad": "grupo",
        "icono": "fa-solid fa-user-clock",
        "descripcion": f"Comprueba que todas las sesiones de tutoría de FP (CFGM, CFGS) y Bachillerato se ubiquen estrictamente en la franja de {tut_ini[:5]} a {tut_fin[:5]}h.",
        "totalAfectados": len(elementos_afectados),
        "totalEvaluados": total_evaluados,
        "estado": "DESCUADRE" if len(elementos_afectados) > 0 else "OK",
        "elementos": elementos_afectados
    }


def auditar_consulta_grupos_aula_referencia(datos_horario: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Consulta de Calidad: 'Grupos - Aula de Referencia'.
    Comprueba que todas las sesiones de cada grupo se impartan en su aula de referencia.
    - El aula de referencia se determina prioritariamente por:
      1. Configuración explícita en 'aulas_referencia_grupos' de params.
      2. Atributo 'aula' asignado al grupo en GHC Peñalara.
      3. Aula donde el grupo tiene mayor número de sesiones lectivas.
    - Muestra los grupos que tienen sesiones fuera de su aula de referencia, indicando
      tramo horario, día, asignatura/módulo, aula ocupada y profesor.
    """
    aulas_ref_map = params.get("aulas_referencia_grupos", {})
    grupos = datos_horario.get("grupos", [])
    profes_def = {p["id"]: p for p in datos_horario.get("profesores", [])}
    materias_def = datos_horario.get("materias", {})

    # Mapa de tramos para horaEntrada y horaSalida
    tramos_dict = {}
    for m in datos_horario.get("marcos", []):
        mid = m.get("id", "A")
        for t in m.get("tramos", []):
            dia = int(t.get("dia", 0))
            idx = int(t.get("indice", 0))
            tramos_dict[(mid, dia, idx)] = (t.get("horaEntrada", "00:00:00"), t.get("horaSalida", "00:00:00"))

    dias_semana = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes"]

    # Indexar clases por grupo y contar aulas utilizadas
    grp_clases = defaultdict(list)
    grp_aulas_count = defaultdict(Counter)

    for tr in datos_horario.get("horario", []):
        dia = int(tr.get("dia", 0))
        idx = int(tr.get("indice", 0))
        marco = tr.get("marco", "A")
        h_in, h_out = tramos_dict.get((marco, dia, idx), ("00:00:00", "00:00:00"))
        dia_nombre = dias_semana[dia] if 0 <= dia < len(dias_semana) else f"Día {dia+1}"

        for cl in tr.get("clases", []):
            aula = cl.get("aula", "")
            mat_raw = cl.get("materia", "")
            mat_nom = resolver_nombre_materia(mat_raw, materias_def)
            prof_id = cl.get("profesor", "")
            prof_info = profes_def.get(prof_id, {})
            prof_abrev = prof_info.get("abreviatura", prof_id)
            prof_nombre = prof_info.get("nombreCompleto", prof_abrev)
            ses_id = cl.get("sesionId", "")

            grps = cl.get("grupos", [cl.get("grupo", "")])
            for g in grps:
                if not g:
                    continue
                info_clase = {
                    "dia": dia,
                    "diaNombre": dia_nombre,
                    "indice": idx,
                    "horaEntrada": h_in,
                    "horaSalida": h_out,
                    "materia": mat_nom,
                    "materiaCodigo": mat_raw,
                    "profesorId": prof_id,
                    "profesor": prof_abrev,
                    "profesorNombre": prof_nombre,
                    "aula": aula,
                    "sesionId": ses_id
                }
                grp_clases[g].append(info_clase)
                if aula:
                    grp_aulas_count[g][aula] += 1

    elementos_afectados = []
    total_evaluados = 0

    for g_obj in sorted(grupos, key=lambda x: x.get("abreviatura", x.get("nombre", ""))):
        g_nom = g_obj.get("nombre", "")
        abrev = g_obj.get("abreviatura", g_nom)
        turno = g_obj.get("turno") or g_obj.get("turnoSugerido", "mañana")
        mod = g_obj.get("modalidad", "Presencial")
        nivel = g_obj.get("nivel", "")
        etapa = g_obj.get("etapa", "")
        curso = g_obj.get("cursoNombreCompleto", "")

        clases = grp_clases.get(g_nom, [])
        if not clases:
            continue

        total_evaluados += 1

        # Determinar aula de referencia
        aula_ref = (
            aulas_ref_map.get(g_nom) or
            aulas_ref_map.get(abrev) or
            g_obj.get("aula") or
            (grp_aulas_count[g_nom].most_common(1)[0][0] if grp_aulas_count[g_nom] else "")
        )

        clases_fuera = [c for c in clases if c["aula"] != aula_ref]

        if clases_fuera:
            fallos = []
            detalles_desglose = []
            for c in clases_fuera:
                d_nom = c["diaNombre"]
                h_in = c["horaEntrada"][:5]
                mat = c["materia"]
                prof = c["profesor"]
                aula_ocupada = c["aula"] or "Sin aula asignada"

                fallos.append(
                    f"{d_nom} {h_in}h: {mat} - {prof} - {aula_ocupada}"
                )
                detalles_desglose.append({
                    "dia": c["dia"],
                    "diaNombre": d_nom,
                    "indice": c["indice"],
                    "horaEntrada": c["horaEntrada"],
                    "horaSalida": c["horaSalida"],
                    "materia": mat,
                    "materiaCodigo": c.get("materiaCodigo", ""),
                    "profesor": prof,
                    "profesorId": c["profesorId"],
                    "aula": c["aula"],
                    "aulaReferencia": aula_ref,
                    "sesionId": c["sesionId"]
                })

            h_en_ref = len(clases) - len(clases_fuera)
            elementos_afectados.append({
                "grupo": g_nom,
                "abreviatura": abrev,
                "turno": turno,
                "modalidad": mod,
                "nivel": nivel,
                "etapa": etapa,
                "curso": curso,
                "aulaReferencia": aula_ref,
                "totalHoras": len(clases),
                "horasEnAulaRef": h_en_ref,
                "horasFuera": len(clases_fuera),
                "totalFallos": len(fallos),
                "fallos": fallos,
                "detalles": detalles_desglose
            })

    return {
        "id": "grupos_aula_referencia",
        "nombre": "Grupos - Aula de Referencia",
        "categoria": "Grupos",
        "tipoEntidad": "grupo",
        "icono": "fa-solid fa-chalkboard-user",
        "descripcion": "Comprueba que todas las sesiones de cada grupo se impartan en su aula de referencia. Reporta las sesiones que se imparten fuera de ella, detallando día, hora, materia/módulo, aula ocupada y profesor.",
        "totalAfectados": len(elementos_afectados),
        "totalEvaluados": total_evaluados,
        "estado": "DESCUADRE" if len(elementos_afectados) > 0 else "OK",
        "elementos": elementos_afectados
    }


def auditar_consulta_grupos_alternancia(datos_horario: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Consulta de Calidad: 'Grupos - Alternancia'.
    - Si una materia se da 2 veces por semana: al menos debe tener 1 día entre ambas.
      (No permitidos pares consecutivos en el ciclo semanal L-M-X-J-V-L: L-M, M-X, X-J, J-V, V-L).
    - Si se da 3 veces: los 2 días sin clase en la semana no deben ser consecutivos.
      (Considerando Lunes y Viernes consecutivos: L-M, M-X, X-J, J-V, V-L).
    """
    materias_def = datos_horario.get("materias", {})
    prof_map = {p["id"]: p.get("abreviatura", p.get("nombre", "")) for p in datos_horario.get("profesores", [])}
    grupos = datos_horario.get("grupos", [])
    dias_semana = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes"]

    # Pares de días consecutivos en ciclo semanal de 5 días (0=L, 1=M, 2=X, 3=J, 4=V)
    CONSECUTIVOS = {(0, 1), (1, 2), (2, 3), (3, 4), (4, 0), (1, 0), (2, 1), (3, 2), (4, 3), (0, 4)}

    # Indexar clases por grupo y materia
    grp_mats = defaultdict(lambda: defaultdict(lambda: {
        "dias": set(),
        "horas": 0,
        "profesores": set(),
        "materiaCodigo": ""
    }))
    grupos_con_clases = set()

    for tr in datos_horario.get("horario", []):
        dia = int(tr.get("dia", 0))
        for cl in tr.get("clases", []):
            mat_raw = cl.get("materia", "")
            mat_nom = resolver_nombre_materia(mat_raw, materias_def)
            prof_id = cl.get("profesor", "")
            prof_abr = prof_map.get(prof_id, prof_id)
            grps = cl.get("grupos", [cl.get("grupo", "")])
            for g in grps:
                if not g:
                    continue
                grupos_con_clases.add(g)
                grp_mats[g][mat_nom]["dias"].add(dia)
                grp_mats[g][mat_nom]["horas"] += 1
                if prof_abr:
                    grp_mats[g][mat_nom]["profesores"].add(prof_abr)
                grp_mats[g][mat_nom]["materiaCodigo"] = mat_raw

    elementos_afectados = []
    total_evaluados = 0

    for g in grupos:
        g_nom = g.get("nombre", "")
        if g_nom not in grupos_con_clases:
            continue

        total_evaluados += 1
        abrev = g.get("abreviatura", g_nom)
        turno = g.get("turno", "mañana")
        mod = g.get("modalidad", "Presencial")
        nivel = g.get("nivel", "OTROS")
        etapa = g.get("etapa", "OTROS")
        curso = g.get("curso", "")

        fallos = []
        detalles_desglose = []
        tot_horas_grupo = sum(info["horas"] for info in grp_mats[g_nom].values())

        for mat_nom, info in sorted(grp_mats[g_nom].items()):
            dias = sorted(info["dias"])
            prof_str = "/".join(sorted(info["profesores"])) if info["profesores"] else ""
            prof_label = f" ({prof_str})" if prof_str else ""
            mat_cod = info["materiaCodigo"]

            # Regla 2 días a la semana
            if len(dias) == 2:
                d1, d2 = dias
                if (d1, d2) in CONSECUTIVOS:
                    d1_nom = dias_semana[d1]
                    d2_nom = dias_semana[d2]
                    if (d1, d2) in ((0, 4), (4, 0)):
                        desc_dias = f"{d1_nom} y {d2_nom} (consecutivos fin de semana)"
                    else:
                        desc_dias = f"{d1_nom} y {d2_nom}"

                    fallos.append(f"{mat_nom}{prof_label}: 2 días sin día intermedio [{desc_dias}]")
                    detalles_desglose.append({
                        "materia": mat_nom,
                        "materiaCodigo": mat_cod,
                        "profesor": prof_str,
                        "tipo": "2_DIAS",
                        "diasClase": [dias_semana[d] for d in dias],
                        "diasSinClase": [dias_semana[d] for d in range(5) if d not in dias],
                        "totalHoras": info["horas"],
                        "motivo": f"Se imparte en 2 días consecutivos ({desc_dias}) sin al menos 1 día libre entre ambas sesiones"
                    })

            # Regla 3 días a la semana
            elif len(dias) == 3:
                sin_clase = sorted(set(range(5)) - set(dias))
                s1, s2 = sin_clase
                if (s1, s2) in CONSECUTIVOS:
                    s1_nom = dias_semana[s1]
                    s2_nom = dias_semana[s2]
                    dias_clase_nombres = ", ".join([dias_semana[d] for d in dias])
                    if (s1, s2) in ((0, 4), (4, 0)):
                        desc_sin = f"{s1_nom} y {s2_nom} (consecutivos fin de semana)"
                    else:
                        desc_sin = f"{s1_nom} y {s2_nom}"

                    fallos.append(f"{mat_nom}{prof_label}: 3 días con descanso consecutivo [Clases: {dias_clase_nombres} | Sin clase: {desc_sin}]")
                    detalles_desglose.append({
                        "materia": mat_nom,
                        "materiaCodigo": mat_cod,
                        "profesor": prof_str,
                        "tipo": "3_DIAS",
                        "diasClase": [dias_semana[d] for d in dias],
                        "diasSinClase": [dias_semana[d] for d in sin_clase],
                        "totalHoras": info["horas"],
                        "motivo": f"Se imparte en 3 días con los 2 días de descanso consecutivos ({desc_sin})"
                    })

        if fallos:
            elementos_afectados.append({
                "id": g_nom,
                "grupo": g_nom,
                "abreviatura": abrev,
                "turno": turno,
                "modalidad": mod,
                "nivel": nivel,
                "etapa": etapa,
                "curso": curso,
                "totalHoras": tot_horas_grupo,
                "totalFallos": len(fallos),
                "fallos": fallos,
                "detalles": detalles_desglose
            })

    return {
        "id": "grupos_alternancia",
        "nombre": "Grupos - Alternancia",
        "categoria": "Grupos",
        "tipoEntidad": "grupo",
        "icono": "fa-solid fa-arrows-rotate",
        "descripcion": "Comprueba que las materias que se imparten 2 días por semana tengan al menos 1 día entre ambas, y que si se imparten 3 días los 2 días sin clase en la semana no sean consecutivos (considerando lunes y viernes consecutivos).",
        "totalAfectados": len(elementos_afectados),
        "totalEvaluados": total_evaluados,
        "estado": "DESCUADRE" if len(elementos_afectados) > 0 else "OK",
        "elementos": elementos_afectados
    }


def auditar_consulta_materias_aulas(datos_horario: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Consulta de Calidad: 'Materias - Aulas'.
    - En un mismo grupo, comprueba que cada materia se imparta todos los días en la misma aula.
    - Si una materia tiene desdobles o varios profesores simultáneos, cada profesor debe impartir
      su parte siempre en la misma aula todos sus días lectivos.
    - Reporta los grupos que tienen alguna materia donde algún docente cambia de aula entre días,
      indicando la materia, el docente que cambia y el desglose de días lectivos en cada aula.
    """
    materias_def = datos_horario.get("materias", {})
    prof_map = {p["id"]: p.get("abreviatura", p.get("nombre", "")) for p in datos_horario.get("profesores", [])}
    grupos = datos_horario.get("grupos", [])
    dias_semana = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes"]

    # Indexar: grupo -> materia -> profesor -> aula -> set(dias)
    grp_mat_prof_aulas = defaultdict(lambda: defaultdict(lambda: defaultdict(lambda: defaultdict(set))))
    grp_mat_horas = defaultdict(lambda: defaultdict(int))
    grp_mat_raw = defaultdict(lambda: defaultdict(str))
    grupos_con_clases = set()

    for tr in datos_horario.get("horario", []):
        dia = int(tr.get("dia", 0))
        for cl in tr.get("clases", []):
            mat_raw = cl.get("materia", "")
            mat_nom = resolver_nombre_materia(mat_raw, materias_def)
            prof_id = cl.get("profesor", "")
            prof_abr = prof_map.get(prof_id, prof_id) or "Docente"
            aula = cl.get("aula", "") or "Sin aula"
            grps = cl.get("grupos", [cl.get("grupo", "")])
            for g in grps:
                if not g:
                    continue
                grupos_con_clases.add(g)
                grp_mat_prof_aulas[g][mat_nom][prof_abr][aula].add(dia)
                grp_mat_horas[g][mat_nom] += 1
                grp_mat_raw[g][mat_nom] = mat_raw

    elementos_afectados = []
    total_evaluados = 0

    for g in grupos:
        g_nom = g.get("nombre", "")
        if g_nom not in grupos_con_clases:
            continue

        total_evaluados += 1
        abrev = g.get("abreviatura", g_nom)
        turno = g.get("turno", "mañana")
        mod = g.get("modalidad", "Presencial")
        nivel = g.get("nivel", "OTROS")
        etapa = g.get("etapa", "OTROS")
        curso = g.get("curso", "")

        fallos = []
        detalles_desglose = []
        tot_horas_grupo = sum(grp_mat_horas[g_nom].values())

        for mat_nom, profs_dict in sorted(grp_mat_prof_aulas[g_nom].items()):
            profs_con_cambio = []
            for p, aulas_dict in sorted(profs_dict.items()):
                if len(aulas_dict) > 1:
                    partes = []
                    desglose_aulas = {}
                    for aula in sorted(aulas_dict.keys()):
                        dias_list = [dias_semana[d] for d in sorted(aulas_dict[aula]) if 0 <= d < len(dias_semana)]
                        partes.append(f"{aula}: {', '.join(dias_list)}")
                        desglose_aulas[aula] = dias_list
                    profs_con_cambio.append({
                        "profesor": p,
                        "desglose_str": " | ".join(partes),
                        "desglose_aulas": desglose_aulas
                    })

            if profs_con_cambio:
                mat_cod = grp_mat_raw[g_nom][mat_nom]
                if len(profs_dict) == 1:
                    p_info = profs_con_cambio[0]
                    p_str = f" ({p_info['profesor']})" if p_info['profesor'] != "Docente" else ""
                    texto_fallo = f"{mat_nom}{p_str} → {p_info['desglose_str']}"
                else:
                    detalles_p = [f"{p_info['profesor']}: {p_info['desglose_str']}" for p_info in profs_con_cambio]
                    texto_fallo = f"{mat_nom} → {' ; '.join(detalles_p)}"

                fallos.append(texto_fallo)
                detalles_desglose.append({
                    "materia": mat_nom,
                    "materiaCodigo": mat_cod,
                    "profesoresAfectados": [p["profesor"] for p in profs_con_cambio],
                    "totalProfesores": len(profs_dict),
                    "profsConCambio": profs_con_cambio,
                    "totalHoras": grp_mat_horas[g_nom][mat_nom]
                })

        if fallos:
            elementos_afectados.append({
                "id": g_nom,
                "grupo": g_nom,
                "abreviatura": abrev,
                "turno": turno,
                "modalidad": mod,
                "nivel": nivel,
                "etapa": etapa,
                "curso": curso,
                "totalHoras": tot_horas_grupo,
                "totalFallos": len(fallos),
                "fallos": fallos,
                "detalles": detalles_desglose
            })

    return {
        "id": "materias_aulas",
        "nombre": "Materias - Aulas",
        "categoria": "Materias",
        "tipoEntidad": "grupo",
        "icono": "fa-solid fa-door-open",
        "descripcion": "Comprueba que cada materia de un mismo grupo se imparta todos los días en la misma aula (o que cada docente mantenga su aula fija en desdobles). Reporta los grupos con cambios de aula entre días indicando el docente y las aulas utilizadas.",
        "totalAfectados": len(elementos_afectados),
        "totalEvaluados": total_evaluados,
        "estado": "DESCUADRE" if len(elementos_afectados) > 0 else "OK",
        "elementos": elementos_afectados
    }


def auditar_consulta_grupos_distribucion_semi(datos_horario: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Consulta de Calidad: 'Grupos - Distribución semi'.
    Evalúa la equidad en la distribución temporal de los grupos semipresenciales:
    1. Equilibrio 50/50 entre mañana y tarde (+-1 si total es impar).
    2. Reparto homogéneo diario en los 5 días lectivos de la semana (Lunes a Viernes).
    Ordena los grupos semipresenciales por peor resultado (menor % de distribución equitativa).
    """
    hora_corte_tarde = params.get("hora_corte_tarde", "15:00:00")
    grupos = datos_horario.get("grupos", [])

    # Mapa de tramos para horaEntrada
    tramos_dict = {}
    for m in datos_horario.get("marcos", []):
        mid = m.get("id", "A")
        for t in m.get("tramos", []):
            dia = int(t.get("dia", 0))
            idx = int(t.get("indice", 0))
            tramos_dict[(mid, dia, idx)] = t.get("horaEntrada", "00:00:00")

    materias_def = datos_horario.get("materias", {})
    dias_semana = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes"]

    # Indexar horas por grupo, día y franja (M/T), así como por módulos
    grp_days_m = defaultdict(lambda: [0] * 5)
    grp_days_t = defaultdict(lambda: [0] * 5)
    grp_modulos = defaultdict(lambda: defaultdict(lambda: {"M": 0, "T": 0}))

    for tr in datos_horario.get("horario", []):
        dia = int(tr.get("dia", 0))
        idx = int(tr.get("indice", 0))
        marco = tr.get("marco", "A")
        h_in = tramos_dict.get((marco, dia, idx), "00:00:00")
        es_tarde = h_in >= hora_corte_tarde

        if 0 <= dia < 5:
            for cl in tr.get("clases", []):
                mat_raw = cl.get("materia", "")
                mat_nom = resolver_nombre_materia(mat_raw, materias_def)
                grps = cl.get("grupos", [cl.get("grupo", "")])
                for g in grps:
                    if not g:
                        continue
                    if es_tarde:
                        grp_days_t[g][dia] += 1
                        grp_modulos[g][mat_nom]["T"] += 1
                    else:
                        grp_days_m[g][dia] += 1
                        grp_modulos[g][mat_nom]["M"] += 1

    elementos = []

    for g_obj in grupos:
        g_nom = g_obj.get("nombre", "")
        abrev = g_obj.get("abreviatura", g_nom)
        turno = g_obj.get("turno") or g_obj.get("turnoSugerido", "")
        mod = g_obj.get("modalidad", "")
        nivel = g_obj.get("nivel", "")
        etapa = g_obj.get("etapa", "")
        curso = g_obj.get("cursoNombreCompleto", "") or g_obj.get("nombreCompleto", "")

        es_semi = (
            turno == "distancia" or
            mod in ["Semipresencial", "Distancia"] or
            "SEMI" in curso.upper() or
            "DIST" in curso.upper() or
            "SEMI" in abrev.upper()
        )
        if not es_semi:
            continue

        m_days = grp_days_m[g_nom]
        t_days = grp_days_t[g_nom]
        nm = sum(m_days)
        nt = sum(t_days)
        tot = nm + nt

        if tot == 0:
            continue

        # 1. Factor de Equilibrio de Franja (Balance 50/50)
        ideal_min = tot // 2
        actual_min = min(nm, nt)
        if tot % 2 == 0:
            bal = actual_min / (tot / 2.0) if tot > 0 else 0.0
        else:
            bal = min(1.0, actual_min / float(ideal_min)) if ideal_min > 0 else 0.0

        # 2. Factor de Reparto Diario Homogéneo (Uniformidad Mañana y Tarde en 5 días)
        if nm > 0:
            mu_m = nm / 5.0
            dev_m = sum(abs(x - mu_m) for x in m_days)
            u_m = max(0.0, 1.0 - dev_m / (1.6 * nm))
        else:
            u_m = 0.0

        if nt > 0:
            mu_t = nt / 5.0
            dev_t = sum(abs(x - mu_t) for x in t_days)
            u_t = max(0.0, 1.0 - dev_t / (1.6 * nt))
        else:
            u_t = 0.0

        u_avg = (u_m + u_t) / 2.0
        score = round(bal * u_avg * 100.0, 1)
        bal_pct = round(bal * 100.0, 1)
        um_pct = round(u_m * 100.0, 1)
        ut_pct = round(u_t * 100.0, 1)

        # Generar desglose de fallos y detalles legibles
        fallos = [
            f"Distribución equitativa global: {score}% (Equilibrio M/T: {bal_pct}%, Homogeneidad semanal: {round(u_avg * 100.0, 1)}%)",
            f"Balance franjas: {nm}h Mañana / {nt}h Tarde (ideal: {tot // 2}h / {tot - tot // 2}h)",
            f"Reparto Mañana ({um_pct}% homog.): L:{m_days[0]}h, M:{m_days[1]}h, X:{m_days[2]}h, J:{m_days[3]}h, V:{m_days[4]}h",
            f"Reparto Tarde ({ut_pct}% homog.): L:{t_days[0]}h, M:{t_days[1]}h, X:{t_days[2]}h, J:{t_days[3]}h, V:{t_days[4]}h"
        ]

        # Verificar si algún módulo supera la descompensación admisible (+-1 si impar)
        for mat, cnts in grp_modulos[g_nom].items():
            tot_mod = cnts["M"] + cnts["T"]
            min_req = tot_mod // 2
            if cnts["M"] < min_req or cnts["T"] < min_req:
                fallos.append(f"Módulo {mat} ({tot_mod}h): {cnts['M']}h mañana y {cnts['T']}h tarde (descompensado)")

        dias_con_cero = [dias_semana[d] for d in range(5) if m_days[d] == 0 and t_days[d] == 0]
        if dias_con_cero:
            fallos.append(f"Días sin docencia en toda la jornada: {', '.join(dias_con_cero)}")

        elementos.append({
            "id": g_nom,
            "grupo": g_nom,
            "abreviatura": abrev,
            "turno": turno,
            "modalidad": mod,
            "nivel": nivel,
            "etapa": etapa,
            "curso": curso,
            "totalHoras": tot,
            "horasManana": nm,
            "horasTarde": nt,
            "diasManana": m_days,
            "diasTarde": t_days,
            "diasDocencia": [m_days[d] + t_days[d] for d in range(5)],
            "balance": bal_pct,
            "uniformidadManana": um_pct,
            "uniformidadTarde": ut_pct,
            "score": score,
            "totalFallos": len(fallos),
            "fallos": fallos,
            "detalles": {
                "score": score,
                "balance": bal_pct,
                "uniformidadManana": um_pct,
                "uniformidadTarde": ut_pct,
                "horasManana": nm,
                "horasTarde": nt,
                "diasManana": m_days,
                "diasTarde": t_days
            }
        })

    # Ordenar por el peor resultado (menor score primero, luego alfabético)
    elementos.sort(key=lambda x: (x["score"], x["abreviatura"]))

    peor_score = elementos[0]["score"] if elementos else 100.0
    mejor_score = elementos[-1]["score"] if elementos else 100.0

    return {
        "id": "grupos_distribucion_semi",
        "nombre": "Grupos - Distribución semi",
        "categoria": "Grupos",
        "tipoEntidad": "grupo",
        "icono": "fa-solid fa-scale-balanced",
        "descripcion": "Evalúa el porcentaje de distribución equitativa de las horas de semipresencial entre mañana y tarde (50/50) y su reparto homogéneo a lo largo de los 5 días de la semana, ordenando del menor al mayor porcentaje.",
        "totalAfectados": len(elementos),
        "totalEvaluados": len(elementos),
        "peorScore": peor_score,
        "mejorScore": mejor_score,
        "estado": "DESCUADRE" if any(e["score"] < 70.0 for e in elementos) else "OK",
        "elementos": elementos
    }


def auditar_consulta_profesores_permanencia_maxima(datos_horario: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Consulta de Calidad Profesores: 'Permanencia máxima'.
    Comprueba los profesores cuya permanencia semanal supera el límite institucional debido a huecos en su horario.
    Regla adaptativa para la Reunión de Departamento (RDD):
    - RDD Interna (entre otras sesiones): se computa como hora ocupada y se evalúa sobre 25h.
    - RDD en Extremo (a primera o última hora): no estira la jornada continua y se evalúa sobre 24h.
    - Sin RDD: se evalúa sobre 25h.
    """
    perm_max_base = obtener_permanencia_maxima_tabla(params)
    profes_def = {p["id"]: p for p in datos_horario.get("profesores", [])}
    period_slots = [0, 1, 2, 4, 5, 6, 8, 10, 11, 12, 14, 15, 16]
    dias_semana = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes"]

    slot_horas_nombre = {
        0: "08:00", 1: "08:55", 2: "09:50", 3: "10:45", 4: "11:10",
        5: "12:05", 6: "13:00", 8: "14:05", 10: "15:00", 11: "15:55",
        12: "16:50", 14: "18:10", 15: "19:05", 16: "20:00"
    }
    slot_horas_fin = {
        0: "08:55", 1: "09:50", 2: "10:45", 3: "11:10", 4: "12:05",
        5: "13:00", 6: "13:55", 8: "15:00", 10: "15:55", 11: "16:50",
        12: "17:45", 14: "19:05", 15: "20:00", 16: "20:55"
    }

    prof_day_other_slots = defaultdict(lambda: defaultdict(set))
    prof_day_rdd_slots = defaultdict(lambda: defaultdict(set))
    prof_day_rdd_names = defaultdict(lambda: defaultdict(list))
    prof_day_pati_slots = defaultdict(lambda: defaultdict(set))
    prof_lectivas = defaultdict(int)
    prof_guardias = defaultdict(int)
    prof_comp = defaultdict(int)

    for tr in datos_horario.get("horario", []):
        dia = int(tr.get("dia", 0))
        idx = int(tr.get("indice", 0))
        for cl in tr.get("clases", []):
            profs_cl = []
            if cl.get("profesor"):
                profs_cl.append(cl.get("profesor"))
            if cl.get("profesores"):
                profs_cl.extend(cl.get("profesores"))
            if cl.get("otros_profesores"):
                profs_cl.extend(cl.get("otros_profesores"))
            for p in set(profs_cl):
                if p:
                    prof_day_other_slots[p][dia].add(idx)
                    prof_lectivas[p] += 1
        for g in tr.get("guardias", []):
            profs_g = []
            if g.get("profesor"):
                profs_g.append(g.get("profesor"))
            if g.get("profesores"):
                profs_g.extend(g.get("profesores"))
            is_pati = bool(g.get("enRecreos")) or ("PATI" in (g.get("nombre") or "").upper()) or ("RECREO" in (g.get("nombre") or "").upper())
            for p in set(profs_g):
                if p:
                    prof_day_other_slots[p][dia].add(idx)
                    prof_guardias[p] += 1
                    if is_pati:
                        prof_day_pati_slots[p][dia].add(idx)
        for comp in tr.get("complementarias", []):
            profs_c = []
            if comp.get("profesor"):
                profs_c.append(comp.get("profesor"))
            if comp.get("profesores"):
                profs_c.extend(comp.get("profesores"))
            for p in set(profs_c):
                if p:
                    prof_day_other_slots[p][dia].add(idx)
                    prof_comp[p] += 1
        for r in tr.get("reuniones", []):
            r_nom = r.get("nombre", "")
            is_rdd = ("RDD" in r_nom.upper() or "DEPART" in r_nom.upper())
            for p in r.get("profesores", []):
                if is_rdd:
                    prof_day_rdd_slots[p][dia].add(idx)
                    prof_day_rdd_names[p][dia].append(r_nom)
                else:
                    prof_day_other_slots[p][dia].add(idx)
                    prof_comp[p] += 1

    elementos_afectados = []
    total_evaluados = 0

    for p_id, p_info in sorted(profes_def.items(), key=lambda x: x[1].get("abreviatura", "")):
        abrev = p_info.get("abreviatura", p_id)
        nom = p_info.get("nombreCompleto", abrev)
        dpto = p_info.get("departamento", "")

        tiene_actividades = any(prof_day_other_slots[p_id][d] or prof_day_rdd_slots[p_id][d] for d in range(5))
        if not tiene_actividades:
            continue

        total_evaluados += 1

        # Clasificación adaptativa de RDD
        rdd_days = [(d, s) for d in range(5) for s in prof_day_rdd_slots[p_id].get(d, set())]
        es_interna = False
        tiene_rdd = len(rdd_days) > 0

        if tiene_rdd:
            for d, rdd_s in rdd_days:
                other_s = prof_day_other_slots[p_id].get(d, set())
                if other_s:
                    min_oth = min(other_s)
                    max_oth = max(other_s)
                    if min_oth < rdd_s < max_oth:
                        es_interna = True
                        break

            if es_interna:
                umbral = perm_max_base
                tipo_rdd = "interna"
                rdd_desc = f"RDD Interna (evaluado a {umbral}h)"
                badge_rdd = "RDD Interna (25h)"
            else:
                umbral = perm_max_base - 1
                tipo_rdd = "extremo"
                rdd_desc = f"RDD en Extremo (evaluado a {umbral}h)"
                badge_rdd = "RDD en Extremo (24h)"
        else:
            umbral = perm_max_base
            tipo_rdd = "sin_rdd"
            rdd_desc = f"Sin RDD asignada (evaluado a {umbral}h)"
            badge_rdd = "Sin RDD (25h)"

        # Medir jornada día a día
        tot_perm = 0
        tot_huecos = 0
        tot_activas = 0
        dias_detalle = []
        dias_texto = []

        for dia in range(5):
            other_s = prof_day_other_slots[p_id].get(dia, set())
            rdd_s = prof_day_rdd_slots[p_id].get(dia, set())

            day_slots = set(other_s)
            if es_interna and rdd_s:
                day_slots.update(rdd_s)

            if not day_slots:
                continue

            min_s = min(day_slots)
            max_s = max(day_slots)

            academic_in_span = [s for s in period_slots if min_s <= s <= max_s]
            h = len(academic_in_span)
            if h == 0 and (3 in day_slots or 13 in day_slots):
                h = 1
            elif 3 in day_slots and min_s == 3 and 2 not in day_slots:
                h += 1

            active_academic = set(s for s in day_slots if s in period_slots)
            if 3 in day_slots and 2 not in day_slots and 4 not in day_slots:
                active_academic.add(3)

            # Tratamiento Guardia de Patio: la sesión libre contigua (antes o después) no se considera hueco
            justified_academic = set(active_academic)
            sesiones_libres_pati = []
            for p_slot in sorted(prof_day_pati_slots[p_id].get(dia, set())):
                s_post = p_slot + 1
                s_ante = p_slot - 1
                if s_post in academic_in_span and s_post not in justified_academic:
                    sesiones_libres_pati.append(s_post)
                    justified_academic.add(s_post)
                elif s_ante in academic_in_span and s_ante not in justified_academic:
                    sesiones_libres_pati.append(s_ante)
                    justified_academic.add(s_ante)

            huecos = max(0, h - len(justified_academic))

            tot_perm += h
            tot_huecos += huecos
            tot_activas += len(active_academic)

            h_ini = slot_horas_nombre.get(min_s, f"s{min_s}")
            h_fin = slot_horas_fin.get(max_s, f"s{max_s}")
            d_nom = dias_semana[dia]

            horas_libres_pati = [slot_horas_nombre.get(s, f"s{s}") for s in sesiones_libres_pati]
            hora_libre_pati_str = ", ".join(horas_libres_pati) if horas_libres_pati else None

            dias_detalle.append({
                "dia": dia,
                "diaNombre": d_nom,
                "horas": h,
                "huecos": huecos,
                "horaInicio": h_ini,
                "horaFin": h_fin,
                "sesionMin": min_s,
                "sesionMax": max_s,
                "sesionesLibresPati": sesiones_libres_pati,
                "horaLibrePati": hora_libre_pati_str
            })

            pati_txt = f" (libre pati {hora_libre_pati_str})" if hora_libre_pati_str else ""
            hueco_txt = f" con {huecos}h hueco" if huecos == 1 else (f" con {huecos}h huecos" if huecos > 1 else "")
            dias_texto.append(f"{d_nom}: {h}h [{h_ini} a {h_fin}{hueco_txt}{pati_txt}]")

        if tot_perm > umbral:
            exceso = tot_perm - umbral
            fallos = [
                f"Permanencia semanal de {tot_perm}h (supera el límite de {umbral}h en +{exceso}h) con {tot_huecos}h de huecos libres",
                f"Tratamiento RDD: {rdd_desc}",
                f"Desglose diario: {' · '.join(dias_texto)}"
            ]

            elementos_afectados.append({
                "id": p_id,
                "profesorId": p_id,
                "abreviatura": abrev,
                "nombre": nom,
                "departamento": dpto,
                "permanencia": tot_perm,
                "umbral": umbral,
                "exceso": exceso,
                "huecos": tot_huecos,
                "horasLectivas": prof_lectivas[p_id],
                "horasGuardias": prof_guardias[p_id],
                "horasComplementarias": prof_comp[p_id],
                "tipoRDD": tipo_rdd,
                "badgeRDD": badge_rdd,
                "totalFallos": len(fallos),
                "fallos": fallos,
                "diasDetalle": dias_detalle,
                "detalles": {
                    "permanencia": tot_perm,
                    "umbral": umbral,
                    "exceso": exceso,
                    "huecos": tot_huecos,
                    "tipoRDD": tipo_rdd,
                    "diasDetalle": dias_detalle
                }
            })

    # Ordenar de mayor a menor exceso, luego permanencia y huecos
    elementos_afectados.sort(key=lambda x: (x["exceso"], x["permanencia"], x["huecos"]), reverse=True)

    return {
        "id": "profesores_permanencia_maxima",
        "nombre": "Permanencia máxima",
        "categoria": "Profesores",
        "tipoEntidad": "profesor",
        "icono": "fa-solid fa-business-time",
        "descripcion": "Comprueba los profesores cuya permanencia semanal supera el límite legal por huecos en su horario. La sesión libre antes o después de guardia de patio no se considera hueco. Si la reunión de departamento es interna se evalúa a 25h; si queda en extremo de jornada se excluye y se evalúa a 24h.",
        "totalAfectados": len(elementos_afectados),
        "totalEvaluados": total_evaluados,
        "estado": "DESCUADRE" if len(elementos_afectados) > 0 else "OK",
        "elementos": elementos_afectados
    }


def auditar_consulta_profesores_horario_incompatible(datos_horario: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Consulta de Calidad Profesores: 'H. Salida - H. Entrada incompatibles'.
    Comprueba el descanso obligatorio mínimo de 12 horas entre jornadas consecutivas (art. 34.3 ET).
    Detecta profesores que tengan clase en la última sesión de un día (ej. 20:00 - 20:55, slot 16)
    y en la primera sesión del día lectivo siguiente (ej. 08:00 - 08:55, slot 0).
    La transición Viernes -> Lunes no se evalúa al mediar el fin de semana (> 59h de descanso).
    """
    solo_clases = params.get("solo_clases_descanso_nocturno", True)
    profes_def = {p["id"]: p for p in datos_horario.get("profesores", [])}
    materias_def = datos_horario.get("materias", {})
    dias_semana = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes"]

    # Determinar slots extremos de la jornada por día
    marcos = datos_horario.get("marcos", [])
    slot_min_dia = {}
    slot_max_dia = {}
    hora_inicio_slot = {}
    hora_fin_slot = {}

    for m in marcos:
        for t in m.get("tramos", []):
            d = int(t.get("dia", 0))
            idx = int(t.get("indice", 0))
            h_ini = t.get("horaEntrada", "")
            h_fin = t.get("horaSalida", "")
            if h_ini and len(h_ini) >= 5:
                hora_inicio_slot[idx] = h_ini[:5]
            if h_fin and len(h_fin) >= 5:
                hora_fin_slot[idx] = h_fin[:5]
            if t.get("tipo") == "lectivo":
                if d not in slot_min_dia or idx < slot_min_dia[d]:
                    slot_min_dia[d] = idx
                if d not in slot_max_dia or idx > slot_max_dia[d]:
                    slot_max_dia[d] = idx

    # Valores por defecto para Marco A (08:00 - 08:55 slot 0; 20:00 - 20:55 slot 16)
    slot_min_def = 0
    slot_max_def = 16
    hora_inicio_slot.setdefault(0, "08:00")
    hora_fin_slot.setdefault(0, "08:55")
    hora_inicio_slot.setdefault(16, "20:00")
    hora_fin_slot.setdefault(16, "20:55")

    # Mapear actividades por profesor en cada (dia, slot)
    prof_slot_actividades = defaultdict(lambda: defaultdict(list))
    profesores_activos = set()

    for tr in datos_horario.get("horario", []):
        dia = int(tr.get("dia", 0))
        idx = int(tr.get("indice", 0))

        # 1. Clases
        for cl in tr.get("clases", []):
            profs_cl = []
            if cl.get("profesor"):
                profs_cl.append(cl.get("profesor"))
            if cl.get("profesores"):
                profs_cl.extend(cl.get("profesores"))
            if cl.get("otros_profesores"):
                profs_cl.extend(cl.get("otros_profesores"))

            raw_mat = cl.get("materia", "")
            mat_nom = resolver_nombre_materia(raw_mat, materias_def)
            grupo_nom = cl.get("grupo") or (cl.get("grupos", [None])[0] if cl.get("grupos") else "") or ""
            aula_nom = cl.get("aula", "")

            for p in set(profs_cl):
                if p:
                    profesores_activos.add(p)
                    prof_slot_actividades[p][(dia, idx)].append({
                        "tipo": "clase",
                        "materia": mat_nom,
                        "materiaRaw": raw_mat,
                        "grupo": grupo_nom,
                        "aula": aula_nom,
                        "horaInicio": hora_inicio_slot.get(idx, ""),
                        "horaFin": hora_fin_slot.get(idx, "")
                    })

        # 2. Guardias (si no es solo_clases)
        if not solo_clases:
            for g in tr.get("guardias", []):
                profs_g = []
                if g.get("profesor"):
                    profs_g.append(g.get("profesor"))
                if g.get("profesores"):
                    profs_g.extend(g.get("profesores"))
                g_nom = g.get("nombre") or "Guardia"
                for p in set(profs_g):
                    if p:
                        profesores_activos.add(p)
                        prof_slot_actividades[p][(dia, idx)].append({
                            "tipo": "guardia",
                            "materia": f"Guardia ({g_nom})",
                            "materiaRaw": g_nom,
                            "grupo": "",
                            "aula": "",
                            "horaInicio": hora_inicio_slot.get(idx, ""),
                            "horaFin": hora_fin_slot.get(idx, "")
                        })

            # 3. Complementarias (si no es solo_clases)
            for comp in tr.get("complementarias", []):
                profs_c = []
                if comp.get("profesor"):
                    profs_c.append(comp.get("profesor"))
                if comp.get("profesores"):
                    profs_c.extend(comp.get("profesores"))
                c_nom = comp.get("nombre") or "Complementaria"
                for p in set(profs_c):
                    if p:
                        profesores_activos.add(p)
                        prof_slot_actividades[p][(dia, idx)].append({
                            "tipo": "complementaria",
                            "materia": f"Comp ({c_nom})",
                            "materiaRaw": c_nom,
                            "grupo": "",
                            "aula": "",
                            "horaInicio": hora_inicio_slot.get(idx, ""),
                            "horaFin": hora_fin_slot.get(idx, "")
                        })

            # 4. Reuniones (si no es solo_clases)
            for r in tr.get("reuniones", []):
                r_nom = r.get("nombre") or "Reunión"
                for p in r.get("profesores", []):
                    if p:
                        profesores_activos.add(p)
                        prof_slot_actividades[p][(dia, idx)].append({
                            "tipo": "reunion",
                            "materia": f"Reunión ({r_nom})",
                            "materiaRaw": r_nom,
                            "grupo": "",
                            "aula": "",
                            "horaInicio": hora_inicio_slot.get(idx, ""),
                            "horaFin": hora_fin_slot.get(idx, "")
                        })

    elementos_afectados = []
    total_evaluados = len(profes_def) if profes_def else len(profesores_activos)

    for p_id, p_info in sorted(profes_def.items(), key=lambda x: x[1].get("abreviatura", "")):
        abrev = p_info.get("abreviatura", p_id)
        nom = p_info.get("nombreCompleto", abrev)
        dpto = p_info.get("departamento", "")

        transiciones_prof = []

        # Evaluar transiciones entre días laborables consecutivos (0->1, 1->2, 2->3, 3->4)
        for d in range(4):
            slot_salida = slot_max_dia.get(d, slot_max_def)
            slot_entrada = slot_min_dia.get(d + 1, slot_min_def)

            acts_salida = prof_slot_actividades[p_id].get((d, slot_salida), [])
            acts_entrada = prof_slot_actividades[p_id].get((d + 1, slot_entrada), [])

            if acts_salida and acts_entrada:
                h_salida_ini = hora_inicio_slot.get(slot_salida, "20:00")
                h_salida_fin = hora_fin_slot.get(slot_salida, "20:55")
                h_entrada_ini = hora_inicio_slot.get(slot_entrada, "08:00")
                h_entrada_fin = hora_fin_slot.get(slot_entrada, "08:55")

                # Calcular descanso
                try:
                    h_sal_parts = [int(x) for x in h_salida_fin.split(":")[:2]]
                    h_ent_parts = [int(x) for x in h_entrada_ini.split(":")[:2]]
                    minutos_medianoche = (24 * 60) - (h_sal_parts[0] * 60 + h_sal_parts[1])
                    minutos_desde_medianoche = h_ent_parts[0] * 60 + h_ent_parts[1]
                    total_rest_min = minutos_medianoche + minutos_desde_medianoche
                except Exception:
                    total_rest_min = 665  # 11h 05m por defecto

                deficit_min = max(0, 720 - total_rest_min)

                def _formato_act(acts):
                    items = []
                    for a in acts:
                        partes = [a["materia"]]
                        if a.get("grupo"):
                            partes.append(f"({a['grupo']})")
                        if a.get("aula"):
                            partes.append(f"[{a['aula']}]")
                        items.append(" ".join(partes))
                    return ", ".join(items)

                resumen_sal = _formato_act(acts_salida)
                resumen_ent = _formato_act(acts_entrada)

                descanso_horas_str = f"{total_rest_min // 60}h {total_rest_min % 60:02d}m"
                deficit_str = f"-{deficit_min}m" if deficit_min > 0 else "0m"

                fallo_str = (
                    f"{dias_semana[d]} {h_salida_ini}-{h_salida_fin} ({resumen_sal}) → "
                    f"{dias_semana[d+1]} {h_entrada_ini}-{h_entrada_fin} ({resumen_ent}): "
                    f"descanso de {descanso_horas_str} (mínimo legal 12h, déficit de {deficit_min} min)"
                )

                transiciones_prof.append({
                    "diaSalida": d,
                    "diaSalidaNombre": dias_semana[d],
                    "slotSalida": slot_salida,
                    "horaSalidaInicio": h_salida_ini,
                    "horaSalidaFin": h_salida_fin,
                    "resumenSalida": resumen_sal,
                    "actividadesSalida": acts_salida,
                    "diaEntrada": d + 1,
                    "diaEntradaNombre": dias_semana[d + 1],
                    "slotEntrada": slot_entrada,
                    "horaEntradaInicio": h_entrada_ini,
                    "horaEntradaFin": h_entrada_fin,
                    "resumenEntrada": resumen_ent,
                    "actividadesEntrada": acts_entrada,
                    "descansoMinutos": total_rest_min,
                    "descansoTexto": descanso_horas_str,
                    "deficitMinutos": deficit_min,
                    "deficitTexto": deficit_str,
                    "texto": fallo_str
                })

        if transiciones_prof:
            elementos_afectados.append({
                "id": p_id,
                "profesorId": p_id,
                "abreviatura": abrev,
                "nombre": nom,
                "departamento": dpto,
                "totalTransicionesIncompatibles": len(transiciones_prof),
                "transiciones": transiciones_prof,
                "totalFallos": len(transiciones_prof),
                "fallos": [t["texto"] for t in transiciones_prof],
                "detalles": {
                    "totalTransiciones": len(transiciones_prof),
                    "transiciones": transiciones_prof
                }
            })

    # Ordenar profesores por cantidad de transiciones incompatibles y abreviatura
    elementos_afectados.sort(key=lambda x: (x["totalTransicionesIncompatibles"], x["abreviatura"]), reverse=True)

    return {
        "id": "profesores_horario_incompatible",
        "nombre": "H. Salida - H. Entrada incompatibles",
        "categoria": "Profesores",
        "tipoEntidad": "profesor",
        "icono": "fa-solid fa-moon",
        "descripcion": "Comprueba el descanso obligatorio mínimo de 12 horas entre jornadas consecutivas. Ningún docente puede tener clase la última sesión de un día (20:00 - 20:55) y la primera sesión del día siguiente (08:00 - 08:55).",
        "totalAfectados": len(elementos_afectados),
        "totalEvaluados": total_evaluados,
        "estado": "DESCUADRE" if len(elementos_afectados) > 0 else "OK",
        "elementos": elementos_afectados
    }


def auditar_consulta_profesores_guardias_mismo_dia(datos_horario: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Consulta de Calidad Profesores: 'Guardias mismo día'.
    Comprueba los profesores que tienen asignada más de una sesión de guardia en un mismo día lectivo.
    Detalla los días afectados, las franjas horarias y los tipos de guardias asignadas.
    """
    profes_def = {p["id"]: p for p in datos_horario.get("profesores", [])}
    dias_semana = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes"]

    slot_horas_nombre = {
        0: "08:00", 1: "08:55", 2: "09:50", 3: "10:45", 4: "11:10",
        5: "12:05", 6: "13:00", 8: "14:05", 10: "15:00", 11: "15:55",
        12: "16:50", 14: "18:10", 15: "19:05", 16: "20:00"
    }
    slot_horas_fin = {
        0: "08:55", 1: "09:50", 2: "10:45", 3: "11:10", 4: "12:05",
        5: "13:00", 6: "13:55", 8: "15:00", 10: "15:55", 11: "16:50",
        12: "17:45", 14: "19:05", 15: "20:00", 16: "20:55"
    }

    # Extraer horas de marcos si están definidos
    for m in datos_horario.get("marcos", []):
        for t in m.get("tramos", []):
            idx = int(t.get("indice", 0))
            hi = t.get("horaEntrada", "")
            hf = t.get("horaSalida", "")
            if hi and len(hi) >= 5:
                slot_horas_nombre[idx] = hi[:5]
            if hf and len(hf) >= 5:
                slot_horas_fin[idx] = hf[:5]

    prof_dia_guardias = defaultdict(lambda: defaultdict(list))
    prof_total_guardias = defaultdict(int)
    profesores_activos = set()

    for tr in datos_horario.get("horario", []):
        dia = int(tr.get("dia", 0))
        idx = int(tr.get("indice", 0))
        for g in tr.get("guardias", []):
            profs_g = []
            if g.get("profesor"):
                profs_g.append(g.get("profesor"))
            if g.get("profesores"):
                profs_g.extend(g.get("profesores"))
            g_nom = g.get("nombre") or "Guardia"
            en_recreo = bool(g.get("enRecreos")) or ("PATI" in g_nom.upper()) or ("RECREO" in g_nom.upper())
            h_ini = slot_horas_nombre.get(idx, f"Slot {idx}")
            h_fin = slot_horas_fin.get(idx, "")
            hora_str = f"{h_ini}-{h_fin}" if h_fin else h_ini

            for p in set(profs_g):
                if p:
                    profesores_activos.add(p)
                    prof_total_guardias[p] += 1
                    prof_dia_guardias[p][dia].append({
                        "slot": idx,
                        "nombre": g_nom,
                        "enRecreos": en_recreo,
                        "horaInicio": h_ini,
                        "horaFin": h_fin,
                        "horario": hora_str
                    })

    elementos_afectados = []
    total_evaluados = len(profes_def) if profes_def else len(profesores_activos)

    for p_id, p_info in sorted(profes_def.items(), key=lambda x: x[1].get("abreviatura", "")):
        abrev = p_info.get("abreviatura", p_id)
        nom = p_info.get("nombreCompleto", abrev)
        dpto = p_info.get("departamento", "")

        dias_afectados = []
        all_guardias_tipos = set()

        for d in range(5):
            gs = sorted(prof_dia_guardias[p_id].get(d, []), key=lambda x: x["slot"])
            if len(gs) > 1:
                resumen_gs = ", ".join([f"{g['horaInicio']} {g['nombre']}" for g in gs])
                fallo_str = f"{dias_semana[d]}: {len(gs)} guardias [{resumen_gs}]"
                dias_afectados.append({
                    "dia": d,
                    "diaNombre": dias_semana[d],
                    "totalGuardias": len(gs),
                    "guardias": gs,
                    "resumen": f"{len(gs)} guardias ({resumen_gs})",
                    "texto": fallo_str
                })
                for g in gs:
                    all_guardias_tipos.add(g["nombre"])

        if dias_afectados:
            es_equipo_directivo = all("EQUIPODIRECTIVO" in t.upper() for t in all_guardias_tipos)
            max_en_un_dia = max(d["totalGuardias"] for d in dias_afectados)
            total_dias = len(dias_afectados)

            elementos_afectados.append({
                "id": p_id,
                "profesorId": p_id,
                "abreviatura": abrev,
                "nombre": nom,
                "departamento": dpto,
                "esEquipoDirectivo": es_equipo_directivo,
                "totalDiasMultiplesGuardias": total_dias,
                "maxGuardiasDia": max_en_un_dia,
                "totalGuardiasSemana": prof_total_guardias[p_id],
                "tiposGuardia": sorted(list(all_guardias_tipos)),
                "diasAfectados": dias_afectados,
                "totalFallos": len(dias_afectados),
                "fallos": [d["texto"] for d in dias_afectados],
                "detalles": {
                    "totalDias": total_dias,
                    "maxGuardiasDia": max_en_un_dia,
                    "totalGuardiasSemana": prof_total_guardias[p_id],
                    "esEquipoDirectivo": es_equipo_directivo,
                    "diasAfectados": dias_afectados
                }
            })

    # Ordenar de mayor a menor días afectados, luego max guardias en un día y abreviatura
    elementos_afectados.sort(key=lambda x: (x["totalDiasMultiplesGuardias"], x["maxGuardiasDia"], x["abreviatura"]), reverse=True)

    return {
        "id": "profesores_guardias_mismo_dia",
        "nombre": "Guardias mismo día",
        "categoria": "Profesores",
        "tipoEntidad": "profesor",
        "icono": "fa-solid fa-shield-halved",
        "descripcion": "Comprueba los profesores que tienen asignada más de una guardia en un mismo día lectivo, lo cual contraviene el criterio de reparto equilibrado de tareas no lectivas.",
        "totalAfectados": len(elementos_afectados),
        "totalEvaluados": total_evaluados,
        "estado": "DESCUADRE" if len(elementos_afectados) > 0 else "OK",
        "elementos": elementos_afectados
    }


def auditar_consulta_profesores_guardias_patio(datos_horario: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Consulta de Calidad: 'Guardias Patio' (profesores_guardias_patio).
    Verifica que todo docente asignado a una guardia de patio/recreo disponga de la sesión
    inmediatamente anterior o inmediatamente posterior libre (período compensativo exento de hueco).
    La infracción se produce si y solo si AMBAS sesiones contiguas están ocupadas.
    """
    profes_def = {p["id"]: p for p in datos_horario.get("profesores", [])}
    materias_def = datos_horario.get("materias", {})
    dias_semana = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes"]

    # Identificar tramos de recreo y horas por slot desde los marcos
    indices_recreo = set()
    slot_horas_inicio = {}
    slot_horas_fin = {}

    for m in datos_horario.get("marcos", []):
        for t in m.get("tramos", []):
            idx = int(t.get("indice", 0))
            hi = t.get("horaEntrada", "")
            hf = t.get("horaSalida", "")
            if hi and len(hi) >= 5:
                slot_horas_inicio[idx] = hi[:5]
            if hf and len(hf) >= 5:
                slot_horas_fin[idx] = hf[:5]
            if t.get("recreo", False):
                indices_recreo.add(idx)

    if not indices_recreo:
        indices_recreo = {3, 7, 13}

    def get_slot_label(idx: int) -> str:
        hi = slot_horas_inicio.get(idx, f"S{idx}")
        hf = slot_horas_fin.get(idx, "")
        return f"{hi}-{hf}" if hf else hi

    def format_actividad(act: Dict[str, Any]) -> str:
        tipo = act.get("tipo", "")
        nom = act.get("nombre", "")
        if tipo == "clase":
            mat = act.get("materia", "")
            grp = act.get("grupo", "")
            return f"{mat} ({grp})" if grp else mat
        elif tipo == "guardia":
            return f"Guardia ({nom})"
        elif tipo == "reunion":
            return f"Reunión ({nom})"
        elif tipo == "complementaria":
            return f"Comp ({nom})"
        return tipo

    # Mapear todas las actividades por profesor, día y slot
    prof_dia_slot_acts = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    prof_patio_guards = defaultdict(list)
    profesores_con_patio = set()

    for tr in datos_horario.get("horario", []):
        dia = int(tr.get("dia", 0))
        idx = int(tr.get("indice", 0))

        # 1. Clases
        for cl in tr.get("clases", []):
            profs_cl = []
            if cl.get("profesor"):
                profs_cl.append(cl.get("profesor"))
            if cl.get("profesores"):
                profs_cl.extend(cl.get("profesores"))
            if cl.get("otros_profesores"):
                profs_cl.extend(cl.get("otros_profesores"))

            raw_mat = cl.get("materia", "")
            mat_nom = resolver_nombre_materia(raw_mat, materias_def)
            grupo_nom = cl.get("grupo") or (cl.get("grupos", [None])[0] if cl.get("grupos") else "") or ""

            for p in set(profs_cl):
                if p:
                    prof_dia_slot_acts[p][dia][idx].append({
                        "tipo": "clase",
                        "materia": mat_nom,
                        "materiaRaw": raw_mat,
                        "grupo": grupo_nom,
                        "slot": idx,
                        "horario": get_slot_label(idx)
                    })

        # 2. Guardias
        for g in tr.get("guardias", []):
            profs_g = []
            if g.get("profesor"):
                profs_g.append(g.get("profesor"))
            if g.get("profesores"):
                profs_g.extend(g.get("profesores"))

            g_nom = g.get("nombre") or "Guardia"
            is_patio = bool(g.get("enRecreos")) or ("PATI" in g_nom.upper()) or ("RECREO" in g_nom.upper()) or (idx in indices_recreo)

            for p in set(profs_g):
                if p:
                    prof_dia_slot_acts[p][dia][idx].append({
                        "tipo": "guardia",
                        "nombre": g_nom,
                        "enRecreos": is_patio,
                        "slot": idx,
                        "horario": get_slot_label(idx)
                    })
                    if is_patio:
                        profesores_con_patio.add(p)
                        prof_patio_guards[p].append({
                            "dia": dia,
                            "slot": idx,
                            "nombre": g_nom,
                            "horario": get_slot_label(idx)
                        })

        # 3. Complementarias
        for comp in tr.get("complementarias", []):
            profs_c = []
            if comp.get("profesor"):
                profs_c.append(comp.get("profesor"))
            if comp.get("profesores"):
                profs_c.extend(comp.get("profesores"))

            c_nom = comp.get("nombre") or comp.get("tarea") or "Complementaria"
            for p in set(profs_c):
                if p:
                    prof_dia_slot_acts[p][dia][idx].append({
                        "tipo": "complementaria",
                        "nombre": c_nom,
                        "slot": idx,
                        "horario": get_slot_label(idx)
                    })

        # 4. Reuniones
        for r in tr.get("reuniones", []):
            profs_r = []
            if r.get("profesor"):
                profs_r.append(r.get("profesor"))
            if r.get("profesores"):
                profs_r.extend(r.get("profesores"))

            r_nom = r.get("nombre") or "Reunión"
            for p in set(profs_r):
                if p:
                    prof_dia_slot_acts[p][dia][idx].append({
                        "tipo": "reunion",
                        "nombre": r_nom,
                        "slot": idx,
                        "horario": get_slot_label(idx)
                    })

    elementos_afectados = []

    for p_id in sorted(profesores_con_patio):
        p_info = profes_def.get(p_id, {})
        abrev = p_info.get("abreviatura", p_id)
        nom = p_info.get("nombre", p_id)
        dpto = p_info.get("departamento", "-")

        infracciones_docente = []
        tipos_guardia = set()

        for g in sorted(prof_patio_guards[p_id], key=lambda x: (x["dia"], x["slot"])):
            tipos_guardia.add(g["nombre"])
            dia = g["dia"]
            s_patio = g["slot"]

            acts_ant = prof_dia_slot_acts[p_id][dia].get(s_patio - 1, [])
            acts_post = prof_dia_slot_acts[p_id][dia].get(s_patio + 1, [])

            if len(acts_ant) > 0 and len(acts_post) > 0:
                res_ant = "; ".join(format_actividad(a) for a in acts_ant)
                res_post = "; ".join(format_actividad(a) for a in acts_post)
                hor_ant = get_slot_label(s_patio - 1)
                hor_post = get_slot_label(s_patio + 1)
                g_hor = g["horario"]
                g_nom = g["nombre"]
                d_nom = dias_semana[dia]

                txt = f"{d_nom} ({g_hor} {g_nom}): Anterior ocupada [{hor_ant} {res_ant}] y Posterior ocupada [{hor_post} {res_post}]"
                infracciones_docente.append({
                    "dia": dia,
                    "diaNombre": d_nom,
                    "slotPatio": s_patio,
                    "nombreGuardia": g_nom,
                    "horarioPatio": g_hor,
                    "slotAnterior": s_patio - 1,
                    "horarioAnterior": hor_ant,
                    "resumenAnterior": res_ant,
                    "actividadesAnterior": acts_ant,
                    "slotPosterior": s_patio + 1,
                    "horarioPosterior": hor_post,
                    "resumenPosterior": res_post,
                    "actividadesPosterior": acts_post,
                    "texto": txt
                })

        if infracciones_docente:
            total_infracciones = len(infracciones_docente)
            total_patios = len(prof_patio_guards[p_id])
            dias_unicos = sorted(list(set(inf["diaNombre"] for inf in infracciones_docente)))

            elementos_afectados.append({
                "id": p_id,
                "profesorId": p_id,
                "abreviatura": abrev,
                "nombre": nom,
                "departamento": dpto,
                "totalGuardiasPatio": total_patios,
                "totalInfracciones": total_infracciones,
                "tiposGuardiaPatio": sorted(list(tipos_guardia)),
                "diasAfectados": infracciones_docente,
                "diasNombres": dias_unicos,
                "totalFallos": total_infracciones,
                "fallos": [inf["texto"] for inf in infracciones_docente],
                "detalles": {
                    "totalInfracciones": total_infracciones,
                    "totalGuardiasPatio": total_patios,
                    "tiposGuardiaPatio": sorted(list(tipos_guardia)),
                    "diasAfectados": infracciones_docente
                }
            })

    # Ordenar por número de infracciones desc, total guardias de patio desc, abreviatura asc
    elementos_afectados.sort(key=lambda x: (x["totalInfracciones"], x["totalGuardiasPatio"], x["abreviatura"]), reverse=True)

    return {
        "id": "profesores_guardias_patio",
        "nombre": "Guardias Patio",
        "categoria": "Profesores",
        "tipoEntidad": "profesor",
        "icono": "fa-solid fa-mug-hot",
        "descripcion": "Comprueba que los profesores con guardia de recreo tengan libre la sesión anterior o posterior (tramo libre que no computa como hueco). Muestra los profesores que tienen ocupadas ambas sesiones contiguas.",
        "totalAfectados": len(elementos_afectados),
        "totalEvaluados": len(profesores_con_patio),
        "estado": "DESCUADRE" if len(elementos_afectados) > 0 else "OK",
        "elementos": elementos_afectados
    }


def auditar_consulta_profesores_compensacion_guardias(datos_horario: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Consulta de Calidad: 'Compensación de guardias' (profesores_compensacion_guardias).
    Comprueba que todo docente con sobrecarga lectiva (a partir de 19h lectivas) disponga de la
    reducción de guardias correspondiente respecto al parámetro 'Guardias Estándar' (por defecto 3):
    - Con 19h lectivas: 1 guardia menos (máx. guardias_estandar - 1).
    - Con 20h lectivas: 2 guardias menos (máx. guardias_estandar - 2).
    - Con >= 21h lectivas: reducción equivalente al exceso sobre horas lectivas completas (18h).
    """
    horas_lectivas_completas = obtener_horas_lectivas_estandar_tabla(params)
    guardias_estandar = obtener_guardias_fila_tabla(horas_lectivas_completas, params)
    if guardias_estandar is None:
        guardias_estandar = params.get("guardias_estandar", 3)
    reduccion_tutor_fp = obtener_reduccion_guardias_tutor_fp(params)
    comp_19h = params.get("compensacion_guardias_19h", 1)
    comp_20h = params.get("compensacion_guardias_20h", 2)
    dias_semana = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes"]

    profes_def = {p["id"]: p for p in datos_horario.get("profesores", [])}

    lectivas_profe = defaultdict(int)
    guardias_profe = defaultdict(list)

    for tr in datos_horario.get("horario", []):
        dia = int(tr.get("dia", 0))
        idx = int(tr.get("indice", 0))

        # 1. Clases
        for cl in tr.get("clases", []):
            profs_cl = []
            if cl.get("profesor"):
                profs_cl.append(cl.get("profesor"))
            if cl.get("profesores"):
                profs_cl.extend(cl.get("profesores"))
            if cl.get("otros_profesores"):
                profs_cl.extend(cl.get("otros_profesores"))

            for p in set(profs_cl):
                if p:
                    lectivas_profe[p] += 1

        # 2. Guardias
        for g in tr.get("guardias", []):
            profs_g = []
            if g.get("profesor"):
                profs_g.append(g.get("profesor"))
            if g.get("profesores"):
                profs_g.extend(g.get("profesores"))
            g_nom = g.get("nombre") or "Guardia"

            for p in set(profs_g):
                if p:
                    guardias_profe[p].append({
                        "dia": dia,
                        "diaNombre": dias_semana[dia] if 0 <= dia < 5 else f"Día {dia+1}",
                        "slot": idx,
                        "nombre": g_nom
                    })

    elementos = []
    elementos_descuadre = []

    for p_id in sorted(lectivas_profe.keys()):
        h_lect = lectivas_profe[p_id]
        if h_lect <= horas_lectivas_completas:
            continue

        p_info = profes_def.get(p_id, {})
        abrev = p_info.get("abreviatura", p_id)
        nom = p_info.get("nombre", p_id)
        dpto = p_info.get("departamento", "-")
        es_ed = p_info.get("esEquipoDirectivo", False)
        es_tfp = p_info.get("esTutorFP", False)

        # Base de guardias estándar según fila completa y rol
        g_base = guardias_estandar
        if es_ed:
            g_base = params.get("guardias_equipo_directivo", 0)
        elif es_tfp:
            g_base = max(0, guardias_estandar - reduccion_tutor_fp)

        # Reducción exigida según tabla 'horas_permanencia' (si existe fila para h_lect) o sobrecarga lectiva
        g_tabla_h = obtener_guardias_fila_tabla(h_lect, params)
        exceso_lectivo = h_lect - horas_lectivas_completas
        if g_tabla_h is not None:
            if es_ed:
                guardias_maximas_permitidas = g_base
            elif es_tfp:
                guardias_maximas_permitidas = max(0, g_tabla_h - reduccion_tutor_fp)
            else:
                guardias_maximas_permitidas = g_tabla_h
            reduccion_exigida = max(0, g_base - guardias_maximas_permitidas)
        else:
            if h_lect == 19:
                reduccion_exigida = comp_19h
            elif h_lect == 20:
                reduccion_exigida = comp_20h
            else:
                reduccion_exigida = exceso_lectivo
            guardias_maximas_permitidas = max(0, g_base - reduccion_exigida)
        gs_asig = len(guardias_profe[p_id])
        reduccion_aplicada = g_base - gs_asig

        cumple = (gs_asig <= guardias_maximas_permitidas)

        if reduccion_aplicada == reduccion_exigida:
            tipo_compensacion = "EXACTA"
            estado_texto = f"Compensado (-{reduccion_aplicada} guardias)" if reduccion_aplicada != 1 else "Compensado (-1 guardia)"
        elif reduccion_aplicada > reduccion_exigida:
            tipo_compensacion = "FAVORABLE"
            estado_texto = f"Compensación extra (-{reduccion_aplicada} guardias)"
        else:
            tipo_compensacion = "INSUFICIENTE"
            deficit = gs_asig - guardias_maximas_permitidas
            estado_texto = f"Sin compensar (+{deficit} guardia en exceso)" if deficit == 1 else f"Sin compensar (+{deficit} guardias en exceso)"

        fallos = []
        if not cumple:
            fallos.append(f"Tiene {gs_asig} guardias asignadas (máximo permitido: {guardias_maximas_permitidas} para {h_lect}h lectivas; reducción exigida: -{reduccion_exigida} guardias respecto a las {g_base} estándar)")

        elem = {
            "id": p_id,
            "profesorId": p_id,
            "abreviatura": abrev,
            "nombre": nom,
            "departamento": dpto,
            "esEquipoDirectivo": es_ed,
            "esTutorFP": es_tfp,
            "horasLectivas": h_lect,
            "horasExceso": exceso_lectivo,
            "guardiasEstandar": g_base,
            "guardiasAsignadas": gs_asig,
            "reduccionExigida": reduccion_exigida,
            "reduccionAplicada": reduccion_aplicada,
            "guardiasMaximasPermitidas": guardias_maximas_permitidas,
            "cumple": cumple,
            "tipoCompensacion": tipo_compensacion,
            "estadoTexto": estado_texto,
            "guardiasDetalle": sorted(guardias_profe[p_id], key=lambda x: (x["dia"], x["slot"])),
            "fallos": fallos,
            "totalFallos": len(fallos)
        }
        elementos.append(elem)
        if not cumple:
            elementos_descuadre.append(elem)

    # Ordenar: primero los que tienen descuadre, luego mayor horas lectivas, mayor reducción aplicada, abreviatura
    elementos.sort(key=lambda x: (0 if not x["cumple"] else 1, -x["horasLectivas"], -x["reduccionAplicada"], x["abreviatura"]))

    return {
        "id": "profesores_compensacion_guardias",
        "nombre": "Compensación de guardias",
        "categoria": "Profesores",
        "tipoEntidad": "profesor",
        "icono": "fa-solid fa-scale-unbalanced",
        "descripcion": f"Comprueba que los profesores con sobrecarga lectiva (>=19h) reciban la compensación de guardias establecida en parámetros ({comp_19h} guardia menos a 19h, {comp_20h} menos a 20h respecto a las {guardias_estandar} Guardias Estándar).",
        "totalAfectados": len(elementos_descuadre),
        "totalEvaluados": len(elementos),
        "totalSobrecarga": len(elementos),
        "estado": "DESCUADRE" if len(elementos_descuadre) > 0 else "OK",
        "elementos": elementos
    }


def auditar_consulta_profesores_max_min_lectivas(datos_horario: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Consulta de Calidad: 'Max y min lectivas' (profesores_max_min_lectivas).
    Comprueba que cada docente cumpla con los límites diarios configurables en Parámetros del Centro:
    - Máximo de horas lectivas diarias: 5h (max_horas_lectivas_dia, por defecto 5).
    - Mínimo de horas lectivas diarias: 2h (min_horas_lectivas_dia, por defecto 2) para jornadas a tiempo completo en días con actividad lectiva.

    Cómputo riguroso de sesión lectiva:
    - Clases lectivas de aula.
    - Guardias marcadas con flag lectiva: true (ej. Guardia EquipoDirectivo).
    - Reuniones marcadas con flag lectiva: true (ej. Equip directiu, reuniones de tutoría/convivencia lectivas).
    - Complementarias marcadas con flag lectiva: true (ej. Funciones Directivas (L), Coordinación Didáctica (L), Erasmus).

    Criterios de evaluación:
    - El límite máximo (5h) se aplica a todo el profesorado.
    - El límite mínimo (2h) se aplica a docentes con jornada completa (>= 18h lectivas semanales).
    - Los miembros del Equipo Directivo computan todas sus sesiones con flag lectiva hacia sus 18h semanales
      y se evalúan bajo las mismas reglas generales sin excepciones.
    """
    max_h_dia = params.get("max_horas_lectivas_dia", 5)
    min_h_dia = params.get("min_horas_lectivas_dia", 2)
    horas_lectivas_completas = obtener_horas_lectivas_estandar_tabla(params)
    dias_semana = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes"]

    profes_def = {p["id"]: p for p in datos_horario.get("profesores", [])}

    # Recorrer tramos y contabilizar sesiones lectivas por profesor y día
    sesiones_lectivas_dia = defaultdict(lambda: defaultdict(list))

    for tr in datos_horario.get("horario", []):
        dia = int(tr.get("dia", 0))
        idx = int(tr.get("indice", 0))

        # 1. Clases de aula
        for cl in tr.get("clases", []):
            mat = (cl.get("materia") or "").strip()
            profs_cl = []
            if cl.get("profesor"):
                profs_cl.append(cl.get("profesor"))
            if cl.get("profesores"):
                profs_cl.extend(cl.get("profesores"))
            if cl.get("otros_profesores"):
                profs_cl.extend(cl.get("otros_profesores"))

            for p in set(profs_cl):
                if p:
                    sesiones_lectivas_dia[p][dia].append({
                        "slot": idx,
                        "tipo": "CLASE",
                        "materia": mat,
                        "grupo": cl.get("grupo", "")
                    })

        # 2. Guardias con flag lectiva: true (ej. Guardia de Equipo Directivo)
        for g in tr.get("guardias", []):
            if g.get("lectiva", False):
                profs_g = []
                if g.get("profesor"):
                    profs_g.append(g.get("profesor"))
                if g.get("profesores"):
                    profs_g.extend(g.get("profesores"))
                for p in set(profs_g):
                    if p:
                        sesiones_lectivas_dia[p][dia].append({
                            "slot": idx,
                            "tipo": "GUARDIA_LECTIVA",
                            "materia": g.get("nombre", "Guardia Lectiva"),
                            "grupo": ""
                        })

        # 3. Reuniones con flag lectiva: true (ej. Equip directiu, tutorías/convivencia lectivas)
        for r in tr.get("reuniones", []):
            if r.get("lectiva", False):
                for p in r.get("profesores", []):
                    if p:
                        sesiones_lectivas_dia[p][dia].append({
                            "slot": idx,
                            "tipo": "REUNION_LECTIVA",
                            "materia": r.get("nombre", "Reunión Lectiva"),
                            "grupo": ""
                        })

        # 4. Complementarias con flag lectiva: true (ej. Funciones directivas (L), etc.)
        for comp in tr.get("complementarias", []):
            if comp.get("lectiva", False):
                p = comp.get("profesor")
                if p:
                    sesiones_lectivas_dia[p][dia].append({
                        "slot": idx,
                        "tipo": "COMPLEMENTARIA_LECTIVA",
                        "materia": comp.get("tarea", "Complementaria Lectiva"),
                        "grupo": ""
                    })

    elementos_afectados = []
    total_evaluados = len(profes_def)

    for p_id in sorted(profes_def.keys()):
        p_info = profes_def[p_id]
        abrev = p_info.get("abreviatura", p_id)
        nom = p_info.get("nombreCompleto") or p_info.get("nombre", p_id)
        dpto = p_info.get("departamento", "-")
        es_ed = p_info.get("esEquipoDirectivo", False)

        dias_dict = sesiones_lectivas_dia.get(p_id, {})
        horas_por_dia = {d: len(dias_dict.get(d, [])) for d in range(5)}
        total_lectivas = sum(horas_por_dia.values())

        # Docentes a jornada completa (>= 18h lectivas en cómputo semanal)
        es_completo = (total_lectivas >= horas_lectivas_completas)

        excesos = []
        defectos = []
        fallos = []

        # 1. Comprobar Máximo diario (> 5h) - aplica a todo el profesorado
        for d in range(5):
            n_lec = horas_por_dia[d]
            if n_lec > max_h_dia:
                d_nom = dias_semana[d]
                excesos.append({
                    "dia": d,
                    "diaNombre": d_nom,
                    "horas": n_lec,
                    "limite": max_h_dia,
                    "diferencia": n_lec - max_h_dia
                })
                fallos.append(f"{d_nom}: {n_lec}h lectivas (máximo permitido: {max_h_dia}h)")

        # 2. Comprobar Mínimo diario (< 2h en días con actividad lectiva) - aplica a jornada completa (incluyendo Equipo Directivo)
        if es_completo:
            for d in range(5):
                n_lec = horas_por_dia[d]
                if 0 < n_lec < min_h_dia:
                    d_nom = dias_semana[d]
                    defectos.append({
                        "dia": d,
                        "diaNombre": d_nom,
                        "horas": n_lec,
                        "limite": min_h_dia,
                        "diferencia": n_lec - min_h_dia
                    })
                    fallos.append(f"{d_nom}: {n_lec}h lectiva (mínimo exigido: {min_h_dia}h)")

        if excesos or defectos:
            tipo_inf = "AMBOS" if (excesos and defectos) else ("EXCESO" if excesos else "DEFECTO")
            elementos_afectados.append({
                "id": p_id,
                "profesorId": p_id,
                "abreviatura": abrev,
                "nombre": nom,
                "departamento": dpto,
                "esEquipoDirectivo": es_ed,
                "esCompleto": es_completo,
                "horasLectivas": total_lectivas,
                "distribucionDias": {dias_semana[d]: horas_por_dia[d] for d in range(5)},
                "horasPorDiaArray": [horas_por_dia[d] for d in range(5)],
                "excesos": excesos,
                "defectos": defectos,
                "tipoInfraccion": tipo_inf,
                "totalInfracciones": len(fallos),
                "totalFallos": len(fallos),
                "fallos": fallos
            })

    # Ordenar por total de infracciones desc, horas lectivas desc, abreviatura asc
    elementos_afectados.sort(key=lambda x: (x["totalInfracciones"], x["horasLectivas"], x["abreviatura"]), reverse=True)

    return {
        "id": "profesores_max_min_lectivas",
        "nombre": "Max y min lectivas",
        "categoria": "Profesores",
        "tipoEntidad": "profesor",
        "icono": "fa-solid fa-gauge-high",
        "descripcion": f"Comprueba que cada profesor tenga como máximo {max_h_dia}h lectivas al día y como mínimo {min_h_dia}h para horarios a tiempo completo en días con docencia/actividad lectiva (parámetros configurables en Parámetros del Centro).",
        "totalAfectados": len(elementos_afectados),
        "totalEvaluados": total_evaluados,
        "estado": "DESCUADRE" if len(elementos_afectados) > 0 else "OK",
        "elementos": elementos_afectados
    }


def auditar_consulta_profesores_doble_turno(datos_horario: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Consulta de Calidad: 'Doble turno' (profesores_doble_turno).
    Identifica el profesorado que tiene asignadas sesiones en turno de mañana (< hora_corte_tarde, por defecto 15:00:00)
    y en turno de tarde (>= hora_corte_tarde) en un mismo día.

    Indica:
    - Cuántos días a la semana tiene doble turno.
    - Cuántas sesiones tiene de mañana y de tarde en cada uno de esos días (y cuántas de ellas son clases lectivas).
    - Desglose detallado por día indicando asignaturas, guardias y reuniones matinales y vespertinas.
    """
    hora_corte_tarde = params.get("hora_corte_tarde", "15:00:00")
    dias_semana = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes"]

    # Mapear tramos y horas
    slot_horas_inicio = {}
    slot_horas_fin = {}
    tramos_hora = {}
    for m in datos_horario.get("marcos", []):
        mid = m.get("id", "A")
        for t in m.get("tramos", []):
            dia = int(t.get("dia", 0))
            idx = int(t.get("indice", 0))
            h_in = t.get("horaEntrada", "00:00:00")
            h_out = t.get("horaSalida", "")
            tramos_hora[(mid, dia, idx)] = h_in
            if idx not in slot_horas_inicio and h_in:
                slot_horas_inicio[idx] = h_in[:5]
                slot_horas_fin[idx] = h_out[:5] if h_out else ""

    profes_def = {p["id"]: p for p in datos_horario.get("profesores", [])}

    # Recorrer tramos y registrar sesiones por profesor, día y turno (M / T)
    prof_dia_sesiones = defaultdict(lambda: defaultdict(lambda: {"M": [], "T": []}))

    for tr in datos_horario.get("horario", []):
        dia = int(tr.get("dia", 0))
        idx = int(tr.get("indice", 0))
        mid = tr.get("marco", "A")
        h_in = tramos_hora.get((mid, dia, idx), "00:00:00")
        h_ini_fmt = slot_horas_inicio.get(idx, h_in[:5])
        h_fin_fmt = slot_horas_fin.get(idx, "")
        horario_str = f"{h_ini_fmt}-{h_fin_fmt}" if h_fin_fmt else h_ini_fmt
        es_tarde = (h_in >= hora_corte_tarde)
        t_key = "T" if es_tarde else "M"

        # 1. Clases
        for cl in tr.get("clases", []):
            mat = (cl.get("materia") or "").strip()
            grp = cl.get("grupo") or ""
            profs_cl = []
            if cl.get("profesor"):
                profs_cl.append(cl.get("profesor"))
            if cl.get("profesores"):
                profs_cl.extend(cl.get("profesores"))
            if cl.get("otros_profesores"):
                profs_cl.extend(cl.get("otros_profesores"))

            mat_up = mat.upper()
            grp_up = grp.upper()
            es_tutoria_fp = (
                (mat_up.startswith("TU01CF") or mat_up.startswith("TU02CF") or mat_up.startswith("TU")) and
                ("CFM" in mat_up or "CFS" in mat_up or "GM" in mat_up or "GS" in mat_up or
                 "CFM" in grp_up or "CFS" in grp_up or "GM" in grp_up or "GS" in grp_up)
            )
            tipo_sesion = "TUTORIA_FP" if es_tutoria_fp else "CLASE"

            for p in set(profs_cl):
                if p:
                    prof_dia_sesiones[p][dia][t_key].append({
                        "slot": idx,
                        "tipo": tipo_sesion,
                        "esTutoriaFP": es_tutoria_fp,
                        "nombre": mat,
                        "detalle": (f"Tutoría FP: {mat}" if es_tutoria_fp else f"Clase: {mat}") + (f" ({grp})" if grp else ""),
                        "grupo": grp,
                        "horaInicio": h_ini_fmt,
                        "horaFin": h_fin_fmt,
                        "horario": horario_str
                    })

        # 2. Guardias
        for g in tr.get("guardias", []):
            g_nom = (g.get("nombre") or "Guardia").strip()
            profs_g = []
            if g.get("profesor"):
                profs_g.append(g.get("profesor"))
            if g.get("profesores"):
                profs_g.extend(g.get("profesores"))
            for p in set(profs_g):
                if p:
                    prof_dia_sesiones[p][dia][t_key].append({
                        "slot": idx,
                        "tipo": "GUARDIA",
                        "nombre": g_nom,
                        "detalle": f"Guardia: {g_nom}",
                        "grupo": "",
                        "horaInicio": h_ini_fmt,
                        "horaFin": h_fin_fmt,
                        "horario": horario_str
                    })

        # 3. Reuniones
        for r in tr.get("reuniones", []):
            r_nom = (r.get("nombre") or "Reunión").strip()
            is_rdd = ("RDD" in r_nom.upper() or "DEPART" in r_nom.upper())
            for p in r.get("profesores", []):
                if p:
                    prof_dia_sesiones[p][dia][t_key].append({
                        "slot": idx,
                        "tipo": "REUNION_RDD" if is_rdd else "REUNION",
                        "nombre": r_nom,
                        "detalle": f"Reunión: {r_nom}",
                        "grupo": "",
                        "horaInicio": h_ini_fmt,
                        "horaFin": h_fin_fmt,
                        "horario": horario_str
                    })

        # 4. Complementarias
        for comp in tr.get("complementarias", []):
            c_tar = (comp.get("tarea") or "Complementaria").strip()
            profs_c = []
            if comp.get("profesor"):
                profs_c.append(comp.get("profesor"))
            if comp.get("profesores"):
                profs_c.extend(comp.get("profesores"))
            for p in set(profs_c):
                if p:
                    prof_dia_sesiones[p][dia][t_key].append({
                        "slot": idx,
                        "tipo": "COMPLEMENTARIA",
                        "nombre": c_tar,
                        "detalle": f"Comp: {c_tar}",
                        "grupo": "",
                        "horaInicio": h_ini_fmt,
                        "horaFin": h_fin_fmt,
                        "horario": horario_str
                    })

    elementos_afectados = []
    con_clases = 0
    solo_rdd = 0
    mixtas = 0

    for p_id in sorted(profes_def.keys()):
        p_info = profes_def[p_id]
        abrev = p_info.get("abreviatura", p_id)
        nom = p_info.get("nombreCompleto") or p_info.get("nombre", p_id)
        dpto = p_info.get("departamento", "-")
        es_ed = p_info.get("esEquipoDirectivo", False)

        dias_afectados = []
        total_ses_m = 0
        total_ses_t = 0
        total_clases_m = 0
        total_clases_t = 0
        tiene_clases_ambos = False
        tiene_clases_ord_ambos = False
        es_solo_rdd = True
        es_solo_rdd_tut = True

        for d in range(5):
            m_list = sorted(prof_dia_sesiones[p_id][d]["M"], key=lambda x: x["slot"])
            t_list = sorted(prof_dia_sesiones[p_id][d]["T"], key=lambda x: x["slot"])
            nm = len(m_list)
            nt = len(t_list)

            if nm > 0 and nt > 0:
                clases_ord_m = sum(1 for s in m_list if s["tipo"] == "CLASE")
                tuts_fp_m = sum(1 for s in m_list if s.get("esTutoriaFP", False))
                clases_m = clases_ord_m + tuts_fp_m
                clases_t = sum(1 for s in t_list if s["tipo"] in ("CLASE", "TUTORIA_FP"))

                dia_tiene_clases_ambos = (clases_m > 0 and clases_t > 0)
                dia_tiene_clases_ord_ambos = (clases_ord_m > 0 and clases_t > 0)
                if dia_tiene_clases_ambos:
                    tiene_clases_ambos = True
                if dia_tiene_clases_ord_ambos:
                    tiene_clases_ord_ambos = True

                dia_es_solo_rdd = (nm == 1 and m_list[0]["tipo"] == "REUNION_RDD" and m_list[0]["slot"] == 8)
                dia_es_solo_tutoria_fp = (nm == 1 and m_list[0].get("esTutoriaFP", False) and m_list[0]["slot"] == 8)
                dia_es_solo_rdd_o_tutoria_fp = (dia_es_solo_rdd or dia_es_solo_tutoria_fp)

                if not dia_es_solo_rdd:
                    es_solo_rdd = False
                if not dia_es_solo_rdd_o_tutoria_fp:
                    es_solo_rdd_tut = False

                total_ses_m += nm
                total_ses_t += nt
                total_clases_m += clases_m
                total_clases_t += clases_t

                d_nom = dias_semana[d]
                m_resumen = ", ".join([f"{s['horaInicio']} {s['nombre']}" for s in m_list])
                t_resumen = ", ".join([f"{s['horaInicio']} {s['nombre']}" for s in t_list])

                dias_afectados.append({
                    "dia": d,
                    "diaNombre": d_nom,
                    "sesionesManana": nm,
                    "sesionesTarde": nt,
                    "clasesManana": clases_m,
                    "clasesOrdinariasManana": clases_ord_m,
                    "tutoriasFPManana": tuts_fp_m,
                    "clasesTarde": clases_t,
                    "tieneClasesAmbosTurnos": dia_tiene_clases_ambos,
                    "tieneClasesOrdinariasAmbosTurnos": dia_tiene_clases_ord_ambos,
                    "esSoloRDD": dia_es_solo_rdd,
                    "esSoloTutoriaFP": dia_es_solo_tutoria_fp,
                    "esSoloRDDoTutoriaFP": dia_es_solo_rdd_o_tutoria_fp,
                    "resumen": f"{nm}M ({m_resumen}) / {nt}T ({t_resumen})",
                    "texto": f"{d_nom}: {nm} ses. mañana ({clases_m} clases) y {nt} ses. tarde ({clases_t} clases)",
                    "sesionesMananaDetalle": m_list,
                    "sesionesTardeDetalle": t_list
                })

        if dias_afectados:
            if tiene_clases_ambos:
                tipo_dt = "CLASES_AMBOS_TURNOS"
                con_clases += 1
            elif es_solo_rdd:
                tipo_dt = "SOLO_RDD_LUNES"
                solo_rdd += 1
            else:
                tipo_dt = "ACTIVIDADES_MIXTAS"
                mixtas += 1

            fallos = [d["texto"] for d in dias_afectados]

            elementos_afectados.append({
                "id": p_id,
                "profesorId": p_id,
                "abreviatura": abrev,
                "nombre": nom,
                "departamento": dpto,
                "esEquipoDirectivo": es_ed,
                "totalDiasDobleTurno": len(dias_afectados),
                "totalSesionesManana": total_ses_m,
                "totalSesionesTarde": total_ses_t,
                "totalClasesManana": total_clases_m,
                "totalClasesTarde": total_clases_t,
                "tieneClasesAmbosTurnos": tiene_clases_ambos,
                "tieneClasesOrdinariasAmbosTurnos": tiene_clases_ord_ambos,
                "esSoloRDD": es_solo_rdd,
                "esSoloRDDoTutoriaFP": es_solo_rdd_tut,
                "tipoDobleTurno": tipo_dt,
                "diasAfectados": dias_afectados,
                "totalFallos": len(fallos),
                "fallos": fallos
            })

    # Ordenar por total de días con doble turno desc, tiene clases en ambos desc, total sesiones desc, abreviatura asc
    elementos_afectados.sort(key=lambda x: (x["totalDiasDobleTurno"], 1 if x["tieneClasesAmbosTurnos"] else 0, x["totalSesionesManana"] + x["totalSesionesTarde"], x["abreviatura"]), reverse=True)

    return {
        "id": "profesores_doble_turno",
        "nombre": "Doble turno",
        "categoria": "Profesores",
        "tipoEntidad": "profesor",
        "icono": "fa-solid fa-cloud-sun",
        "descripcion": f"Detecta el profesorado que tiene asignadas sesiones de mañana (< {hora_corte_tarde[:5]}h) y tarde (>= {hora_corte_tarde[:5]}h) en un mismo día. Permite filtrar y excluir reuniones RDD y tutorías de FP (GM y GS) de 14h a 15h.",
        "totalAfectados": len(elementos_afectados),
        "totalEvaluados": len(profes_def),
        "totalConClasesAmbosTurnos": con_clases,
        "totalConClasesOrdinariasAmbosTurnos": len([e for e in elementos_afectados if e.get("tieneClasesOrdinariasAmbosTurnos")]),
        "totalSinContarRDD": con_clases + mixtas,
        "totalSinContarRDDoTutoriaFP": len([e for e in elementos_afectados if not e.get("esSoloRDDoTutoriaFP")]),
        "totalSoloRDD": solo_rdd,
        "totalSoloRDDoTutoriaFP": len([e for e in elementos_afectados if e.get("esSoloRDDoTutoriaFP")]),
        "estado": "DESCUADRE" if len(elementos_afectados) > 0 else "OK",
        "elementos": elementos_afectados
    }










