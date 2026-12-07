"""
Parser de ficheros .xrho generados por GHC Peñalara.
Maneja la descompresión gzip, extracción de la sección XML limpia
y estructuración de los datos en estructuras de datos de Python.
"""

import gzip
import xml.etree.ElementTree as ET
from typing import Dict, List, Any, Optional
import os


def clasificar_etapa_y_familia(curso_cod: str, curso_nombre: str, grupo_nombre: str):
    """
    Determina la etapa educativa (ESO, BACH, FPB, GM, GS, CE, UECO)
    y la familia profesional si aplica.
    """
    cod_upper = (curso_cod or "").upper()
    nom_upper = (curso_nombre or "").upper()
    grp_upper = (grupo_nombre or "").upper()

    etapa = "OTROS"
    familia = None

    if "UECO" in grp_upper or "EESO" in cod_upper or "ESPECIAL" in nom_upper:
        etapa = "UECO"
    elif "1ESO" in grp_upper or "1ESO" in cod_upper or "1º ESO" in nom_upper or "PRIMERO ESO" in nom_upper:
        etapa = "1ESO"
    elif "2ESO" in grp_upper or "2ESO" in cod_upper or "2º ESO" in nom_upper or "SEGUNDO ESO" in nom_upper:
        etapa = "2ESO"
    elif "3ESO" in grp_upper or "3ESO" in cod_upper or "3º ESO" in nom_upper or "TERCERO ESO" in nom_upper:
        etapa = "3ESO"
    elif "4ESO" in grp_upper or "4ESO" in cod_upper or "4º ESO" in nom_upper or "CUARTO ESO" in nom_upper:
        etapa = "4ESO"
    elif "1BAC" in grp_upper or "1BAC" in cod_upper or "1BAH" in grp_upper or "1º BACH" in nom_upper or "PRIMERO BACH" in nom_upper:
        etapa = "1BACH"
    elif "2BAC" in grp_upper or "2BAC" in cod_upper or "2BAH" in grp_upper or "2º BACH" in nom_upper or "SEGUNDO BACH" in nom_upper:
        etapa = "2BACH"
    elif "CES" in grp_upper or "CE," in cod_upper or "CURSO DE ESPECIALIZACIÓN" in nom_upper or " CE " in nom_upper:
        etapa = "CE"
    elif "CFB" in grp_upper or "FPB" in cod_upper or "BÁSICA" in nom_upper:
        etapa = "FPB"
    elif "CFM" in grp_upper or "GM" in cod_upper or "MEDIO" in nom_upper:
        etapa = "GM"
    elif "CFS" in grp_upper or "GS" in cod_upper or "SUPERIOR" in nom_upper:
        etapa = "GS"

    # Familias profesionales típicas por código o nombre
    if "190" in cod_upper or "INFORMÁTICA" in nom_upper or "INFORMÀTICA" in nom_upper or "BIG DATA" in nom_upper or "VIDEOJUEGOS" in nom_upper or "CIBERSEGURIDAD" in nom_upper:
        familia = "Informática y Comunicaciones"
    elif "001" in cod_upper or "ADMINISTRACIÓN" in nom_upper or "ADMINISTRACIO" in nom_upper or "GESTIÓN ADMINISTRATIVA" in nom_upper or "ADMINISTRACIÓ" in nom_upper:
        familia = "Administración y Gestión"
    elif "020" in cod_upper or "COMERCIO" in nom_upper or "COMERÇ" in nom_upper or "MARKETING" in nom_upper or "COMERCIALES" in nom_upper:
        familia = "Comercio y Marketing"
    elif "068" in cod_upper or "VIDRIO" in nom_upper or "CERÁMICA" in nom_upper or "CERAMICA" in nom_upper:
        familia = "Vidrio y Cerámica"

    return etapa, familia


def resolver_nivel_grupo(grupo_nombre: str, curso_cod: str = "", curso_nombre: str = "") -> str:
    """
    Identifica el nivel específico del grupo para cotejar contra
    las horas lectivas semanales requeridas en parámetros:
    1ESO, 2ESO, 3ESO, 4ESO, 1BACH, 2BACH, UECO, FPB, CFGM, CFGS,
    CESCI, CESDPSC, CESVJ, CESBIA, etc.
    """
    grp_upper = (grupo_nombre or "").upper()
    cod_upper = (curso_cod or "").upper()
    cur_upper = (curso_nombre or "").upper()

    # Cursos de Especialización específicos
    if "CESCI" in grp_upper:
        return "CESCI"
    elif "CESDPSC" in grp_upper:
        return "CESDPSC"
    elif "CESVJ" in grp_upper:
        return "CESVJ"
    elif "CESBIA" in grp_upper:
        return "CESBIA"
    elif "CES" in grp_upper or "CE," in cod_upper or "ESPECIALIZACIÓN" in cur_upper:
        return "CE"

    # UECO
    if "UECO" in grp_upper or "EESO" in cod_upper or "ESPECIAL" in cur_upper:
        return "UECO"

    # ESO
    if "1ESO" in grp_upper or "1ESO" in cod_upper or "1º ESO" in cur_upper or "PRIMERO ESO" in cur_upper:
        return "1ESO"
    elif "2ESO" in grp_upper or "2ESO" in cod_upper or "2º ESO" in cur_upper or "SEGUNDO ESO" in cur_upper:
        return "2ESO"
    elif "3ESO" in grp_upper or "3ESO" in cod_upper or "3º ESO" in cur_upper or "TERCERO ESO" in cur_upper:
        return "3ESO"
    elif "4ESO" in grp_upper or "4ESO" in cod_upper or "4º ESO" in cur_upper or "CUARTO ESO" in cur_upper:
        return "4ESO"

    # Bachillerato
    if "1BAC" in grp_upper or "1BAC" in cod_upper or "1BAH" in grp_upper or "1º BACH" in cur_upper or "PRIMERO BACH" in cur_upper:
        return "1BACH"
    elif "2BAC" in grp_upper or "2BAC" in cod_upper or "2BAH" in grp_upper or "2º BACH" in cur_upper or "SEGUNDO BACH" in cur_upper:
        return "2BACH"

    # Formación Profesional
    if "CFB" in grp_upper or "FPB" in cod_upper or "BÁSICA" in cur_upper:
        return "FPB"
    elif "CFM" in grp_upper or "GM" in cod_upper or "MEDIO" in cur_upper:
        return "CFGM"
    elif "CFS" in grp_upper or "GS" in cod_upper or "SUPERIOR" in cur_upper:
        return "CFGS"

    return "OTROS"


def parse_xrho_file(filepath: str) -> Dict[str, Any]:
    """
    Lee y procesa un archivo .xrho comprimido en gzip de GHC Peñalara.
    Devuelve un diccionario estructurado con todas las entidades y la matriz horaria.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"No existe el archivo {filepath}")

    with gzip.open(filepath, "rb") as f:
        data = f.read()

    xml_start = data.find(b"<?xml")
    if xml_start == -1:
        xml_start = data.find(b"<datosGHC")
    if xml_start == -1:
        raise ValueError("El archivo no contiene una sección XML válida de datosGHC")

    xml_end = data.find(b"</datosGHC>")
    if xml_end == -1:
        raise ValueError("El archivo XML de datosGHC está truncado o incompleto")
    xml_end += len(b"</datosGHC>")

    xml_bytes = data[xml_start:xml_end]
    root = ET.fromstring(xml_bytes.decode("latin1"))

    # 1. Marco de Horario (Tramos)
    marcos = []
    marcos_elem = root.find("marcosDeHorario")
    if marcos_elem is not None:
        for m in marcos_elem:
            m_id = m.get("id", "A")
            m_nom = m.get("nombre", "")
            tramos = []
            for t in m.findall("tramo"):
                tramos.append({
                    "submarco": t.findtext("submarco", "A"),
                    "dia": int(t.findtext("dia", "0")),
                    "indice": int(t.findtext("indice", "0")),
                    "horaEntrada": t.findtext("horaEntrada", ""),
                    "horaSalida": t.findtext("horaSalida", ""),
                    "tipo": t.findtext("Tipo", "lectivo").lower()
                })
            marcos.append({
                "id": m_id,
                "nombre": m_nom,
                "tramos": tramos
            })

    # 2. Departamentos
    departamentos = []
    dpto_map = {}
    dptos_elem = root.find("departamentos")
    if dptos_elem is not None:
        for d in dptos_elem:
            nom = (d.findtext("nombre") or "").strip()
            nom_comp = (d.findtext("nombreCompleto") or nom).strip()
            departamentos.append({
                "nombre": nom,
                "nombreCompleto": nom_comp
            })
            dpto_map[nom] = nom_comp
            dpto_map[nom_comp] = nom_comp

    # 3. Profesores
    profesores = []
    abrev_to_id = {}
    prof_elem = root.find("profesores")
    if prof_elem is not None:
        for p in prof_elem:
            p_id = (p.findtext("nombre") or "").strip()
            abrev = (p.findtext("abreviatura") or "").strip()
            nom_comp = (p.findtext("nombreCompleto") or abrev or p_id).strip()
            dpto_raw = (p.findtext("departamento") or "").strip()
            dpto = dpto_map.get(dpto_raw, dpto_raw)
            opc = p.find("opciones")
            perm_esperada = int(opc.findtext("intervalosDePermanenciaSemanales") or 25) if opc is not None else 25
            profesores.append({
                "id": p_id,
                "abreviatura": abrev,
                "nombreCompleto": nom_comp,
                "departamento": dpto,
                "permanenciaEsperada": perm_esperada
            })
            if abrev:
                abrev_to_id[abrev] = p_id

    def resolve_pid(raw_p: str) -> str:
        if not raw_p:
            return ""
        return abrev_to_id.get(raw_p, raw_p)

    # 4. Aulas
    aulas = []
    aulas_elem = root.find("aulas")
    if aulas_elem is not None:
        for a in aulas_elem:
            a_id = (a.findtext("nombre") or "").strip()
            abrev = (a.findtext("abreviatura") or a_id).strip()
            dedicada = (a.findtext("dedicada") or "false").lower() == "true"
            
            # Detección inicial de sede por nomenclatura habitual
            sede = "Sede A"
            if a_id.startswith("B"):
                sede = "Sede B"
            elif a_id.startswith("E") or a_id.startswith("Fict") or a_id.startswith("LABORA"):
                sede = "Específica / Ficticia"

            aulas.append({
                "id": a_id,
                "abreviatura": abrev,
                "dedicada": dedicada,
                "sedeSugerida": sede
            })

    # 5. Cursos
    cursos = {}
    cursos_elem = root.find("cursos")
    if cursos_elem is not None:
        for c in cursos_elem:
            c_nom = (c.findtext("nombre") or "").strip()
            c_full = (c.findtext("nombreCompleto") or c_nom).strip()
            cursos[c_nom] = c_full

    # 5b. Materias
    materias = {}
    materias_elem = root.find("materias")
    if materias_elem is not None:
        for m in materias_elem:
            m_nom = (m.findtext("nombre") or "").strip()
            m_abrev = (m.findtext("abreviatura") or "").strip()
            m_full = (m.findtext("nombreCompleto") or "").strip()
            if m_nom:
                materias[m_nom] = {
                    "nombre": m_nom,
                    "abreviatura": m_abrev,
                    "nombreCompleto": m_full
                }

    # 6. Grupos
    grupos = []
    grupos_elem = root.find("grupos")
    if grupos_elem is not None:
        for g in grupos_elem:
            g_nom = (g.findtext("nombre") or "").strip()
            abrev = (g.findtext("abreviatura") or g_nom).strip()
            curso_cod = (g.findtext("cursoPerteneciente") or "").strip()
            curso_full = cursos.get(curso_cod, curso_cod)
            aula_grp = (g.findtext("aula") or "").strip()
            etapa, familia = clasificar_etapa_y_familia(curso_cod, curso_full, g_nom)
            nivel = resolver_nivel_grupo(g_nom, curso_cod, curso_full)

            # Modalidad del grupo: Presencial o Semipresencial
            is_semi = (
                "SEMIPRESENCIAL" in curso_full.upper() or
                "DISTANCIA" in curso_full.upper() or
                aula_grp.startswith("Fict") or
                "CESCIB" in abrev.upper() or
                "Fict" in g_nom
            )
            modalidad = "Semipresencial" if is_semi else "Presencial"

            # Turno del grupo (mañana, tarde o distancia)
            turno = "mañana"
            if is_semi:
                turno = "distancia"
            else:
                p_elem = g.find("plantilla")
                prohib_m = 0
                prohib_t = 0
                if p_elem is not None:
                    for tramo_p in p_elem:
                        if (tramo_p.text or "").strip() == "prohibido":
                            idx_p = int(tramo_p.attrib.get("indice", "0"))
                            if idx_p < 10:
                                prohib_m += 1
                            else:
                                prohib_t += 1
                if prohib_m > prohib_t:
                    turno = "tarde"
                elif "TARDE" in g_nom.upper() or "VESP" in g_nom.upper() or "-T" in abrev.upper():
                    turno = "tarde"
                else:
                    turno = "mañana"

            grupos.append({
                "nombre": g_nom,
                "abreviatura": abrev,
                "cursoCodigo": curso_cod,
                "cursoNombreCompleto": curso_full,
                "aula": aula_grp,
                "etapa": etapa,
                "nivel": nivel,
                "modalidad": modalidad,
                "familiaProfesional": familia,
                "turno": turno,
                "turnoSugerido": turno
            })

    nombres_grupos = {g["nombre"] for g in grupos}

    # 7. Tareas
    tareas = {}
    tareas_elem = root.find("tareas")
    if tareas_elem is not None:
        for t in tareas_elem:
            t_nom = (t.findtext("nombre") or "").strip()
            t_full = (t.findtext("nombreCompleto") or t_nom).strip()
            tareas[t_nom] = t_full

    # 8. Sesiones Lectivas
    sesiones = {}
    sesiones_elem = root.find("sesionesLectivas")
    if sesiones_elem is not None:
        for s in sesiones_elem:
            s_id = s.get("id")
            materia = (s.findtext("materia") or "").strip()
            grupo = (s.findtext("grupo") or "").strip()
            profesor = resolve_pid((s.findtext("profesor") or "").strip())
            otros_elem = s.find("otrosProfesores")
            otros_profs = [resolve_pid(p.text.strip()) for p in otros_elem.findall("profesor") if p.text] if otros_elem is not None else []
            all_profs = [profesor] if profesor else []
            for op in otros_profs:
                if op and op not in all_profs:
                    all_profs.append(op)
            duracion = float(s.findtext("duracionSemanal") or "1.0")
            dpto_raw = (s.findtext("departamento") or "").strip()
            dpto = dpto_map.get(dpto_raw, dpto_raw)
            ses_sim = (s.findtext("sesionesSimultaneas") or "").strip()

            # Extraer todos los grupos asociados a la sesión lectiva
            grupos_sesion = set()
            if grupo:
                grupos_sesion.add(grupo)

            omg = s.find("otrasMateriasGrupos")
            if omg is not None:
                for mg in omg.findall("materiaGrupo"):
                    g_txt = (mg.findtext("grupo") or "").strip()
                    if g_txt:
                        grupos_sesion.add(g_txt)

            gm = (s.findtext("grupoMateria") or "").strip()
            if gm:
                for part in gm.split("/"):
                    clean_part = part.split("#")[0].strip()
                    if clean_part in nombres_grupos:
                        grupos_sesion.add(clean_part)

            all_grupos_list = list(grupos_sesion) if grupos_sesion else ([grupo] if grupo else [])

            sesiones[s_id] = {
                "id": s_id,
                "materia": materia,
                "grupo": grupo,
                "grupos": all_grupos_list,
                "profesor": profesor,
                "profesores": all_profs,
                "duracionSemanal": duracion,
                "departamento": dpto,
                "sesionesSimultaneas": ses_sim
            }

    # 9. Guardias
    guardias_def = {}
    guardias_elem = root.find("guardias")
    if guardias_elem is not None:
        for g in guardias_elem:
            g_nom = (g.findtext("nombre") or "").strip()
            en_rec = (g.findtext("enRecreos") or "false").lower() == "true"
            lectiva = (g.findtext("lectiva") or "false").lower() == "true"
            guardias_def[g_nom] = {
                "nombre": g_nom,
                "enRecreos": en_rec,
                "lectiva": lectiva
            }

    # 10. Reuniones
    reuniones_def = {}
    reuniones_elem = root.find("reuniones")
    if reuniones_elem is not None:
        for r in reuniones_elem:
            r_nom = (r.findtext("nombre") or "").strip()
            es_dpto = "RDD" in r_nom.upper() or "DEPART" in r_nom.upper()
            # Las reuniones de departamento son horas complementarias; otras reuniones (p. ej. equip directiu, convivència, tutorías) siguen el tag lectiva
            lectiva = False if es_dpto else ((r.findtext("lectiva") or "false").lower() == "true")
            integrantes = [resolve_pid(i.text.strip()) for i in (r.find("integrantes") or []) if i.text]
            reuniones_def[r_nom] = {
                "nombre": r_nom,
                "lectiva": lectiva,
                "esDpto": es_dpto,
                "integrantes": integrantes
            }

    # 11. Complementarias
    complementarias_def = {}
    comp_elem = root.find("complementarias")
    if comp_elem is not None:
        for c in comp_elem:
            c_id = (c.findtext("identificador") or "").strip()
            t_id = (c.findtext("tarea") or "").strip()
            prof = resolve_pid((c.findtext("profesor") or "").strip())
            lectiva_tag = (c.findtext("lectiva") or "false").lower() == "true"
            t_nom = tareas.get(t_id, t_id)
            t_nom_upper = t_nom.upper()

            # Detección de lectiva: si el tag en GHC es true, o si la tarea está definida expresamente con (L),
            # "LECTIVAS AUTORIZADAS" o "2º HORA TUTORÍA" (que en GHC a veces sufre despistes de marcación individual)
            es_intrinsicamente_lectiva = (
                "(L)" in t_nom_upper or
                "LECTIVAS AUTORIZADAS" in t_nom_upper or
                "2º HORA TUTORÍA" in t_nom_upper or
                "2ª HORA TUTORIA" in t_nom_upper or
                "2ª HORA TUTORÍA" in t_nom_upper
            )
            lectiva = lectiva_tag or es_intrinsicamente_lectiva

            complementarias_def[c_id] = {
                "identificador": c_id,
                "tareaId": t_id,
                "tareaNombre": t_nom,
                "profesor": prof,
                "lectiva": lectiva
            }

    # 12. Matriz de Horario Efectivo
    tramos_horario = []
    horario_elem = root.find("horario")
    if horario_elem is not None:
        for tramo in horario_elem:
            dia = int(tramo.get("dia", "0"))
            indice = int(tramo.get("indice", "0"))
            marco = tramo.get("marco", "A")

            # Asignaciones de clase (aulas con sesión y profesor principal / co-docentes)
            clases = []
            for aula in tramo.findall("aula"):
                aula_id = aula.get("id")
                s_id = (aula.findtext("sesion") or "").strip()
                p_id = resolve_pid((aula.findtext("profesor") or "").strip())
                ses = sesiones.get(s_id, {})
                profs = list(ses.get("profesores", []))
                if p_id and p_id not in profs:
                    profs.append(p_id)
                clases.append({
                    "aula": aula_id,
                    "sesionId": s_id,
                    "profesor": p_id,
                    "profesores": profs,
                    "grupo": ses.get("grupo", ""),
                    "grupos": ses.get("grupos", [ses.get("grupo", "")]),
                    "materia": ses.get("materia", ""),
                    "departamento": ses.get("departamento", "")
                })

            # Guardias asignadas
            guardias = []
            for g in tramo.findall("guardia"):
                g_nom = (g.findtext("nombre") or "").strip()
                p_id = resolve_pid((g.findtext("profesor") or "").strip())
                g_info = guardias_def.get(g_nom, {})
                guardias.append({
                    "nombre": g_nom,
                    "profesor": p_id,
                    "enRecreos": g_info.get("enRecreos", False),
                    "lectiva": g_info.get("lectiva", False)
                })

            # Reuniones asignadas
            reuniones = []
            for r in tramo.findall("reunion"):
                r_nom = (r.text or "").strip()
                r_info = reuniones_def.get(r_nom, {})
                reuniones.append({
                    "nombre": r_nom,
                    "lectiva": r_info.get("lectiva", False),
                    "esDpto": r_info.get("esDpto", False),
                    "profesores": r_info.get("integrantes", [])
                })

            # Complementarias asignadas
            comps = []
            for c in tramo.findall("complementaria"):
                c_id = (c.text or "").strip()
                c_info = complementarias_def.get(c_id, {})
                comps.append({
                    "id": c_id,
                    "profesor": c_info.get("profesor", ""),
                    "tarea": c_info.get("tareaNombre", ""),
                    "lectiva": c_info.get("lectiva", False)
                })

            tramos_horario.append({
                "dia": dia,
                "indice": indice,
                "marco": marco,
                "clases": clases,
                "guardias": guardias,
                "reuniones": reuniones,
                "complementarias": comps
            })

    # 13. Identificación de Tutores de FP
    fp_etapas = {"FPB", "GM", "GS", "CE", "FP"}
    grupos_fp_map = {g["nombre"]: g for g in grupos if g.get("etapa") in fp_etapas}
    tutores_fp_ids = set()

    # a) Por etiqueta <profesorTutor> en grupos de FP
    if grupos_elem is not None:
        for g in grupos_elem:
            gn = (g.findtext("nombre") or "").strip()
            pt = resolve_pid((g.findtext("profesorTutor") or "").strip())
            if pt and gn in grupos_fp_map:
                tutores_fp_ids.add(pt)

    # b) Por materias de tutoría de grupos de FP (TU01CF..., TU02CF..., esTutoria...)
    for s in sesiones.values():
        m_nom = (s.get("materia") or "").upper()
        g_nom = s.get("grupo") or ""
        p_id = s.get("profesor") or ""
        if p_id and g_nom in grupos_fp_map:
            if "TU0" in m_nom or "TUT" in m_nom:
                tutores_fp_ids.add(p_id)

    # 14. Identificación de Miembros del Equipo Directivo
    # Criterio: sesiones/tareas con FUNCIONES DIRECTIVAS o integrantes de reunión del Equipo Directivo
    equipo_directivo_ids = set()
    for c in complementarias_def.values():
        t_nom = (c.get("tareaNombre") or "").upper()
        if "FUNCIONES DIRECTIVAS" in t_nom or "FUNCIÓN DIRECTIVA" in t_nom or "FUNCION DIRECTIVA" in t_nom:
            pid = c.get("profesor")
            if pid:
                equipo_directivo_ids.add(pid)

    for r_nom, r_info in reuniones_def.items():
        if "DIRECTI" in r_nom.upper():
            for pid in r_info.get("integrantes", []):
                equipo_directivo_ids.add(pid)

    # Asignar indicadores a cada profesor
    for p in profesores:
        p["esTutorFP"] = (p["id"] in tutores_fp_ids)
        p["esEquipoDirectivo"] = (p["id"] in equipo_directivo_ids)

    return {
        "marcos": marcos,
        "departamentos": departamentos,
        "profesores": profesores,
        "aulas": aulas,
        "grupos": grupos,
        "cursos": cursos,
        "materias": materias,
        "tareas": tareas,
        "sesiones": sesiones,
        "guardiasDef": guardias_def,
        "reunionesDef": reuniones_def,
        "complementariasDef": complementarias_def,
        "horario": tramos_horario
    }
