"""
Módulo de Auditoría de Cantidad (Integridad de Horarios).
Comprueba que cada grupo y profesor tiene asignada exactamente
la carga lectiva y complementaria que le corresponde.
"""

from typing import Dict, List, Any
from backend.config_parametros import evaluar_permanencia_profesor


def auditar_cantidad(datos_horario: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
    """
    Realiza la auditoría de cantidad para grupos y profesores.
    """
    grupos_def = {g["nombre"]: g for g in datos_horario.get("grupos", [])}
    profes_def = {p["id"]: p for p in datos_horario.get("profesores", [])}
    tramos_horario = datos_horario.get("horario", [])
    sesiones_def = datos_horario.get("sesiones", {})
    comp_def = datos_horario.get("complementariasDef", {})
    reun_def = datos_horario.get("reunionesDef", {})

    horas_presenc_etapa = params.get("horas_presenciales_por_etapa", {})
    horas_tutoria_etapa = params.get("horas_tutoria_por_etapa", {})

    # Mapa de configuración detallada por nivel (con horas_presencial y horas_semipresencial)
    mapa_niveles_cfg = {}
    for item in params.get("horas_por_nivel", []):
        lvl = item.get("nivel")
        if lvl:
            mapa_niveles_cfg[lvl] = item

    # 1. Conteo de horas por grupo
    # Mapeo: grupo_id -> lista de sesiones por tramo
    horas_por_grupo = {g_nom: {"lectivas": 0, "tutorias": 0, "sesiones": []} for g_nom in grupos_def}

    # 2. Conteo de horas por profesor
    horas_por_profe = {
        p_id: {
            "lectivas": 0,
            "guardias": 0,
            "atencion_familias": 0,
            "reunion_dpto": 0,
            "autorizadas": 0,
            "otras_comp": 0,
            "total_complementarias": 0,
            "total_presencia": 0
        }
        for p_id in profes_def
    }

    # Recorremos cada tramo del horario
    for tramo in tramos_horario:
        dia = tramo.get("dia")
        indice = tramo.get("indice")

        # Clases lectivas
        grupos_vistos_en_tramo = set()
        for c in tramo.get("clases", []):
            p_id = c.get("profesor")
            materia = (c.get("materia") or "").upper()

            # Todos los grupos involucrados en esta sesión (incluyendo materias optativas/compartidas)
            ses_grupos = c.get("grupos") or ([c.get("grupo")] if c.get("grupo") else [])
            for g_nom in ses_grupos:
                if g_nom in horas_por_grupo and g_nom not in grupos_vistos_en_tramo:
                    horas_por_grupo[g_nom]["lectivas"] += 1
                    if "TUT" in materia:
                        horas_por_grupo[g_nom]["tutorias"] += 1
                    grupos_vistos_en_tramo.add(g_nom)

            # Sumar a todos los profesores involucrados en la sesión (profesor principal + co-docentes)
            profs_sesion = c.get("profesores") or ([p_id] if p_id else [])
            for p in profs_sesion:
                if p in horas_por_profe:
                    horas_por_profe[p]["lectivas"] += 1

        # Guardias
        for g in tramo.get("guardias", []):
            p_id = g.get("profesor")
            if p_id in horas_por_profe:
                if g.get("lectiva", False):
                    horas_por_profe[p_id]["lectivas"] += 1
                else:
                    horas_por_profe[p_id]["guardias"] += 1

        # Reuniones
        for r in tramo.get("reuniones", []):
            r_nom = (r.get("nombre") or "").upper()
            es_dpto = r.get("esDpto", ("RDD" in r_nom or "DEPART" in r_nom))
            is_lec = r.get("lectiva", False)
            for p_id in r.get("profesores", []):
                if p_id in horas_por_profe:
                    if is_lec:
                        horas_por_profe[p_id]["lectivas"] += 1
                    elif es_dpto:
                        horas_por_profe[p_id]["reunion_dpto"] += 1
                    else:
                        horas_por_profe[p_id]["autorizadas"] += 1

        # Complementarias (separando las lectivas autorizadas de las complementarias puras)
        for comp in tramo.get("complementarias", []):
            p_id = comp.get("profesor")
            tarea = (comp.get("tarea") or "").upper()
            is_lec = comp.get("lectiva", False)
            if p_id in horas_por_profe:
                if is_lec:
                    horas_por_profe[p_id]["lectivas"] += 1
                else:
                    if "FAMILIA" in tarea:
                        horas_por_profe[p_id]["atencion_familias"] += 1
                    elif "REUNIÓN DEPARTAMENTO" in tarea or "REUNION DEPARTAMENTO" in tarea or "RDD" in tarea:
                        horas_por_profe[p_id]["reunion_dpto"] += 1
                    elif "GUARDIA" in tarea:
                        horas_por_profe[p_id]["guardias"] += 1
                    elif "AUTORIZAD" in tarea or "TUTORÍA" in tarea or "TUTORIA" in tarea or "DIRECCIÓN" in tarea or "DIRECTIVA" in tarea or "COORDIN" in tarea or "ERASMUS" in tarea:
                        horas_por_profe[p_id]["autorizadas"] += 1
                    else:
                        horas_por_profe[p_id]["otras_comp"] += 1

    # Consolidación de grupos
    auditoria_grupos = []
    grupos_correctos = 0
    grupos_con_incidencia = 0

    for g_nom, data in sorted(horas_por_grupo.items()):
        g_info = grupos_def[g_nom]
        etapa = g_info.get("etapa", "OTROS")
        nivel = g_info.get("nivel")
        if not nivel:
            from backend.parser_xrho import resolver_nivel_grupo
            nivel = resolver_nivel_grupo(g_nom, g_info.get("cursoCodigo", ""), g_info.get("cursoNombreCompleto", ""))

        modalidad = g_info.get("modalidad", "Presencial")

        # Determinar horas esperadas según nivel y modalidad
        h_esperadas = None
        if nivel in mapa_niveles_cfg:
            lvl_cfg = mapa_niveles_cfg[nivel]
            if modalidad == "Semipresencial" and lvl_cfg.get("horas_semipresencial") is not None:
                h_esperadas = lvl_cfg.get("horas_semipresencial")
            elif lvl_cfg.get("horas_presencial") is not None:
                h_esperadas = lvl_cfg.get("horas_presencial")
            elif lvl_cfg.get("horas") is not None:
                h_esperadas = lvl_cfg.get("horas")

        if h_esperadas is None:
            h_esperadas = horas_presenc_etapa.get(nivel, horas_presenc_etapa.get(etapa, 30))

        t_esperadas = horas_tutoria_etapa.get(nivel, horas_tutoria_etapa.get(etapa, 0))
        h_asignadas = data["lectivas"]
        t_asignadas = data["tutorias"]

        diferencia = h_asignadas - h_esperadas
        estado = "OK"
        if diferencia < 0:
            estado = "DEFICIT"
            grupos_con_incidencia += 1
        elif diferencia > 0:
            estado = "EXCESO"
            grupos_con_incidencia += 1
        else:
            grupos_correctos += 1

        auditoria_grupos.append({
            "grupo": g_nom,
            "abreviatura": g_info.get("abreviatura", g_nom),
            "etapa": etapa,
            "nivel": nivel,
            "modalidad": modalidad,
            "familia": g_info.get("familiaProfesional"),
            "horasAsignadas": h_asignadas,
            "horasEsperadas": h_esperadas,
            "tutoriasAsignadas": t_asignadas,
            "tutoriasEsperadas": t_esperadas,
            "diferencia": diferencia,
            "estado": estado
        })

    # Consolidación de profesores
    auditoria_profes = []
    profes_correctos = 0
    profes_con_incidencia = 0

    for p_id, data in sorted(horas_por_profe.items(), key=lambda x: profes_def[x[0]].get("abreviatura", x[0])):
        p_info = profes_def[p_id]
        lect = data["lectivas"]
        guards = data["guardias"]
        fam = data["atencion_familias"]
        dpto = data["reunion_dpto"]
        autoriz = data["autorizadas"]
        otras = data["otras_comp"]

        tot_comp = guards + fam + dpto + autoriz + otras
        tot_presenc = lect + tot_comp
        data["total_complementarias"] = tot_comp
        data["total_presencia"] = tot_presenc

        # Evaluar carga completa o parcial directamente desde la tabla 'horas_permanencia'
        es_equipo_dir = p_info.get("esEquipoDirectivo", False)
        es_tutor_fp = p_info.get("esTutorFP", False)
        evaluacion = evaluar_permanencia_profesor(
            lectivas=lect,
            guardias=guards,
            atencion_familias=fam,
            reunion_dpto=dpto,
            autorizadas=autoriz,
            otras=otras,
            total_presencia=tot_presenc,
            es_tutor_fp=es_tutor_fp,
            es_equipo_directivo=es_equipo_dir,
            params=params,
        )
        es_completo = evaluacion["es_completo"]
        estado = evaluacion["estado"]
        alertas = evaluacion["alertas"]
        guards_esperadas = evaluacion["guardias_esperadas"] if evaluacion["guardias_esperadas"] is not None else 0

        if len(alertas) > 0 and estado != "OK":
            profes_con_incidencia += 1
        else:
            profes_correctos += 1

        auditoria_profes.append({
            "id": p_id,
            "abreviatura": p_info.get("abreviatura", p_id),
            "nombreCompleto": p_info.get("nombreCompleto", p_id),
            "departamento": p_info.get("departamento", ""),
            "tutorFP": es_tutor_fp,
            "equipoDirectivo": es_equipo_dir,
            "lectivas": lect,
            "guardias": guards,
            "guardiasEsperadas": guards_esperadas,
            "atencionFamilias": fam,
            "reunionDepartamento": dpto,
            "autorizadas": autoriz,
            "otras": otras,
            "totalComplementarias": tot_comp,
            "totalPresencia": tot_presenc,
            "permanenciaEsperada": evaluacion.get("permanencia_esperada"),
            "esperadas": evaluacion.get("esperadas"),
            "esCompleto": es_completo,
            "estado": estado,
            "alertas": alertas
        })

    return {
        "resumen": {
            "totalGrupos": len(auditoria_grupos),
            "gruposCorrectos": grupos_correctos,
            "gruposIncidencias": grupos_con_incidencia,
            "totalProfesores": len(auditoria_profes),
            "profesoresCorrectos": profes_correctos,
            "profesoresIncidencias": profes_con_incidencia,
            "totalGuardiasPlanificadas": sum(p["guardias"] for p in auditoria_profes),
            "totalReunionesDpto": sum(p["reunionDepartamento"] for p in auditoria_profes)
        },
        "grupos": auditoria_grupos,
        "profesores": auditoria_profes
    }
