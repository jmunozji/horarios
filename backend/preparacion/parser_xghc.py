"""
Parser de ficheros .xghc de GHC Peñalara.
Maneja la descompresión gzip, validación de la cabecera binaria Peñalara,
extracción del XML ISO-8859-1 y parseo de entidades docentes, grupos, aulas,
plantillas de disponibilidad y relaciones horarias.
"""

import gzip
import struct
import xml.etree.ElementTree as ET
from typing import Dict, List, Any, Optional
import os


CABECERAS_CURSO_ESPURIAS = {
    "se imparte en cursos",
    "se imparte en curso",
    "imparte en cursos",
    "cursos",
    "curso",
    "cursos en que se imparte",
}


def es_curso_espurio(nombre: str, nombre_completo: str = "", clave_exportacion: str = "") -> bool:
    """
    Detecta si un elemento <curso> del .xghc corresponde en realidad a una cabecera
    de columna importada por error en Peñalara GHC (por ejemplo 'Se imparte en cursos').
    """
    nom = (nombre or "").strip().lower()
    comp = (nombre_completo or "").strip().lower()
    clav = (clave_exportacion or "").strip().lower()

    if nom in CABECERAS_CURSO_ESPURIAS or comp in CABECERAS_CURSO_ESPURIAS or clav in CABECERAS_CURSO_ESPURIAS:
        return True

    if nom.startswith("se imparte en") or comp.startswith("se imparte en") or clav.startswith("se imparte en"):
        return True

    return False


def parse_xghc(file_path_or_bytes) -> Dict[str, Any]:
    """
    Lee y procesa un archivo .xghc (gzip + cabecera Peñalara + XML ISO-8859-1 + sufijo).
    Devuelve un diccionario estructurado con todas las entidades.
    """
    if isinstance(file_path_or_bytes, (str, os.PathLike)):
        if not os.path.exists(file_path_or_bytes):
            raise FileNotFoundError(f"No existe el archivo {file_path_or_bytes}")
        with gzip.open(file_path_or_bytes, "rb") as f:
            raw_data = f.read()
    elif isinstance(file_path_or_bytes, bytes):
        try:
            raw_data = gzip.decompress(file_path_or_bytes)
        except gzip.BadGzipFile:
            raw_data = file_path_or_bytes
    else:
        with gzip.GzipFile(fileobj=file_path_or_bytes, mode="rb") as f:
            raw_data = f.read()

    # Localizar sección XML
    xml_start = raw_data.find(b"<?xml")
    if xml_start == -1:
        xml_start = raw_data.find(b"<datosGHC")
    if xml_start == -1:
        raise ValueError("El archivo no contiene una sección XML válida de datosGHC")

    xml_end = raw_data.rfind(b"</datosGHC>")
    if xml_end == -1:
        raise ValueError("El archivo XML de datosGHC está incompleto")
    xml_end += len(b"</datosGHC>")

    prefix = raw_data[:xml_start]
    xml_bytes = raw_data[xml_start:xml_end]
    suffix = raw_data[xml_end:]

    root = ET.fromstring(xml_bytes.decode("latin1"))

    # 1. Marco de horario y tramos
    marcos = []
    marcos_elem = root.find("marcosDeHorario")
    tramos_lista = []
    if marcos_elem is not None:
        for m in marcos_elem:
            m_id = m.get("id", "A")
            m_nom = m.get("nombre", "")
            tramos = []
            for t in m.findall("tramo"):
                t_obj = {
                    "submarco": t.findtext("submarco", "A"),
                    "dia": int(t.findtext("dia", "0")),
                    "indice": int(t.findtext("indice", "0")),
                    "horaEntrada": t.findtext("horaEntrada", ""),
                    "horaSalida": t.findtext("horaSalida", ""),
                    "tipo": (t.findtext("Tipo", "lectivo") or "lectivo").lower(),
                    "claveX": t.findtext("clavX", "")
                }
                tramos.append(t_obj)
                tramos_lista.append(t_obj)
            marcos.append({
                "id": m_id,
                "nombre": m_nom,
                "tramos": tramos
            })

    # 2. Aulas
    aulas = []
    aulas_elem = root.find("aulas")
    if aulas_elem is not None:
        for a in aulas_elem.findall("aula"):
            plantilla_dict = {}
            plant_elem = a.find("plantilla")
            if plant_elem is not None:
                for tr in plant_elem.findall("tramo"):
                    dia_str = tr.get("dia", "0")
                    idx_str = tr.get("indice", "0")
                    val = (tr.text or "").strip()
                    if val:
                        plantilla_dict[f"{dia_str}_{idx_str}"] = val

            aulas.append({
                "nombre": a.findtext("nombre", ""),
                "abreviatura": a.findtext("abreviatura", ""),
                "dedicada": (a.findtext("dedicada", "false") or "false").lower() == "true",
                "claveDeExportacion": a.findtext("claveDeExportacion", ""),
                "plantilla": plantilla_dict
            })

    # 3. Profesores
    profesores = []
    profesores_elem = root.find("profesores")
    if profesores_elem is not None:
        for p in profesores_elem.findall("profesor"):
            plantilla_dict = {}
            plant_elem = p.find("plantilla")
            if plant_elem is not None:
                for tr in plant_elem.findall("tramo"):
                    dia_str = tr.get("dia", "0")
                    idx_str = tr.get("indice", "0")
                    val = (tr.text or "").strip()
                    plantilla_dict[f"{dia_str}_{idx_str}"] = val

            profesores.append({
                "nombre": p.findtext("nombre", ""),
                "abreviatura": p.findtext("abreviatura", ""),
                "nombreCompleto": p.findtext("nombreCompleto", ""),
                "departamento": p.findtext("departamento", "") or "",
                "claveDeExportacion": p.findtext("claveDeExportacion", "") or "",
                "plantilla": plantilla_dict
            })

    # 4. Departamentos
    departamentos = []
    dept_elem = root.find("departamentos")
    if dept_elem is not None:
        for d in dept_elem.findall("departamento"):
            departamentos.append({
                "nombre": d.findtext("nombre", ""),
                "nombreCompleto": d.findtext("nombreCompleto", "")
            })

    # 5. Grupos
    grupos = []
    grupos_elem = root.find("grupos")
    if grupos_elem is not None:
        for g in grupos_elem.findall("grupo"):
            plantilla_dict = {}
            plant_elem = g.find("plantilla")
            if plant_elem is not None:
                for tr in plant_elem.findall("tramo"):
                    dia_str = tr.get("dia", "0")
                    idx_str = tr.get("indice", "0")
                    val = (tr.text or "").strip()
                    plantilla_dict[f"{dia_str}_{idx_str}"] = val

            grupos.append({
                "nombre": g.findtext("nombre", ""),
                "abreviatura": g.findtext("abreviatura", ""),
                "cursoPerteneciente": g.findtext("cursoPerteneciente", ""),
                "aula": g.findtext("aula", "") or "",
                "profesorTutor": g.findtext("profesorTutor", "") or "",
                "claveDeExportacion": g.findtext("claveDeExportacion", "") or "",
                "plantilla": plantilla_dict
            })

    # 5.5 Cursos
    cursos = []
    cursos_elem = root.find("cursos")
    if cursos_elem is not None:
        for c in cursos_elem.findall("curso"):
            nom = c.findtext("nombre", "")
            nom_comp = c.findtext("nombreCompleto", "")
            clav = c.findtext("claveDeExportacion", "") or ""
            if es_curso_espurio(nom, nom_comp, clav):
                continue
            cursos.append({
                "nombre": nom,
                "nombreCompleto": nom_comp,
                "claveDeExportacion": clav
            })

    # 6. Materias
    materias = []
    mat_elem = root.find("materias")
    if mat_elem is not None:
        for m in mat_elem.findall("materia"):
            materias.append({
                "nombre": m.findtext("nombre", ""),
                "abreviatura": m.findtext("abreviatura", ""),
                "nombreCompleto": m.findtext("nombreCompleto", ""),
                "departamento": m.findtext("departamento", "") or "",
                "claveDeExportacion": m.findtext("claveDeExportacion", "") or ""
            })

    # 7. Sesiones lectivas
    sesiones = []
    ses_elem = root.find("sesionesLectivas")
    if ses_elem is not None:
        for s in ses_elem.findall("sesion"):
            aulas_s = []
            la = s.find("listaDeAulas")
            if la is not None:
                aulas_s = [a.text.strip() for a in la.findall("aula") if a.text and a.text.strip()]

            otras_aulas_s = []
            oa = s.find("otrasAulas")
            if oa is not None:
                for item in oa:
                    origen_a = item.get("origenAula", "1") or "1"
                    if item.tag == "otraAula":
                        aula_sub = item.findtext("aula", "") or ""
                        if not aula_sub and item.text:
                            aula_sub = item.text
                        aula_sub = aula_sub.strip()
                        if aula_sub:
                            otras_aulas_s.append({"aula": aula_sub, "origen_aula": origen_a})
                    elif item.tag == "aula" and item.text and item.text.strip():
                        otras_aulas_s.append({"aula": item.text.strip(), "origen_aula": origen_a})

            conj_alts = []
            lalt = s.find("listaDeAlternativas")
            if lalt is not None:
                conj_alts = [c.text.strip() for c in lalt.findall("conjuntoAlternativo") if c.text and c.text.strip()]
            if not conj_alts:
                conj_alts = ["general"]

            dist_tipo = "fija"
            dist_patrones = []
            ds = s.find("distribucionSemanal")
            if ds is not None:
                df = ds.find("distribucionFija")
                dp = ds.find("distribucionPersonalizada")
                if df is not None:
                    nums = []
                    for n in df.findall("numSesiones"):
                        try:
                            nums.append(int(float(n.text or 0)))
                        except ValueError:
                            continue
                    if nums:
                        dist_patrones = [nums]
                elif dp is not None:
                    dist_tipo = "personalizada"
                    for d_node in dp.findall("distribucion"):
                        nums = []
                        for n in d_node.findall("numSesiones"):
                            try:
                                nums.append(int(float(n.text or 0)))
                            except ValueError:
                                continue
                        if nums:
                            dist_patrones.append(nums)
            if not dist_patrones:
                dur_val = float(s.findtext("duracionSemanal", "1.0") or 1.0)
                dist_patrones = [[max(1, int(round(dur_val)))]]

            otros_grupos = []
            og = s.find("otrosGrupos")
            if og is not None:
                otros_grupos = [g.text.strip() for g in og.findall("grupo") if g.text and g.text.strip()]

            otros_profesores = []
            op = s.find("otrosProfesores")
            if op is not None:
                otros_profesores = [p.text.strip() for p in op.findall("profesor") if p.text and p.text.strip()]

            otras_mat_grp = []
            omg = s.find("otrasMateriasGrupos")
            if omg is not None:
                for mg in omg.findall("materiaGrupo"):
                    m_txt = (mg.findtext("materia", "") or "").strip()
                    g_txt = (mg.findtext("grupo", "") or "").strip()
                    if m_txt or g_txt:
                        otras_mat_grp.append({
                            "materia": m_txt,
                            "grupo": g_txt,
                            "claveX": mg.get("claveX", "") or ""
                        })

            gm_elem = s.find("grupoMateria")
            gm_text = (gm_elem.text or "").strip() if gm_elem is not None and gm_elem.text else ""
            gm_tipo = (gm_elem.get("tipo", "N") or "N") if gm_elem is not None else "N"

            opciones_dict = {}
            opc_elem = s.find("opciones")
            if opc_elem is not None:
                for opt in opc_elem:
                    opciones_dict[opt.tag] = (opt.text or "").strip()

            plantilla_dict = {}
            plant_elem = s.find("plantilla")
            if plant_elem is not None:
                for tr in plant_elem.findall("tramo"):
                    dia_str = tr.get("dia", "0")
                    idx_str = tr.get("indice", "0")
                    val = (tr.text or "").strip()
                    if val:
                        plantilla_dict[f"{dia_str}_{idx_str}"] = val

            no_consec = []
            nc_elem = s.find("noConsecutivas")
            if nc_elem is not None:
                no_consec = [x.text.strip() for x in nc_elem.findall("sesion") if x.text and x.text.strip()]

            en_dist_dict = {}
            ed_elem = s.find("enDistintoDia")
            if ed_elem is not None:
                ed_ses = [x.text.strip() for x in ed_elem.findall("sesiones/sesion") if x.text and x.text.strip()]
                ed_seg = (ed_elem.findtext("enDiasSeguidos", "") or "").strip()
                if ed_ses or ed_seg:
                    en_dist_dict = {"sesiones": ed_ses, "enDiasSeguidos": ed_seg}

            sesiones.append({
                "id": s.get("id", ""),
                "materia": (s.findtext("materia", "") or "").strip(),
                "grupo": (s.findtext("grupo", "") or "").strip(),
                "profesor": (s.findtext("profesor", "") or "").strip(),
                "duracionSemanal": float(s.findtext("duracionSemanal", "0.0") or 0.0),
                "distribucionTipo": dist_tipo,
                "distribucionPatrones": dist_patrones,
                "departamento": (s.findtext("departamento", "") or "").strip(),
                "tarea": (s.findtext("tarea", "LEC") or "LEC").strip(),
                "grupoMateria": gm_text,
                "grupoMateriaTipo": gm_tipo,
                "aulas": aulas_s,
                "otrasAulas": otras_aulas_s,
                "conjuntosAlternativos": conj_alts,
                "otrosGrupos": otros_grupos,
                "otrosProfesores": otros_profesores,
                "otrasMateriasGrupos": otras_mat_grp,
                "sesionesSimultaneas": (s.findtext("sesionesSimultaneas", "") or "").strip(),
                "consecutivas": (s.findtext("consecutivas", "") or "").strip(),
                "noConsecutivas": no_consec,
                "enDistintoDia": en_dist_dict,
                "opciones": opciones_dict,
                "plantilla": plantilla_dict,
            })

    # 7b. Bloques de sesiones simultáneas (listasDeRelacion/simultaneas)
    simultaneas = []
    ldr_sim = root.find("listasDeRelacion/simultaneas")
    if ldr_sim is not None:
        for b in ldr_sim.findall("bloqueDeSesiones"):
            bid = (b.get("id", "") or "").strip()
            if not bid:
                continue
            sids = [x.text.strip() for x in b.findall("sesiones/sesion") if x.text and x.text.strip()]
            b_plant = {}
            b_pl = b.find("plantilla")
            if b_pl is not None:
                for tr in b_pl.findall("tramo"):
                    dia_str = tr.get("dia", "0")
                    idx_str = tr.get("indice", "0")
                    val = (tr.text or "").strip()
                    if val:
                        b_plant[f"{dia_str}_{idx_str}"] = val
            simultaneas.append({
                "id": bid,
                "submarco": (b.get("submarco", "A") or "A").strip(),
                "sesiones": sids,
                "plantilla": b_plant,
            })

    # 8. Tareas
    tareas = []
    tar_elem = root.find("tareas")
    if tar_elem is not None:
        for t in tar_elem.findall("tarea"):
            plantilla_dict = {}
            plant_elem = t.find("plantilla")
            if plant_elem is not None:
                for tr in plant_elem.findall("tramo"):
                    dia_str = tr.get("dia", "0")
                    idx_str = tr.get("indice", "0")
                    val = (tr.text or "").strip()
                    plantilla_dict[f"{dia_str}_{idx_str}"] = val

            tareas.append({
                "nombre": t.findtext("nombre", ""),
                "nombreCompleto": t.findtext("nombreCompleto", ""),
                "claveDeExportacion": t.findtext("claveDeExportacion", "") or "",
                "plantilla": plantilla_dict
            })

    # 9. Servicios de guardias
    guardias = []
    guard_elem = root.find("guardias")
    if guard_elem is not None:
        for g in guard_elem.findall("guardia"):
            pac = g.find("profesoresACadaHora")
            cantidad_defecto = 1
            por_tramo = {}
            if pac is not None:
                try:
                    cantidad_defecto = int(pac.findtext("cantidad", "1") or 1)
                except ValueError:
                    cantidad_defecto = 1
                pt_elem = pac.find("porTramo")
                if pt_elem is not None:
                    for ct in pt_elem.findall("cantidadTramo"):
                        dia_str = ct.get("dia", "0")
                        idx_str = ct.get("indice", "0")
                        try:
                            por_tramo[f"{dia_str}_{idx_str}"] = int(ct.text or 0)
                        except ValueError:
                            continue

            plantilla_dict = {}
            plant_elem = g.find("plantilla")
            if plant_elem is not None:
                for tr in plant_elem.findall("tramo"):
                    dia_str = tr.get("dia", "0")
                    idx_str = tr.get("indice", "0")
                    val = (tr.text or "").strip()
                    plantilla_dict[f"{dia_str}_{idx_str}"] = val

            integrantes = []
            integ_elem = g.find("integrantes")
            if integ_elem is not None:
                for i in integ_elem.findall("integrante"):
                    prof_nom = (i.findtext("nombre", "") or "").strip()
                    if not prof_nom:
                        continue
                    try:
                        num_g = int(i.findtext("numeroDeGuardias", "1") or 0)
                    except ValueError:
                        num_g = 1
                    i_plant = {}
                    i_pl_elem = i.find("plantilla")
                    if i_pl_elem is not None:
                        for tr in i_pl_elem.findall("tramo"):
                            dia_str = tr.get("dia", "0")
                            idx_str = tr.get("indice", "0")
                            i_plant[f"{dia_str}_{idx_str}"] = (tr.text or "").strip()
                    integrantes.append({
                        "profesor": prof_nom,
                        "numeroDeGuardias": num_g,
                        "plantilla": i_plant
                    })

            guardias.append({
                "nombre": g.findtext("nombre", "") or "",
                "submarco": g.get("subMarco", "A") or "A",
                "tipoDeTarea": g.findtext("tipoDeTarea", "G") or "G",
                "enRecreos": (g.findtext("enRecreos", "false") or "false").lower() == "true",
                "lectiva": (g.findtext("lectiva", "false") or "false").lower() == "true",
                "cantidadDefecto": cantidad_defecto,
                "porTramo": por_tramo,
                "plantilla": plantilla_dict,
                "integrantes": integrantes
            })

    # 10. Reuniones
    reuniones = []
    reun_elem = root.find("reuniones")
    if reun_elem is not None:
        for r in reun_elem.findall("reunion"):
            plantilla_dict = {}
            plant_elem = r.find("plantilla")
            if plant_elem is not None:
                for tr in plant_elem.findall("tramo"):
                    dia_str = tr.get("dia", "0")
                    idx_str = tr.get("indice", "0")
                    val = (tr.text or "").strip()
                    plantilla_dict[f"{dia_str}_{idx_str}"] = val

            integrantes = []
            integ_elem = r.find("integrantes")
            if integ_elem is not None:
                for i in integ_elem.findall("integrante"):
                    prof_nom = (i.text or "").strip()
                    if prof_nom:
                        integrantes.append(prof_nom)

            try:
                num_reun = int(r.findtext("numeroDeReuniones", "1") or 1)
            except ValueError:
                num_reun = 1

            reuniones.append({
                "nombre": r.findtext("nombre", "") or "",
                "submarco": r.get("subMarco", "A") or "A",
                "numeroDeReuniones": num_reun,
                "dobleDuracion": (r.findtext("dobleDuracion", "false") or "false").lower() == "true",
                "tipoDeTarea": r.findtext("tipoDeTarea", "") or "",
                "lectiva": (r.findtext("lectiva", "false") or "false").lower() == "true",
                "plantilla": plantilla_dict,
                "integrantes": integrantes
            })

    # 11. Conjuntos de aulas
    conjuntos_aulas = []
    ca_elem = root.find("conjuntoDeAulas")
    if ca_elem is not None:
        for c in ca_elem:
            nom = (c.get("nombre", "") or c.tag or "").strip()
            if not nom:
                continue
            aulas_c = [
                a.text.strip()
                for a in c.findall("aula")
                if a.text and a.text.strip()
            ]
            conjuntos_aulas.append({
                "nombre": nom,
                "tipo_tag": c.tag,
                "sinDeclarar": c.get("sinDeclarar", "") or "",
                "aulas": aulas_c
            })

    # 12. Actividades complementarias (ocupaciones asignadas a profesores)
    complementarias = []
    comp_elem = root.find("complementarias")
    if comp_elem is not None:
        for c in comp_elem.findall("complementaria"):
            tarea_cod = (c.findtext("tarea", "") or "").strip()
            prof_cod = (c.findtext("profesor", "") or "").strip()
            if not tarea_cod or not prof_cod:
                continue
            try:
                ident = int(c.findtext("identificador", "0") or 0)
            except ValueError:
                ident = 0

            ds = c.find("distribucionSemanal")
            dv = ds.find("distribucionVariable") if ds is not None else None
            try:
                num_ses = float(dv.findtext("numSesiones", "1.0") or 1.0) if dv is not None else 1.0
            except ValueError:
                num_ses = 1.0
            try:
                max_d = int(dv.findtext("numMaximoDeSesiones", "1") or 1) if dv is not None else 1
            except ValueError:
                max_d = 1
            try:
                min_d = int(dv.findtext("numMinimoDeSesiones", "1") or 1) if dv is not None else 1
            except ValueError:
                min_d = 1
            disc = (
                (dv.findtext("admitirBloquesDiscontinuos", "true") or "true").lower() == "true"
                if dv is not None else True
            )

            plantilla_dict = {}
            plant_elem = c.find("plantilla")
            if plant_elem is not None:
                for tr in plant_elem.findall("tramo"):
                    dia_str = tr.get("dia", "0")
                    idx_str = tr.get("indice", "0")
                    plantilla_dict[f"{dia_str}_{idx_str}"] = (tr.text or "").strip()

            complementarias.append({
                "identificador": ident,
                "submarco": c.get("subMarco", "A") or "A",
                "tarea": tarea_cod,
                "profesor": prof_cod,
                "lectiva": (c.findtext("lectiva", "false") or "false").lower() == "true",
                "numSesiones": num_ses,
                "numMaximoDeSesiones": max_d,
                "numMinimoDeSesiones": min_d,
                "admitirBloquesDiscontinuos": disc,
                "plantilla": plantilla_dict,
            })

    # Metadatos del pie
    suffix_text = suffix.decode("latin1", errors="replace") if suffix else ""

    return {
        "marcos": marcos,
        "tramos": tramos_lista,
        "aulas": aulas,
        "profesores": profesores,
        "departamentos": departamentos,
        "grupos": grupos,
        "cursos": cursos,
        "materias": materias,
        "sesiones": sesiones,
        "simultaneas": simultaneas,
        "tareas": tareas,
        "guardias": guardias,
        "reuniones": reuniones,
        "conjuntos_aulas": conjuntos_aulas,
        "complementarias": complementarias,
        "suffix_text": suffix_text,
        "suffix_bytes": suffix,
        "xml_crudo": xml_bytes.decode("latin1")
    }
