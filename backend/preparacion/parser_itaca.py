"""
Parser de ficheros de exportación de ITACA (XML).
Extrae entidades docentes, aulas, grupos, cursos, enseñanzas, contenidos, ocupaciones
y tramos horarios.
"""

import xml.etree.ElementTree as ET
from typing import Dict, List, Any, Optional
import os


def parse_itaca_xml(file_path_or_bytes) -> Dict[str, Any]:
    """
    Parsea el fichero XML exportado de ITACA (EntidadesHorario*.xml).
    Acepta una ruta a archivo (str) o contenido en bytes.
    """
    if isinstance(file_path_or_bytes, (str, os.PathLike)):
        if not os.path.exists(file_path_or_bytes):
            raise FileNotFoundError(f"No existe el archivo {file_path_or_bytes}")
        tree = ET.parse(file_path_or_bytes)
        root = tree.getroot()
    elif isinstance(file_path_or_bytes, bytes):
        root = ET.fromstring(file_path_or_bytes)
    else:
        # File-like object
        tree = ET.parse(file_path_or_bytes)
        root = tree.getroot()

    # 1. Metadatos del centro
    meta = {
        "codigo": root.get("codigo", ""),
        "denominacion": root.get("denominacion", ""),
        "curso": root.get("curso", ""),
        "fechaExportacion": root.get("fechaExportacion", ""),
        "version": root.get("version", "1.0")
    }

    # 2. Aulas
    aulas = []
    for a in root.findall(".//aula"):
        aid = a.get("aula_id", "")
        cod = a.get("codigo", "")
        aulas.append({
            "aula_id": aid,
            "codigo": cod,
            "nombre": a.get("nombre", "") or cod,
            "capacidad": int(a.get("capacidad", 0) or 0),
            "observaciones": a.get("observaciones", "") or "",
            "clave_itaca": f"#{cod}#{aid}#"
        })

    # 2.5 Docente Idiomas / Puestos
    docente_idiomas = {}
    for di in root.findall(".//docente_idioma"):
        doc_id = (di.get("docente_id") or "").strip()
        i_id = (di.get("idioma_id") or "").strip()
        if doc_id and i_id:
            if doc_id not in docente_idiomas:
                docente_idiomas[doc_id] = []
            docente_idiomas[doc_id].append(i_id)

    # 3. Docentes
    docentes = []
    for d in root.findall(".//docente"):
        ape1 = (d.get("apellido1") or "").strip()
        ape2 = (d.get("apellido2") or "").strip()
        nom = (d.get("nombre") or "").strip()
        apellidos = f"{ape1} {ape2}".strip()
        nombre_completo = f"{apellidos}, {nom}".strip(", ")
        docente_id = (d.get("docente_id") or "").strip()
        documento = (d.get("documento") or "").strip()
        tipo_doc_raw = d.get("tipo_doc")
        tipo_doc_clave = tipo_doc_raw.strip() if tipo_doc_raw is not None and tipo_doc_raw.strip() else "null"
        ensenanza = d.get("ensenanza", "")
        idiomas_list = docente_idiomas.get(docente_id, [])
        idiomas_str = ",".join(idiomas_list)
        clave_itaca = f"#{documento}#{tipo_doc_clave}#{ensenanza}#{docente_id}#{idiomas_str}#"
        
        docentes.append({
            "docente_id": docente_id,
            "documento": documento,
            "nombre": nom,
            "apellido1": ape1,
            "apellido2": ape2,
            "nombre_completo": nombre_completo,
            "tipo_doc": d.get("tipo_doc", "N"),
            "tipo_docente": d.get("tipo_docente", "D"),
            "ensenanza": ensenanza,
            "idiomas": idiomas_str,
            "clave_itaca": clave_itaca
        })

    # 4. Enseñanzas
    ensenanzas = {}
    for e in root.findall(".//ensenanza"):
        ensenanzas[e.get("ensenanza")] = {
            "ensenanza": e.get("ensenanza"),
            "nombre_cas": e.get("nombre_cas", ""),
            "nombre_val": e.get("nombre_val", ""),
            "abreviatura": e.get("abreviatura", "")
        }

    # 5. Cursos
    cursos = {}
    for c in root.findall(".//curso"):
        cid = c.get("curso_id")
        cursos[cid] = {
            "curso_id": cid,
            "codigo": c.get("codigo", ""),
            "nombre_cas": c.get("nombre_cas", ""),
            "nombre_val": c.get("nombre_val", ""),
            "ensenanza": c.get("ensenanza", ""),
            "padre_id": c.get("padre_id", "")
        }

    # Calcular rama jerárquica, clave_itaca y nombre completo para cada curso
    for cid, c in cursos.items():
        cod = c["codigo"]
        ens = c["ensenanza"]
        codigos = [cod]
        nombres_padre = []
        curr = c
        while curr.get("padre_id"):
            pid = curr.get("padre_id")
            parent = cursos.get(pid)
            if not parent:
                break
            if parent.get("codigo"):
                codigos.append(parent["codigo"])
            if parent.get("nombre_cas"):
                nombres_padre.append(parent["nombre_cas"])
            curr = parent
        rama = ",".join(codigos)
        c["jerarquia"] = rama
        c["clave_itaca"] = f"#{cod}#{ens}#{cid}#{rama}#"
        
        # Nombre completo pedagógico
        nom_comp = f"{cod}-{c['nombre_cas']}"
        if nombres_padre:
            nom_comp += f" {nombres_padre[0]}"
        c["nombre_completo"] = nom_comp
        
        # Abreviatura de enseñanza
        ens_obj = ensenanzas.get(ens, {})
        c["ensenanza_nombre"] = ens_obj.get("abreviatura") or ens_obj.get("nombre_cas") or ens

    # 6. Grupos y su curso_grupo
    grupos_dict = {}
    for g in root.findall(".//grupo"):
        gid = g.get("grupo_id")
        grupos_dict[gid] = {
            "grupo_id": gid,
            "codigo": g.get("codigo", ""),
            "nombre": g.get("nombre", ""),
            "ensenanza": g.get("ensenanza", ""),
            "curso_id": "",
            "curso_codigo": "",
            "curso_nombre": ""
        }

    for cg in root.findall(".//curso_grupo"):
        gid = cg.get("grupo_id")
        cid = cg.get("curso_id")
        if gid in grupos_dict:
            grupos_dict[gid]["curso_id"] = cid
            c = cursos.get(cid)
            if c:
                grupos_dict[gid]["curso_codigo"] = c["codigo"]
                grupos_dict[gid]["curso_nombre"] = c["nombre_cas"]

    grupos = sorted(list(grupos_dict.values()), key=lambda x: x["codigo"])

    # 7. Contenidos (Materias)
    contenidos = []
    for cnt in root.findall(".//contenido"):
        cid = cnt.get("curso_id", "")
        c_obj = cursos.get(cid, {})
        cod = cnt.get("codigo", "")
        ens = cnt.get("ensenanza", "")
        cnt_id = cnt.get("contenido_id", "")
        jerarquia = c_obj.get("jerarquia", "")
        clave_itaca = f"#{cod}#{ens}#{cid}#{cnt_id}#{jerarquia}#"

        contenidos.append({
            "contenido_id": cnt_id,
            "codigo": cod,
            "nombre_cas": cnt.get("nombre_cas", ""),
            "nombre_val": cnt.get("nombre_val", ""),
            "curso_id": cid,
            "curso_codigo": c_obj.get("codigo", ""),
            "curso_nombre": c_obj.get("nombre_cas", ""),
            "ensenanza": ens,
            "jerarquia": jerarquia,
            "clave_itaca": clave_itaca
        })

    # 8. Ocupaciones (Tareas complementarias / guardias / reuniones)
    ocupaciones = []
    for o in root.findall(".//ocupacion"):
        ocupaciones.append({
            "ocupacion_id": o.get("ocupacion_id", ""),
            "nombre_cas": o.get("nombre_cas", ""),
            "nombre_val": o.get("nombre_val", ""),
            "ensenanza": o.get("ensenanza", "")
        })

    # 9. Tramos / Sesiones de horario de ITACA
    dia_map = {"L": 0, "M": 1, "X": 2, "J": 3, "V": 4, "S": 5, "D": 6}
    sesiones_horario = []
    for sh in root.findall(".//sesion_horario"):
        raw_dia = sh.get("dia_semana", "0")
        dia_num = dia_map.get(raw_dia.upper(), int(raw_dia) if raw_dia.isdigit() else 0)
        sesiones_horario.append({
            "sesion_id": sh.get("sesion_id", ""),
            "plantilla_id": sh.get("plantilla_id", ""),
            "dia_semana": dia_num,
            "dia_letra": raw_dia,
            "sesion_orden": int(sh.get("sesion_orden", "0")),
            "hora_desde": sh.get("hora_desde", ""),
            "hora_hasta": sh.get("hora_hasta", ""),
            "lectiva": sh.get("lectiva", "1") == "1",
            "turno": sh.get("turno", "")
        })

    return {
        "metadata": meta,
        "aulas": aulas,
        "docentes": docentes,
        "ensenanzas": ensenanzas,
        "cursos": cursos,
        "grupos": grupos,
        "contenidos": contenidos,
        "ocupaciones": ocupaciones,
        "sesiones_horario": sesiones_horario
    }
