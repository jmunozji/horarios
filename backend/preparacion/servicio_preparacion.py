"""
Servicio de lógica de negocio para la Preparación de Horarios (.xghc).
Gestiona la comparativa de grupos, generación de grupos de trabajo,
edición interactiva de aula/tutor y cuadrícula de disponibilidad semanal estilo Peñalara.
"""

import os
import gzip
import struct
import threading
import unicodedata
import re
import xml.etree.ElementTree as ET
from typing import Dict, List, Any, Optional, Tuple

from .parser_itaca import parse_itaca_xml
from .parser_xghc import parse_xghc, es_curso_espurio
from .database_preparacion import (
    init_db_preparacion,
    guardar_fuente_datos,
    obtener_fuente_datos,
    guardar_grupos_trabajo,
    listar_grupos_trabajo,
    actualizar_grupo_trabajo,
    actualizar_plantilla_grupo,
    reiniciar_tablas_preparacion,
    limpiar_grupos_trabajo,
    actualizar_clave_externa_itaca,
    insertar_grupo_desde_itaca,
    guardar_sesiones_trabajo,
    limpiar_sesiones_trabajo,
    listar_sesiones_trabajo,
    actualizar_sesion_trabajo,
    insertar_sesion_desde_itaca,
    guardar_cursos_trabajo,
    listar_cursos_trabajo,
    obtener_curso_trabajo,
    actualizar_curso_trabajo,
    actualizar_clave_externa_curso,
    insertar_curso_desde_itaca,
    limpiar_cursos_trabajo,
    sincronizar_curso_en_grupos,
    guardar_ocupaciones_trabajo,
    listar_ocupaciones_trabajo,
    obtener_ocupacion_trabajo,
    actualizar_ocupacion_trabajo,
    actualizar_clave_externa_ocupacion,
    insertar_ocupacion_desde_itaca,
    limpiar_ocupaciones_trabajo,
    actualizar_plantilla_ocupacion,
    guardar_aulas_trabajo,
    listar_aulas_trabajo,
    obtener_aula_trabajo,
    actualizar_aula_trabajo,
    actualizar_clave_externa_aula,
    insertar_aula_desde_itaca,
    limpiar_aulas_trabajo,
    actualizar_plantilla_aula,
    guardar_materias_trabajo,
    listar_materias_trabajo,
    obtener_materia_trabajo,
    actualizar_materia_trabajo,
    actualizar_clave_externa_materia,
    insertar_materia_desde_itaca,
    limpiar_materias_trabajo,
    guardar_docentes_trabajo,
    listar_docentes_trabajo,
    obtener_docente_trabajo,
    actualizar_docente_trabajo,
    actualizar_plantilla_docente,
    actualizar_clave_externa_docente,
    insertar_docente_desde_itaca,
    limpiar_docentes_trabajo,
    guardar_departamentos_trabajo,
    listar_departamentos_trabajo,
    limpiar_departamentos_trabajo,
    asignar_profesor_a_departamento,
    quitar_profesor_de_departamento,
    guardar_guardias_trabajo,
    listar_guardias_trabajo,
    obtener_guardia_trabajo,
    actualizar_guardia_integrantes,
    actualizar_plantilla_guardia,
    limpiar_guardias_trabajo,
    guardar_reuniones_trabajo,
    listar_reuniones_trabajo,
    obtener_reunion_trabajo,
    crear_reunion_trabajo,
    actualizar_reunion_trabajo,
    actualizar_plantilla_reunion,
    eliminar_reunion_trabajo,
    limpiar_reuniones_trabajo,
    guardar_conjuntos_aulas_trabajo,
    listar_conjuntos_aulas_trabajo,
    obtener_conjunto_aulas_trabajo,
    crear_conjunto_aulas_trabajo,
    actualizar_conjunto_aulas_trabajo,
    eliminar_conjunto_aulas_trabajo,
    limpiar_conjuntos_aulas_trabajo,
    guardar_complementarias_trabajo,
    listar_complementarias_trabajo,
    obtener_complementaria_trabajo,
    crear_complementaria_trabajo,
    actualizar_complementaria_trabajo,
    actualizar_plantilla_complementaria,
    eliminar_complementaria_trabajo,
    limpiar_complementarias_trabajo,
    DEFAULT_OPCIONES_SESION,
    limpiar_sesiones_lectivas_trabajo,
    guardar_sesiones_lectivas_trabajo,
    listar_sesiones_lectivas_trabajo,
    listar_simultaneas_trabajo,
    obtener_sesion_lectiva_trabajo,
    crear_sesion_lectiva_trabajo,
    actualizar_sesion_lectiva_trabajo,
    actualizar_plantilla_sesion_lectiva,
    eliminar_sesion_lectiva_trabajo,
    vincular_sesiones_simultaneas_db,
    desvincular_sesion_simultanea_db
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FUENTES_DIR = os.path.join(BASE_DIR, "Fuentes")
_INIT_FUENTES_LOCK = threading.Lock()

# Mapeo de las 13 sesiones lectivas a los índices de tramo de Peñalara
SESIONES_LECTIVAS = [
    {"num": 1, "tramo_idx": 0, "hora": "08:00 - 08:55", "hora_inicio": "08:00", "hora_fin": "08:55", "es_tarde": False},
    {"num": 2, "tramo_idx": 1, "hora": "08:55 - 09:50", "hora_inicio": "08:55", "hora_fin": "09:50", "es_tarde": False},
    {"num": 3, "tramo_idx": 2, "hora": "09:50 - 10:45", "hora_inicio": "09:50", "hora_fin": "10:45", "es_tarde": False},
    {"num": 4, "tramo_idx": 4, "hora": "11:10 - 12:05", "hora_inicio": "11:10", "hora_fin": "12:05", "es_tarde": False},
    {"num": 5, "tramo_idx": 5, "hora": "12:05 - 13:00", "hora_inicio": "12:05", "hora_fin": "13:00", "es_tarde": False},
    {"num": 6, "tramo_idx": 6, "hora": "13:00 - 13:55", "hora_inicio": "13:00", "hora_fin": "13:55", "es_tarde": False},
    {"num": 7, "tramo_idx": 8, "hora": "14:05 - 15:00", "hora_inicio": "14:05", "hora_fin": "15:00", "es_tarde": False},
    {"num": 8, "tramo_idx": 10, "hora": "15:00 - 15:55", "hora_inicio": "15:00", "hora_fin": "15:55", "es_tarde": True},
    {"num": 9, "tramo_idx": 11, "hora": "15:55 - 16:50", "hora_inicio": "15:55", "hora_fin": "16:50", "es_tarde": True},
    {"num": 10, "tramo_idx": 12, "hora": "16:50 - 17:45", "hora_inicio": "16:50", "hora_fin": "17:45", "es_tarde": True},
    {"num": 11, "tramo_idx": 14, "hora": "18:10 - 19:05", "hora_inicio": "18:10", "hora_fin": "19:05", "es_tarde": True},
    {"num": 12, "tramo_idx": 15, "hora": "19:05 - 20:00", "hora_inicio": "19:05", "hora_fin": "20:00", "es_tarde": True},
    {"num": 13, "tramo_idx": 16, "hora": "20:00 - 20:55", "hora_inicio": "20:00", "hora_fin": "20:55", "es_tarde": True},
]

# Definición de recreos y pausas entre sesiones lectivas
RECREOS = [
    {"despues_de_sesion": 3, "tipo": "patio", "nombre": "Patio de Mañana", "hora": "10:45 - 11:10"},
    {"despues_de_sesion": 6, "tipo": "patio", "nombre": "Patio de Mediodía", "hora": "13:55 - 14:05"},
    {"despues_de_sesion": 7, "tipo": "turno", "nombre": "Turno de Tarde (15:00)", "hora": "15:00"},
    {"despues_de_sesion": 10, "tipo": "patio", "nombre": "Patio de Tarde", "hora": "17:45 - 18:10"},
]

SESIONES_RECREO = [
    {"num": 1, "tramo_idx": 3, "hora": "10:45 - 11:10", "hora_inicio": "10:45", "hora_fin": "11:10", "es_tarde": False},
    {"num": 2, "tramo_idx": 7, "hora": "13:55 - 14:05", "hora_inicio": "13:55", "hora_fin": "14:05", "es_tarde": False},
    {"num": 3, "tramo_idx": 13, "hora": "17:45 - 18:10", "hora_inicio": "17:45", "hora_fin": "18:10", "es_tarde": True},
]

# Mapa inverso de índice de tramo a número de sesión
TRAMO_A_SESION = {s["tramo_idx"]: s["num"] for s in SESIONES_LECTIVAS}
SESION_A_TRAMO = {s["num"]: s["tramo_idx"] for s in SESIONES_LECTIVAS}


def _construir_grupos_desde_xghc(datos_xghc: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Construye la lista de grupos de trabajo a partir de los datos parseados de un .xghc."""
    profes_map = {}
    for p in datos_xghc.get("profesores", []):
        clave = p.get("claveDeExportacion", "")
        nom = p.get("nombreCompleto") or p.get("nombre", "")
        if clave:
            profes_map[clave] = nom
        if p.get("nombre"):
            profes_map[p["nombre"]] = nom
        if p.get("abreviatura"):
            profes_map[p["abreviatura"]] = nom

    cursos_map = {}
    for c in datos_xghc.get("cursos", []):
        nom = c.get("nombreCompleto") or c.get("nombre", "")
        cod = c.get("nombre", "")
        clav = c.get("claveDeExportacion", "")
        if cod and not es_curso_espurio(cod, nom, clav):
            cursos_map[cod] = nom
            if clav:
                cursos_map[clav] = nom

    grupos_insertar = []
    for g in datos_xghc.get("grupos", []):
        cod = g.get("nombre") or g.get("abreviatura", "")
        if not cod:
            continue

        tutor_id = g.get("profesorTutor", "")
        tutor_nom = profes_map.get(tutor_id, tutor_id) if tutor_id else ""

        clave_xghc = g.get("claveDeExportacion", "") or ""
        curso_id = g.get("cursoPerteneciente", "")
        curso_nom = cursos_map.get(curso_id, curso_id)

        grupos_insertar.append({
            "codigo": cod,
            "nombre": g.get("nombre", cod),
            "curso_codigo": curso_id,
            "curso_nombre": curso_nom,
            "curso_id": curso_id,
            "ensenanza": "",
            "clave_itaca": "",
            "clave_xghc": clave_xghc,
            "aula_codigo": g.get("aula", ""),
            "tutor_id": tutor_id,
            "tutor_nombre": tutor_nom,
            "plantilla": g.get("plantilla", {}),
            "seleccionado": True,
            "origen": "xghc"
        })
    return grupos_insertar


def _construir_sesiones_desde_xghc(datos_xghc: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Construye la lista de sesiones/tramos de trabajo a partir de los datos parseados de un .xghc."""
    dia_map_num = {0: "L", 1: "M", 2: "X", 3: "J", 4: "V"}
    sesiones_insertar = []
    for t in datos_xghc.get("tramos", []):
        d_num = int(t.get("dia", 0))
        d_letra = dia_map_num.get(d_num, "L")
        idx = int(t.get("indice", 0))
        tipo = t.get("tipo", "lectivo").lower()
        clavX = t.get("claveX", "") or ""

        sesion_orden = 0
        if clavX:
            partes = [p for p in clavX.split("#") if p]
            if len(partes) >= 3 and partes[2].isdigit():
                sesion_orden = int(partes[2])

        if sesion_orden == 0 and tipo == "mediodia":
            codigo = f"{d_letra}_MEDIODIA"
        else:
            if sesion_orden == 0:
                sesion_orden = idx + 1 if idx < 9 else idx
            codigo = f"{d_letra}_{sesion_orden}"

        h_desde = t.get("horaEntrada", "")[:5]
        h_hasta = t.get("horaSalida", "")[:5]

        sesiones_insertar.append({
            "codigo": codigo,
            "dia_semana": d_letra,
            "dia_num": d_num,
            "sesion_orden": sesion_orden,
            "hora_desde": h_desde,
            "hora_hasta": h_hasta,
            "tipo": tipo,
            "submarco": t.get("submarco", "A"),
            "indice_xghc": idx,
            "clave_itaca": "",
            "clave_xghc": clavX,
            "seleccionado": True,
            "origen": "xghc"
        })
    return sesiones_insertar


def _construir_cursos_desde_xghc(datos_xghc: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Construye la lista de cursos de trabajo a partir de los datos parseados de un .xghc."""
    cursos_insertar = []
    ens_map = {"3": "ESO", "4": "BAC", "5": "FP"}
    for c in datos_xghc.get("cursos", []):
        cod = c.get("nombre", "")
        if not cod:
            continue
        nom_comp = c.get("nombreCompleto", "") or cod
        clave_xghc = c.get("claveDeExportacion", "") or ""
        if es_curso_espurio(cod, nom_comp, clave_xghc):
            continue

        partes = [p for p in clave_xghc.split("#") if p]
        cod_it = partes[0] if len(partes) >= 1 else ""
        ens_id = partes[1] if len(partes) >= 2 else ""
        cid_it = partes[2] if len(partes) >= 3 else cod
        rama = partes[3] if len(partes) >= 4 else ""
        ens_nombre = ens_map.get(ens_id, ens_id)

        cursos_insertar.append({
            "codigo": cod,
            "codigo_itaca": cod_it or cod,
            "nombre": nom_comp,
            "nombre_completo": nom_comp,
            "ensenanza": ens_nombre,
            "ensenanza_id": ens_id,
            "jerarquia": rama,
            "clave_itaca": "",
            "clave_xghc": clave_xghc,
            "curso_id_itaca": cid_it,
            "seleccionado": True,
            "origen": "xghc"
        })
    return cursos_insertar


def _construir_ocupaciones_desde_xghc(datos_xghc: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Construye la lista de ocupaciones/tareas de trabajo a partir de los datos parseados de un .xghc."""
    ocupaciones_insertar = []
    ens_map_ocup = {"3": "ESO", "4": "BAC", "5": "FP"}
    for t in datos_xghc.get("tareas", []):
        cod = t.get("nombre", "")
        if not cod:
            continue
        nom_comp = t.get("nombreCompleto", "") or cod
        clave_xghc = t.get("claveDeExportacion", "") or ""

        partes = [p for p in clave_xghc.split("#") if p]
        oid_it = partes[0] if len(partes) >= 1 else cod
        ens_id = partes[2] if len(partes) >= 3 else ""
        ens_nombre = ens_map_ocup.get(ens_id, ens_id)

        ocupaciones_insertar.append({
            "codigo": cod,
            "nombre": nom_comp,
            "nombre_completo": nom_comp,
            "ensenanza": ens_nombre,
            "ensenanza_id": ens_id,
            "clave_itaca": "",
            "clave_xghc": clave_xghc,
            "ocupacion_id_itaca": oid_it,
            "plantilla_json": t.get("plantilla", {}),
            "seleccionado": True,
            "origen": "xghc"
        })
    return ocupaciones_insertar


def _construir_aulas_desde_xghc(datos_xghc: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Construye la lista de aulas de trabajo a partir de los datos parseados de un .xghc."""
    aulas_insertar = []
    for a in datos_xghc.get("aulas", []):
        cod = a.get("nombre") or a.get("abreviatura", "")
        if not cod:
            continue
        nom = a.get("nombre", cod)
        abrev = a.get("abreviatura", nom)
        clave_xghc = a.get("claveDeExportacion", "") or ""
        partes = [p for p in clave_xghc.split("#") if p]
        aid_it = partes[1] if len(partes) >= 2 else ""

        aulas_insertar.append({
            "codigo": cod,
            "nombre": nom,
            "abreviatura": abrev,
            "clave_itaca": "",
            "clave_xghc": clave_xghc,
            "aula_id_itaca": aid_it,
            "dedicada": a.get("dedicada", True),
            "capacidad": 0,
            "observaciones": "",
            "plantilla_json": a.get("plantilla", {}),
            "seleccionado": True,
            "origen": "xghc"
        })
    return aulas_insertar


def _construir_materias_desde_xghc(datos_xghc: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Construye la lista de materias de trabajo a partir de los datos parseados de un .xghc."""
    cursos_map = {}
    for c in datos_xghc.get("cursos", []):
        cod_c = c.get("nombre", "")
        nom_c = c.get("nombreCompleto") or cod_c
        if cod_c and not es_curso_espurio(cod_c, nom_c, c.get("claveDeExportacion", "")):
            cursos_map[str(cod_c)] = nom_c

    materias_insertar = []
    for m in datos_xghc.get("materias", []):
        cod = m.get("nombre") or m.get("abreviatura", "")
        if not cod:
            continue
        nom = m.get("nombre", cod)
        abrev = m.get("abreviatura", nom)
        nom_comp = m.get("nombreCompleto", nom)
        dpto = m.get("departamento", "")
        clave_xghc = m.get("claveDeExportacion", "") or ""

        partes = [p for p in clave_xghc.split("#") if p]
        c_cod = partes[0] if len(partes) >= 1 else ""
        c_ens = partes[1] if len(partes) >= 2 else ""
        c_cid = partes[2] if len(partes) >= 3 else ""
        c_cnt_id = partes[3] if len(partes) >= 4 else ""

        materias_insertar.append({
            "codigo": cod,
            "nombre": nom,
            "abreviatura": abrev,
            "nombre_completo": nom_comp,
            "departamento": dpto,
            "curso_id": c_cid,
            "curso_codigo": c_cod,
            "curso_nombre": cursos_map.get(str(c_cid), ""),
            "ensenanza": c_ens,
            "contenido_id_itaca": c_cnt_id,
            "clave_itaca": "",
            "clave_xghc": clave_xghc,
            "seleccionado": True,
            "origen": "xghc"
        })
    return materias_insertar


def _construir_docentes_desde_xghc(datos_xghc: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Construye la lista de docentes de trabajo a partir de los datos parseados de un .xghc."""
    docentes_insertar = []
    for p in datos_xghc.get("profesores", []):
        cod = p.get("nombre") or p.get("abreviatura", "")
        if not cod:
            continue
        nom = p.get("nombreCompleto") or cod
        abrev = p.get("abreviatura", "")
        nom_comp = p.get("nombreCompleto", nom)
        dpto = p.get("departamento", "")
        clave_xghc = p.get("claveDeExportacion", "") or ""

        c_doc = ""
        c_tipo = "N"
        c_ens = ""
        c_doc_id = ""
        c_idiomas = ""
        if clave_xghc:
            partes = clave_xghc.split("#")
            if len(partes) >= 6:
                c_doc = partes[1]
                c_tipo = partes[2] if partes[2] != "null" else "N"
                c_ens = partes[3]
                c_doc_id = partes[4]
                c_idiomas = partes[5]

        docentes_insertar.append({
            "codigo": cod,
            "nombre": nom,
            "abreviatura": abrev,
            "nombre_completo": nom_comp,
            "departamento": dpto,
            "documento": c_doc or (cod if cod.isalnum() and len(cod) in (9, 10) else ""),
            "docente_id_itaca": c_doc_id,
            "tipo_doc": c_tipo,
            "tipo_docente": "D",
            "ensenanza": c_ens,
            "idiomas": c_idiomas,
            "clave_itaca": "",
            "clave_xghc": clave_xghc,
            "plantilla": p.get("plantilla", {}),
            "seleccionado": True,
            "origen": "xghc"
        })
    return docentes_insertar


def _construir_departamentos_desde_xghc(datos_xghc: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Construye la lista de departamentos de trabajo a partir de los datos parseados de un .xghc."""
    departamentos_map = {}
    for d in datos_xghc.get("departamentos", []):
        cod = (d.get("nombre") or "").strip()
        if not cod:
            continue
        nom_comp = (d.get("nombreCompleto") or cod).strip()
        departamentos_map[cod] = {
            "codigo": cod,
            "nombre": cod,
            "nombre_completo": nom_comp,
            "seleccionado": True,
            "origen": "xghc"
        }
    return list(departamentos_map.values())


def listar_departamentos_trabajo_enriquecidos() -> List[Dict[str, Any]]:
    """
    Devuelve los departamentos enriquecidos con el recuento y la lista de profesores
    que pertenecen a cada departamento.
    """
    dptos = listar_departamentos_trabajo()
    docentes = listar_docentes_trabajo(solo_seleccionados=False)
    profes_por_dpto: Dict[str, List[Dict[str, Any]]] = {}
    for d in docentes:
        dep = (d.get("departamento") or "").strip()
        if dep:
            profes_por_dpto.setdefault(dep, []).append({
                "codigo": d["codigo"],
                "abreviatura": d.get("abreviatura") or d["codigo"],
                "nombre_completo": d.get("nombre_completo") or d["codigo"],
            })

    resultado = []
    for dpto in dptos:
        cod = dpto["codigo"]
        profes = sorted(
            profes_por_dpto.get(cod, []),
            key=lambda x: (x["abreviatura"].lower(), x["codigo"].lower())
        )
        item = dict(dpto)
        item["num_profesores"] = len(profes)
        item["profesores"] = profes
        resultado.append(item)
    return resultado


def _construir_guardias_desde_xghc(datos_xghc: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Construye la lista de servicios de guardias a partir de los datos parseados de un .xghc."""
    guardias_insertar = []
    for g in datos_xghc.get("guardias", []):
        cod = (g.get("nombre") or "").strip()
        if not cod:
            continue
        guardias_insertar.append({
            "codigo": cod,
            "nombre": cod,
            "submarco": g.get("submarco", "A") or "A",
            "tipo_tarea": g.get("tipoDeTarea", "G") or "G",
            "en_recreos": bool(g.get("enRecreos", False)),
            "lectiva": bool(g.get("lectiva", False)),
            "cantidad_defecto": int(g.get("cantidadDefecto", 1) or 1),
            "por_tramo": g.get("porTramo") or {},
            "plantilla": g.get("plantilla") or {},
            "integrantes": g.get("integrantes") or [],
            "seleccionado": True,
            "origen": "xghc"
        })
    return guardias_insertar


def calcular_huecos_guardia(guardia: Dict[str, Any], sesiones_trabajo: Optional[List[Dict[str, Any]]] = None) -> int:
    """
    Calcula el número total de huecos semanales a cubrir para un servicio de guardia,
    teniendo en cuenta en_recreos (recreo vs lectivo), los tramos prohibidos en su plantilla,
    cantidad_defecto y excepciones por_tramo.
    """
    if sesiones_trabajo is None:
        sesiones_trabajo = listar_sesiones_trabajo(solo_seleccionados=True)
        if not sesiones_trabajo:
            sesiones_trabajo = listar_sesiones_trabajo(solo_seleccionados=False)

    submarco = guardia.get("submarco") or "A"
    target_tipo = "recreo" if guardia.get("en_recreos") else "lectivo"
    default_cant = int(guardia.get("cantidad_defecto", 1) or 1)
    por_tramo = guardia.get("por_tramo") or {}
    plantilla = guardia.get("plantilla") or {}
    prohibidos = {
        k for k, v in plantilla.items()
        if str(v or "").strip().lower() == "prohibido"
    }

    huecos = 0
    for s in sesiones_trabajo:
        if (s.get("submarco") or "A") != submarco:
            continue
        if (s.get("tipo") or "lectivo").lower() != target_tipo:
            continue
        dia = s.get("dia_num")
        idx = s.get("indice_xghc")
        key = f"{dia}_{idx}"
        if key in prohibidos:
            continue
        cant = int(por_tramo[key]) if key in por_tramo else default_cant
        if cant > 0:
            huecos += cant
    return huecos


def listar_guardias_trabajo_enriquecidas() -> List[Dict[str, Any]]:
    """
    Devuelve los servicios de guardias con los 3 indicadores clave:
    - num_profesores: número de docentes asignados
    - guardias_asignadas: suma de sesiones de guardia asignadas a sus integrantes
    - huecos_cubrir: número total de huecos semanales a cubrir
    Además enriquece cada integrante con su abreviatura y nombre completo.
    """
    guardias = listar_guardias_trabajo()
    sesiones = listar_sesiones_trabajo(solo_seleccionados=True)
    if not sesiones:
        sesiones = listar_sesiones_trabajo(solo_seleccionados=False)

    docentes = listar_docentes_trabajo(solo_seleccionados=False)
    docentes_map = {}
    for d in docentes:
        docentes_map[d["codigo"]] = {
            "abreviatura": d.get("abreviatura") or d["codigo"],
            "nombre_completo": d.get("nombre_completo") or d["codigo"],
            "departamento": d.get("departamento") or ""
        }

    resultado = []
    for g in guardias:
        integrantes_enriq = []
        total_asignadas = 0
        for integ in (g.get("integrantes") or []):
            prof_cod = integ.get("profesor", "")
            num_g = int(integ.get("numeroDeGuardias", 0) or 0)
            total_asignadas += num_g
            info_doc = docentes_map.get(prof_cod, {})
            integrantes_enriq.append({
                "profesor": prof_cod,
                "abreviatura": info_doc.get("abreviatura") or prof_cod,
                "nombre_completo": info_doc.get("nombre_completo") or prof_cod,
                "departamento": info_doc.get("departamento") or "",
                "numeroDeGuardias": num_g,
                "plantilla": integ.get("plantilla") or {}
            })

        integrantes_enriq.sort(key=lambda x: (x["abreviatura"].lower(), x["profesor"].lower()))
        huecos = calcular_huecos_guardia(g, sesiones)

        resultado.append({
            "codigo": g["codigo"],
            "nombre": g["nombre"],
            "submarco": g.get("submarco", "A"),
            "tipo_tarea": g.get("tipo_tarea", "G"),
            "en_recreos": bool(g.get("en_recreos")),
            "lectiva": bool(g.get("lectiva")),
            "cantidad_defecto": int(g.get("cantidad_defecto", 1) or 1),
            "num_profesores": len(integrantes_enriq),
            "guardias_asignadas": total_asignadas,
            "huecos_cubrir": huecos,
            "diferencia": total_asignadas - huecos,
            "integrantes": integrantes_enriq,
            "seleccionado": g.get("seleccionado", True),
            "origen": g.get("origen", "xghc")
        })
    return resultado


def agregar_integrante_guardia(codigo_guardia: str, profesor: str, numero_guardias: int = 1) -> Dict[str, Any]:
    """Añade un profesor como integrante de un servicio de guardia."""
    guardia = obtener_guardia_trabajo(codigo_guardia)
    if not guardia:
        raise ValueError(f"Servicio de guardia '{codigo_guardia}' no encontrado.")

    prof_cod = (profesor or "").strip()
    if not prof_cod:
        raise ValueError("Debes seleccionar un profesor.")

    try:
        num = int(numero_guardias)
    except (ValueError, TypeError):
        raise ValueError("El número de guardias debe ser un entero válido.")
    if num < 1:
        raise ValueError("El número de guardias debe ser al menos 1.")

    integrantes = list(guardia.get("integrantes") or [])
    for integ in integrantes:
        if integ.get("profesor") == prof_cod:
            raise ValueError(f"El profesor '{prof_cod}' ya está asignado a la guardia '{codigo_guardia}'.")

    integrantes.append({
        "profesor": prof_cod,
        "numeroDeGuardias": num,
        "plantilla": {}
    })
    actualizar_guardia_integrantes(codigo_guardia, integrantes)
    return next(g for g in listar_guardias_trabajo_enriquecidas() if g["codigo"] == codigo_guardia)


def actualizar_integrante_guardia(codigo_guardia: str, profesor: str, numero_guardias: int) -> Dict[str, Any]:
    """Actualiza el número de sesiones de guardia asignadas a un profesor en un servicio."""
    guardia = obtener_guardia_trabajo(codigo_guardia)
    if not guardia:
        raise ValueError(f"Servicio de guardia '{codigo_guardia}' no encontrado.")

    try:
        num = int(numero_guardias)
    except (ValueError, TypeError):
        raise ValueError("El número de guardias debe ser un entero válido.")
    if num < 1:
        raise ValueError("El número de guardias debe ser al menos 1.")

    integrantes = list(guardia.get("integrantes") or [])
    encontrado = False
    for integ in integrantes:
        if integ.get("profesor") == profesor:
            integ["numeroDeGuardias"] = num
            encontrado = True
            break

    if not encontrado:
        raise ValueError(f"El profesor '{profesor}' no está asignado a la guardia '{codigo_guardia}'.")

    actualizar_guardia_integrantes(codigo_guardia, integrantes)
    return next(g for g in listar_guardias_trabajo_enriquecidas() if g["codigo"] == codigo_guardia)


def eliminar_integrante_guardia(codigo_guardia: str, profesor: str) -> Dict[str, Any]:
    """Elimina un profesor de un servicio de guardia."""
    guardia = obtener_guardia_trabajo(codigo_guardia)
    if not guardia:
        raise ValueError(f"Servicio de guardia '{codigo_guardia}' no encontrado.")

    integrantes = list(guardia.get("integrantes") or [])
    nuevos = [i for i in integrantes if i.get("profesor") != profesor]
    if len(nuevos) == len(integrantes):
        raise ValueError(f"El profesor '{profesor}' no está asignado a la guardia '{codigo_guardia}'.")

    actualizar_guardia_integrantes(codigo_guardia, nuevos)
    return next(g for g in listar_guardias_trabajo_enriquecidas() if g["codigo"] == codigo_guardia)


def _construir_reuniones_desde_xghc(datos_xghc: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Construye la lista de reuniones a partir de los datos parseados de un .xghc."""
    reuniones_insertar = []
    for r in datos_xghc.get("reuniones", []):
        cod = (r.get("nombre") or "").strip()
        if not cod:
            continue
        reuniones_insertar.append({
            "codigo": cod,
            "nombre": cod,
            "submarco": r.get("submarco", "A") or "A",
            "numero_reuniones": int(r.get("numeroDeReuniones", 1) or 1),
            "doble_duracion": bool(r.get("dobleDuracion", False)),
            "tipo_tarea": r.get("tipoDeTarea", "") or "",
            "lectiva": bool(r.get("lectiva", False)),
            "plantilla": r.get("plantilla") or {},
            "integrantes": r.get("integrantes") or [],
            "seleccionado": True,
            "origen": "xghc"
        })
    return reuniones_insertar


def listar_reuniones_trabajo_enriquecidas() -> List[Dict[str, Any]]:
    """
    Devuelve las reuniones con el número de profesores, nombre de ocupación/tarea
    y el detalle de cada integrante enriquecido con abreviatura y nombre completo.
    """
    reuniones = listar_reuniones_trabajo()
    docentes = listar_docentes_trabajo(solo_seleccionados=False)
    docentes_map = {}
    for d in docentes:
        docentes_map[d["codigo"]] = {
            "abreviatura": d.get("abreviatura") or d["codigo"],
            "nombre_completo": d.get("nombre_completo") or d["codigo"],
            "departamento": d.get("departamento") or ""
        }

    ocupaciones = listar_ocupaciones_trabajo(solo_seleccionados=False)
    ocup_map = {}
    for o in ocupaciones:
        cod_oc = str(o.get("codigo") or "").strip()
        if cod_oc:
            ocup_map[cod_oc] = o.get("nombre_completo") or o.get("nombre") or cod_oc
    for o in ocupaciones:
        nom_oc = o.get("nombre_completo") or o.get("nombre") or o["codigo"]
        for key in (o.get("clave_xghc"), o.get("ocupacion_id_itaca"), o.get("clave_itaca")):
            k = str(key or "").strip()
            if k and k not in ocup_map:
                ocup_map[k] = nom_oc

    resultado = []
    for r in reuniones:
        integrantes_enriq = []
        for prof_cod in (r.get("integrantes") or []):
            info_doc = docentes_map.get(prof_cod, {})
            integrantes_enriq.append({
                "profesor": prof_cod,
                "abreviatura": info_doc.get("abreviatura") or prof_cod,
                "nombre_completo": info_doc.get("nombre_completo") or prof_cod,
                "departamento": info_doc.get("departamento") or ""
            })
        integrantes_enriq.sort(key=lambda x: (x["abreviatura"].lower(), x["profesor"].lower()))

        tipo_tarea = (r.get("tipo_tarea") or "").strip()
        plantilla = r.get("plantilla") or {}
        tramos_fijados = sum(1 for v in plantilla.values() if str(v).strip().lower() == "fijado")
        tramos_prohibidos = sum(1 for v in plantilla.values() if str(v).strip().lower() == "prohibido")

        resultado.append({
            "codigo": r["codigo"],
            "nombre": r["nombre"],
            "submarco": r.get("submarco", "A"),
            "numero_reuniones": int(r.get("numero_reuniones", 1) or 1),
            "doble_duracion": bool(r.get("doble_duracion")),
            "tipo_tarea": tipo_tarea,
            "ocupacion_nombre": ocup_map.get(tipo_tarea, tipo_tarea),
            "lectiva": bool(r.get("lectiva")),
            "tramos_fijados": tramos_fijados,
            "tramos_prohibidos": tramos_prohibidos,
            "num_profesores": len(integrantes_enriq),
            "integrantes": integrantes_enriq,
            "seleccionado": r.get("seleccionado", True),
            "origen": r.get("origen", "xghc")
        })
    return resultado


def agregar_integrante_reunion(codigo_reunion: str, profesor: str) -> Dict[str, Any]:
    """Añade un profesor a una reunión."""
    reunion = obtener_reunion_trabajo(codigo_reunion)
    if not reunion:
        raise ValueError(f"Reunión '{codigo_reunion}' no encontrada.")
    prof_cod = (profesor or "").strip()
    if not prof_cod:
        raise ValueError("Debes seleccionar un profesor.")
    integrantes = list(reunion.get("integrantes") or [])
    if prof_cod in integrantes:
        raise ValueError(f"El profesor '{prof_cod}' ya pertenece a la reunión '{codigo_reunion}'.")
    integrantes.append(prof_cod)
    actualizar_reunion_trabajo(codigo_reunion, integrantes=integrantes)
    return next(r for r in listar_reuniones_trabajo_enriquecidas() if r["codigo"] == codigo_reunion)


def eliminar_integrante_reunion(codigo_reunion: str, profesor: str) -> Dict[str, Any]:
    """Elimina un profesor de una reunión."""
    reunion = obtener_reunion_trabajo(codigo_reunion)
    if not reunion:
        raise ValueError(f"Reunión '{codigo_reunion}' no encontrada.")
    integrantes = list(reunion.get("integrantes") or [])
    nuevos = [p for p in integrantes if p != profesor]
    if len(nuevos) == len(integrantes):
        raise ValueError(f"El profesor '{profesor}' no pertenece a la reunión '{codigo_reunion}'.")
    actualizar_reunion_trabajo(codigo_reunion, integrantes=nuevos)
    return next(r for r in listar_reuniones_trabajo_enriquecidas() if r["codigo"] == codigo_reunion)


def _construir_conjuntos_aulas_desde_xghc(datos_xghc: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Construye la lista de conjuntos de aulas a partir de los datos parseados de un .xghc."""
    conjuntos_insertar = []
    for c in datos_xghc.get("conjuntos_aulas", []):
        cod = (c.get("nombre") or "").strip()
        if not cod:
            continue
        conjuntos_insertar.append({
            "codigo": cod,
            "nombre": cod,
            "tipo_tag": c.get("tipo_tag", "otroConjunto") or "otroConjunto",
            "sin_declarar": c.get("sinDeclarar", "") or "",
            "aulas": c.get("aulas") or [],
            "seleccionado": True,
            "origen": "xghc"
        })
    return conjuntos_insertar


def listar_conjuntos_aulas_trabajo_enriquecidos() -> List[Dict[str, Any]]:
    """
    Devuelve los conjuntos de aulas enriquecidos con el detalle de cada aula
    (nombre, abreviatura, capacidad, dedicada) y el recuento total.
    """
    conjuntos = listar_conjuntos_aulas_trabajo()
    aulas_db = listar_aulas_trabajo(solo_seleccionados=False)
    aulas_map = {a["codigo"]: a for a in aulas_db}

    resultado = []
    for c in conjuntos:
        aulas_det = []
        for a_cod in (c.get("aulas") or []):
            info = aulas_map.get(a_cod, {})
            aulas_det.append({
                "codigo": a_cod,
                "nombre": info.get("nombre") or a_cod,
                "abreviatura": info.get("abreviatura") or a_cod,
                "capacidad": info.get("capacidad", 0),
                "dedicada": bool(info.get("dedicada", True)),
            })
        aulas_det.sort(key=lambda x: x["codigo"].lower())
        resultado.append({
            "codigo": c["codigo"],
            "nombre": c["nombre"],
            "tipo_tag": c.get("tipo_tag", "otroConjunto"),
            "es_general": c.get("tipo_tag") == "general",
            "sin_declarar": c.get("sin_declarar", ""),
            "num_aulas": len(aulas_det),
            "aulas": [a["codigo"] for a in aulas_det],
            "aulas_detalle": aulas_det,
            "seleccionado": c.get("seleccionado", True),
            "origen": c.get("origen", "xghc"),
        })
    return resultado


def agregar_aula_a_conjunto(codigo_conjunto: str, aula_codigo: str) -> Dict[str, Any]:
    """Añade un aula a un conjunto de aulas."""
    conjunto = obtener_conjunto_aulas_trabajo(codigo_conjunto)
    if not conjunto:
        raise ValueError(f"Conjunto de aulas '{codigo_conjunto}' no encontrado.")
    a_cod = (aula_codigo or "").strip()
    if not a_cod:
        raise ValueError("Debes seleccionar un aula.")
    aulas = list(conjunto.get("aulas") or [])
    if a_cod in aulas:
        raise ValueError(f"El aula '{a_cod}' ya pertenece al conjunto '{codigo_conjunto}'.")
    aulas.append(a_cod)
    actualizar_conjunto_aulas_trabajo(codigo_conjunto, aulas=aulas)
    return next(c for c in listar_conjuntos_aulas_trabajo_enriquecidos() if c["codigo"] == codigo_conjunto)


def eliminar_aula_de_conjunto(codigo_conjunto: str, aula_codigo: str) -> Dict[str, Any]:
    """Elimina un aula de un conjunto de aulas."""
    conjunto = obtener_conjunto_aulas_trabajo(codigo_conjunto)
    if not conjunto:
        raise ValueError(f"Conjunto de aulas '{codigo_conjunto}' no encontrado.")
    aulas = list(conjunto.get("aulas") or [])
    nuevas = [a for a in aulas if a != aula_codigo]
    if len(nuevas) == len(aulas):
        raise ValueError(f"El aula '{aula_codigo}' no pertenece al conjunto '{codigo_conjunto}'.")
    actualizar_conjunto_aulas_trabajo(codigo_conjunto, aulas=nuevas)
    return next(c for c in listar_conjuntos_aulas_trabajo_enriquecidos() if c["codigo"] == codigo_conjunto)


def _construir_complementarias_desde_xghc(datos_xghc: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Construye la lista de actividades complementarias a partir de los datos parseados de un .xghc."""
    lista = []
    for c in datos_xghc.get("complementarias", []):
        tarea_cod = (c.get("tarea") or "").strip()
        prof_cod = (c.get("profesor") or "").strip()
        if not tarea_cod or not prof_cod:
            continue
        lista.append({
            "identificador": int(c.get("identificador", 0) or 0),
            "submarco": c.get("submarco", "A") or "A",
            "tarea": tarea_cod,
            "profesor": prof_cod,
            "lectiva": bool(c.get("lectiva", False)),
            "num_sesiones": float(c.get("numSesiones", 1.0) or 1.0),
            "max_diario": int(c.get("numMaximoDeSesiones", 1) or 1),
            "min_diario": int(c.get("numMinimoDeSesiones", 1) or 0),
            "discontinuos": bool(c.get("admitirBloquesDiscontinuos", True)),
            "plantilla": c.get("plantilla") or {},
            "seleccionado": True,
            "origen": "xghc"
        })
    return lista


def listar_complementarias_trabajo_enriquecidas() -> Dict[str, Any]:
    """
    Devuelve las actividades complementarias enriquecidas y preagrupadas en dos vistas:
    - por_ocupacion: cada ocupación con sus profesores asignados y total de sesiones
    - por_profesor: cada docente con sus ocupaciones asignadas y total de sesiones
    - items: lista plana completa
    """
    items_raw = listar_complementarias_trabajo()
    docentes = listar_docentes_trabajo(solo_seleccionados=False)
    docentes_map = {}
    for d in docentes:
        docentes_map[d["codigo"]] = {
            "codigo": d["codigo"],
            "abreviatura": d.get("abreviatura") or d["codigo"],
            "nombre_completo": d.get("nombre_completo") or d["codigo"],
            "departamento": d.get("departamento") or ""
        }

    ocupaciones = listar_ocupaciones_trabajo(solo_seleccionados=False)
    ocup_map = {}
    for o in ocupaciones:
        cod_oc = str(o.get("codigo") or "").strip()
        if cod_oc:
            ocup_map[cod_oc] = o.get("nombre_completo") or o.get("nombre") or cod_oc
    for o in ocupaciones:
        nom_oc = o.get("nombre_completo") or o.get("nombre") or o["codigo"]
        for key in (o.get("clave_xghc"), o.get("ocupacion_id_itaca"), o.get("clave_itaca")):
            k = str(key or "").strip()
            if k and k not in ocup_map:
                ocup_map[k] = nom_oc

    items_enriq = []
    grupos_ocup = {}
    grupos_prof = {}

    # Pre-poblar grupos_prof con todos los docentes y grupos_ocup con todas las ocupaciones
    for cod_d, info_d in docentes_map.items():
        grupos_prof[cod_d] = {
            "codigo": cod_d,
            "abreviatura": info_d["abreviatura"],
            "nombre_completo": info_d["nombre_completo"],
            "departamento": info_d["departamento"],
            "num_asignaciones": 0,
            "total_sesiones": 0.0,
            "items": []
        }

    for o in ocupaciones:
        cod_o = str(o.get("codigo") or "").strip()
        if cod_o:
            grupos_ocup[cod_o] = {
                "codigo": cod_o,
                "nombre": ocup_map.get(cod_o, cod_o),
                "profesores_distintos": set(),
                "num_profesores": 0,
                "num_asignaciones": 0,
                "total_sesiones": 0.0,
                "items": []
            }

    for c in items_raw:
        t_cod = c["tarea"]
        p_cod = c["profesor"]
        info_d = docentes_map.get(p_cod, {
            "codigo": p_cod,
            "abreviatura": p_cod,
            "nombre_completo": p_cod,
            "departamento": ""
        })
        oc_nom = ocup_map.get(t_cod, t_cod)
        ses = float(c.get("num_sesiones", 1.0) or 1.0)

        item = {
            "id": c["id"],
            "identificador": c.get("identificador", 0),
            "tarea": t_cod,
            "ocupacion_nombre": oc_nom,
            "profesor": p_cod,
            "profesor_abrev": info_d["abreviatura"],
            "profesor_nombre": info_d["nombre_completo"],
            "profesor_departamento": info_d["departamento"],
            "num_sesiones": ses,
            "max_diario": int(c.get("max_diario", 1) or 1),
            "min_diario": int(c.get("min_diario", 1) or 0),
            "discontinuos": bool(c.get("discontinuos", True)),
            "lectiva": bool(c.get("lectiva", False)),
            "origen": c.get("origen", "xghc")
        }
        items_enriq.append(item)

        if t_cod not in grupos_ocup:
            grupos_ocup[t_cod] = {
                "codigo": t_cod,
                "nombre": oc_nom,
                "profesores_distintos": set(),
                "num_profesores": 0,
                "num_asignaciones": 0,
                "total_sesiones": 0.0,
                "items": []
            }
        grupos_ocup[t_cod]["profesores_distintos"].add(p_cod)
        grupos_ocup[t_cod]["num_asignaciones"] += 1
        grupos_ocup[t_cod]["total_sesiones"] += ses
        grupos_ocup[t_cod]["items"].append(item)

        if p_cod not in grupos_prof:
            grupos_prof[p_cod] = {
                "codigo": p_cod,
                "abreviatura": info_d["abreviatura"],
                "nombre_completo": info_d["nombre_completo"],
                "departamento": info_d["departamento"],
                "num_asignaciones": 0,
                "total_sesiones": 0.0,
                "items": []
            }
        grupos_prof[p_cod]["num_asignaciones"] += 1
        grupos_prof[p_cod]["total_sesiones"] += ses
        grupos_prof[p_cod]["items"].append(item)

    por_ocupacion = []
    for g in grupos_ocup.values():
        g["num_profesores"] = len(g.pop("profesores_distintos"))
        g["total_sesiones"] = round(g["total_sesiones"], 2)
        g["items"].sort(key=lambda x: (x["profesor_abrev"].lower(), x["id"]))
        por_ocupacion.append(g)
    por_ocupacion.sort(key=lambda x: (0 if x["num_asignaciones"] > 0 else 1, x["nombre"].lower(), x["codigo"].lower()))

    por_profesor = []
    for g in grupos_prof.values():
        g["total_sesiones"] = round(g["total_sesiones"], 2)
        g["items"].sort(key=lambda x: (x["ocupacion_nombre"].lower(), x["id"]))
        por_profesor.append(g)
    por_profesor.sort(key=lambda x: (x["abreviatura"].lower(), x["codigo"].lower()))

    return {
        "total": len(items_enriq),
        "items": items_enriq,
        "por_ocupacion": por_ocupacion,
        "por_profesor": por_profesor,
    }


def _construir_sesiones_lectivas_desde_xghc(datos_xghc: Dict[str, Any]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Construye las listas de sesiones lectivas y bloques simultáneos a partir de un .xghc."""
    simultaneas_raw = datos_xghc.get("simultaneas", [])
    sid_a_bloque: Dict[str, str] = {}
    simultaneas_out = []
    for b in simultaneas_raw:
        bid = str(b.get("id") or "").strip()
        if not bid:
            continue
        sids = [str(x).strip() for x in (b.get("sesiones") or []) if str(x).strip()]
        for xid in sids:
            sid_a_bloque[xid] = bid
        simultaneas_out.append({
            "id": bid,
            "submarco": b.get("submarco", "A") or "A",
            "sesiones": sids,
            "plantilla": b.get("plantilla") or {},
        })

    sesiones_out = []
    for s in datos_xghc.get("sesiones", []):
        xid = str(s.get("id") or "").strip()
        bloque = str(s.get("sesionesSimultaneas") or "").strip() or sid_a_bloque.get(xid, "")
        sesiones_out.append({
            "xghc_id": xid,
            "materia": s.get("materia", ""),
            "grupo": s.get("grupo", ""),
            "profesor": s.get("profesor", "") or "",
            "duracion_semanal": float(s.get("duracionSemanal", 1.0) or 1.0),
            "distribucion_tipo": s.get("distribucionTipo", "fija") or "fija",
            "distribucion_patrones": s.get("distribucionPatrones") or [[max(1, int(round(float(s.get("duracionSemanal", 1.0) or 1.0))))]],
            "aulas": s.get("aulas") or [],
            "otras_aulas": s.get("otrasAulas") or [],
            "conjuntos_aulas": s.get("conjuntosAlternativos") or ["general"],
            "tarea": s.get("tarea", "LEC") or "LEC",
            "grupo_materia": s.get("grupoMateria", "") or "",
            "grupo_materia_tipo": s.get("grupoMateriaTipo", "N") or "N",
            "departamento": s.get("departamento", "") or "",
            "otros_grupos": s.get("otrosGrupos") or [],
            "otros_profesores": s.get("otrosProfesores") or [],
            "otras_materias_grupos": s.get("otrasMateriasGrupos") or [],
            "bloque_simultaneo": bloque,
            "consecutivas": s.get("consecutivas", "") or "",
            "no_consecutivas": s.get("noConsecutivas") or [],
            "en_distinto_dia": s.get("enDistintoDia") or {},
            "opciones": s.get("opciones") or dict(DEFAULT_OPCIONES_SESION),
            "plantilla": s.get("plantilla") or {},
            "seleccionado": True,
            "origen": "xghc",
        })
    return sesiones_out, simultaneas_out


def formatear_distribucion_tmp(patrones: List[List[int]]) -> str:
    """Convierte patrones como [[1,1,1]] -> '111' o [[2,2,1],[2,1,1,1]] -> '221 / 2111'."""
    if not patrones:
        return "1"
    partes = []
    for p in patrones:
        nums = [int(x) for x in p if int(x) > 0]
        if not nums:
            continue
        if any(x >= 10 for x in nums):
            partes.append("+".join(str(x) for x in nums))
        else:
            partes.append("".join(str(x) for x in nums))
    return " / ".join(partes) if partes else "1"


def parsear_distribucion_tmp(tmp_str: str) -> Tuple[str, List[List[int]], float]:
    """
    Parsea una cadena Tmp estilo Peñalara ('111', '21', '2+1', '221 / 2111')
    y devuelve (distribucion_tipo, patrones, duracion_semanal).
    """
    raw = (tmp_str or "").strip()
    if not raw:
        raise ValueError("La temporalización (Tmp) no puede estar vacía.")

    alternativas = [alt.strip() for alt in raw.split("/") if alt.strip()]
    if not alternativas:
        raise ValueError("Formato de temporalización no válido.")

    patrones: List[List[int]] = []
    for alt in alternativas:
        if "+" in alt or "," in alt or " " in alt:
            tokens = [t.strip() for t in re.split(r"[+,\s]+", alt) if t.strip()]
            try:
                nums = [int(t) for t in tokens]
            except ValueError:
                raise ValueError(f"Temporalización '{alt}' contiene valores no numéricos.")
        else:
            if not alt.isdigit():
                raise ValueError(f"Temporalización '{alt}' debe contener solo dígitos (ej. 111, 21) o valores separados por '+'.")
            nums = [int(ch) for ch in alt]
        if not nums or any(n <= 0 for n in nums):
            raise ValueError(f"Cada bloque de sesión en '{alt}' debe ser mayor que 0.")
        patrones.append(nums)

    suma_base = sum(patrones[0])
    for p in patrones[1:]:
        if sum(p) != suma_base:
            raise ValueError("Todas las alternativas de temporalización deben sumar el mismo total semanal de sesiones.")

    tipo = "personalizada" if len(patrones) > 1 else "fija"
    return tipo, patrones, float(suma_base)


def _construir_mapas_sesiones_lectivas() -> Dict[str, Any]:
    grupos = listar_grupos_trabajo(solo_seleccionados=False)
    docentes = listar_docentes_trabajo(solo_seleccionados=False)
    materias = listar_materias_trabajo(solo_seleccionados=False)
    ocupaciones = listar_ocupaciones_trabajo(solo_seleccionados=False)
    aulas = listar_aulas_trabajo(solo_seleccionados=False)
    conjuntos = listar_conjuntos_aulas_trabajo(solo_seleccionados=False)
    departamentos = listar_departamentos_trabajo(solo_seleccionados=False)

    grp_map = {g["codigo"]: g for g in grupos}
    prof_map = {
        d["codigo"]: {
            "codigo": d["codigo"],
            "abreviatura": d.get("abreviatura") or d["codigo"],
            "nombre_completo": d.get("nombre_completo") or d["codigo"],
            "departamento": d.get("departamento") or "",
        }
        for d in docentes
    }
    mat_map = {}
    for m in materias:
        mat_map[m["codigo"]] = {
            "codigo": m["codigo"],
            "nombre": m.get("nombre_completo") or m.get("nombre") or m["codigo"],
            "abreviatura": m.get("abreviatura") or m["codigo"],
            "departamento": m.get("departamento") or "",
        }
    tarea_map = {}
    for o in ocupaciones:
        cod_o = str(o.get("codigo") or "").strip()
        if cod_o:
            tarea_map[cod_o] = o.get("nombre_completo") or o.get("nombre") or cod_o
    if "LEC" not in tarea_map:
        tarea_map["LEC"] = "LECTIVAS AUTORIZADAS"

    return {
        "grupos": grupos,
        "docentes": docentes,
        "materias": materias,
        "ocupaciones": ocupaciones,
        "aulas": aulas,
        "conjuntos": conjuntos,
        "departamentos": departamentos,
        "grp_map": grp_map,
        "prof_map": prof_map,
        "mat_map": mat_map,
        "tarea_map": tarea_map,
    }


def _enriquecer_sesion_lectiva(s: Dict[str, Any], mapas: Dict[str, Any]) -> Dict[str, Any]:
    mat_info = mapas["mat_map"].get(s["materia"], {
        "codigo": s["materia"],
        "nombre": s["materia"],
        "abreviatura": s["materia"],
        "departamento": s.get("departamento") or "",
    })
    prof_info = mapas["prof_map"].get(s["profesor"], {
        "codigo": s["profesor"],
        "abreviatura": s["profesor"] or "—",
        "nombre_completo": s["profesor"] or "Sin asignar",
        "departamento": "",
    })
    otros_profs_det = []
    for p_cod in (s.get("otros_profesores") or []):
        pi = mapas["prof_map"].get(p_cod, {
            "codigo": p_cod,
            "abreviatura": p_cod,
            "nombre_completo": p_cod,
            "departamento": "",
        })
        otros_profs_det.append(pi)

    otras_mg_det = []
    for mg in (s.get("otras_materias_grupos") or []):
        mc = mg.get("materia", "")
        gc = mg.get("grupo", "")
        mi = mapas["mat_map"].get(mc, {"nombre": mc, "abreviatura": mc})
        otras_mg_det.append({
            "materia": mc,
            "materia_nombre": mi.get("nombre") or mc,
            "materia_abrev": mi.get("abreviatura") or mi.get("nombre") or mc,
            "grupo": gc,
            "claveX": mg.get("claveX", ""),
        })

    opciones = s.get("opciones") or {}
    en_dias_seg = opciones.get("permitirImpartanEnDiasSeguidos", "prohibido")

    return {
        **s,
        "materia_nombre": mat_info["nombre"],
        "materia_abrev": mat_info["abreviatura"],
        "profesor_abrev": prof_info["abreviatura"],
        "profesor_nombre": prof_info["nombre_completo"],
        "tmp_str": formatear_distribucion_tmp(s.get("distribucion_patrones") or [[1]]),
        "tarea_nombre": mapas["tarea_map"].get(s.get("tarea") or "LEC", s.get("tarea") or "LEC"),
        "otros_profesores_detalles": otros_profs_det,
        "otras_materias_grupos_detalles": otras_mg_det,
        "en_dias_seguidos": en_dias_seg,
        "plantilla_restringida": len(s.get("plantilla") or {}),
    }


def _grupos_de_sesion(s: Dict[str, Any]) -> set:
    grupos = set()
    if s.get("grupo"):
        grupos.add(s["grupo"])
    for og in (s.get("otros_grupos") or []):
        if og:
            grupos.add(og)
    for mg in (s.get("otras_materias_grupos") or []):
        g_mg = mg.get("grupo")
        if g_mg:
            grupos.add(g_mg)
    return grupos


def _profesores_de_sesion(s: Dict[str, Any]) -> set:
    profs = set()
    if s.get("profesor"):
        profs.add(s["profesor"])
    for op in (s.get("otros_profesores") or []):
        if op:
            profs.add(op)
    return profs


def _calcular_horas_grupo(sesiones_grupo: List[Dict[str, Any]]) -> float:
    bloques_vistos = set()
    total = 0.0
    for s in sesiones_grupo:
        dur = float(s.get("duracion_semanal") or 0.0)
        bid = str(s.get("bloque_simultaneo") or "").strip()
        if bid:
            if bid not in bloques_vistos:
                bloques_vistos.add(bid)
                total += dur
        else:
            total += dur
    return round(total, 2)


def obtener_resumen_sesiones_lectivas() -> Dict[str, Any]:
    """
    Devuelve los resúmenes por grupo y por profesor para la consulta de Sesiones Lectivas,
    junto con los catálogos necesarios para la edición inline.
    """
    inicializar_fuentes_si_no_existen()
    sesiones = listar_sesiones_lectivas_trabajo(solo_seleccionados=False)
    mapas = _construir_mapas_sesiones_lectivas()
    complementarias = listar_complementarias_trabajo(solo_seleccionados=False)
    reuniones = listar_reuniones_trabajo(solo_seleccionados=False)
    guardias = listar_guardias_trabajo(solo_seleccionados=False)

    ses_por_grupo: Dict[str, List[Dict[str, Any]]] = {g["codigo"]: [] for g in mapas["grupos"]}
    ses_por_prof: Dict[str, List[Dict[str, Any]]] = {d["codigo"]: [] for d in mapas["docentes"]}

    for s in sesiones:
        for g_cod in _grupos_de_sesion(s):
            ses_por_grupo.setdefault(g_cod, []).append(s)
        for p_cod in _profesores_de_sesion(s):
            ses_por_prof.setdefault(p_cod, []).append(s)

    por_grupo = []
    for g_cod, g_ses in ses_por_grupo.items():
        g_info = mapas["grp_map"].get(g_cod, {})
        por_grupo.append({
            "codigo": g_cod,
            "nombre": g_info.get("nombre") or g_cod,
            "curso_nombre": g_info.get("curso_nombre") or "",
            "aula_codigo": g_info.get("aula_codigo") or "",
            "tutor_nombre": g_info.get("tutor_nombre") or "",
            "num_sesiones": len(g_ses),
            "horas_clase": _calcular_horas_grupo(g_ses),
        })
    por_grupo.sort(key=lambda x: x["codigo"].lower())

    comp_horas_prof: Dict[str, float] = {}
    for c in complementarias:
        p = c.get("profesor") or ""
        if p:
            comp_horas_prof[p] = comp_horas_prof.get(p, 0.0) + float(c.get("num_sesiones") or 0.0)

    reun_horas_prof: Dict[str, int] = {}
    for r in reuniones:
        nr = int(r.get("numero_reuniones") or 1)
        for p in (r.get("integrantes") or []):
            reun_horas_prof[p] = reun_horas_prof.get(p, 0) + nr

    guard_prof: Dict[str, int] = {}
    for g in guardias:
        for i in (g.get("integrantes") or []):
            p = i.get("profesor") or ""
            if p:
                guard_prof[p] = guard_prof.get(p, 0) + int(i.get("numeroDeGuardias") or 0)

    por_profesor = []
    for p_cod, p_ses in ses_por_prof.items():
        p_info = mapas["prof_map"].get(p_cod, {})
        h_clase = round(sum(float(s.get("duracion_semanal") or 0.0) for s in p_ses), 2)
        h_otras = round(comp_horas_prof.get(p_cod, 0.0) + reun_horas_prof.get(p_cod, 0), 2)
        n_guard = guard_prof.get(p_cod, 0)
        por_profesor.append({
            "codigo": p_cod,
            "abreviatura": p_info.get("abreviatura") or p_cod,
            "nombre_completo": p_info.get("nombre_completo") or p_cod,
            "departamento": p_info.get("departamento") or "",
            "num_sesiones": len(p_ses),
            "horas_clase": h_clase,
            "otras_actividades": h_otras,
            "guardias": n_guard,
        })
    por_profesor.sort(key=lambda x: (x["abreviatura"].lower(), x["codigo"].lower()))

    return {
        "total": len(sesiones),
        "por_grupo": por_grupo,
        "por_profesor": por_profesor,
        "catalogos": {
            "grupos": [{"codigo": g["codigo"], "nombre": g.get("nombre") or g["codigo"], "aula_codigo": g.get("aula_codigo") or ""} for g in mapas["grupos"]],
            "docentes": [
                {"codigo": d["codigo"], "abreviatura": d.get("abreviatura") or d["codigo"], "nombre_completo": d.get("nombre_completo") or d["codigo"], "departamento": d.get("departamento") or ""}
                for d in mapas["docentes"]
            ],
            "materias": [
                {"codigo": m["codigo"], "nombre": m.get("nombre_completo") or m.get("nombre") or m["codigo"], "abreviatura": m.get("abreviatura") or m["codigo"], "departamento": m.get("departamento") or ""}
                for m in mapas["materias"]
            ],
            "aulas": [{"codigo": a["codigo"], "nombre": a.get("nombre") or a["codigo"]} for a in mapas["aulas"]],
            "conjuntos_aulas": [{"codigo": c["codigo"], "nombre": c.get("nombre") or c["codigo"]} for c in mapas["conjuntos"]],
            "departamentos": [{"codigo": d["codigo"], "nombre": d.get("nombre") or d["codigo"]} for d in mapas["departamentos"]],
            "tareas": [{"codigo": k, "nombre": v} for k, v in sorted(mapas["tarea_map"].items())],
        },
    }


def listar_sesiones_lectivas_por_filtro(modo: str, codigo: str) -> Dict[str, Any]:
    """
    Devuelve las sesiones lectivas filtradas por Grupo de Alumnos ('por_grupo') o por Profesor ('por_profesor').
    En modo 'por_grupo', incluye las sesiones del grupo y las sesiones hermanas de sus bloques simultáneos,
    ordenadas y agrupadas por bloque simultáneo con metadatos visuales.
    """
    inicializar_fuentes_si_no_existen()
    resumen_global = obtener_resumen_sesiones_lectivas()
    sesiones = listar_sesiones_lectivas_trabajo(solo_seleccionados=False)
    simultaneas = listar_simultaneas_trabajo()
    mapas = _construir_mapas_sesiones_lectivas()

    bloque_orden_sids: Dict[str, List[str]] = {b["id"]: (b.get("sesiones") or []) for b in simultaneas}
    ses_por_xid: Dict[str, Dict[str, Any]] = {str(s["xghc_id"]): s for s in sesiones if s.get("xghc_id")}

    modo_norm = (modo or "por_grupo").strip().lower()
    cod = (codigo or "").strip()

    if modo_norm == "por_profesor":
        ses_prof = [s for s in sesiones if cod in _profesores_de_sesion(s)]
        enriquecidas = []
        for s in ses_prof:
            e = _enriquecer_sesion_lectiva(s, mapas)
            e["es_co_docencia_profesor"] = (s.get("profesor") != cod and cod in (s.get("otros_profesores") or []))
            e["pertenece_al_filtro"] = True
            e["bloque_info"] = None
            enriquecidas.append(e)
        enriquecidas.sort(key=lambda x: (x["materia_nombre"].lower(), x["grupo"].lower(), x["id"]))

        info_p = next((p for p in resumen_global["por_profesor"] if p["codigo"] == cod), None) or {
            "codigo": cod, "abreviatura": cod, "nombre_completo": cod, "departamento": "",
            "horas_clase": round(sum(float(s.get("duracion_semanal") or 0.0) for s in ses_prof), 2),
            "otras_actividades": 0.0, "guardias": 0, "num_sesiones": len(ses_prof)
        }
        return {
            "modo": "por_profesor",
            "codigo": cod,
            "resumen": info_p,
            "sesiones": enriquecidas,
        }

    # Modo 'por_grupo'
    ses_directas = [s for s in sesiones if cod in _grupos_de_sesion(s)]
    bloques_tocados = {str(s.get("bloque_simultaneo") or "").strip() for s in ses_directas if str(s.get("bloque_simultaneo") or "").strip()}

    ids_incluidos = set()
    items_ordenados = []

    # Primero agrupar cada sesión directa: si pertenece a un bloque simultáneo, expandir todo el bloque junto
    bloques_emitidos = set()
    # Orden inicial por nombre de materia + id
    ses_directas_ord = sorted(
        ses_directas,
        key=lambda x: (
            (mapas["mat_map"].get(x["materia"], {}).get("nombre") or x["materia"]).lower(),
            int(x["xghc_id"]) if str(x.get("xghc_id", "")).isdigit() else x["id"],
        )
    )

    for s in ses_directas_ord:
        if s["id"] in ids_incluidos:
            continue
        bid = str(s.get("bloque_simultaneo") or "").strip()
        if bid and bid in bloques_tocados:
            if bid in bloques_emitidos:
                continue
            bloques_emitidos.add(bid)
            # Reunir todas las sesiones del bloque en su orden definido
            orden_xids = bloque_orden_sids.get(bid, [])
            bloque_ses = []
            vistos_b = set()
            for xid in orden_xids:
                sb = ses_por_xid.get(str(xid))
                if sb and sb["id"] not in vistos_b:
                    bloque_ses.append(sb)
                    vistos_b.add(sb["id"])
            # Añadir cualquier otra sesión que apunte a este bloque
            for sb in sesiones:
                if str(sb.get("bloque_simultaneo") or "").strip() == bid and sb["id"] not in vistos_b:
                    bloque_ses.append(sb)
                    vistos_b.add(sb["id"])

            total_b = len(bloque_ses)
            for idx_b, sb in enumerate(bloque_ses):
                e = _enriquecer_sesion_lectiva(sb, mapas)
                e["pertenece_al_filtro"] = (cod in _grupos_de_sesion(sb))
                e["es_otro_grupo_sesion"] = (sb.get("grupo") != cod and cod in (sb.get("otros_grupos") or []))
                e["es_otra_materia_sesion"] = (sb.get("grupo") != cod and any(mg.get("grupo") == cod for mg in (sb.get("otras_materias_grupos") or [])))
                e["bloque_info"] = {
                    "id": bid,
                    "total_en_bloque": total_b,
                    "pos_en_bloque": idx_b,
                    "es_inicio_bloque": idx_b == 0,
                    "es_fin_bloque": idx_b == total_b - 1,
                }
                items_ordenados.append(e)
                ids_incluidos.add(sb["id"])
        else:
            e = _enriquecer_sesion_lectiva(s, mapas)
            e["pertenece_al_filtro"] = True
            e["es_otro_grupo_sesion"] = (s.get("grupo") != cod and cod in (s.get("otros_grupos") or []))
            e["es_otra_materia_sesion"] = (s.get("grupo") != cod and any(mg.get("grupo") == cod for mg in (s.get("otras_materias_grupos") or [])))
            e["bloque_info"] = None
            items_ordenados.append(e)
            ids_incluidos.add(s["id"])

    info_g = next((g for g in resumen_global["por_grupo"] if g["codigo"] == cod), None) or {
        "codigo": cod, "nombre": cod, "curso_nombre": "", "aula_codigo": "", "tutor_nombre": "",
        "horas_clase": _calcular_horas_grupo(ses_directas), "num_sesiones": len(ses_directas),
    }

    return {
        "modo": "por_grupo",
        "codigo": cod,
        "resumen": info_g,
        "sesiones": items_ordenados,
    }


def agregar_simultanea_a_sesion(sesion_id: int, payload: Dict[str, Any]) -> Dict[str, Any]:
    """
    Situación 1: Simultánea en otra aula.
    Vincula una sesión existente ('sesion_existente_id') o crea una nueva sesión simultánea
    y la une en el bloque simultáneo de sesion_id.
    """
    s_origen = obtener_sesion_lectiva_trabajo(sesion_id)
    if not s_origen:
        raise ValueError("Sesión origen no encontrada.")

    existente_id = payload.get("sesion_existente_id")
    if existente_id is not None and str(existente_id).strip() != "":
        bloque_id = vincular_sesiones_simultaneas_db(sesion_id, int(existente_id))
        return {"status": "ok", "bloque_id": bloque_id, "sesion_id": int(existente_id)}

    materia = (payload.get("materia") or s_origen["materia"] or "").strip()
    grupo = (payload.get("grupo") or s_origen["grupo"] or "").strip()
    profesor = (payload.get("profesor") or "").strip()
    aulas = payload.get("aulas")
    if isinstance(aulas, str):
        aulas = [aulas] if aulas.strip() else []
    elif aulas is None:
        aula_single = (payload.get("aula") or "").strip()
        aulas = [aula_single] if aula_single else []
    conjuntos = payload.get("conjuntos_aulas") or s_origen.get("conjuntos_aulas") or ["general"]
    tmp_str = (payload.get("tmp") or "").strip()
    if tmp_str:
        dist_tipo, dist_patrones, dur = parsear_distribucion_tmp(tmp_str)
    else:
        dist_tipo = s_origen.get("distribucion_tipo", "fija")
        dist_patrones = s_origen.get("distribucion_patrones") or [[1]]
        dur = float(s_origen.get("duracion_semanal") or 1.0)
    depto = (payload.get("departamento") or s_origen.get("departamento") or "").strip()

    nueva = crear_sesion_lectiva_trabajo(
        materia=materia,
        grupo=grupo,
        profesor=profesor,
        duracion_semanal=dur,
        distribucion_tipo=dist_tipo,
        distribucion_patrones=dist_patrones,
        aulas=aulas,
        conjuntos_aulas=conjuntos,
        tarea=s_origen.get("tarea", "LEC"),
        departamento=depto,
    )
    bloque_id = vincular_sesiones_simultaneas_db(sesion_id, nueva["id"])
    return {"status": "ok", "bloque_id": bloque_id, "sesion": nueva}


def agregar_otro_grupo_a_sesion(sesion_id: int, grupo_codigo: str) -> Dict[str, Any]:
    """Situación 2: Otro grupo en el aula (<otrosGrupos>)."""
    s = obtener_sesion_lectiva_trabajo(sesion_id)
    if not s:
        raise ValueError("Sesión no encontrada.")
    g_cod = (grupo_codigo or "").strip()
    if not g_cod:
        raise ValueError("Debes seleccionar un grupo.")
    if g_cod == s["grupo"]:
        raise ValueError(f"El grupo '{g_cod}' ya es el grupo principal de la sesión.")
    otros = list(s.get("otros_grupos") or [])
    if g_cod in otros:
        raise ValueError(f"El grupo '{g_cod}' ya está añadido en esta sesión.")
    otros.append(g_cod)
    actualizada = actualizar_sesion_lectiva_trabajo(sesion_id, {"otros_grupos": otros})
    return {"status": "ok", "sesion": actualizada}


def eliminar_otro_grupo_de_sesion(sesion_id: int, grupo_codigo: str) -> Dict[str, Any]:
    """Elimina un grupo de <otrosGrupos>."""
    s = obtener_sesion_lectiva_trabajo(sesion_id)
    if not s:
        raise ValueError("Sesión no encontrada.")
    g_cod = (grupo_codigo or "").strip()
    otros = [g for g in (s.get("otros_grupos") or []) if g != g_cod]
    actualizada = actualizar_sesion_lectiva_trabajo(sesion_id, {"otros_grupos": otros})
    return {"status": "ok", "sesion": actualizada}


def agregar_otro_profesor_a_sesion(sesion_id: int, profesor_codigo: str) -> Dict[str, Any]:
    """Situación 3: Otro profesor en el aula (<otrosProfesores>)."""
    s = obtener_sesion_lectiva_trabajo(sesion_id)
    if not s:
        raise ValueError("Sesión no encontrada.")
    p_cod = (profesor_codigo or "").strip()
    if not p_cod:
        raise ValueError("Debes seleccionar un profesor.")
    if p_cod == s["profesor"]:
        raise ValueError("Ese profesor ya es el titular de la sesión.")
    otros = list(s.get("otros_profesores") or [])
    if p_cod in otros:
        raise ValueError("Ese profesor ya está asignado como co-docente en esta sesión.")
    otros.append(p_cod)
    actualizada = actualizar_sesion_lectiva_trabajo(sesion_id, {"otros_profesores": otros})
    return {"status": "ok", "sesion": actualizada}


def reemplazar_otro_profesor_en_sesion(
    sesion_id: int,
    profesor_actual: str,
    nuevo_profesor: str
) -> Dict[str, Any]:
    """Reemplaza un co-docente de <otrosProfesores> manteniendo su posición."""
    s = obtener_sesion_lectiva_trabajo(sesion_id)
    if not s:
        raise ValueError("Sesión no encontrada.")
    p_old = (profesor_actual or "").strip()
    p_new = (nuevo_profesor or "").strip()
    if not p_new:
        raise ValueError("Debes seleccionar un profesor.")
    if p_new == s["profesor"]:
        raise ValueError("Ese profesor ya es el titular de la sesión.")
    otros = list(s.get("otros_profesores") or [])
    if p_old not in otros:
        raise ValueError("El co-docente original no figura en la sesión.")
    if p_new == p_old:
        return {"status": "ok", "sesion": s}
    if p_new in otros:
        raise ValueError("Ese profesor ya está asignado como co-docente en esta sesión.")
    idx = otros.index(p_old)
    otros[idx] = p_new
    actualizada = actualizar_sesion_lectiva_trabajo(sesion_id, {"otros_profesores": otros})
    return {"status": "ok", "sesion": actualizada}


def eliminar_otro_profesor_de_sesion(sesion_id: int, profesor_codigo: str) -> Dict[str, Any]:
    """Elimina un profesor de <otrosProfesores>."""
    s = obtener_sesion_lectiva_trabajo(sesion_id)
    if not s:
        raise ValueError("Sesión no encontrada.")
    p_cod = (profesor_codigo or "").strip()
    otros = [p for p in (s.get("otros_profesores") or []) if p != p_cod]
    actualizada = actualizar_sesion_lectiva_trabajo(sesion_id, {"otros_profesores": otros})
    return {"status": "ok", "sesion": actualizada}


def agregar_otra_aula_a_sesion(sesion_id: int, aula_codigo: str, origen_aula: str = "1") -> Dict[str, Any]:
    """Situación 4: Otra aula al profesor (<otrasAulas>)."""
    s = obtener_sesion_lectiva_trabajo(sesion_id)
    if not s:
        raise ValueError("Sesión no encontrada.")
    a_cod = (aula_codigo or "").strip()
    if not a_cod:
        raise ValueError("Debes seleccionar un aula.")
    if a_cod in (s.get("aulas") or []):
        raise ValueError(f"El aula '{a_cod}' ya es el aula principal de la sesión.")
    otras = list(s.get("otras_aulas") or [])
    if any((oa.get("aula") if isinstance(oa, dict) else oa) == a_cod for oa in otras):
        raise ValueError(f"El aula '{a_cod}' ya figura como otra aula en esta sesión.")
    otras.append({"aula": a_cod, "origen_aula": str(origen_aula or "1")})
    actualizada = actualizar_sesion_lectiva_trabajo(sesion_id, {"otras_aulas": otras})
    return {"status": "ok", "sesion": actualizada}


def eliminar_otra_aula_de_sesion(sesion_id: int, aula_codigo: str) -> Dict[str, Any]:
    """Elimina un aula de <otrasAulas>."""
    s = obtener_sesion_lectiva_trabajo(sesion_id)
    if not s:
        raise ValueError("Sesión no encontrada.")
    a_cod = (aula_codigo or "").strip()
    otras = [
        oa for oa in (s.get("otras_aulas") or [])
        if (oa.get("aula") if isinstance(oa, dict) else oa) != a_cod
    ]
    actualizada = actualizar_sesion_lectiva_trabajo(sesion_id, {"otras_aulas": otras})
    return {"status": "ok", "sesion": actualizada}


def agregar_otra_materia_a_sesion(sesion_id: int, materia_codigo: str, grupo_codigo: str) -> Dict[str, Any]:
    """Situación 5: Otra materia en el aula (<otrasMateriasGrupos>)."""
    s = obtener_sesion_lectiva_trabajo(sesion_id)
    if not s:
        raise ValueError("Sesión no encontrada.")
    m_cod = (materia_codigo or "").strip()
    g_cod = (grupo_codigo or "").strip()
    if not m_cod or not g_cod:
        raise ValueError("Debes indicar materia y grupo.")
    otras = list(s.get("otras_materias_grupos") or [])
    if any(mg.get("materia") == m_cod and mg.get("grupo") == g_cod for mg in otras):
        raise ValueError(f"La combinación {m_cod} / {g_cod} ya está añadida en esta sesión.")
    otras.append({"materia": m_cod, "grupo": g_cod, "claveX": ""})
    actualizada = actualizar_sesion_lectiva_trabajo(sesion_id, {"otras_materias_grupos": otras})
    return {"status": "ok", "sesion": actualizada}


def eliminar_otra_materia_de_sesion(sesion_id: int, materia_codigo: str, grupo_codigo: str) -> Dict[str, Any]:
    """Elimina un par materia-grupo de <otrasMateriasGrupos>."""
    s = obtener_sesion_lectiva_trabajo(sesion_id)
    if not s:
        raise ValueError("Sesión no encontrada.")
    m_cod = (materia_codigo or "").strip()
    g_cod = (grupo_codigo or "").strip()
    otras = [
        mg for mg in (s.get("otras_materias_grupos") or [])
        if not (mg.get("materia") == m_cod and mg.get("grupo") == g_cod)
    ]
    actualizada = actualizar_sesion_lectiva_trabajo(sesion_id, {"otras_materias_grupos": otras})
    return {"status": "ok", "sesion": actualizada}


def obtener_plantilla_sesion_lectiva_para_visor(sesion_id: int) -> Dict[str, Any]:
    """
    Genera la matriz semanal de disponibilidad estilo Peñalara para una sesión lectiva,
    incluyendo contexto heredado por celda:
    - prohibido_origen: True si está prohibida en alguno de los grupos, profesores, aulas,
      ocupación/tarea o en las sesiones hermanas de su bloque simultáneo.
    - prefijado_otro: True si algún profesor implicado tiene ese tramo 'fijado' en una reunión o complementaria.
    - pref_no_origen: 'preferentementeNo2' o 'preferentementeNo1' heredado de grupo/profesor/aula.
    """
    inicializar_fuentes_si_no_existen()
    s = obtener_sesion_lectiva_trabajo(sesion_id)
    if not s:
        raise ValueError(f"No existe la sesión lectiva {sesion_id}")

    mapas = _construir_mapas_sesiones_lectivas()
    enriq = _enriquecer_sesion_lectiva(s, mapas)

    grupos_map = {g["codigo"]: g for g in mapas["grupos"]}
    docentes_map = {d["codigo"]: d for d in mapas["docentes"]}
    aulas_map = {a["codigo"]: a for a in mapas["aulas"]}
    ocup_map = {o["codigo"]: o for o in mapas["ocupaciones"]}

    # Reunir la sesión y, si pertenece a un bloque simultáneo, todas las del bloque
    sesiones_contexto = [s]
    bloque_id = str(s.get("bloque_simultaneo") or "").strip()
    bloque_plantilla: Dict[str, str] = {}
    if bloque_id:
        for sb in listar_sesiones_lectivas_trabajo():
            if sb["id"] != sesion_id and str(sb.get("bloque_simultaneo") or "").strip() == bloque_id:
                sesiones_contexto.append(sb)
        for b in listar_simultaneas_trabajo():
            if str(b.get("id") or "") == bloque_id:
                bloque_plantilla = b.get("plantilla") or {}
                break

    # Recopilar todas las fuentes de restricciones heredadas con etiqueta descriptiva
    # Cada entrada: (etiqueta, plantilla_dict)
    fuentes_plantilla: List[Tuple[str, Dict[str, str]]] = []
    vistos_fuente = set()

    def _add_fuente(clave_unica: str, etiqueta: str, pl: Dict[str, str]):
        if clave_unica in vistos_fuente or not pl:
            return
        vistos_fuente.add(clave_unica)
        fuentes_plantilla.append((etiqueta, pl))

    if bloque_plantilla:
        _add_fuente(f"bloque:{bloque_id}", f"bloque simultáneo #{bloque_id}", bloque_plantilla)

    profs_implicados = set()
    for sc in sesiones_contexto:
        es_hermana = sc["id"] != sesion_id
        prefijo_sim = "simultánea " if es_hermana else ""
        if es_hermana and (sc.get("plantilla") or {}):
            _add_fuente(f"ses:{sc['id']}", f"sesión simultánea ({sc['grupo']})", sc.get("plantilla") or {})

        for g_cod in sorted(_grupos_de_sesion(sc)):
            g_obj = grupos_map.get(g_cod)
            if g_obj:
                _add_fuente(f"grp:{g_cod}", f"{prefijo_sim}grupo {g_cod}", g_obj.get("plantilla") or {})

        for p_cod in sorted(_profesores_de_sesion(sc)):
            profs_implicados.add(p_cod)
            d_obj = docentes_map.get(p_cod)
            if d_obj:
                abrev = d_obj.get("abreviatura") or p_cod
                _add_fuente(f"prof:{p_cod}", f"{prefijo_sim}prof. {abrev}", d_obj.get("plantilla") or {})

        aulas_sc = list(sc.get("aulas") or []) + [
            (oa.get("aula") if isinstance(oa, dict) else oa) for oa in (sc.get("otras_aulas") or [])
        ]
        for a_cod in aulas_sc:
            if a_cod and a_cod in aulas_map:
                _add_fuente(f"aula:{a_cod}", f"{prefijo_sim}aula {a_cod}", aulas_map[a_cod].get("plantilla") or {})

        t_cod = sc.get("tarea") or "LEC"
        if t_cod in ocup_map:
            _add_fuente(f"tarea:{t_cod}", f"ocupación {t_cod}", ocup_map[t_cod].get("plantilla") or {})

    # Tramos prefijados para alguno de los profesores implicados (reuniones o complementarias)
    prefijados_otros: Dict[str, List[str]] = {}
    if profs_implicados:
        for reu in listar_reuniones_trabajo():
            comunes = profs_implicados.intersection(reu.get("integrantes") or [])
            if not comunes:
                continue
            for k, est in (reu.get("plantilla") or {}).items():
                if est == "fijado":
                    prefijados_otros.setdefault(k, []).append(f"reunión {reu.get('nombre') or reu.get('codigo', '')}")

        for comp in listar_complementarias_trabajo():
            p_c = comp.get("profesor") or ""
            if p_c not in profs_implicados:
                continue
            abrev = (docentes_map.get(p_c) or {}).get("abreviatura") or p_c
            for k, est in (comp.get("plantilla") or {}).items():
                if est == "fijado":
                    prefijados_otros.setdefault(k, []).append(f"comp. {comp.get('tarea', '')} ({abrev})")

    plantilla_norm = {}
    for k, v in (s.get("plantilla") or {}).items():
        plantilla_norm[k] = "preferentementeNo" if v == "preferentementeNo1" else v
    visor = _construir_visor_plantilla(plantilla_norm)

    for fila in visor["filas"]:
        tramo_idx = fila["tramo_idx"]
        contextos = {}
        for d in visor["dias_encabezado"]:
            dia_str = str(d["dia"])
            key = f"{dia_str}_{tramo_idx}"
            motivos_proh = []
            motivos_pref_no2 = []
            motivos_pref_no1 = []
            for etiqueta, pl in fuentes_plantilla:
                est = pl.get(key)
                if est == "prohibido":
                    motivos_proh.append(etiqueta)
                elif est == "preferentementeNo2":
                    motivos_pref_no2.append(etiqueta)
                elif est in ("preferentementeNo1", "preferentementeNo"):
                    motivos_pref_no1.append(etiqueta)

            motivos_pref = prefijados_otros.get(key, [])
            pref_no_nivel = ""
            motivo_pref_no = ""
            if motivos_pref_no2:
                pref_no_nivel = "preferentementeNo2"
                motivo_pref_no = f"Pref. No 2 en {', '.join(motivos_pref_no2[:3])}"
            elif motivos_pref_no1:
                pref_no_nivel = "preferentementeNo1"
                motivo_pref_no = f"Pref. No 1 en {', '.join(motivos_pref_no1[:3])}"

            contextos[dia_str] = {
                "prohibido_origen": len(motivos_proh) > 0,
                "motivo_prohibido": f"Prohibido en {', '.join(motivos_proh[:3])}{'...' if len(motivos_proh) > 3 else ''}" if motivos_proh else "",
                "prefijado_otro": len(motivos_pref) > 0,
                "motivo_prefijado": f"Prefijado en {', '.join(motivos_pref[:2])}{'...' if len(motivos_pref) > 2 else ''}" if motivos_pref else "",
                "pref_no_origen": pref_no_nivel,
                "motivo_pref_no": motivo_pref_no,
            }
        fila["contextos"] = contextos

    return {
        "sesion_id": sesion_id,
        "materia": s["materia"],
        "materia_nombre": enriq["materia_nombre"],
        "materia_abrev": enriq["materia_abrev"],
        "grupo": s["grupo"],
        "profesor_abrev": enriq["profesor_abrev"],
        "tmp_str": enriq["tmp_str"],
        **visor,
    }


def alternar_estado_tramo_sesion_lectiva(
    sesion_id: int,
    dia: int,
    tramo_idx: int,
    nuevo_estado: Optional[str] = None
) -> Dict[str, Any]:
    """Alterna el estado de una celda en la plantilla de la sesión lectiva."""
    s = obtener_sesion_lectiva_trabajo(sesion_id)
    if not s:
        raise ValueError(f"No existe la sesión lectiva {sesion_id}")
    plantilla_norm = {
        k: ("preferentementeNo" if v == "preferentementeNo1" else v)
        for k, v in (s.get("plantilla") or {}).items()
    }
    plantilla, estado_final = _alternar_estado_en_plantilla(plantilla_norm, dia, tramo_idx, nuevo_estado)
    actualizar_plantilla_sesion_lectiva(sesion_id, plantilla)
    return {
        "status": "ok",
        "sesion_id": sesion_id,
        "dia": dia,
        "tramo_idx": tramo_idx,
        "nuevo_estado": estado_final,
    }


def cambiar_bloque_plantilla_sesion_lectiva(
    sesion_id: int,
    tipo: str,
    valor: Optional[int] = None,
    nuevo_estado: Optional[str] = None
) -> Dict[str, Any]:
    """Cambia en bloque (todo, columna, fila) la plantilla de la sesión lectiva."""
    s = obtener_sesion_lectiva_trabajo(sesion_id)
    if not s:
        raise ValueError(f"No existe la sesión lectiva {sesion_id}")
    plantilla_norm = {
        k: ("preferentementeNo" if v == "preferentementeNo1" else v)
        for k, v in (s.get("plantilla") or {}).items()
    }
    plantilla, estado_final, total = _cambiar_bloque_en_plantilla(plantilla_norm, tipo, valor, nuevo_estado)
    actualizar_plantilla_sesion_lectiva(sesion_id, plantilla)
    return {
        "status": "ok",
        "sesion_id": sesion_id,
        "tipo": tipo,
        "valor": valor,
        "nuevo_estado": estado_final,
        "total_afectadas": total,
    }


def aplicar_patron_horario_sesion_lectiva(sesion_id: int, patron: str) -> Dict[str, Any]:
    """Aplica patrones rápidos ('solo_manana', 'solo_tarde', 'todo_disponible') a la sesión lectiva."""
    s = obtener_sesion_lectiva_trabajo(sesion_id)
    if not s:
        raise ValueError(f"No existe la sesión lectiva {sesion_id}")
    plantilla_norm = {
        k: ("preferentementeNo" if v == "preferentementeNo1" else v)
        for k, v in (s.get("plantilla") or {}).items()
    }
    plantilla = _aplicar_patron_en_plantilla(plantilla_norm, patron)
    actualizar_plantilla_sesion_lectiva(sesion_id, plantilla)
    return {"status": "ok", "patron": patron, "sesion_id": sesion_id}


def inicializar_fuentes_si_no_existen():
    """
    Inicializa la base de datos de preparación y puebla con los ficheros
    por defecto de Fuentes/ si aún no se han cargado, asegurando que
    todas las tablas de trabajo (grupos, cursos, sesiones, ocupaciones,
    aulas, materias y docentes) dispongan de datos completos.
    """
    with _INIT_FUENTES_LOCK:
        _inicializar_fuentes_si_no_existen_interno()


def _inicializar_fuentes_si_no_existen_interno():
    init_db_preparacion()
    
    fuente_itaca = obtener_fuente_datos("itaca")
    if not fuente_itaca or not fuente_itaca.get("aulas"):
        ruta_itaca = os.path.join(FUENTES_DIR, "EntidadesHorario202606271.xml")
        if os.path.exists(ruta_itaca):
            datos_itaca = parse_itaca_xml(ruta_itaca)
            guardar_fuente_datos("itaca", "EntidadesHorario202606271.xml", datos_itaca)
            fuente_itaca = datos_itaca

    ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
    fuente_xghc = obtener_fuente_datos("xghc")
    if not fuente_xghc:
        if os.path.exists(ruta_xghc):
            datos_xghc = parse_xghc(ruta_xghc)
            guardar_fuente_datos(
                "xghc",
                "Hor26_27_20260727_v3.xghc",
                datos_xghc,
                xml_crudo=datos_xghc.get("xml_crudo"),
                sufijo_bytes=datos_xghc.get("suffix_bytes"),
            )
            fuente_xghc = datos_xghc

    datos_x_cache = None

    def _obtener_datos_xghc_con_clave(clave: str) -> Dict[str, Any]:
        nonlocal datos_x_cache
        if fuente_xghc and fuente_xghc.get(clave):
            return fuente_xghc
        if datos_x_cache is None and os.path.exists(ruta_xghc):
            datos_x_cache = parse_xghc(ruta_xghc)
        return datos_x_cache or {}

    # Poblar tablas de trabajo vacías a partir del .xghc de referencia
    if not listar_grupos_trabajo():
        datos_x = _obtener_datos_xghc_con_clave("grupos")
        if datos_x.get("grupos"):
            guardar_grupos_trabajo(_construir_grupos_desde_xghc(datos_x), sobrescribir_plantilla=True)

    if not listar_cursos_trabajo():
        datos_x = _obtener_datos_xghc_con_clave("cursos")
        if datos_x.get("cursos"):
            guardar_cursos_trabajo(_construir_cursos_desde_xghc(datos_x))

    if not listar_sesiones_trabajo():
        datos_x = _obtener_datos_xghc_con_clave("tramos")
        if datos_x.get("tramos"):
            guardar_sesiones_trabajo(_construir_sesiones_desde_xghc(datos_x), sobrescribir=True)

    if not listar_ocupaciones_trabajo():
        datos_x = _obtener_datos_xghc_con_clave("tareas")
        if datos_x.get("tareas"):
            guardar_ocupaciones_trabajo(_construir_ocupaciones_desde_xghc(datos_x))

    if not listar_aulas_trabajo():
        datos_x = _obtener_datos_xghc_con_clave("aulas")
        if datos_x.get("aulas"):
            guardar_aulas_trabajo(_construir_aulas_desde_xghc(datos_x))

    if not listar_materias_trabajo():
        datos_x = _obtener_datos_xghc_con_clave("materias")
        if datos_x.get("materias"):
            guardar_materias_trabajo(_construir_materias_desde_xghc(datos_x))

    if not listar_docentes_trabajo():
        datos_x = _obtener_datos_xghc_con_clave("profesores")
        if datos_x.get("profesores"):
            guardar_docentes_trabajo(_construir_docentes_desde_xghc(datos_x))

    if not listar_departamentos_trabajo():
        datos_x = _obtener_datos_xghc_con_clave("departamentos")
        if datos_x.get("departamentos"):
            guardar_departamentos_trabajo(_construir_departamentos_desde_xghc(datos_x))

    if not listar_guardias_trabajo():
        datos_x = _obtener_datos_xghc_con_clave("guardias")
        if datos_x.get("guardias"):
            guardar_guardias_trabajo(_construir_guardias_desde_xghc(datos_x))

    if not listar_reuniones_trabajo():
        datos_x = _obtener_datos_xghc_con_clave("reuniones")
        if datos_x.get("reuniones"):
            guardar_reuniones_trabajo(_construir_reuniones_desde_xghc(datos_x))

    if not listar_conjuntos_aulas_trabajo():
        datos_x = _obtener_datos_xghc_con_clave("conjuntos_aulas")
        if datos_x.get("conjuntos_aulas"):
            guardar_conjuntos_aulas_trabajo(_construir_conjuntos_aulas_desde_xghc(datos_x))

    if not listar_complementarias_trabajo():
        datos_x = _obtener_datos_xghc_con_clave("complementarias")
        if datos_x.get("complementarias"):
            guardar_complementarias_trabajo(_construir_complementarias_desde_xghc(datos_x))

    if not listar_sesiones_lectivas_trabajo():
        datos_x = _obtener_datos_xghc_con_clave("sesiones")
        if datos_x.get("sesiones"):
            ses_l, sim_l = _construir_sesiones_lectivas_desde_xghc(datos_x)
            guardar_sesiones_lectivas_trabajo(ses_l, sim_l)


def obtener_comparativa_grupos() -> Dict[str, Any]:
    """
    Compara los grupos presentes en el XML de ITACA contra los datos internos
    actuales de la base de datos de trabajo (prep_grupos_trabajo cargados de .xghc).
    Identifica:
    - 'ambos' (En ambos): existe en ITACA y en los datos internos.
    - 'solo_itaca' (ITACA): existe en ITACA pero no en datos internos.
    - 'solo_xghc' (.xghc): existe en datos internos pero no en ITACA.
    """
    inicializar_fuentes_si_no_existen()
    
    itaca = obtener_fuente_datos("itaca") or {"grupos": []}
    itaca_map = {g["codigo"]: g for g in itaca.get("grupos", [])}

    # Datos internos actuales (fuente de verdad en preparación)
    grupos_internos = listar_grupos_trabajo()
    internos_map = {g["codigo"]: g for g in grupos_internos}

    todos_codigos = sorted(set(list(itaca_map.keys()) + list(internos_map.keys())))

    resultado_grupos = []
    conteo = {"ambos": 0, "en_ambos": 0, "solo_itaca": 0, "solo_xghc": 0, "total": len(todos_codigos), "seleccionados": 0}

    for cod in todos_codigos:
        g_it = itaca_map.get(cod)
        g_int = internos_map.get(cod)

        if g_it and g_int:
            origen = "ambos"
            conteo["ambos"] += 1
            conteo["en_ambos"] += 1
            clave_itaca = f"#{g_it['codigo']}#{g_it.get('ensenanza', '')}#{g_it.get('grupo_id', '')}#"
            clave_xghc = g_int.get("clave_xghc") or "—"
            aula_actual = g_int.get("aula_codigo") or "—"
            tutor_id = g_int.get("tutor_id") or ""
            tutor_nombre = g_int.get("tutor_nombre") or "—"
            nombre = g_it.get("nombre") or g_int.get("nombre") or cod
            curso_codigo = g_it.get("curso_codigo") or g_int.get("curso_codigo") or ""
            curso_nombre = g_it.get("curso_nombre") or g_int.get("curso_nombre") or ""
            ensenanza = g_it.get("ensenanza") or g_int.get("ensenanza") or ""
            seleccionado = bool(g_int.get("seleccionado", True))
            misma_clave = bool(clave_itaca and clave_xghc and clave_xghc != "—" and clave_itaca.strip() == clave_xghc.strip())
        elif g_it:
            origen = "solo_itaca"
            conteo["solo_itaca"] += 1
            clave_itaca = f"#{g_it['codigo']}#{g_it.get('ensenanza', '')}#{g_it.get('grupo_id', '')}#"
            clave_xghc = "—"
            aula_actual = "—"
            tutor_id = ""
            tutor_nombre = "—"
            nombre = g_it.get("nombre") or cod
            curso_codigo = g_it.get("curso_codigo", "")
            curso_nombre = g_it.get("curso_nombre", "")
            ensenanza = g_it.get("ensenanza", "")
            seleccionado = True
            misma_clave = None
        else:
            origen = "solo_xghc"
            conteo["solo_xghc"] += 1
            clave_itaca = "—"
            clave_xghc = g_int.get("clave_xghc") or "—"
            aula_actual = g_int.get("aula_codigo") or "—"
            tutor_id = g_int.get("tutor_id") or ""
            tutor_nombre = g_int.get("tutor_nombre") or "—"
            nombre = g_int.get("nombre") or cod
            curso_codigo = g_int.get("curso_codigo", "")
            curso_nombre = g_int.get("curso_nombre", "")
            ensenanza = g_int.get("ensenanza", "")
            seleccionado = bool(g_int.get("seleccionado", True))
            misma_clave = None

        if seleccionado:
            conteo["seleccionados"] += 1

        resultado_grupos.append({
            "codigo": cod,
            "nombre": nombre,
            "curso_codigo": curso_codigo,
            "curso_nombre": curso_nombre,
            "ensenanza": ensenanza,
            "origen": origen,
            "clave_itaca": clave_itaca,
            "clave_xghc": clave_xghc,
            "misma_clave": misma_clave,
            "aula_actual": aula_actual,
            "tutor_id": tutor_id,
            "tutor_nombre": tutor_nombre,
            "seleccionado": seleccionado
        })

    return {
        "conteo": conteo,
        "grupos": resultado_grupos
    }


def actualizar_grupos_desde_seleccion(codigos_seleccionados: List[str]) -> Dict[str, Any]:
    """
    Ejecuta el procedimiento estándar de actualización para los grupos seleccionados:
    1. Añade los grupos seleccionados que están en ITACA y no en datos internos con su clave externa.
    2. Actualiza la clave externa de los grupos seleccionados que están en ambos (preservando aula, tutor y plantilla).
    3. Si se seleccionó alguno que no está en ITACA y sí en .xghc, NO lo borra y lo reporta para informar al usuario.
    """
    fuente_itaca = obtener_fuente_datos("itaca") or {"grupos": []}
    itaca_map = {g["codigo"]: g for g in fuente_itaca.get("grupos", [])}

    internos = listar_grupos_trabajo()
    internos_map = {g["codigo"]: g for g in internos}

    anadidos = []
    actualizados = []
    no_borrados_xghc = []

    for cod in codigos_seleccionados:
        g_it = itaca_map.get(cod)
        g_int = internos_map.get(cod)

        if g_it and not g_int:
            # 1. Añadir grupo nuevo de ITACA con su clave externa
            clave_itaca = f"#{g_it['codigo']}#{g_it.get('ensenanza', '')}#{g_it.get('grupo_id', '')}#"
            curso_id_val = g_it.get("curso_id", "")
            insertar_grupo_desde_itaca({
                "codigo": g_it["codigo"],
                "nombre": g_it.get("nombre", g_it["codigo"]),
                "curso_codigo": g_it.get("curso_codigo", ""),
                "curso_nombre": g_it.get("curso_nombre", ""),
                "ensenanza": g_it.get("ensenanza", ""),
                "curso_id": curso_id_val,
                "clave_itaca": clave_itaca,
                "clave_xghc": clave_itaca
            })
            anadidos.append(cod)
        elif g_it and g_int:
            # 2. En ambos: actualizar clave externa de ITACA sin alterar aula, tutor ni plantilla
            clave_itaca = f"#{g_it['codigo']}#{g_it.get('ensenanza', '')}#{g_it.get('grupo_id', '')}#"
            curso_id_val = g_it.get("curso_id") or g_int.get("curso_id") or g_int.get("curso_codigo") or ""
            actualizar_clave_externa_itaca(
                codigo=cod,
                clave_itaca=clave_itaca,
                clave_xghc=clave_itaca,
                curso_codigo=g_it.get("curso_codigo") or g_int.get("curso_codigo") or "",
                curso_nombre=g_it.get("curso_nombre") or g_int.get("curso_nombre") or "",
                ensenanza=g_it.get("ensenanza") or g_int.get("ensenanza") or "",
                curso_id=curso_id_val
            )
            actualizados.append(cod)
        elif not g_it and g_int:
            # 3. Solo en datos internos (.xghc): NO se borra. Informar al usuario.
            no_borrados_xghc.append(cod)

    return {
        "status": "ok",
        "anadidos": anadidos,
        "actualizados": actualizados,
        "no_borrados_xghc": no_borrados_xghc,
        "total_anadidos": len(anadidos),
        "total_actualizados": len(actualizados),
        "total_no_borrados_xghc": len(no_borrados_xghc)
    }


def ordenar_clave_sesion(cod: str) -> tuple:
    dia_order = {"L": 0, "M": 1, "X": 2, "J": 3, "V": 4, "S": 5, "D": 6}
    partes = cod.split("_")
    d_idx = dia_order.get(partes[0], 99)
    if len(partes) > 1:
        if partes[1].isdigit():
            return (d_idx, int(partes[1]), 0)
        else:
            return (d_idx, 9, 1)  # mediodia va tras sesion 9
    return (d_idx, 0, 0)


def obtener_comparativa_sesiones() -> Dict[str, Any]:
    """
    Compara las sesiones de horario presentes en ITACA (prep_fuentes)
    contra los tramos / sesiones de trabajo internos (prep_sesiones_trabajo cargados de .xghc).
    Identifica:
    - 'ambos': existe en ITACA y en los datos internos.
    - 'solo_itaca': existe en ITACA pero no en datos internos.
    - 'solo_xghc': existe en datos internos pero no en ITACA (ej. mediodía).
    """
    inicializar_fuentes_si_no_existen()
    itaca = obtener_fuente_datos("itaca") or {"sesiones_horario": []}
    itaca_sesiones = itaca.get("sesiones_horario", [])

    dia_map_num = {0: "L", 1: "M", 2: "X", 3: "J", 4: "V"}
    dia_nombres = {"L": "Lunes", "M": "Martes", "X": "Miércoles", "J": "Jueves", "V": "Viernes"}

    # Mapa ITACA indexado por (dia_letra, sesion_orden)
    itaca_map = {}
    for s in itaca_sesiones:
        d_letra = s.get("dia_letra") or dia_map_num.get(s.get("dia_semana", 0), "L")
        orden = int(s.get("sesion_orden", 0))
        key = f"{d_letra}_{orden}"
        itaca_map[key] = s

    # Datos internos actuales
    sesiones_internas = listar_sesiones_trabajo()
    internos_map = {s["codigo"]: s for s in sesiones_internas}

    # Todos los códigos únicos
    todos_codigos = sorted(set(list(itaca_map.keys()) + list(internos_map.keys())), key=lambda c: ordenar_clave_sesion(c))

    resultado_sesiones = []
    conteo = {"ambos": 0, "en_ambos": 0, "solo_itaca": 0, "solo_xghc": 0, "total": len(todos_codigos), "seleccionados": 0}

    for cod in todos_codigos:
        s_it = itaca_map.get(cod)
        s_int = internos_map.get(cod)

        if s_it and s_int:
            origen = "ambos"
            conteo["ambos"] += 1
            conteo["en_ambos"] += 1
            d_letra = s_int["dia_semana"]
            dia_num = s_int["dia_num"]
            orden = s_int["sesion_orden"]
            hora_desde = s_int["hora_desde"] or s_it.get("hora_desde", "")
            hora_hasta = s_int["hora_hasta"] or s_it.get("hora_hasta", "")
            tipo = s_int["tipo"]
            pid = s_it.get("plantilla_id", "")
            sid = s_it.get("sesion_id", "")
            clave_itaca = f"#{pid}#{d_letra}#{orden}#{s_it.get('hora_desde', '')}#{s_it.get('hora_hasta', '')}#{sid}#"
            clave_xghc = s_int.get("clave_xghc") or "—"
            seleccionado = bool(s_int.get("seleccionado", True))
            misma_clave = bool(clave_itaca and clave_xghc and clave_xghc != "—" and clave_itaca.strip() == clave_xghc.strip())
        elif s_it:
            origen = "solo_itaca"
            conteo["solo_itaca"] += 1
            d_letra = s_it.get("dia_letra") or dia_map_num.get(s_it.get("dia_semana", 0), "L")
            dia_num = s_it.get("dia_semana", 0) if isinstance(s_it.get("dia_semana"), int) else 0
            orden = int(s_it.get("sesion_orden", 0))
            hora_desde = s_it.get("hora_desde", "")
            hora_hasta = s_it.get("hora_hasta", "")
            tipo = "lectivo" if s_it.get("lectiva", True) else "recreo"
            pid = s_it.get("plantilla_id", "")
            sid = s_it.get("sesion_id", "")
            clave_itaca = f"#{pid}#{d_letra}#{orden}#{hora_desde}#{hora_hasta}#{sid}#"
            clave_xghc = "—"
            seleccionado = True
            misma_clave = None
        else:
            origen = "solo_xghc"
            conteo["solo_xghc"] += 1
            d_letra = s_int["dia_semana"]
            dia_num = s_int["dia_num"]
            orden = s_int["sesion_orden"]
            hora_desde = s_int["hora_desde"]
            hora_hasta = s_int["hora_hasta"]
            tipo = s_int["tipo"]
            clave_itaca = "—"
            clave_xghc = s_int.get("clave_xghc") or "—"
            seleccionado = bool(s_int.get("seleccionado", True))
            misma_clave = None

        if seleccionado:
            conteo["seleccionados"] += 1

        resultado_sesiones.append({
            "codigo": cod,
            "dia": d_letra,
            "dia_semana": d_letra,
            "dia_nombre": dia_nombres.get(d_letra, d_letra),
            "dia_num": dia_num,
            "sesion_orden": orden,
            "hora_desde": hora_desde,
            "hora_hasta": hora_hasta,
            "horario": f"{hora_desde} - {hora_hasta}",
            "tipo": tipo,
            "origen": origen,
            "clave_itaca": clave_itaca,
            "clave_xghc": clave_xghc,
            "misma_clave": misma_clave,
            "seleccionado": seleccionado
        })

    return {
        "conteo": conteo,
        "sesiones": resultado_sesiones
    }


def actualizar_sesiones_desde_seleccion(codigos_seleccionados: List[str]) -> Dict[str, Any]:
    """
    Ejecuta el procedimiento estándar de actualización para las sesiones seleccionadas:
    1. Añade a prep_sesiones_trabajo las sesiones que están en ITACA y no en trabajo.
    2. Actualiza la clave externa de ITACA de las sesiones en ambos.
    3. Si se seleccionó alguna sesión que solo existe en .xghc (ej. mediodía), NO la borra y la reporta.
    """
    itaca = obtener_fuente_datos("itaca") or {"sesiones_horario": []}
    itaca_sesiones = itaca.get("sesiones_horario", [])
    dia_map_num = {0: "L", 1: "M", 2: "X", 3: "J", 4: "V"}
    itaca_map = {}
    for s in itaca_sesiones:
        d_letra = s.get("dia_letra") or dia_map_num.get(s.get("dia_semana", 0), "L")
        orden = int(s.get("sesion_orden", 0))
        key = f"{d_letra}_{orden}"
        pid = s.get("plantilla_id", "")
        sid = s.get("sesion_id", "")
        hd = s.get("hora_desde", "")
        hh = s.get("hora_hasta", "")
        clave = f"#{pid}#{d_letra}#{orden}#{hd}#{hh}#{sid}#"
        s_copy = dict(s)
        s_copy["clave_itaca"] = clave
        itaca_map[key] = s_copy

    internos = {s["codigo"]: s for s in listar_sesiones_trabajo()}

    anadidos = []
    actualizados = []
    no_borrados_xghc = []

    for cod in codigos_seleccionados:
        s_it = itaca_map.get(cod)
        s_int = internos.get(cod)

        if s_it and not s_int:
            # Regla A: Añadir desde ITACA
            insertar_sesion_desde_itaca(s_it)
            anadidos.append(cod)
        elif s_it and s_int:
            # Regla B: Actualizar clave en ambos (clave_itaca y clave_xghc a la oficial de ITACA)
            actualizar_sesion_trabajo(
                cod,
                clave_itaca=s_it["clave_itaca"],
                clave_xghc=s_it["clave_itaca"],
                origen="ambos",
                seleccionado=True
            )
            actualizados.append(cod)
        elif s_int and not s_it:
            # Regla C: Solo en .xghc -> No borrar
            no_borrados_xghc.append(cod)

    return {
        "status": "ok",
        "anadidos": anadidos,
        "actualizados": actualizados,
        "no_borrados_xghc": no_borrados_xghc,
        "total_anadidos": len(anadidos),
        "total_actualizados": len(actualizados),
        "total_no_borrados_xghc": len(no_borrados_xghc),
        "total_procesados": len(codigos_seleccionados)
    }


def obtener_comparativa_cursos() -> Dict[str, Any]:
    """
    Compara los cursos de ITACA contra los cursos en datos internos (prep_cursos_trabajo).
    Identifica:
    - 'ambos' (En ambos): existe en ITACA y en los datos internos.
    - 'solo_itaca' (ITACA): existe en ITACA pero no en datos internos.
    - 'solo_xghc' (.xghc): existe en datos internos pero no en ITACA.
    Evalúa si coinciden exactamente las claves externas (misma_clave: True/False).
    """
    inicializar_fuentes_si_no_existen()

    itaca = obtener_fuente_datos("itaca") or {"cursos": {}}
    itaca_cursos_dict = itaca.get("cursos", {})

    # Cursos hoja de ITACA (los que no son padre de ningún otro curso)
    padres = set(c.get("padre_id") for c in itaca_cursos_dict.values() if c.get("padre_id"))
    itaca_hojas = {cid: c for cid, c in itaca_cursos_dict.items() if cid not in padres}

    # Cursos internos de trabajo (excluyendo cabeceras/cursos espurios)
    cursos_internos = [c for c in listar_cursos_trabajo() if not es_curso_espurio(c.get("codigo", ""), c.get("nombre", ""), c.get("clave_xghc", ""))]
    internos_map = {c["codigo"]: c for c in cursos_internos}

    # Mapas de búsqueda para ITACA
    itaca_by_id = itaca_hojas
    itaca_by_clave = {c.get("clave_itaca", "").strip(): c for c in itaca_hojas.values() if c.get("clave_itaca")}
    itaca_by_pedagogico = {}
    for cid, c in itaca_hojas.items():
        key = (c.get("codigo", ""), str(c.get("ensenanza", "")), c.get("jerarquia", ""))
        itaca_by_pedagogico[key] = c

    # Mapa de grupos asociados para cada curso interno (información complementaria)
    grupos_db = listar_grupos_trabajo()
    grupos_por_curso = {}
    for g in grupos_db:
        cid = g.get("curso_id") or g.get("curso_codigo")
        if cid:
            grupos_por_curso.setdefault(cid, []).append(g["codigo"])

    resultado_cursos = []
    itaca_emparejados = set()
    conteo = {
        "ambos": 0,
        "en_ambos": 0,
        "solo_itaca": 0,
        "solo_xghc": 0,
        "total": 0,
        "seleccionados": 0,
        "mismas_claves": 0,
        "distintas_claves": 0
    }

    # 1. Procesar cursos internos
    for cod_int, c_int in internos_map.items():
        clave_xghc = c_int.get("clave_xghc") or "—"
        
        # Intentar emparejar con ITACA
        c_it = None
        if clave_xghc and clave_xghc != "—":
            c_it = itaca_by_clave.get(clave_xghc.strip())
        if not c_it:
            c_it = itaca_by_id.get(cod_int) or itaca_by_id.get(c_int.get("curso_id_itaca", ""))
        if not c_it and clave_xghc and clave_xghc != "—":
            partes = [p for p in clave_xghc.split("#") if p]
            if len(partes) >= 4:
                ped_key = (partes[0], partes[1], partes[3])
                c_it = itaca_by_pedagogico.get(ped_key)
        if not c_it and c_int.get("codigo_itaca") and c_int.get("ensenanza_id"):
            ped_key = (c_int["codigo_itaca"], str(c_int["ensenanza_id"]), c_int.get("jerarquia", ""))
            c_it = itaca_by_pedagogico.get(ped_key)

        if c_it:
            itaca_emparejados.add(c_it["curso_id"])
            origen = "ambos"
            conteo["ambos"] += 1
            conteo["en_ambos"] += 1
            clave_itaca = c_it.get("clave_itaca", "")
            misma_clave = bool(clave_itaca and clave_xghc and clave_xghc != "—" and clave_itaca.strip() == clave_xghc.strip())
            if misma_clave:
                conteo["mismas_claves"] += 1
            else:
                conteo["distintas_claves"] += 1

            cid_it = c_it["curso_id"]
            nom = c_it.get("nombre_completo") or c_int.get("nombre") or cod_int
            ens = c_it.get("ensenanza_nombre") or c_int.get("ensenanza") or ""
            cod_it = c_it.get("codigo") or c_int.get("codigo_itaca") or cod_int
        else:
            origen = "solo_xghc"
            conteo["solo_xghc"] += 1
            clave_itaca = "—"
            misma_clave = None
            cid_it = c_int.get("curso_id_itaca", "")
            nom = c_int.get("nombre") or cod_int
            ens = c_int.get("ensenanza", "")
            cod_it = c_int.get("codigo_itaca") or cod_int

        seleccionado = bool(c_int.get("seleccionado", True))
        if seleccionado:
            conteo["seleccionados"] += 1

        grps = grupos_por_curso.get(cod_int, [])

        resultado_cursos.append({
            "codigo": cod_int,
            "codigo_itaca": cod_it,
            "nombre": nom,
            "ensenanza": ens,
            "origen": origen,
            "clave_itaca": clave_itaca,
            "clave_xghc": clave_xghc,
            "misma_clave": misma_clave,
            "curso_id_itaca": cid_it,
            "grupos_asociados": grps,
            "seleccionado": seleccionado
        })

    # 2. Cursos solo en ITACA (que no se emparejaron con ninguno interno)
    for cid_it, c_it in itaca_hojas.items():
        if cid_it not in itaca_emparejados:
            origen = "solo_itaca"
            conteo["solo_itaca"] += 1
            clave_itaca = c_it.get("clave_itaca", "")
            nom = c_it.get("nombre_completo", "")
            ens = c_it.get("ensenanza_nombre", "")
            cod_it = c_it.get("codigo", "")

            conteo["seleccionados"] += 1
            resultado_cursos.append({
                "codigo": cid_it,
                "codigo_itaca": cod_it,
                "nombre": nom,
                "ensenanza": ens,
                "origen": origen,
                "clave_itaca": clave_itaca,
                "clave_xghc": "—",
                "misma_clave": None,
                "curso_id_itaca": cid_it,
                "grupos_asociados": [],
                "seleccionado": True
            })

    conteo["total"] = len(resultado_cursos)

    # Ordenar por enseñanza y luego por nombre/código
    resultado_cursos.sort(key=lambda x: (x.get("ensenanza", ""), x.get("codigo_itaca", ""), x.get("nombre", "")))

    return {
        "status": "ok",
        "conteo": conteo,
        "cursos": resultado_cursos
    }


def actualizar_cursos_desde_seleccion(codigos_seleccionados: List[str]) -> Dict[str, Any]:
    """
    Aplica las 3 Reglas del estándar a los cursos seleccionados:
    - Regla A: Si solo está en ITACA -> Insertar en prep_cursos_trabajo.
    - Regla B: Si está en ambos -> Actualizar clave externa y curso_id_itaca a la versión oficial de ITACA.
      Además, sincroniza el curso_id en prep_grupos_trabajo para los grupos asociados.
    - Regla C: Si solo está en .xghc -> Preservar intacto (no borrar).
    """
    comp = obtener_comparativa_cursos()
    cursos_comp_map = {c["codigo"]: c for c in comp["cursos"]}

    itaca = obtener_fuente_datos("itaca") or {"cursos": {}}
    itaca_cursos = itaca.get("cursos", {})

    anadidos = []
    actualizados = []
    no_borrados_xghc = []

    for cod in codigos_seleccionados:
        item = cursos_comp_map.get(cod)
        if not item:
            continue

        origen = item["origen"]
        clave_itaca = item.get("clave_itaca", "")
        cid_itaca = item.get("curso_id_itaca", "")
        if not cid_itaca and clave_itaca:
            partes_c = [p for p in clave_itaca.split("#") if p]
            if len(partes_c) >= 3 and partes_c[2]:
                cid_itaca = partes_c[2]

        if origen == "solo_itaca":
            # Regla A: Añadir a prep_cursos_trabajo
            c_it = itaca_cursos.get(cid_itaca) or {}
            insertar_curso_desde_itaca({
                "codigo": cid_itaca,
                "codigo_itaca": item.get("codigo_itaca", ""),
                "nombre": item.get("nombre", ""),
                "nombre_completo": item.get("nombre", ""),
                "ensenanza": item.get("ensenanza", ""),
                "ensenanza_id": str(c_it.get("ensenanza", "")),
                "jerarquia": c_it.get("jerarquia", ""),
                "clave_itaca": clave_itaca,
                "clave_xghc": clave_itaca,
                "curso_id_itaca": cid_itaca
            })
            if cid_itaca:
                sincronizar_curso_en_grupos(
                    codigo_curso_antiguo=cod,
                    nuevo_curso_id=cid_itaca,
                    codigos_alternativos=[item.get("codigo_itaca")],
                    nuevo_nombre_curso=item.get("nombre")
                )
            anadidos.append(cod)
        elif origen == "ambos":
            # Regla B: Actualizar clave externa oficial de ITACA y curso_id_itaca
            actualizar_clave_externa_curso(
                codigo=cod,
                clave_itaca=clave_itaca,
                clave_xghc=clave_itaca,
                curso_id_itaca=cid_itaca
            )
            # Sincronizar en prep_grupos_trabajo para que los grupos apunten al nuevo curso_id y denominación
            if cid_itaca:
                sincronizar_curso_en_grupos(
                    codigo_curso_antiguo=cod,
                    nuevo_curso_id=cid_itaca,
                    codigos_alternativos=[item.get("codigo_itaca")],
                    nuevo_nombre_curso=item.get("nombre")
                )

            actualizados.append(cod)
        elif origen == "solo_xghc":
            # Regla C: Preservar intacto
            no_borrados_xghc.append(cod)

    return {
        "status": "ok",
        "anadidos": anadidos,
        "actualizados": actualizados,
        "no_borrados_xghc": no_borrados_xghc,
        "total_anadidos": len(anadidos),
        "total_actualizados": len(actualizados),
        "total_no_borrados_xghc": len(no_borrados_xghc),
        "total_procesados": len(codigos_seleccionados)
    }


def obtener_comparativa_ocupaciones() -> Dict[str, Any]:
    """
    Compara las ocupaciones de ITACA contra las ocupaciones de trabajo en datos internos (prep_ocupaciones_trabajo).
    Retorna métricas (en_ambos, solo_itaca, solo_xghc, total) y lista de ocupaciones
    con indicador 'misma_clave' (True/False/None), detección inteligente de alias de centro y badges de alto contraste.
    """
    itaca = obtener_fuente_datos("itaca") or {"ocupaciones": []}
    itaca_ocupaciones = itaca.get("ocupaciones", [])

    # Mapas de ITACA
    itaca_by_clave = {}
    itaca_by_id = {}
    itaca_by_nom_ens = {}  # (nombre_cas.lower(), ensenanza) -> it_obj
    itaca_by_nom = {}      # nombre_cas.lower() -> list(it_obj)
    for o in itaca_ocupaciones:
        oid = o.get("ocupacion_id", "")
        ncas = o.get("nombre_cas", "")
        ens = o.get("ensenanza", "")
        c_oficial = f"#{oid}#{ncas}#{ens}#"
        itaca_by_clave[c_oficial] = o
        itaca_by_id.setdefault(oid, []).append(o)
        itaca_by_nom_ens[(ncas.strip().lower(), str(ens).strip())] = o
        itaca_by_nom.setdefault(ncas.strip().lower(), []).append(o)

    # Ocupaciones internas de trabajo
    ocupaciones_internas = listar_ocupaciones_trabajo()

    resultado_ocupaciones = []
    conteo = {"en_ambos": 0, "solo_itaca": 0, "solo_xghc": 0, "total": 0}
    matched_itaca_claves = set()
    ens_map = {"3": "ESO", "4": "BAC", "5": "FP"}

    # 1. Procesar ocupaciones internas de trabajo
    for o_int in ocupaciones_internas:
        cod = o_int["codigo"]
        nom = o_int.get("nombre") or cod
        clave_xghc = (o_int.get("clave_xghc") or "").strip()
        clave_itaca = (o_int.get("clave_itaca") or "").strip()

        ens_id = str(o_int.get("ensenanza_id", "")).strip()
        ens_nombre = o_int.get("ensenanza") or ens_map.get(ens_id, ens_id)

        partes = [p for p in clave_xghc.split("#") if p]
        c_oid = partes[0] if len(partes) >= 1 else cod
        c_nom = partes[1].strip() if len(partes) >= 2 else ""
        c_ens = partes[2].strip() if len(partes) >= 3 else ens_id

        it_obj = None
        es_alias = False
        it_clave = ""
        it_oid = ""
        it_ncas = ""
        it_ens = ""
        misma = False

        # 1.1 Coincidencia exacta por clave de exportación
        if clave_xghc and clave_xghc in itaca_by_clave:
            it_obj = itaca_by_clave[clave_xghc]
            it_oid = it_obj.get("ocupacion_id", "")
            it_ncas = it_obj.get("nombre_cas", "")
            it_ens = it_obj.get("ensenanza", "")
            it_clave = clave_xghc
            misma = True
            if cod != it_oid and cod.strip().lower() != it_ncas.strip().lower():
                es_alias = True

        # 1.2 Coincidencia inteligente por (nombre_oficial, etapa) de la clave externa (ej. XARXA -> LECTIVAS AUTORIZADAS, FP)
        elif c_nom and (c_nom.lower(), c_ens) in itaca_by_nom_ens:
            it_obj = itaca_by_nom_ens[(c_nom.lower(), c_ens)]
            it_oid = it_obj.get("ocupacion_id", "")
            it_ncas = it_obj.get("nombre_cas", "")
            it_ens = it_obj.get("ensenanza", "")
            it_clave = f"#{it_oid}#{it_ncas}#{it_ens}#"
            misma = bool(clave_xghc and clave_xghc == it_clave)
            es_alias = True

        # 1.3 Coincidencia por ID o nombre directo
        else:
            matches = itaca_by_id.get(c_oid, [])
            if not matches:
                matches = itaca_by_id.get(cod, [])
            if not matches and c_nom:
                matches = itaca_by_nom.get(c_nom.lower(), [])
            if not matches:
                matches = itaca_by_nom.get(nom.strip().lower(), [])

            if matches:
                m_same_ens = [m for m in matches if str(m.get("ensenanza", "")).strip() == c_ens]
                it_obj = m_same_ens[0] if m_same_ens else matches[0]
                it_oid = it_obj.get("ocupacion_id", "")
                it_ncas = it_obj.get("nombre_cas", "")
                it_ens = it_obj.get("ensenanza", "")
                it_clave = f"#{it_oid}#{it_ncas}#{it_ens}#"
                misma = bool(clave_xghc and clave_xghc == it_clave)
                if cod != it_oid and cod.strip().lower() != it_ncas.strip().lower():
                    es_alias = True

        if it_obj:
            matched_itaca_claves.add(it_clave)
            conteo["en_ambos"] += 1
            ens_final_id = it_ens or ens_id
            ens_final_nom = ens_map.get(ens_final_id, ens_final_id)
            alias_de = f"{it_ncas} ({ens_final_nom})" if es_alias else ""
            resultado_ocupaciones.append({
                "codigo": cod,
                "nombre": nom,
                "nombre_itaca": it_ncas,
                "ensenanza": ens_final_nom,
                "ensenanza_id": ens_final_id,
                "origen": "ambos",
                "misma_clave": misma,
                "clave_itaca": it_clave,
                "clave_xghc": clave_xghc or "—",
                "ocupacion_id_itaca": it_oid,
                "es_alias": es_alias,
                "alias_de": alias_de,
                "seleccionado": o_int.get("seleccionado", True)
            })
        else:
            conteo["solo_xghc"] += 1
            resultado_ocupaciones.append({
                "codigo": cod,
                "nombre": nom,
                "nombre_itaca": "—",
                "ensenanza": ens_nombre,
                "ensenanza_id": ens_id,
                "origen": "solo_xghc",
                "misma_clave": None,
                "clave_itaca": "—",
                "clave_xghc": clave_xghc or "—",
                "ocupacion_id_itaca": "",
                "es_alias": False,
                "alias_de": "",
                "seleccionado": o_int.get("seleccionado", True)
            })

    # 2. Procesar ocupaciones de ITACA no emparejadas (solo_itaca)
    for c_it, it_obj in itaca_by_clave.items():
        if c_it not in matched_itaca_claves:
            conteo["solo_itaca"] += 1
            it_ens = it_obj.get("ensenanza", "")
            ens_nombre = ens_map.get(it_ens, it_ens)
            it_oid = it_obj.get("ocupacion_id", "")
            ncas = it_obj.get("nombre_cas", "")

            resultado_ocupaciones.append({
                "codigo": f"{it_oid}_{it_ens}",
                "nombre": ncas,
                "nombre_itaca": ncas,
                "ensenanza": ens_nombre,
                "ensenanza_id": it_ens,
                "origen": "solo_itaca",
                "misma_clave": None,
                "clave_itaca": c_it,
                "clave_xghc": "—",
                "ocupacion_id_itaca": it_oid,
                "es_alias": False,
                "alias_de": "",
                "seleccionado": False
            })

    conteo["total"] = len(resultado_ocupaciones)
    resultado_ocupaciones.sort(key=lambda x: (x.get("ensenanza", ""), x.get("nombre", "")))

    return {
        "status": "ok",
        "conteo": conteo,
        "ocupaciones": resultado_ocupaciones
    }


def actualizar_ocupaciones_desde_seleccion(codigos_seleccionados: List[str]) -> Dict[str, Any]:
    """
    Aplica las 3 Reglas del estándar a las ocupaciones seleccionadas:
    - Regla A: Si solo está en ITACA -> Insertar en prep_ocupaciones_trabajo.
    - Regla B: Si está en ambos -> Actualizar clave oficial de ITACA preservando restricciones.
      Además, propaga en cascada la nueva clave a todas las tareas de centro que compartían la clave anterior.
    - Regla C: Si solo está en .xghc -> NO borrar y reportar aviso.
    """
    comp = obtener_comparativa_ocupaciones()
    ocupaciones_comp = {o["codigo"]: o for o in comp.get("ocupaciones", [])}

    anadidos = []
    actualizados = []
    actualizados_cascada = []
    no_borrados_xghc = []

    for cod in codigos_seleccionados:
        if cod not in ocupaciones_comp:
            continue
        o_data = ocupaciones_comp[cod]
        origen = o_data.get("origen")

        if origen == "solo_itaca":
            oid = o_data.get("ocupacion_id_itaca") or cod.split("_")[0]
            cod_final = oid if not obtener_ocupacion_trabajo(oid) else cod
            insertar_ocupacion_desde_itaca({
                "codigo": cod_final,
                "nombre": o_data["nombre"],
                "nombre_completo": o_data.get("nombre_itaca", o_data["nombre"]),
                "ensenanza": o_data.get("ensenanza", ""),
                "ensenanza_id": o_data.get("ensenanza_id", ""),
                "clave_itaca": o_data.get("clave_itaca", ""),
                "clave_xghc": o_data.get("clave_itaca", ""),
                "ocupacion_id_itaca": oid
            })
            anadidos.append(cod)

        elif origen == "ambos":
            clave_itaca = o_data.get("clave_itaca", "")
            if clave_itaca and clave_itaca != "—":
                o_db = obtener_ocupacion_trabajo(cod)
                clave_anterior = (o_db.get("clave_xghc") or o_data.get("clave_xghc") or "").strip() if o_db else ""

                actualizar_clave_externa_ocupacion(
                    cod,
                    clave_itaca=clave_itaca,
                    clave_xghc=clave_itaca
                )
                actualizados.append(cod)

                # Propagación automática en cascada a tareas de centro que compartían la clave anterior
                if clave_anterior and clave_anterior != "—" and clave_anterior != clave_itaca:
                    todas_internas = listar_ocupaciones_trabajo()
                    for otra in todas_internas:
                        otra_cod = otra["codigo"]
                        if otra_cod != cod and otra_cod not in codigos_seleccionados:
                            otra_k = (otra.get("clave_xghc") or otra.get("clave_itaca") or "").strip()
                            if otra_k == clave_anterior:
                                actualizar_clave_externa_ocupacion(
                                    otra_cod,
                                    clave_itaca=clave_itaca,
                                    clave_xghc=clave_itaca
                                )
                                etiqueta = f"{otra_cod} ({otra.get('nombre', otra_cod)})"
                                if etiqueta not in actualizados_cascada:
                                    actualizados_cascada.append(etiqueta)

        elif origen == "solo_xghc":
            no_borrados_xghc.append(cod)

    return {
        "status": "ok",
        "anadidos": anadidos,
        "actualizados": actualizados,
        "actualizados_cascada": actualizados_cascada,
        "no_borrados_xghc": no_borrados_xghc,
        "total_anadidos": len(anadidos),
        "total_actualizados": len(actualizados),
        "total_actualizados_cascada": len(actualizados_cascada),
        "total_no_borrados_xghc": len(no_borrados_xghc),
        "total_procesados": len(codigos_seleccionados)
    }


def listar_ocupaciones_trabajo_enriquecidas() -> List[Dict[str, Any]]:
    """
    Devuelve la lista de ocupaciones de trabajo en prep_ocupaciones_trabajo
    enriquecidas con la información de vinculación con el catálogo de ITACA:
    - vinculacion_itaca: {
        'nombre_oficial': str,
        'ensenanza': str,
        'estado': 'sincronizada' | 'desactualizada' | 'no_encontrada' | 'sin_clave',
        'nueva_clave': str (si desactualizada)
      }
    """
    itaca = obtener_fuente_datos("itaca") or {"ocupaciones": []}
    itaca_ocupaciones = itaca.get("ocupaciones", [])

    itaca_by_clave = {}
    itaca_by_nom_ens = {}
    ens_map = {"3": "ESO", "4": "BAC", "5": "FP"}

    for o in itaca_ocupaciones:
        oid = o.get("ocupacion_id", "")
        ncas = o.get("nombre_cas", "")
        ens = o.get("ensenanza", "")
        c_oficial = f"#{oid}#{ncas}#{ens}#"
        itaca_by_clave[c_oficial] = o
        itaca_by_nom_ens[(ncas.strip().lower(), str(ens).strip())] = o

    ocupaciones = listar_ocupaciones_trabajo()
    resultado = []

    for o in ocupaciones:
        item = dict(o)
        clave = (o.get("clave_xghc") or o.get("clave_itaca") or "").strip()
        partes = [p for p in clave.split("#") if p]

        if not clave or clave == "—" or len(partes) < 2:
            item["vinculacion_itaca"] = {
                "nombre_oficial": "—",
                "ensenanza": "—",
                "estado": "sin_clave"
            }
        elif clave in itaca_by_clave:
            it_obj = itaca_by_clave[clave]
            ens_str = ens_map.get(it_obj.get("ensenanza", ""), it_obj.get("ensenanza", ""))
            item["vinculacion_itaca"] = {
                "nombre_oficial": it_obj.get("nombre_cas", ""),
                "ensenanza": ens_str,
                "estado": "sincronizada",
                "clave_oficial": clave
            }
        else:
            c_nom = partes[1].strip().lower()
            c_ens = partes[2].strip() if len(partes) >= 3 else ""
            key_tuple = (c_nom, c_ens)
            if key_tuple in itaca_by_nom_ens:
                it_obj = itaca_by_nom_ens[key_tuple]
                ens_str = ens_map.get(it_obj.get("ensenanza", ""), it_obj.get("ensenanza", ""))
                nueva_clave = f"#{it_obj.get('ocupacion_id')}#{it_obj.get('nombre_cas')}#{it_obj.get('ensenanza')}#"
                item["vinculacion_itaca"] = {
                    "nombre_oficial": it_obj.get("nombre_cas", ""),
                    "ensenanza": ens_str,
                    "estado": "desactualizada",
                    "nueva_clave": nueva_clave
                }
            else:
                item["vinculacion_itaca"] = {
                    "nombre_oficial": partes[1] if len(partes) >= 2 else "—",
                    "ensenanza": ens_map.get(partes[2], partes[2]) if len(partes) >= 3 else "—",
                    "estado": "no_encontrada"
                }

        resultado.append(item)

    return resultado


# ==============================================================================
# Comparativa y Actualización de Aulas (ITACA vs .xghc)
# ==============================================================================

def obtener_comparativa_aulas() -> Dict[str, Any]:
    """
    Compara las aulas de ITACA contra las aulas de trabajo en datos internos (prep_aulas_trabajo).
    Retorna métricas (en_ambos, solo_itaca, solo_xghc, total) y lista de aulas
    con indicador 'misma_clave' (True/False/None), claves externas y badges de alto contraste.
    """
    inicializar_fuentes_si_no_existen()
    itaca = obtener_fuente_datos("itaca") or {"aulas": []}
    itaca_aulas = itaca.get("aulas", [])

    # Mapas de ITACA
    itaca_by_clave = {}
    itaca_by_codigo = {}
    itaca_by_id = {}
    itaca_by_nombre = {}

    for a in itaca_aulas:
        aid = str(a.get("aula_id", "")).strip()
        cod = str(a.get("codigo", "")).strip()
        nom = str(a.get("nombre", "") or cod).strip()
        c_oficial = a.get("clave_itaca") or f"#{cod}#{aid}#"
        a["clave_itaca"] = c_oficial

        if c_oficial:
            itaca_by_clave[c_oficial] = a
        if cod:
            itaca_by_codigo[cod.upper()] = a
        if aid:
            itaca_by_id[aid] = a
        if nom:
            itaca_by_nombre[nom.upper()] = a

    # Aulas internas de trabajo
    aulas_internas = listar_aulas_trabajo()

    resultado_aulas = []
    conteo = {"en_ambos": 0, "solo_itaca": 0, "solo_xghc": 0, "total": 0}
    matched_itaca_claves = set()

    for a_int in aulas_internas:
        cod = a_int["codigo"]
        nom = a_int.get("nombre") or cod
        abrev = a_int.get("abreviatura") or nom
        clave_xghc = (a_int.get("clave_xghc") or "").strip()
        capacidad = a_int.get("capacidad", 0)
        observaciones = a_int.get("observaciones", "")
        dedicada = a_int.get("dedicada", True)

        partes = [p for p in clave_xghc.split("#") if p]
        c_cod = partes[0] if len(partes) >= 1 else cod
        c_aid = partes[1] if len(partes) >= 2 else ""

        it_obj = None

        # 1. Coincidencia exacta por clave de exportación
        if clave_xghc and clave_xghc in itaca_by_clave:
            it_obj = itaca_by_clave[clave_xghc]
        # 2. Coincidencia por código directo
        elif cod.strip().upper() in itaca_by_codigo:
            it_obj = itaca_by_codigo[cod.strip().upper()]
        # 3. Coincidencia por aula_id en clave o en BD
        elif c_aid and c_aid in itaca_by_id:
            it_obj = itaca_by_id[c_aid]
        elif a_int.get("aula_id_itaca") and str(a_int["aula_id_itaca"]).strip() in itaca_by_id:
            it_obj = itaca_by_id[str(a_int["aula_id_itaca"]).strip()]
        # 4. Coincidencia por código extraído de la clave
        elif c_cod and c_cod.strip().upper() in itaca_by_codigo:
            it_obj = itaca_by_codigo[c_cod.strip().upper()]
        # 5. Coincidencia por nombre
        elif nom.strip().upper() in itaca_by_nombre:
            it_obj = itaca_by_nombre[nom.strip().upper()]

        if it_obj:
            it_cod = it_obj.get("codigo", "")
            it_aid = it_obj.get("aula_id", "")
            it_clave = it_obj.get("clave_itaca") or f"#{it_cod}#{it_aid}#"
            matched_itaca_claves.add(it_clave)
            conteo["en_ambos"] += 1
            misma = bool(clave_xghc and clave_xghc == it_clave)

            resultado_aulas.append({
                "codigo": cod,
                "nombre": nom,
                "nombre_itaca": it_obj.get("nombre", nom),
                "abreviatura": abrev,
                "capacidad": capacidad or it_obj.get("capacidad", 0),
                "observaciones": observaciones or it_obj.get("observaciones", ""),
                "dedicada": dedicada,
                "origen": "ambos",
                "misma_clave": misma,
                "clave_itaca": it_clave,
                "clave_xghc": clave_xghc or "—",
                "aula_id_itaca": it_aid,
                "seleccionado": a_int.get("seleccionado", True)
            })
        else:
            conteo["solo_xghc"] += 1
            resultado_aulas.append({
                "codigo": cod,
                "nombre": nom,
                "nombre_itaca": "—",
                "abreviatura": abrev,
                "capacidad": capacidad,
                "observaciones": observaciones,
                "dedicada": dedicada,
                "origen": "solo_xghc",
                "misma_clave": None,
                "clave_itaca": "—",
                "clave_xghc": clave_xghc or "—",
                "aula_id_itaca": "",
                "seleccionado": a_int.get("seleccionado", True)
            })

    # Aulas de ITACA no coincidentes (solo_itaca)
    for it_clave, it_obj in itaca_by_clave.items():
        if it_clave not in matched_itaca_claves:
            conteo["solo_itaca"] += 1
            it_cod = it_obj.get("codigo", "")
            it_nom = it_obj.get("nombre", "") or it_cod
            it_aid = it_obj.get("aula_id", "")

            resultado_aulas.append({
                "codigo": it_cod,
                "nombre": it_nom,
                "nombre_itaca": it_nom,
                "abreviatura": it_cod,
                "capacidad": it_obj.get("capacidad", 0),
                "observaciones": it_obj.get("observaciones", ""),
                "dedicada": True,
                "origen": "solo_itaca",
                "misma_clave": None,
                "clave_itaca": it_clave,
                "clave_xghc": "—",
                "aula_id_itaca": it_aid,
                "seleccionado": False
            })

    conteo["total"] = len(resultado_aulas)
    resultado_aulas.sort(key=lambda x: x.get("codigo", ""))

    return {
        "status": "ok",
        "conteo": conteo,
        "aulas": resultado_aulas
    }


def actualizar_aulas_desde_seleccion(codigos_seleccionados: List[str]) -> Dict[str, Any]:
    """
    Aplica las 3 Reglas del estándar a las aulas seleccionadas:
    - Regla A: Si solo está en ITACA -> Insertar en prep_aulas_trabajo.
    - Regla B: Si está en ambos -> Actualizar clave oficial de ITACA preservando atributos internos.
    - Regla C: Si solo está en .xghc -> NO borrar y reportar aviso.
    """
    comp = obtener_comparativa_aulas()
    aulas_comp = {a["codigo"]: a for a in comp.get("aulas", [])}

    anadidos = []
    actualizados = []
    no_borrados_xghc = []

    for cod in codigos_seleccionados:
        if cod not in aulas_comp:
            continue
        a_data = aulas_comp[cod]
        origen = a_data.get("origen")

        if origen == "solo_itaca":
            insertar_aula_desde_itaca({
                "codigo": cod,
                "nombre": a_data["nombre"],
                "abreviatura": a_data.get("abreviatura", cod),
                "clave_itaca": a_data.get("clave_itaca", ""),
                "clave_xghc": a_data.get("clave_itaca", ""),
                "aula_id_itaca": a_data.get("aula_id_itaca", ""),
                "capacidad": a_data.get("capacidad", 0),
                "observaciones": a_data.get("observaciones", ""),
                "dedicada": True
            })
            anadidos.append(cod)

        elif origen == "ambos":
            clave_itaca = a_data.get("clave_itaca", "")
            if clave_itaca and clave_itaca != "—":
                actualizar_clave_externa_aula(
                    cod,
                    clave_itaca=clave_itaca,
                    clave_xghc=clave_itaca,
                    aula_id_itaca=a_data.get("aula_id_itaca", "")
                )
                actualizados.append(cod)

        elif origen == "solo_xghc":
            no_borrados_xghc.append(cod)

    return {
        "status": "ok",
        "anadidos": anadidos,
        "actualizados": actualizados,
        "no_borrados_xghc": no_borrados_xghc,
        "total_anadidos": len(anadidos),
        "total_actualizados": len(actualizados),
        "total_no_borrados_xghc": len(no_borrados_xghc),
        "total_procesados": len(codigos_seleccionados)
    }


def obtener_comparativa_materias() -> Dict[str, Any]:
    """
    Compara los contenidos de ITACA contra las materias de trabajo en datos internos (prep_materias_trabajo).
    Retorna métricas (en_ambos, solo_itaca, solo_xghc, total) y lista de materias
    con indicador 'misma_clave' (True/False/None), claves externas y denominaciones.
    """
    inicializar_fuentes_si_no_existen()
    itaca = obtener_fuente_datos("itaca") or {"contenidos": [], "cursos": {}}
    itaca_contenidos = itaca.get("contenidos", [])
    itaca_cursos = itaca.get("cursos", {})
    if isinstance(itaca_cursos, list):
        itaca_cursos = {c.get("curso_id"): c for c in itaca_cursos}

    cursos_trabajo_map = {
        str(c["codigo"]): (c.get("nombre_completo") or c.get("nombre") or "")
        for c in listar_cursos_trabajo()
    }

    # Mapas de ITACA
    itaca_by_clave = {}
    itaca_by_cod_cid = {}
    itaca_by_cnt_id = {}
    itaca_by_cod_ens = {}
    itaca_by_codigo = {}

    for cnt in itaca_contenidos:
        cid = cnt.get("curso_id", "")
        c_obj = itaca_cursos.get(cid, {})
        cod = str(cnt.get("codigo", "")).strip()
        ens = str(cnt.get("ensenanza", "")).strip()
        cnt_id = str(cnt.get("contenido_id", "")).strip()
        jerarquia = c_obj.get("jerarquia", "")
        c_oficial = cnt.get("clave_itaca") or f"#{cod}#{ens}#{cid}#{cnt_id}#{jerarquia}#"
        cnt["clave_itaca"] = c_oficial
        cnt["curso_codigo"] = c_obj.get("codigo", "")
        cnt["curso_nombre"] = c_obj.get("nombre_completo") or c_obj.get("nombre_cas", "")

        if c_oficial:
            itaca_by_clave[c_oficial] = cnt
        if cod and cid:
            itaca_by_cod_cid[(cod.upper(), str(cid))] = cnt
        if cnt_id:
            itaca_by_cnt_id[cnt_id] = cnt
        if cod and ens:
            itaca_by_cod_ens[(cod.upper(), ens)] = cnt
        if cod and cod.upper() not in itaca_by_codigo:
            itaca_by_codigo[cod.upper()] = cnt

    # Materias internas de trabajo
    materias_internas = listar_materias_trabajo()

    resultado_materias = []
    conteo = {"en_ambos": 0, "solo_itaca": 0, "solo_xghc": 0, "total": 0}
    matched_itaca_claves = set()

    for m_int in materias_internas:
        cod = m_int["codigo"]
        nom = m_int.get("nombre") or cod
        abrev = m_int.get("abreviatura") or nom
        nom_comp = m_int.get("nombre_completo") or nom
        dpto = m_int.get("departamento") or ""
        clave_xghc = (m_int.get("clave_xghc") or "").strip()

        partes = [p for p in clave_xghc.split("#") if p]
        c_cod = partes[0] if len(partes) >= 1 else ""
        c_ens = partes[1] if len(partes) >= 2 else ""
        c_cid = partes[2] if len(partes) >= 3 else ""
        c_cnt_id = partes[3] if len(partes) >= 4 else ""

        it_obj = None

        # 1. Coincidencia exacta por clave de exportación
        if clave_xghc and clave_xghc in itaca_by_clave:
            it_obj = itaca_by_clave[clave_xghc]
        # 2. Coincidencia por (codigo, curso_id) de la clave
        elif c_cod and c_cid and (c_cod.upper(), str(c_cid)) in itaca_by_cod_cid:
            it_obj = itaca_by_cod_cid[(c_cod.upper(), str(c_cid))]
        # 3. Coincidencia por (codigo, curso_id) de los datos del registro
        elif m_int.get("curso_id") and (cod.upper(), str(m_int["curso_id"])) in itaca_by_cod_cid:
            it_obj = itaca_by_cod_cid[(cod.upper(), str(m_int["curso_id"]))]
        # 4. Coincidencia por token en código compuesto (ej. 0116-5-3476697623)
        elif "-" in cod:
            partes_cod = cod.split("-")
            if len(partes_cod) >= 3 and (partes_cod[0].upper(), partes_cod[2]) in itaca_by_cod_cid:
                it_obj = itaca_by_cod_cid[(partes_cod[0].upper(), partes_cod[2])]
        # 5. Coincidencia por contenido_id de la clave o registro
        if not it_obj:
            if c_cnt_id and c_cnt_id in itaca_by_cnt_id:
                it_obj = itaca_by_cnt_id[c_cnt_id]
            elif m_int.get("contenido_id_itaca") and str(m_int["contenido_id_itaca"]) in itaca_by_cnt_id:
                it_obj = itaca_by_cnt_id[str(m_int["contenido_id_itaca"])]
        # 6. Coincidencia por código directo y enseñanza
        if not it_obj and c_cod and c_ens and (c_cod.upper(), c_ens) in itaca_by_cod_ens:
            it_obj = itaca_by_cod_ens[(c_cod.upper(), c_ens)]
        elif not it_obj and cod.upper() in itaca_by_codigo:
            it_obj = itaca_by_codigo[cod.upper()]

        if it_obj:
            it_clave = it_obj.get("clave_itaca")
            matched_itaca_claves.add(it_clave)
            conteo["en_ambos"] += 1
            misma = bool(clave_xghc and clave_xghc == it_clave)
            cid_res = str(it_obj.get("curso_id") or c_cid or m_int.get("curso_id", ""))
            nombre_mostrar = it_obj.get("nombre_cas") or (nom_comp if nom_comp != cod else abrev) or nom
            curso_nombre_mostrar = (
                it_obj.get("curso_nombre")
                or cursos_trabajo_map.get(cid_res, "")
                or m_int.get("curso_nombre", "")
            )

            resultado_materias.append({
                "codigo": cod,
                "nombre": nombre_mostrar,
                "nombre_itaca": it_obj.get("nombre_cas", nombre_mostrar),
                "abreviatura": abrev,
                "nombre_completo": nom_comp,
                "departamento": dpto,
                "curso_id": cid_res,
                "curso_codigo": it_obj.get("curso_codigo", "") or c_cod or m_int.get("curso_codigo", ""),
                "curso_nombre": curso_nombre_mostrar,
                "ensenanza": it_obj.get("ensenanza", "") or c_ens or m_int.get("ensenanza", ""),
                "contenido_id_itaca": it_obj.get("contenido_id", "") or c_cnt_id,
                "origen": "ambos",
                "misma_clave": misma,
                "clave_itaca": it_clave,
                "clave_xghc": clave_xghc or "—",
                "seleccionado": m_int.get("seleccionado", True)
            })
        else:
            conteo["solo_xghc"] += 1
            cid_res = str(c_cid or m_int.get("curso_id", ""))
            nombre_mostrar = (nom_comp if nom_comp != cod else abrev) or nom
            curso_nombre_mostrar = (
                cursos_trabajo_map.get(cid_res, "")
                or m_int.get("curso_nombre", "")
            )
            resultado_materias.append({
                "codigo": cod,
                "nombre": nombre_mostrar,
                "nombre_itaca": "—",
                "abreviatura": abrev,
                "nombre_completo": nom_comp,
                "departamento": dpto,
                "curso_id": cid_res,
                "curso_codigo": c_cod or m_int.get("curso_codigo", ""),
                "curso_nombre": curso_nombre_mostrar,
                "ensenanza": c_ens or m_int.get("ensenanza", ""),
                "contenido_id_itaca": c_cnt_id or m_int.get("contenido_id_itaca", ""),
                "origen": "solo_xghc",
                "misma_clave": None,
                "clave_itaca": "—",
                "clave_xghc": clave_xghc or "—",
                "seleccionado": m_int.get("seleccionado", True)
            })

    # Materias de ITACA no coincidentes (solo_itaca)
    for it_clave, it_obj in itaca_by_clave.items():
        if it_clave not in matched_itaca_claves:
            conteo["solo_itaca"] += 1
            it_cod = it_obj.get("codigo", "")
            it_cid = it_obj.get("curso_id", "")
            it_ens = it_obj.get("ensenanza", "")
            m_cod = f"{it_cod}-{it_ens}-{it_cid}" if it_cid else it_cod
            it_nom = it_obj.get("nombre_cas", it_cod)
            c_cod = it_obj.get("curso_codigo", "")

            resultado_materias.append({
                "codigo": m_cod,
                "codigo_itaca": it_cod,
                "nombre": it_nom,
                "nombre_itaca": it_nom,
                "abreviatura": it_nom,
                "nombre_completo": f"{it_nom}-{c_cod}" if c_cod else it_nom,
                "departamento": "",
                "curso_id": it_cid,
                "curso_codigo": c_cod,
                "curso_nombre": it_obj.get("curso_nombre", ""),
                "ensenanza": it_ens,
                "contenido_id_itaca": it_obj.get("contenido_id", ""),
                "origen": "solo_itaca",
                "misma_clave": None,
                "clave_itaca": it_clave,
                "clave_xghc": "—",
                "seleccionado": False
            })

    conteo["total"] = len(resultado_materias)
    resultado_materias.sort(key=lambda x: x.get("codigo", ""))

    return {
        "status": "ok",
        "conteo": conteo,
        "materias": resultado_materias
    }


def actualizar_materias_desde_seleccion(codigos_seleccionados: List[str]) -> Dict[str, Any]:
    """
    Aplica las 3 Reglas del estándar a las materias seleccionadas:
    - Regla A: Si solo está en ITACA -> Insertar en prep_materias_trabajo.
    - Regla B: Si está en ambos -> Actualizar clave oficial de ITACA preservando atributos internos.
    - Regla C: Si solo está en .xghc -> NO borrar y reportar aviso.
    """
    comp = obtener_comparativa_materias()
    mats_comp = {m["codigo"]: m for m in comp.get("materias", [])}

    anadidos = []
    actualizados = []
    no_borrados_xghc = []

    for cod in codigos_seleccionados:
        if cod not in mats_comp:
            continue
        m_data = mats_comp[cod]
        origen = m_data.get("origen")

        if origen == "solo_itaca":
            insertar_materia_desde_itaca({
                "codigo": cod,
                "nombre": m_data["nombre"],
                "abreviatura": m_data.get("abreviatura", cod),
                "nombre_completo": m_data.get("nombre_completo", m_data["nombre"]),
                "departamento": m_data.get("departamento", ""),
                "curso_id": m_data.get("curso_id", ""),
                "curso_codigo": m_data.get("curso_codigo", ""),
                "curso_nombre": m_data.get("curso_nombre", ""),
                "ensenanza": m_data.get("ensenanza", ""),
                "contenido_id_itaca": m_data.get("contenido_id_itaca", ""),
                "clave_itaca": m_data.get("clave_itaca", ""),
                "clave_xghc": m_data.get("clave_itaca", "")
            })
            anadidos.append(cod)

        elif origen == "ambos":
            clave_itaca = m_data.get("clave_itaca", "")
            if clave_itaca and clave_itaca != "—":
                actualizar_clave_externa_materia(
                    cod,
                    clave_itaca=clave_itaca,
                    clave_xghc=clave_itaca,
                    contenido_id_itaca=m_data.get("contenido_id_itaca", "")
                )
                actualizados.append(cod)

        elif origen == "solo_xghc":
            no_borrados_xghc.append(cod)

    return {
        "status": "ok",
        "anadidos": anadidos,
        "actualizados": actualizados,
        "no_borrados_xghc": no_borrados_xghc,
        "total_anadidos": len(anadidos),
        "total_actualizados": len(actualizados),
        "total_no_borrados_xghc": len(no_borrados_xghc),
        "total_procesados": len(codigos_seleccionados)
    }


def normalizar_texto_docente(texto: str) -> str:
    """Normaliza texto para comparación fuzzy de nombres de docentes."""
    if not texto:
        return ""
    t = unicodedata.normalize("NFKD", texto)
    t = "".join(c for c in t if not unicodedata.combining(c))
    t = t.upper()
    t = re.sub(r"\bMª\b", "MARIA", t)
    t = re.sub(r"\bMA\.\b", "MARIA", t)
    t = re.sub(r"\bM\.\b", "MARIA", t)
    t = re.sub(r"[^A-Z0-9\s]", " ", t)
    return " ".join(t.split())


def obtener_tokens_docente(texto: str) -> set:
    """Extrae conjunto de palabras clave significativas de un nombre."""
    norm = normalizar_texto_docente(texto)
    stopwords = {"DE", "DEL", "LA", "LAS", "LOS", "I", "Y", "D"}
    return set(w for w in norm.split() if w not in stopwords and len(w) > 1)


def obtener_comparativa_docentes() -> Dict[str, Any]:
    """
    Compara los docentes de ITACA (<docente> y <docente_idioma>) contra los
    datos internos de trabajo (prep_docentes_trabajo cargados de .xghc).
    Utiliza emparejamiento en cascada:
    1. Coincidencia exacta por clave de exportación (clave_xghc == clave_itaca).
    2. Coincidencia por DNI / Documento.
    3. Coincidencia por docente_id extraído de los tokens de clave_xghc.
    4. Coincidencia por tokens de nombre normalizado.
    """
    inicializar_fuentes_si_no_existen()

    itaca = obtener_fuente_datos("itaca") or {"docentes": []}
    itaca_docentes = itaca.get("docentes", [])

    itaca_by_clave = {}
    itaca_by_doc = {}
    itaca_by_doc_id = {}
    itaca_token_list = []

    for d in itaca_docentes:
        c = d.get("clave_itaca", "")
        if c:
            itaca_by_clave[c] = d
        doc = (d.get("documento") or "").strip().upper()
        if doc:
            itaca_by_doc[doc] = d
        did = str(d.get("docente_id") or "").strip()
        if did:
            itaca_by_doc_id[did] = d

        nom = d.get("nombre", "")
        ape1 = d.get("apellido1", "")
        ape2 = d.get("apellido2", "")
        tokens = obtener_tokens_docente(f"{nom} {ape1} {ape2}")
        itaca_token_list.append((d, tokens))

    docentes_internos = listar_docentes_trabajo()
    if not docentes_internos:
        fuente_xghc = obtener_fuente_datos("xghc") or {}
        docentes_internos = fuente_xghc.get("profesores", [])

    resultado_docentes = []
    conteo = {"en_ambos": 0, "solo_itaca": 0, "solo_xghc": 0, "total": 0, "mismas_claves": 0, "distintas_claves": 0}
    matched_itaca_claves = set()

    for d_int in docentes_internos:
        cod = d_int.get("codigo") or d_int.get("nombre") or ""
        nom = d_int.get("nombre") or cod
        abrev = d_int.get("abreviatura") or ""
        nom_comp = d_int.get("nombre_completo") or d_int.get("nombreCompleto") or nom
        dpto = d_int.get("departamento") or ""
        clave_xghc = (d_int.get("clave_xghc") or d_int.get("claveDeExportacion") or "").strip()
        doc_int = (d_int.get("documento") or "").strip().upper()
        doc_id_int = str(d_int.get("docente_id_itaca") or "").strip()

        it_obj = None

        # 1. Coincidencia exacta por clave de exportación
        if clave_xghc and clave_xghc in itaca_by_clave:
            it_obj = itaca_by_clave[clave_xghc]
        # 2. Coincidencia por DNI / Documento
        if not it_obj:
            if cod.upper() in itaca_by_doc:
                it_obj = itaca_by_doc[cod.upper()]
            elif doc_int and doc_int in itaca_by_doc:
                it_obj = itaca_by_doc[doc_int]
        # 3. Coincidencia por docente_id en tokens de clave_xghc o campo
        if not it_obj:
            if clave_xghc:
                partes = clave_xghc.split("#")
                if len(partes) >= 6 and partes[4] and partes[4] in itaca_by_doc_id:
                    it_obj = itaca_by_doc_id[partes[4]]
            if not it_obj and doc_id_int and doc_id_int in itaca_by_doc_id:
                it_obj = itaca_by_doc_id[doc_id_int]
        # 4. Coincidencia por nombre normalizado (tokens)
        if not it_obj:
            tokens_x = obtener_tokens_docente(nom_comp)
            if len(tokens_x) >= 2:
                cands = [item for item in itaca_token_list if tokens_x.issubset(item[1]) or item[1].issubset(tokens_x)]
                if cands:
                    cands.sort(key=lambda item: len(tokens_x.intersection(item[1])), reverse=True)
                    it_obj = cands[0][0]

        if it_obj:
            it_clave = it_obj.get("clave_itaca", "")
            matched_itaca_claves.add(it_clave)
            conteo["en_ambos"] += 1
            misma = bool(clave_xghc and clave_xghc != "—" and clave_xghc.strip() == it_clave.strip())
            if misma:
                conteo["mismas_claves"] += 1
            else:
                conteo["distintas_claves"] += 1

            resultado_docentes.append({
                "codigo": cod,
                "nombre": nom,
                "nombre_completo": nom_comp,
                "nombre_itaca": it_obj.get("nombre_completo") or f"{it_obj.get('apellido1', '')} {it_obj.get('apellido2', '')}, {it_obj.get('nombre', '')}".strip(", "),
                "abreviatura": abrev,
                "departamento": dpto,
                "documento": it_obj.get("documento") or doc_int or cod,
                "docente_id_itaca": it_obj.get("docente_id", ""),
                "tipo_doc": it_obj.get("tipo_doc", "N"),
                "tipo_docente": it_obj.get("tipo_docente", "D"),
                "ensenanza": it_obj.get("ensenanza", ""),
                "idiomas": it_obj.get("idiomas", ""),
                "origen": "ambos",
                "misma_clave": misma,
                "clave_itaca": it_clave,
                "clave_xghc": clave_xghc or "—",
                "seleccionado": d_int.get("seleccionado", True)
            })
        else:
            conteo["solo_xghc"] += 1
            resultado_docentes.append({
                "codigo": cod,
                "nombre": nom,
                "nombre_completo": nom_comp,
                "nombre_itaca": "—",
                "abreviatura": abrev,
                "departamento": dpto,
                "documento": doc_int or (cod if cod.isalnum() and len(cod) in (9, 10) else ""),
                "docente_id_itaca": doc_id_int,
                "tipo_doc": d_int.get("tipo_doc", "N"),
                "tipo_docente": d_int.get("tipo_docente", "D"),
                "ensenanza": d_int.get("ensenanza", ""),
                "idiomas": d_int.get("idiomas", ""),
                "origen": "solo_xghc",
                "misma_clave": None,
                "clave_itaca": "—",
                "clave_xghc": clave_xghc or "—",
                "seleccionado": False
            })

    # Docentes exclusivos de ITACA
    for d_it in itaca_docentes:
        it_clave = d_it.get("clave_itaca", "")
        if it_clave not in matched_itaca_claves:
            conteo["solo_itaca"] += 1
            doc_cod = d_it.get("documento") or d_it.get("docente_id")
            nom_it = d_it.get("nombre_completo") or f"{d_it.get('apellido1', '')} {d_it.get('apellido2', '')}, {d_it.get('nombre', '')}".strip(", ")
            resultado_docentes.append({
                "codigo": doc_cod,
                "nombre": nom_it,
                "nombre_completo": nom_it,
                "nombre_itaca": nom_it,
                "abreviatura": "",
                "departamento": "",
                "documento": d_it.get("documento", ""),
                "docente_id_itaca": d_it.get("docente_id", ""),
                "tipo_doc": d_it.get("tipo_doc", "N"),
                "tipo_docente": d_it.get("tipo_docente", "D"),
                "ensenanza": d_it.get("ensenanza", ""),
                "idiomas": d_it.get("idiomas", ""),
                "origen": "solo_itaca",
                "misma_clave": None,
                "clave_itaca": it_clave,
                "clave_xghc": "—",
                "seleccionado": False
            })

    conteo["total"] = len(resultado_docentes)
    resultado_docentes.sort(key=lambda x: x.get("nombre_completo") or x.get("codigo", ""))

    return {
        "status": "ok",
        "conteo": conteo,
        "docentes": resultado_docentes
    }


def actualizar_docentes_desde_seleccion(codigos_seleccionados: List[str]) -> Dict[str, Any]:
    """
    Aplica las 3 Reglas del estándar a los docentes seleccionados:
    - Regla A: Si solo está en ITACA -> Insertar en prep_docentes_trabajo con 100% disponibilidad.
    - Regla B: Si está en ambos -> Actualizar clave oficial de ITACA preservando atributos internos (departamento, abreviatura, tutorías).
    - Regla C: Si solo está en .xghc -> NO borrar y reportar aviso.
    """
    comp = obtener_comparativa_docentes()
    docs_comp = {d["codigo"]: d for d in comp.get("docentes", [])}

    anadidos = []
    actualizados = []
    no_borrados_xghc = []

    for cod in codigos_seleccionados:
        if cod not in docs_comp:
            continue
        d_data = docs_comp[cod]
        origen = d_data.get("origen")

        if origen == "solo_itaca":
            insertar_docente_desde_itaca({
                "codigo": cod,
                "nombre": d_data["nombre"],
                "abreviatura": d_data.get("abreviatura", ""),
                "nombre_completo": d_data.get("nombre_completo", d_data["nombre"]),
                "departamento": d_data.get("departamento", ""),
                "documento": d_data.get("documento", ""),
                "docente_id_itaca": d_data.get("docente_id_itaca", ""),
                "tipo_doc": d_data.get("tipo_doc", "N"),
                "tipo_docente": d_data.get("tipo_docente", "D"),
                "ensenanza": d_data.get("ensenanza", ""),
                "idiomas": d_data.get("idiomas", ""),
                "clave_itaca": d_data.get("clave_itaca", ""),
                "clave_xghc": d_data.get("clave_itaca", "")
            })
            anadidos.append(cod)

        elif origen == "ambos":
            clave_itaca = d_data.get("clave_itaca", "")
            if clave_itaca and clave_itaca != "—":
                actualizar_clave_externa_docente(
                    cod,
                    clave_itaca=clave_itaca,
                    clave_xghc=clave_itaca,
                    docente_id_itaca=d_data.get("docente_id_itaca", ""),
                    documento=d_data.get("documento", ""),
                    tipo_doc=d_data.get("tipo_doc", ""),
                    tipo_docente=d_data.get("tipo_docente", ""),
                    ensenanza=d_data.get("ensenanza", ""),
                    idiomas=d_data.get("idiomas", "")
                )
                actualizados.append(cod)

        elif origen == "solo_xghc":
            no_borrados_xghc.append(cod)

    return {
        "status": "ok",
        "anadidos": anadidos,
        "actualizados": actualizados,
        "no_borrados_xghc": no_borrados_xghc,
        "total_anadidos": len(anadidos),
        "total_actualizados": len(actualizados),
        "total_no_borrados_xghc": len(no_borrados_xghc),
        "total_procesados": len(codigos_seleccionados)
    }



def generar_tabla_grupos_desde_seleccion(codigos_seleccionados: List[str], sobrescribir_plantilla: bool = False) -> Dict[str, Any]:
    """
    Toma la lista de códigos de grupo seleccionados y genera/actualiza
    la tabla de grupos de trabajo en SQLite con su tutor, aula y plantilla inicial.
    """
    inicializar_fuentes_si_no_existen()

    itaca = obtener_fuente_datos("itaca") or {"grupos": [], "docentes": []}
    xghc = obtener_fuente_datos("xghc") or {"grupos": []}

    itaca_map = {g["codigo"]: g for g in itaca.get("grupos", [])}
    xghc_map = {g["nombre"]: g for g in xghc.get("grupos", [])}
    
    # Mapeo rápido de docentes ITACA para resolver nombres de tutor si viene DNI
    docentes_map = {}
    for d in itaca.get("docentes", []):
        docentes_map[d["docente_id"]] = d["nombre_completo"]
        docentes_map[d["documento"]] = d["nombre_completo"]

    grupos_a_guardar = []
    set_seleccionados = set(codigos_seleccionados)

    # Todos los grupos potenciales
    todos_codigos = sorted(set(list(itaca_map.keys()) + list(xghc_map.keys())))

    for cod in todos_codigos:
        g_it = itaca_map.get(cod)
        g_xg = xghc_map.get(cod)
        es_seleccionado = cod in set_seleccionados

        if g_it and g_xg:
            origen = "ambos"
        elif g_it:
            origen = "solo_itaca"
        else:
            origen = "solo_xghc"

        clave_itaca = f"#{g_it['codigo']}#{g_it.get('ensenanza', '')}#{g_it.get('grupo_id', '')}#" if g_it else ""
        clave_xghc = g_xg.get("claveDeExportacion", "") if g_xg else ""

        # Aula de referencia: de XGHC si existe
        aula_def = g_xg.get("aula", "") if g_xg else ""

        # Tutor: de XGHC si existe
        tutor_id_def = g_xg.get("profesorTutor", "") if g_xg else ""
        tutor_nom_def = docentes_map.get(tutor_id_def, tutor_id_def) if tutor_id_def else ""

        # Plantilla: de XGHC si existe
        plantilla_def = g_xg.get("plantilla", {}) if g_xg else {}

        grupos_a_guardar.append({
            "codigo": cod,
            "nombre": g_it["nombre"] if g_it else (g_xg.get("abreviatura") or cod),
            "curso_codigo": g_it.get("curso_codigo", "") if g_it else "",
            "curso_nombre": g_it.get("curso_nombre", "") if g_it else "",
            "ensenanza": g_it.get("ensenanza", "") if g_it else "",
            "clave_itaca": clave_itaca,
            "clave_xghc": clave_xghc,
            "aula_codigo": aula_def,
            "tutor_id": tutor_id_def,
            "tutor_nombre": tutor_nom_def,
            "plantilla": plantilla_def,
            "seleccionado": es_seleccionado,
            "origen": origen
        })

    guardar_grupos_trabajo(grupos_a_guardar, sobrescribir_plantilla=sobrescribir_plantilla)
    
    return {
        "status": "ok",
        "total_procesados": len(grupos_a_guardar),
        "total_seleccionados": len(set_seleccionados)
    }


def obtener_recursos_disponibles() -> Dict[str, Any]:
    """
    Devuelve las listas de aulas y docentes disponibles para los desplegables.
    Pobladas principalmente de ITACA (y aulas complementarias de XGHC si procede).
    """
    inicializar_fuentes_si_no_existen()

    itaca = obtener_fuente_datos("itaca") or {}
    xghc = obtener_fuente_datos("xghc") or {}

    # 1. Aulas
    aulas_map = {}
    for a in itaca.get("aulas", []):
        aulas_map[a["codigo"]] = {
            "codigo": a["codigo"],
            "nombre": a.get("nombre", a["codigo"]),
            "capacidad": a.get("capacidad", 0)
        }
    # Aulas ficticias o especiales de XGHC si no están en ITACA
    for a in xghc.get("aulas", []):
        cod = a["nombre"]
        if cod not in aulas_map:
            aulas_map[cod] = {
                "codigo": cod,
                "nombre": a.get("abreviatura", cod),
                "capacidad": 0
            }

    aulas_lista = sorted(list(aulas_map.values()), key=lambda x: x["codigo"])

    # 2. Docentes / Tutores
    docentes_map = {}
    for d in itaca.get("docentes", []):
        key = d.get("documento") or d.get("docente_id")
        docentes_map[key] = {
            "id": key,
            "docente_id": d.get("docente_id", ""),
            "documento": d.get("documento", ""),
            "nombre_completo": d.get("nombre_completo", ""),
            "apellidos": f"{d.get('apellido1', '')} {d.get('apellido2', '')}".strip(),
            "nombre": d.get("nombre", "")
        }

    # Profesores de XGHC que puedan ser códigos provisionales (ej. 26FOL2)
    for p in xghc.get("profesores", []):
        cod = p.get("nombre")
        if cod and cod not in docentes_map:
            docentes_map[cod] = {
                "id": cod,
                "docente_id": cod,
                "documento": cod,
                "nombre_completo": p.get("nombreCompleto") or cod,
                "apellidos": p.get("abreviatura") or cod,
                "nombre": ""
            }

    # Docentes de trabajo (si existen, enriquecer o sobreescribir con datos actualizados)
    for d in listar_docentes_trabajo():
        cod = d["codigo"]
        docentes_map[cod] = {
            "id": cod,
            "docente_id": d.get("docente_id_itaca") or cod,
            "documento": d.get("documento") or cod,
            "nombre_completo": d.get("nombre_completo") or d.get("nombre") or cod,
            "apellidos": d.get("abreviatura") or cod,
            "nombre": d.get("nombre") or cod
        }

    docentes_lista = sorted(list(docentes_map.values()), key=lambda x: x["nombre_completo"])

    departamentos_lista = [
        {
            "codigo": d["codigo"],
            "nombre": d["nombre"],
            "nombre_completo": d.get("nombre_completo") or d["nombre"]
        }
        for d in listar_departamentos_trabajo()
    ]

    return {
        "aulas": aulas_lista,
        "docentes": docentes_lista,
        "departamentos": departamentos_lista
    }


def _construir_visor_plantilla(plantilla: Dict[str, str], sesiones: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
    """Construye la matriz semanal (L-V x sesiones) para el visor estilo Peñalara."""
    dias_semana = [
        {"dia": 0, "letra": "L", "nombre": "Lunes"},
        {"dia": 1, "letra": "M", "nombre": "Martes"},
        {"dia": 2, "letra": "X", "nombre": "Miércoles"},
        {"dia": 3, "letra": "J", "nombre": "Jueves"},
        {"dia": 4, "letra": "V", "nombre": "Viernes"},
    ]

    lista_sesiones = sesiones if sesiones is not None else SESIONES_LECTIVAS
    filas = []
    for ses in lista_sesiones:
        num = ses["num"]
        tramo_idx = ses["tramo_idx"]
        hora = ses["hora"]
        es_tarde = ses["es_tarde"]

        celdas_dias = {}
        for d in dias_semana:
            dia_num = d["dia"]
            key = f"{dia_num}_{tramo_idx}"
            estado = plantilla.get(key, "disponible") or "disponible"
            celdas_dias[str(dia_num)] = estado

        filas.append({
            "num": num,
            "tramo_idx": tramo_idx,
            "hora": hora,
            "hora_inicio": ses.get("hora_inicio", hora.split(" - ")[0]),
            "hora_fin": ses.get("hora_fin", hora.split(" - ")[-1]),
            "es_tarde": es_tarde,
            "dias": celdas_dias
        })

    return {
        "dias_encabezado": dias_semana,
        "recreos": RECREOS,
        "filas": filas
    }


def _alternar_estado_en_plantilla(
    plantilla_actual: Dict[str, str],
    dia: int,
    tramo_idx: int,
    nuevo_estado: Optional[str] = None
) -> Tuple[Dict[str, str], str]:
    """Alterna o establece el estado de un tramo en una copia de la plantilla."""
    plantilla = dict(plantilla_actual)
    key = f"{dia}_{tramo_idx}"
    actual = plantilla.get(key, "disponible")
    ciclo = {
        "disponible": "prohibido",
        "prohibido": "preferentementeNo2",
        "preferentementeNo2": "preferentementeNo",
        "preferentementeNo": "disponible"
    }
    estado_final = nuevo_estado if nuevo_estado else ciclo.get(actual, "prohibido")
    if estado_final == "disponible":
        plantilla.pop(key, None)
    else:
        plantilla[key] = estado_final
    return plantilla, estado_final


def _cambiar_bloque_en_plantilla(
    plantilla_actual: Dict[str, str],
    tipo: str,
    valor: Optional[int] = None,
    nuevo_estado: Optional[str] = None
) -> Tuple[Dict[str, str], str, int]:
    """Aplica un cambio en bloque (todo, columna, fila) sobre una copia de la plantilla."""
    plantilla = dict(plantilla_actual)
    ciclo = {
        "disponible": "prohibido",
        "prohibido": "preferentementeNo2",
        "preferentementeNo2": "preferentementeNo",
        "preferentementeNo": "disponible"
    }

    celdas_afectadas = []
    if tipo == "todo":
        for dia in range(5):
            for ses in SESIONES_LECTIVAS:
                celdas_afectadas.append((dia, ses["tramo_idx"]))
    elif tipo == "columna":
        dia = int(valor)
        for ses in SESIONES_LECTIVAS:
            celdas_afectadas.append((dia, ses["tramo_idx"]))
    elif tipo == "fila":
        ses_num = int(valor)
        tramo_idx = SESION_A_TRAMO.get(ses_num, 0)
        for dia in range(5):
            celdas_afectadas.append((dia, tramo_idx))
    else:
        raise ValueError(f"Tipo de bloque desconocido: {tipo}")

    if not nuevo_estado:
        estados_actuales = [plantilla.get(f"{d}_{t}", "disponible") for d, t in celdas_afectadas]
        if len(set(estados_actuales)) == 1:
            nuevo_estado = ciclo.get(estados_actuales[0], "prohibido")
        elif any(s != "prohibido" for s in estados_actuales):
            nuevo_estado = "prohibido"
        else:
            nuevo_estado = "preferentementeNo2"

    for dia, tramo_idx in celdas_afectadas:
        key = f"{dia}_{tramo_idx}"
        if nuevo_estado == "disponible":
            plantilla.pop(key, None)
        else:
            plantilla[key] = nuevo_estado

    return plantilla, nuevo_estado, len(celdas_afectadas)


def _aplicar_patron_en_plantilla(plantilla_actual: Dict[str, str], patron: str) -> Dict[str, str]:
    """Aplica un patrón rápido (solo_manana, solo_tarde, todo_disponible) a una plantilla."""
    plantilla = dict(plantilla_actual)
    tramos_tarde = [10, 11, 12, 14, 15, 16]
    tramos_manana = [0, 1, 2, 4, 5, 6, 8]

    if patron == "solo_manana":
        for dia in range(5):
            for t in tramos_tarde:
                plantilla[f"{dia}_{t}"] = "prohibido"
    elif patron == "solo_tarde":
        for dia in range(5):
            for t in tramos_manana:
                plantilla[f"{dia}_{t}"] = "prohibido"
    elif patron == "todo_disponible":
        plantilla = {}
    return plantilla


def obtener_plantilla_grupo_para_visor(codigo: str) -> Dict[str, Any]:
    """Genera la matriz semanal de disponibilidad para el grupo especificado."""
    inicializar_fuentes_si_no_existen()
    grupos = {g["codigo"]: g for g in listar_grupos_trabajo()}
    g = grupos.get(codigo)
    plantilla = g.get("plantilla", {}) if g else {}
    visor = _construir_visor_plantilla(plantilla)
    return {
        "grupo_codigo": codigo,
        "grupo_nombre": g.get("nombre", codigo) if g else codigo,
        "aula": g.get("aula_codigo", "") if g else "",
        "tutor": g.get("tutor_nombre", "") if g else "",
        **visor
    }


def alternar_estado_tramo(codigo: str, dia: int, tramo_idx: int, nuevo_estado: Optional[str] = None) -> Dict[str, Any]:
    """Modifica el estado de un tramo en la plantilla horaria del grupo."""
    grupos = {g["codigo"]: g for g in listar_grupos_trabajo()}
    g = grupos.get(codigo)
    if not g:
        raise ValueError(f"No existe el grupo {codigo} en la tabla de trabajo")
    plantilla, estado_final = _alternar_estado_en_plantilla(g.get("plantilla", {}), dia, tramo_idx, nuevo_estado)
    actualizar_plantilla_grupo(codigo, plantilla)
    return {
        "status": "ok",
        "codigo": codigo,
        "dia": dia,
        "tramo_idx": tramo_idx,
        "nuevo_estado": estado_final
    }


def cambiar_bloque_plantilla(codigo: str, tipo: str, valor: Optional[int] = None, nuevo_estado: Optional[str] = None) -> Dict[str, Any]:
    """Modifica el estado en bloque de la plantilla horaria de un grupo."""
    grupos = {g["codigo"]: g for g in listar_grupos_trabajo()}
    g = grupos.get(codigo)
    if not g:
        raise ValueError(f"No existe el grupo {codigo} en la tabla de trabajo")
    plantilla, estado_final, total = _cambiar_bloque_en_plantilla(g.get("plantilla", {}), tipo, valor, nuevo_estado)
    actualizar_plantilla_grupo(codigo, plantilla)
    return {
        "status": "ok",
        "codigo": codigo,
        "tipo": tipo,
        "valor": valor,
        "nuevo_estado": estado_final,
        "total_afectadas": total
    }


def aplicar_patron_horario(codigo: str, patron: str) -> Dict[str, Any]:
    """Aplica patrones rápidos a un grupo."""
    grupos = {g["codigo"]: g for g in listar_grupos_trabajo()}
    g = grupos.get(codigo)
    if not g:
        raise ValueError(f"No existe el grupo {codigo}")
    plantilla = _aplicar_patron_en_plantilla(g.get("plantilla", {}), patron)
    actualizar_plantilla_grupo(codigo, plantilla)
    return {"status": "ok", "patron": patron, "codigo": codigo}


def obtener_plantilla_docente_para_visor(codigo: str) -> Dict[str, Any]:
    """
    Genera la matriz semanal de disponibilidad para el docente especificado,
    incluyendo contexto por celda:
    - prefijado_otro: True si el docente tiene ese tramo 'fijado' en alguna complementaria, reunión o guardia.
    - prohibido_origen: True si existe conflicto (tramo prohibido en docente pero fijado en otra entidad, o fijado múltiple).
    """
    inicializar_fuentes_si_no_existen()
    docentes = {d["codigo"]: d for d in listar_docentes_trabajo()}
    d = docentes.get(codigo)
    plantilla = d.get("plantilla", {}) if d else {}

    ocupaciones_map = {o["codigo"]: o.get("nombre") or o["codigo"] for o in listar_ocupaciones_trabajo()}
    prefijados_otros: Dict[str, List[str]] = {}

    for comp in listar_complementarias_trabajo():
        if comp.get("profesor") != codigo:
            continue
        nom_o = ocupaciones_map.get(comp.get("tarea", ""), comp.get("tarea", ""))
        for k, est in (comp.get("plantilla") or {}).items():
            if est == "fijado":
                prefijados_otros.setdefault(k, []).append(f"comp. {nom_o}")

    for reu in listar_reuniones_trabajo():
        if codigo not in (reu.get("integrantes") or []):
            continue
        nom_r = reu.get("nombre") or reu.get("codigo", "")
        for k, est in (reu.get("plantilla") or {}).items():
            if est == "fijado":
                prefijados_otros.setdefault(k, []).append(f"reunión {nom_r}")

    for grd in listar_guardias_trabajo():
        nom_g = grd.get("nombre") or grd.get("codigo", "")
        for integ in (grd.get("integrantes") or []):
            if integ.get("profesor") != codigo:
                continue
            for k, est in (integ.get("plantilla") or {}).items():
                if est == "fijado":
                    prefijados_otros.setdefault(k, []).append(f"guardia {nom_g}")

    visor = _construir_visor_plantilla(plantilla)
    for fila in visor["filas"]:
        tramo_idx = fila["tramo_idx"]
        contextos = {}
        for dia_obj in visor["dias_encabezado"]:
            dia_str = str(dia_obj["dia"])
            key = f"{dia_str}_{tramo_idx}"
            motivos_pref = prefijados_otros.get(key, [])
            conflicto = (plantilla.get(key) == "prohibido" and len(motivos_pref) > 0) or len(motivos_pref) > 1
            motivo_proh = ""
            if plantilla.get(key) == "prohibido" and len(motivos_pref) > 0:
                motivo_proh = f"Conflicto: prohibido en profesor y prefijado en {', '.join(motivos_pref)}"
            elif len(motivos_pref) > 1:
                motivo_proh = f"Conflicto: prefijado múltiple ({', '.join(motivos_pref)})"
            contextos[dia_str] = {
                "prohibido_origen": conflicto,
                "motivo_prohibido": motivo_proh,
                "prefijado_otro": len(motivos_pref) > 0 and not conflicto,
                "motivo_prefijado": f"Prefijado en {', '.join(motivos_pref[:2])}{'...' if len(motivos_pref) > 2 else ''}" if motivos_pref else ""
            }
        fila["contextos"] = contextos

    return {
        "docente_codigo": codigo,
        "docente_nombre": (d.get("nombre_completo") or d.get("nombre") or codigo) if d else codigo,
        "abreviatura": d.get("abreviatura", "") if d else "",
        "departamento": d.get("departamento", "") if d else "",
        "tutorias": d.get("tutorias", "") if d else "",
        **visor
    }


def alternar_estado_tramo_docente(codigo: str, dia: int, tramo_idx: int, nuevo_estado: Optional[str] = None) -> Dict[str, Any]:
    """Modifica el estado de un tramo en la plantilla horaria de un docente."""
    docentes = {d["codigo"]: d for d in listar_docentes_trabajo()}
    d = docentes.get(codigo)
    if not d:
        raise ValueError(f"No existe el docente {codigo} en la tabla de trabajo")
    plantilla, estado_final = _alternar_estado_en_plantilla(d.get("plantilla", {}), dia, tramo_idx, nuevo_estado)
    actualizar_plantilla_docente(codigo, plantilla)
    return {
        "status": "ok",
        "codigo": codigo,
        "dia": dia,
        "tramo_idx": tramo_idx,
        "nuevo_estado": estado_final
    }


def cambiar_bloque_plantilla_docente(codigo: str, tipo: str, valor: Optional[int] = None, nuevo_estado: Optional[str] = None) -> Dict[str, Any]:
    """Modifica el estado en bloque de la plantilla horaria de un docente."""
    docentes = {d["codigo"]: d for d in listar_docentes_trabajo()}
    d = docentes.get(codigo)
    if not d:
        raise ValueError(f"No existe el docente {codigo} en la tabla de trabajo")
    plantilla, estado_final, total = _cambiar_bloque_en_plantilla(d.get("plantilla", {}), tipo, valor, nuevo_estado)
    actualizar_plantilla_docente(codigo, plantilla)
    return {
        "status": "ok",
        "codigo": codigo,
        "tipo": tipo,
        "valor": valor,
        "nuevo_estado": estado_final,
        "total_afectadas": total
    }


def aplicar_patron_horario_docente(codigo: str, patron: str) -> Dict[str, Any]:
    """Aplica patrones rápidos a un docente."""
    docentes = {d["codigo"]: d for d in listar_docentes_trabajo()}
    d = docentes.get(codigo)
    if not d:
        raise ValueError(f"No existe el docente {codigo}")
    plantilla = _aplicar_patron_en_plantilla(d.get("plantilla", {}), patron)
    actualizar_plantilla_docente(codigo, plantilla)
    return {"status": "ok", "patron": patron, "codigo": codigo}


def obtener_plantilla_aula_para_visor(codigo: str) -> Dict[str, Any]:
    """Genera la matriz semanal de disponibilidad para el aula especificada (solo disponible / prohibido)."""
    inicializar_fuentes_si_no_existen()
    a = obtener_aula_trabajo(codigo)
    plantilla = a.get("plantilla", {}) if a else {}
    visor = _construir_visor_plantilla(plantilla)
    return {
        "aula_codigo": codigo,
        "aula_nombre": a.get("nombre", codigo) if a else codigo,
        "abreviatura": a.get("abreviatura", "") if a else "",
        "dedicada": a.get("dedicada", True) if a else True,
        **visor
    }


def alternar_estado_tramo_aula(codigo: str, dia: int, tramo_idx: int, nuevo_estado: Optional[str] = None) -> Dict[str, Any]:
    """Alterna entre 'disponible' y 'prohibido' para una celda de la plantilla de un aula."""
    a = obtener_aula_trabajo(codigo)
    if not a:
        raise ValueError(f"No existe el aula {codigo} en la tabla de trabajo")
    plantilla = dict(a.get("plantilla", {}))
    key = f"{dia}_{tramo_idx}"
    actual = plantilla.get(key, "disponible")
    if nuevo_estado in ("disponible", "prohibido"):
        estado_final = nuevo_estado
    else:
        estado_final = "prohibido" if actual == "disponible" else "disponible"

    if estado_final == "disponible":
        plantilla.pop(key, None)
    else:
        plantilla[key] = "prohibido"

    actualizar_plantilla_aula(codigo, plantilla)
    return {
        "status": "ok",
        "codigo": codigo,
        "dia": dia,
        "tramo_idx": tramo_idx,
        "nuevo_estado": estado_final
    }


def cambiar_bloque_plantilla_aula(codigo: str, tipo: str, valor: Optional[int] = None, nuevo_estado: Optional[str] = None) -> Dict[str, Any]:
    """Modifica en bloque (todo, columna, fila) entre 'disponible' y 'prohibido' para un aula."""
    a = obtener_aula_trabajo(codigo)
    if not a:
        raise ValueError(f"No existe el aula {codigo} en la tabla de trabajo")
    plantilla = dict(a.get("plantilla", {}))

    celdas_afectadas = []
    if tipo == "todo":
        for dia in range(5):
            for ses in SESIONES_LECTIVAS:
                celdas_afectadas.append((dia, ses["tramo_idx"]))
    elif tipo == "columna":
        dia = int(valor)
        for ses in SESIONES_LECTIVAS:
            celdas_afectadas.append((dia, ses["tramo_idx"]))
    elif tipo == "fila":
        ses_num = int(valor)
        tramo_idx = SESION_A_TRAMO.get(ses_num, 0)
        for dia in range(5):
            celdas_afectadas.append((dia, tramo_idx))
    else:
        raise ValueError(f"Tipo de bloque desconocido: {tipo}")

    if nuevo_estado in ("disponible", "prohibido"):
        estado_final = nuevo_estado
    else:
        estados_actuales = [plantilla.get(f"{d}_{t}", "disponible") for d, t in celdas_afectadas]
        estado_final = "disponible" if all(s == "prohibido" for s in estados_actuales) else "prohibido"

    for dia, tramo_idx in celdas_afectadas:
        key = f"{dia}_{tramo_idx}"
        if estado_final == "disponible":
            plantilla.pop(key, None)
        else:
            plantilla[key] = "prohibido"

    actualizar_plantilla_aula(codigo, plantilla)
    return {
        "status": "ok",
        "codigo": codigo,
        "tipo": tipo,
        "valor": valor,
        "nuevo_estado": estado_final,
        "total_afectadas": len(celdas_afectadas)
    }


def aplicar_patron_horario_aula(codigo: str, patron: str) -> Dict[str, Any]:
    """Aplica patrones rápidos ('solo_manana', 'solo_tarde', 'todo_disponible') a un aula."""
    a = obtener_aula_trabajo(codigo)
    if not a:
        raise ValueError(f"No existe el aula {codigo}")
    plantilla = _aplicar_patron_en_plantilla(a.get("plantilla", {}), patron)
    actualizar_plantilla_aula(codigo, plantilla)
    return {"status": "ok", "patron": patron, "codigo": codigo}


def obtener_plantilla_guardia_para_visor(codigo: str) -> Dict[str, Any]:
    """
    Genera la matriz semanal de disponibilidad para un servicio de guardia (lectivo o recreos),
    sombreando en rojo las celdas prohibidas en su ocupación asociada (tipo_tarea).
    """
    inicializar_fuentes_si_no_existen()
    g = obtener_guardia_trabajo(codigo)
    if not g:
        raise ValueError(f"No existe la guardia {codigo}")
    en_recreos = bool(g.get("en_recreos", False))
    sesiones = SESIONES_RECREO if en_recreos else SESIONES_LECTIVAS
    visor = _construir_visor_plantilla(g.get("plantilla", {}), sesiones=sesiones)

    tarea_cod = g.get("tipo_tarea", "") or "G"
    ocupacion = obtener_ocupacion_trabajo(tarea_cod)
    if not ocupacion and tarea_cod == "G":
        # Respaldo por si la ocupación de guardia está registrada por nombre 'GUARDIA'
        for o in listar_ocupaciones_trabajo():
            if (o.get("nombre") or "").strip().upper() == "GUARDIA":
                ocupacion = o
                break
    ocup_plantilla = (ocupacion or {}).get("plantilla") or {}
    ocup_nombre = (ocupacion or {}).get("nombre") or tarea_cod

    for fila in visor["filas"]:
        tramo_idx = fila["tramo_idx"]
        contextos = {}
        for d in visor["dias_encabezado"]:
            dia_str = str(d["dia"])
            key = f"{dia_str}_{tramo_idx}"
            proh = ocup_plantilla.get(key) == "prohibido"
            contextos[dia_str] = {
                "prohibido_origen": proh,
                "motivo_prohibido": f"Prohibido en ocupación ({ocup_nombre})" if proh else "",
                "prefijado_otro": False,
                "motivo_prefijado": ""
            }
        fila["contextos"] = contextos

    huecos = calcular_huecos_guardia(g)
    return {
        "guardia_codigo": codigo,
        "guardia_nombre": g.get("nombre", codigo),
        "en_recreos": en_recreos,
        "lectiva": bool(g.get("lectiva", False)),
        "huecos_cubrir": huecos,
        **visor
    }


def alternar_estado_tramo_guardia(codigo: str, dia: int, tramo_idx: int, nuevo_estado: Optional[str] = None) -> Dict[str, Any]:
    """Alterna entre 'disponible' y 'prohibido' para una celda de la plantilla de una guardia."""
    g = obtener_guardia_trabajo(codigo)
    if not g:
        raise ValueError(f"No existe la guardia {codigo}")
    plantilla = dict(g.get("plantilla", {}))
    key = f"{dia}_{tramo_idx}"
    actual = plantilla.get(key, "disponible")
    if nuevo_estado in ("disponible", "prohibido"):
        estado_final = nuevo_estado
    else:
        estado_final = "prohibido" if actual == "disponible" else "disponible"

    if estado_final == "disponible":
        plantilla.pop(key, None)
    else:
        plantilla[key] = "prohibido"

    actualizar_plantilla_guardia(codigo, plantilla)
    g["plantilla"] = plantilla
    huecos = calcular_huecos_guardia(g)
    return {
        "status": "ok",
        "codigo": codigo,
        "dia": dia,
        "tramo_idx": tramo_idx,
        "nuevo_estado": estado_final,
        "huecos_cubrir": huecos
    }


def cambiar_bloque_plantilla_guardia(codigo: str, tipo: str, valor: Optional[int] = None, nuevo_estado: Optional[str] = None) -> Dict[str, Any]:
    """Modifica en bloque (todo, columna, fila) entre 'disponible' y 'prohibido' para una guardia."""
    g = obtener_guardia_trabajo(codigo)
    if not g:
        raise ValueError(f"No existe la guardia {codigo}")
    plantilla = dict(g.get("plantilla", {}))
    en_recreos = bool(g.get("en_recreos", False))
    sesiones = SESIONES_RECREO if en_recreos else SESIONES_LECTIVAS
    num_a_tramo = {s["num"]: s["tramo_idx"] for s in sesiones}

    celdas_afectadas = []
    if tipo == "todo":
        for dia in range(5):
            for ses in sesiones:
                celdas_afectadas.append((dia, ses["tramo_idx"]))
    elif tipo == "columna":
        dia = int(valor)
        for ses in sesiones:
            celdas_afectadas.append((dia, ses["tramo_idx"]))
    elif tipo == "fila":
        ses_num = int(valor)
        tramo_idx = num_a_tramo.get(ses_num, sesiones[0]["tramo_idx"])
        for dia in range(5):
            celdas_afectadas.append((dia, tramo_idx))
    else:
        raise ValueError(f"Tipo de bloque desconocido: {tipo}")

    if nuevo_estado in ("disponible", "prohibido"):
        estado_final = nuevo_estado
    else:
        estados_actuales = [plantilla.get(f"{d}_{t}", "disponible") for d, t in celdas_afectadas]
        estado_final = "disponible" if all(s == "prohibido" for s in estados_actuales) else "prohibido"

    for dia, tramo_idx in celdas_afectadas:
        key = f"{dia}_{tramo_idx}"
        if estado_final == "disponible":
            plantilla.pop(key, None)
        else:
            plantilla[key] = "prohibido"

    actualizar_plantilla_guardia(codigo, plantilla)
    g["plantilla"] = plantilla
    huecos = calcular_huecos_guardia(g)
    return {
        "status": "ok",
        "codigo": codigo,
        "tipo": tipo,
        "valor": valor,
        "nuevo_estado": estado_final,
        "total_afectadas": len(celdas_afectadas),
        "huecos_cubrir": huecos
    }


def aplicar_patron_horario_guardia(codigo: str, patron: str) -> Dict[str, Any]:
    """Aplica patrones rápidos ('solo_manana', 'solo_tarde', 'todo_disponible') a una guardia."""
    g = obtener_guardia_trabajo(codigo)
    if not g:
        raise ValueError(f"No existe la guardia {codigo}")
    if g.get("en_recreos"):
        plantilla = dict(g.get("plantilla", {}))
        if patron == "solo_manana":
            for dia in range(5):
                plantilla[f"{dia}_13"] = "prohibido"
                plantilla.pop(f"{dia}_3", None)
                plantilla.pop(f"{dia}_7", None)
        elif patron == "solo_tarde":
            for dia in range(5):
                plantilla[f"{dia}_3"] = "prohibido"
                plantilla[f"{dia}_7"] = "prohibido"
                plantilla.pop(f"{dia}_13", None)
        elif patron == "todo_disponible":
            plantilla = {}
    else:
        plantilla = _aplicar_patron_en_plantilla(g.get("plantilla", {}), patron)

    actualizar_plantilla_guardia(codigo, plantilla)
    g["plantilla"] = plantilla
    huecos = calcular_huecos_guardia(g)
    return {"status": "ok", "patron": patron, "codigo": codigo, "huecos_cubrir": huecos}


def obtener_plantilla_ocupacion_para_visor(codigo: str) -> Dict[str, Any]:
    """Genera la matriz semanal de disponibilidad para la ocupación especificada (4 estados)."""
    inicializar_fuentes_si_no_existen()
    o = obtener_ocupacion_trabajo(codigo)
    plantilla = o.get("plantilla", {}) if o else {}
    visor = _construir_visor_plantilla(plantilla)
    return {
        "ocupacion_codigo": codigo,
        "ocupacion_nombre": o.get("nombre", codigo) if o else codigo,
        "ensenanza": o.get("ensenanza", "") if o else "",
        **visor
    }


def alternar_estado_tramo_ocupacion(codigo: str, dia: int, tramo_idx: int, nuevo_estado: Optional[str] = None) -> Dict[str, Any]:
    """Modifica el estado de un tramo en la plantilla horaria de una ocupación."""
    o = obtener_ocupacion_trabajo(codigo)
    if not o:
        raise ValueError(f"No existe la ocupación {codigo} en la tabla de trabajo")
    plantilla, estado_final = _alternar_estado_en_plantilla(o.get("plantilla", {}), dia, tramo_idx, nuevo_estado)
    actualizar_plantilla_ocupacion(codigo, plantilla)
    return {
        "status": "ok",
        "codigo": codigo,
        "dia": dia,
        "tramo_idx": tramo_idx,
        "nuevo_estado": estado_final
    }


def cambiar_bloque_plantilla_ocupacion(codigo: str, tipo: str, valor: Optional[int] = None, nuevo_estado: Optional[str] = None) -> Dict[str, Any]:
    """Modifica el estado en bloque de la plantilla horaria de una ocupación."""
    o = obtener_ocupacion_trabajo(codigo)
    if not o:
        raise ValueError(f"No existe la ocupación {codigo} en la tabla de trabajo")
    plantilla, estado_final, total = _cambiar_bloque_en_plantilla(o.get("plantilla", {}), tipo, valor, nuevo_estado)
    actualizar_plantilla_ocupacion(codigo, plantilla)
    return {
        "status": "ok",
        "codigo": codigo,
        "tipo": tipo,
        "valor": valor,
        "nuevo_estado": estado_final,
        "total_afectadas": total
    }


def aplicar_patron_horario_ocupacion(codigo: str, patron: str) -> Dict[str, Any]:
    """Aplica patrones rápidos a una ocupación."""
    o = obtener_ocupacion_trabajo(codigo)
    if not o:
        raise ValueError(f"No existe la ocupación {codigo}")
    plantilla = _aplicar_patron_en_plantilla(o.get("plantilla", {}), patron)
    actualizar_plantilla_ocupacion(codigo, plantilla)
    return {"status": "ok", "patron": patron, "codigo": codigo}


def obtener_plantilla_complementaria_para_visor(comp_id: int) -> Dict[str, Any]:
    """
    Genera la matriz semanal de disponibilidad para una actividad complementaria (disponible / prohibido / fijado),
    incluyendo contexto por celda:
    - prohibido_origen: True si está prohibida en el profesor o en la ocupación.
    - prefijado_otro: True si el profesor tiene un tramo 'fijado' en otra complementaria o reunión.
    """
    inicializar_fuentes_si_no_existen()
    c = obtener_complementaria_trabajo(comp_id)
    if not c:
        raise ValueError(f"No existe la actividad complementaria {comp_id}")

    prof_cod = c.get("profesor", "")
    tarea_cod = c.get("tarea", "")
    docente = obtener_docente_trabajo(prof_cod) if prof_cod else None
    ocupacion = obtener_ocupacion_trabajo(tarea_cod) if tarea_cod else None

    prof_plantilla = (docente or {}).get("plantilla") or {}
    ocup_plantilla = (ocupacion or {}).get("plantilla") or {}

    # Mapa de tramos prefijados en otros sitios para el mismo profesor
    prefijados_otros: Dict[str, List[str]] = {}
    for otra in listar_complementarias_trabajo():
        if otra.get("id") == comp_id or otra.get("profesor") != prof_cod:
            continue
        for k, est in (otra.get("plantilla") or {}).items():
            if est == "fijado":
                prefijados_otros.setdefault(k, []).append(f"otra complementaria ({otra.get('tarea', '')})")

    for reu in listar_reuniones_trabajo():
        if prof_cod in (reu.get("integrantes") or []):
            for k, est in (reu.get("plantilla") or {}).items():
                if est == "fijado":
                    prefijados_otros.setdefault(k, []).append(f"reunión ({reu.get('nombre') or reu.get('codigo', '')})")

    visor = _construir_visor_plantilla(c.get("plantilla", {}))
    for fila in visor["filas"]:
        tramo_idx = fila["tramo_idx"]
        contextos = {}
        for d in visor["dias_encabezado"]:
            dia_str = str(d["dia"])
            key = f"{dia_str}_{tramo_idx}"
            motivos_proh = []
            if prof_plantilla.get(key) == "prohibido":
                motivos_proh.append("profesor")
            if ocup_plantilla.get(key) == "prohibido":
                motivos_proh.append("ocupación")
            motivos_pref = prefijados_otros.get(key, [])
            contextos[dia_str] = {
                "prohibido_origen": len(motivos_proh) > 0,
                "motivo_prohibido": f"Prohibido en {', '.join(motivos_proh)}" if motivos_proh else "",
                "prefijado_otro": len(motivos_pref) > 0,
                "motivo_prefijado": f"Prefijado en {', '.join(motivos_pref)}" if motivos_pref else ""
            }
        fila["contextos"] = contextos

    return {
        "comp_id": comp_id,
        "tarea": tarea_cod,
        "ocupacion_nombre": (ocupacion or {}).get("nombre") or tarea_cod,
        "profesor": prof_cod,
        "profesor_abrev": (docente or {}).get("abreviatura") or prof_cod,
        "profesor_nombre": (docente or {}).get("nombre_completo") or (docente or {}).get("nombre") or prof_cod,
        "num_sesiones": c.get("num_sesiones", 1),
        **visor
    }


def alternar_estado_tramo_complementaria(
    comp_id: int,
    dia: int,
    tramo_idx: int,
    nuevo_estado: Optional[str] = None
) -> Dict[str, Any]:
    """Cicla entre 'disponible' -> 'prohibido' -> 'fijado' -> 'disponible' en una complementaria."""
    c = obtener_complementaria_trabajo(comp_id)
    if not c:
        raise ValueError(f"No existe la complementaria {comp_id}")
    plantilla = dict(c.get("plantilla", {}))
    key = f"{dia}_{tramo_idx}"
    actual = plantilla.get(key, "disponible")
    ciclo = {
        "disponible": "prohibido",
        "prohibido": "fijado",
        "fijado": "disponible"
    }
    if nuevo_estado in ("disponible", "prohibido", "fijado"):
        estado_final = nuevo_estado
    else:
        estado_final = ciclo.get(actual, "prohibido")

    if estado_final == "disponible":
        plantilla.pop(key, None)
    else:
        plantilla[key] = estado_final

    actualizar_plantilla_complementaria(comp_id, plantilla)
    return {
        "status": "ok",
        "comp_id": comp_id,
        "dia": dia,
        "tramo_idx": tramo_idx,
        "nuevo_estado": estado_final
    }


def cambiar_bloque_plantilla_complementaria(
    comp_id: int,
    tipo: str,
    valor: Optional[int] = None,
    nuevo_estado: Optional[str] = None
) -> Dict[str, Any]:
    """Cambia en bloque (todo, columna, fila) entre 'disponible', 'prohibido' y 'fijado' en una complementaria."""
    c = obtener_complementaria_trabajo(comp_id)
    if not c:
        raise ValueError(f"No existe la complementaria {comp_id}")
    plantilla = dict(c.get("plantilla", {}))

    celdas_afectadas = []
    if tipo == "todo":
        for dia in range(5):
            for ses in SESIONES_LECTIVAS:
                celdas_afectadas.append((dia, ses["tramo_idx"]))
    elif tipo == "columna":
        dia = int(valor)
        for ses in SESIONES_LECTIVAS:
            celdas_afectadas.append((dia, ses["tramo_idx"]))
    elif tipo == "fila":
        ses_num = int(valor)
        tramo_idx = SESION_A_TRAMO.get(ses_num, 0)
        for dia in range(5):
            celdas_afectadas.append((dia, tramo_idx))
    else:
        raise ValueError(f"Tipo de bloque desconocido: {tipo}")

    ciclo = {"disponible": "prohibido", "prohibido": "fijado", "fijado": "disponible"}
    if nuevo_estado in ("disponible", "prohibido", "fijado"):
        estado_final = nuevo_estado
    else:
        estados_actuales = [plantilla.get(f"{d}_{t}", "disponible") for d, t in celdas_afectadas]
        if len(set(estados_actuales)) == 1:
            estado_final = ciclo.get(estados_actuales[0], "prohibido")
        elif any(s != "prohibido" for s in estados_actuales):
            estado_final = "prohibido"
        else:
            estado_final = "disponible"

    for dia, tramo_idx in celdas_afectadas:
        key = f"{dia}_{tramo_idx}"
        if estado_final == "disponible":
            plantilla.pop(key, None)
        else:
            plantilla[key] = estado_final

    actualizar_plantilla_complementaria(comp_id, plantilla)
    return {
        "status": "ok",
        "comp_id": comp_id,
        "tipo": tipo,
        "valor": valor,
        "nuevo_estado": estado_final,
        "total_afectadas": len(celdas_afectadas)
    }


def aplicar_patron_horario_complementaria(comp_id: int, patron: str) -> Dict[str, Any]:
    """Aplica patrones rápidos ('solo_manana', 'solo_tarde', 'todo_disponible') a una complementaria."""
    c = obtener_complementaria_trabajo(comp_id)
    if not c:
        raise ValueError(f"No existe la complementaria {comp_id}")
    plantilla = _aplicar_patron_en_plantilla(c.get("plantilla", {}), patron)
    actualizar_plantilla_complementaria(comp_id, plantilla)
    return {"status": "ok", "patron": patron, "comp_id": comp_id}


def obtener_plantilla_reunion_para_visor(codigo: str) -> Dict[str, Any]:
    """
    Genera la matriz semanal de disponibilidad para una reunión (disponible / prohibido / fijado),
    incluyendo contexto por celda:
    - prohibido_origen: True si está prohibida en la ocupación o en alguno de sus profesores integrantes.
    - prefijado_otro: True si algún profesor integrante tiene ese tramo 'fijado' en otra reunión o complementaria.
    """
    inicializar_fuentes_si_no_existen()
    r = obtener_reunion_trabajo(codigo)
    if not r:
        raise ValueError(f"No existe la reunión {codigo}")

    tarea_cod = r.get("tipo_tarea", "")
    ocupacion = obtener_ocupacion_trabajo(tarea_cod) if tarea_cod else None
    ocup_plantilla = (ocupacion or {}).get("plantilla") or {}

    integrantes = set(r.get("integrantes") or [])
    docentes_map = {d["codigo"]: d for d in listar_docentes_trabajo() if d["codigo"] in integrantes}

    prohibidos_profes: Dict[str, List[str]] = {}
    for prof_cod, d in docentes_map.items():
        abrev = d.get("abreviatura") or prof_cod
        for k, est in (d.get("plantilla") or {}).items():
            if est == "prohibido":
                prohibidos_profes.setdefault(k, []).append(abrev)

    prefijados_otros: Dict[str, List[str]] = {}
    if integrantes:
        for otra_r in listar_reuniones_trabajo():
            if otra_r.get("codigo") == codigo:
                continue
            comunes = integrantes.intersection(otra_r.get("integrantes") or [])
            if not comunes:
                continue
            for k, est in (otra_r.get("plantilla") or {}).items():
                if est == "fijado":
                    prefijados_otros.setdefault(k, []).append(f"reunión {otra_r.get('nombre') or otra_r.get('codigo', '')}")

        for comp in listar_complementarias_trabajo():
            prof_c = comp.get("profesor")
            if prof_c not in integrantes:
                continue
            abrev = (docentes_map.get(prof_c) or {}).get("abreviatura") or prof_c
            for k, est in (comp.get("plantilla") or {}).items():
                if est == "fijado":
                    prefijados_otros.setdefault(k, []).append(f"comp. {comp.get('tarea', '')} ({abrev})")

    visor = _construir_visor_plantilla(r.get("plantilla", {}))
    for fila in visor["filas"]:
        tramo_idx = fila["tramo_idx"]
        contextos = {}
        for d in visor["dias_encabezado"]:
            dia_str = str(d["dia"])
            key = f"{dia_str}_{tramo_idx}"
            motivos_proh = []
            if ocup_plantilla.get(key) == "prohibido":
                motivos_proh.append("ocupación")
            prohs_p = prohibidos_profes.get(key, [])
            if prohs_p:
                motivos_proh.append(f"prof. {', '.join(prohs_p[:3])}{'...' if len(prohs_p) > 3 else ''}")
            motivos_pref = prefijados_otros.get(key, [])
            contextos[dia_str] = {
                "prohibido_origen": len(motivos_proh) > 0,
                "motivo_prohibido": f"Prohibido en {' y '.join(motivos_proh)}" if motivos_proh else "",
                "prefijado_otro": len(motivos_pref) > 0,
                "motivo_prefijado": f"Prefijado en {', '.join(motivos_pref[:2])}{'...' if len(motivos_pref) > 2 else ''}" if motivos_pref else ""
            }
        fila["contextos"] = contextos

    return {
        "reunion_codigo": codigo,
        "reunion_nombre": r.get("nombre", codigo),
        "ocupacion_nombre": (ocupacion or {}).get("nombre") or tarea_cod or "Sin ocupación",
        "num_profesores": len(integrantes),
        "numero_reuniones": r.get("numero_reuniones", 1),
        **visor
    }


def alternar_estado_tramo_reunion(
    codigo: str,
    dia: int,
    tramo_idx: int,
    nuevo_estado: Optional[str] = None
) -> Dict[str, Any]:
    """Cicla entre 'disponible' -> 'prohibido' -> 'fijado' -> 'disponible' en una reunión."""
    r = obtener_reunion_trabajo(codigo)
    if not r:
        raise ValueError(f"No existe la reunión {codigo}")
    plantilla = dict(r.get("plantilla", {}))
    key = f"{dia}_{tramo_idx}"
    actual = plantilla.get(key, "disponible")
    ciclo = {
        "disponible": "prohibido",
        "prohibido": "fijado",
        "fijado": "disponible"
    }
    if nuevo_estado in ("disponible", "prohibido", "fijado"):
        estado_final = nuevo_estado
    else:
        estado_final = ciclo.get(actual, "prohibido")

    if estado_final == "disponible":
        plantilla.pop(key, None)
    else:
        plantilla[key] = estado_final

    actualizar_plantilla_reunion(codigo, plantilla)
    return {
        "status": "ok",
        "codigo": codigo,
        "dia": dia,
        "tramo_idx": tramo_idx,
        "nuevo_estado": estado_final
    }


def cambiar_bloque_plantilla_reunion(
    codigo: str,
    tipo: str,
    valor: Optional[int] = None,
    nuevo_estado: Optional[str] = None
) -> Dict[str, Any]:
    """Cambia en bloque (todo, columna, fila) entre 'disponible', 'prohibido' y 'fijado' en una reunión."""
    r = obtener_reunion_trabajo(codigo)
    if not r:
        raise ValueError(f"No existe la reunión {codigo}")
    plantilla = dict(r.get("plantilla", {}))

    celdas_afectadas = []
    if tipo == "todo":
        for dia in range(5):
            for ses in SESIONES_LECTIVAS:
                celdas_afectadas.append((dia, ses["tramo_idx"]))
    elif tipo == "columna":
        dia = int(valor)
        for ses in SESIONES_LECTIVAS:
            celdas_afectadas.append((dia, ses["tramo_idx"]))
    elif tipo == "fila":
        ses_num = int(valor)
        tramo_idx = SESION_A_TRAMO.get(ses_num, 0)
        for dia in range(5):
            celdas_afectadas.append((dia, tramo_idx))
    else:
        raise ValueError(f"Tipo de bloque desconocido: {tipo}")

    ciclo = {"disponible": "prohibido", "prohibido": "fijado", "fijado": "disponible"}
    if nuevo_estado in ("disponible", "prohibido", "fijado"):
        estado_final = nuevo_estado
    else:
        estados_actuales = [plantilla.get(f"{d}_{t}", "disponible") for d, t in celdas_afectadas]
        if len(set(estados_actuales)) == 1:
            estado_final = ciclo.get(estados_actuales[0], "prohibido")
        elif any(s != "prohibido" for s in estados_actuales):
            estado_final = "prohibido"
        else:
            estado_final = "disponible"

    for dia, tramo_idx in celdas_afectadas:
        key = f"{dia}_{tramo_idx}"
        if estado_final == "disponible":
            plantilla.pop(key, None)
        else:
            plantilla[key] = estado_final

    actualizar_plantilla_reunion(codigo, plantilla)
    return {
        "status": "ok",
        "codigo": codigo,
        "tipo": tipo,
        "valor": valor,
        "nuevo_estado": estado_final,
        "total_afectadas": len(celdas_afectadas)
    }


def aplicar_patron_horario_reunion(codigo: str, patron: str) -> Dict[str, Any]:
    """Aplica patrones rápidos ('solo_manana', 'solo_tarde', 'todo_disponible') a una reunión."""
    r = obtener_reunion_trabajo(codigo)
    if not r:
        raise ValueError(f"No existe la reunión {codigo}")
    plantilla = _aplicar_patron_en_plantilla(r.get("plantilla", {}), patron)
    actualizar_plantilla_reunion(codigo, plantilla)
    return {"status": "ok", "patron": patron, "codigo": codigo}


def reiniciar_preparacion() -> Dict[str, Any]:
    """
    Borra todas las tablas de preparación de horarios (grupos y fuentes cargadas).
    """
    reiniciar_tablas_preparacion()
    return {"status": "ok", "mensaje": "Base de datos de preparación reiniciada"}


# Alias de compatibilidad
reiniciar_datos_preparacion = reiniciar_preparacion


def cargar_xghc_a_base_datos(contenido_bytes: bytes, nombre_fichero: str) -> Dict[str, Any]:
    """
    Carga un archivo .xghc directamente a la base de datos de preparación:
    1. Parsea el fichero completo (marcos, grupos, aulas, docentes, materias, sesiones, XML crudo, sufijo binario).
    2. Guarda la fuente en prep_fuentes.
    3. Limpia prep_grupos_trabajo para que refleje exclusivamente el contenido del nuevo fichero .xghc.
    4. Puebla prep_grupos_trabajo con todos los grupos del .xghc (código, tutor, aula, plantilla y claves).
    """
    datos_xghc = parse_xghc(contenido_bytes)
    
    # Guardar en prep_fuentes
    guardar_fuente_datos(
        tipo="xghc",
        nombre_fichero=nombre_fichero,
        datos=datos_xghc,
        xml_crudo=datos_xghc.get("xml_crudo"),
        sufijo_bytes=datos_xghc.get("suffix_bytes")
    )

    # Limpiar y poblar tablas de trabajo a partir EXCLUSIVAMENTE de los datos del .xghc
    limpiar_grupos_trabajo()
    grupos_insertar = _construir_grupos_desde_xghc(datos_xghc)
    guardar_grupos_trabajo(grupos_insertar, sobrescribir_plantilla=True)

    limpiar_sesiones_trabajo()
    sesiones_insertar = _construir_sesiones_desde_xghc(datos_xghc)
    guardar_sesiones_trabajo(sesiones_insertar, sobrescribir=True)

    limpiar_cursos_trabajo()
    cursos_insertar = _construir_cursos_desde_xghc(datos_xghc)
    guardar_cursos_trabajo(cursos_insertar)

    limpiar_ocupaciones_trabajo()
    ocupaciones_insertar = _construir_ocupaciones_desde_xghc(datos_xghc)
    guardar_ocupaciones_trabajo(ocupaciones_insertar)

    limpiar_aulas_trabajo()
    aulas_insertar = _construir_aulas_desde_xghc(datos_xghc)
    guardar_aulas_trabajo(aulas_insertar)

    limpiar_materias_trabajo()
    materias_insertar = _construir_materias_desde_xghc(datos_xghc)
    guardar_materias_trabajo(materias_insertar)

    limpiar_docentes_trabajo()
    docentes_insertar = _construir_docentes_desde_xghc(datos_xghc)
    guardar_docentes_trabajo(docentes_insertar)

    limpiar_departamentos_trabajo()
    departamentos_insertar = _construir_departamentos_desde_xghc(datos_xghc)
    guardar_departamentos_trabajo(departamentos_insertar)

    limpiar_guardias_trabajo()
    guardias_insertar = _construir_guardias_desde_xghc(datos_xghc)
    guardar_guardias_trabajo(guardias_insertar)

    limpiar_reuniones_trabajo()
    reuniones_insertar = _construir_reuniones_desde_xghc(datos_xghc)
    guardar_reuniones_trabajo(reuniones_insertar)

    limpiar_conjuntos_aulas_trabajo()
    conjuntos_insertar = _construir_conjuntos_aulas_desde_xghc(datos_xghc)
    guardar_conjuntos_aulas_trabajo(conjuntos_insertar)

    limpiar_complementarias_trabajo()
    comp_insertar = _construir_complementarias_desde_xghc(datos_xghc)
    guardar_complementarias_trabajo(comp_insertar)

    limpiar_sesiones_lectivas_trabajo()
    ses_lect_insertar, sim_insertar = _construir_sesiones_lectivas_desde_xghc(datos_xghc)
    guardar_sesiones_lectivas_trabajo(ses_lect_insertar, sim_insertar)

    return {
        "status": "ok",
        "fichero": nombre_fichero,
        "grupos": len(grupos_insertar),
        "aulas": len(aulas_insertar),
        "profesores": len(docentes_insertar),
        "departamentos": len(departamentos_insertar),
        "guardias": len(guardias_insertar),
        "reuniones": len(reuniones_insertar),
        "conjuntos_aulas": len(conjuntos_insertar),
        "complementarias": len(comp_insertar),
        "sesiones_lectivas": len(ses_lect_insertar),
        "sesiones": len(sesiones_insertar),
        "cursos": len(cursos_insertar),
        "ocupaciones": len(ocupaciones_insertar),
        "materias": len(materias_insertar),
        "grupos_cargados": len(grupos_insertar),
        "aulas_cargadas": len(aulas_insertar),
        "docentes_cargados": len(docentes_insertar),
        "sesiones_cargadas": len(sesiones_insertar),
        "tramos_cargados": len(sesiones_insertar),
        "cursos_cargados": len(cursos_insertar),
        "ocupaciones_cargadas": len(ocupaciones_insertar),
        "materias_cargadas": len(materias_insertar)
    }


def exportar_xghc_desde_base_datos() -> bytes:
    """
    Genera y exporta el fichero binario .xghc completo con todos los cambios
    realizados en la base de datos de preparación (aulas, tutores, plantillas y claves ITACA).
    Mantiene el 100% de compatibilidad con Peñalara GHC:
      - Cabecera binaria Peñalara M\x06\xc0 + longitud uint32 LE
      - XML en ISO-8859-1
      - Sufijo binario con longitud y metadatos
      - Compresión gzip
    """
    # 1. Obtener fuente base xghc
    fuente_xghc = obtener_fuente_datos("xghc")
    xml_crudo = None
    suffix_bytes = None

    if fuente_xghc:
        xml_crudo = fuente_xghc.get("xml_crudo")
        suffix_bytes = fuente_xghc.get("suffix_bytes")

    if not xml_crudo:
        ruta_base = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        if not os.path.exists(ruta_base):
            archivos_xghc = [f for f in os.listdir(FUENTES_DIR) if f.endswith(".xghc")]
            if archivos_xghc:
                ruta_base = os.path.join(FUENTES_DIR, archivos_xghc[0])
            else:
                raise FileNotFoundError("No se encontró ningún fichero .xghc base para exportar.")
        
        datos_base = parse_xghc(ruta_base)
        xml_crudo = datos_base.get("xml_crudo")
        suffix_bytes = datos_base.get("suffix_bytes")

    # 2. Parsear el XML base
    root = ET.fromstring(xml_crudo.encode("latin1"))

    # 3. Obtener grupos y cursos de la base de datos
    grupos_db = listar_grupos_trabajo(solo_seleccionados=True)
    if not grupos_db:
        grupos_db = listar_grupos_trabajo(solo_seleccionados=False)
    grupos_db_map = {g["codigo"]: g for g in grupos_db}

    cursos_db = listar_cursos_trabajo(solo_seleccionados=True)
    if not cursos_db:
        cursos_db = listar_cursos_trabajo(solo_seleccionados=False)
    cursos_db_map = {c["codigo"]: c for c in cursos_db}

    # 4. Sincronizar <cursos> en el XML base
    cursos_elem = root.find("cursos")
    if cursos_elem is None:
        cursos_elem = ET.SubElement(root, "cursos")

    cursos_existentes_codigos = set()
    mapa_curso_nombre = {}  # {cualquier_id: nombre_final_en_xghc}

    for c_node in list(cursos_elem.findall("curso")):
        cod = c_node.findtext("nombre", "")
        nc = c_node.findtext("nombreCompleto", "")
        clav = c_node.findtext("claveDeExportacion", "")
        if es_curso_espurio(cod, nc, clav):
            cursos_elem.remove(c_node)
            continue

        if cod in cursos_db_map:
            cursos_existentes_codigos.add(cod)
            c_data = cursos_db_map[cod]

            nuevo_id = c_data.get("curso_id_itaca")
            target_nom = str(nuevo_id) if nuevo_id and nuevo_id != cod else cod
            mapa_curso_nombre[cod] = target_nom
            if nuevo_id:
                mapa_curso_nombre[nuevo_id] = target_nom
            if c_data.get("codigo_itaca"):
                mapa_curso_nombre[c_data["codigo_itaca"]] = target_nom

            nom_elem = c_node.find("nombre")
            if nom_elem is not None:
                nom_elem.text = target_nom

            nc_node = c_node.find("nombreCompleto")
            if c_data.get("nombre"):
                if nc_node is None:
                    nc_node = ET.SubElement(c_node, "nombreCompleto")
                nc_node.text = str(c_data["nombre"])

            clave_exp = c_data.get("clave_itaca") or c_data.get("clave_xghc")
            if clave_exp and clave_exp != "—":
                clave_node = c_node.find("claveDeExportacion")
                if clave_node is None:
                    clave_node = ET.SubElement(c_node, "claveDeExportacion")
                clave_node.text = str(clave_exp)
        else:
            if cod:
                mapa_curso_nombre[cod] = cod

    # Añadir cursos nuevos que no existían en el XML base
    for cod, c_data in cursos_db_map.items():
        if cod not in cursos_existentes_codigos:
            new_c = ET.SubElement(cursos_elem, "curso")
            target_nom = str(c_data.get("curso_id_itaca") or cod)
            mapa_curso_nombre[cod] = target_nom
            if c_data.get("curso_id_itaca"):
                mapa_curso_nombre[c_data["curso_id_itaca"]] = target_nom
            if c_data.get("codigo_itaca"):
                mapa_curso_nombre[c_data["codigo_itaca"]] = target_nom

            ET.SubElement(new_c, "nombre").text = target_nom
            ET.SubElement(new_c, "nombreCompleto").text = str(c_data.get("nombre", cod))
            clave_exp = c_data.get("clave_itaca") or c_data.get("clave_xghc")
            if clave_exp and clave_exp != "—":
                ET.SubElement(new_c, "claveDeExportacion").text = str(clave_exp)
            ET.SubElement(new_c, "materiasDelCurso")

    # 5. Actualizar <grupos> en el XML
    grupos_elem = root.find("grupos")
    if grupos_elem is None:
        grupos_elem = ET.SubElement(root, "grupos")

    grupos_existentes_codigos = set()
    for g_node in list(grupos_elem.findall("grupo")):
        cod = g_node.findtext("nombre", "")
        if cod in grupos_db_map:
            grupos_existentes_codigos.add(cod)
            g_data = grupos_db_map[cod]

            # Actualizar cursoPerteneciente de forma robusta
            curso_val = g_data.get("curso_id") or g_data.get("curso_codigo")
            if curso_val:
                final_curso = mapa_curso_nombre.get(curso_val, curso_val)
                cp_node = g_node.find("cursoPerteneciente")
                if cp_node is None:
                    cp_node = ET.SubElement(g_node, "cursoPerteneciente")
                cp_node.text = str(final_curso)

            # Actualizar aula
            aula_node = g_node.find("aula")
            if g_data.get("aula_codigo"):
                if aula_node is None:
                    aula_node = ET.SubElement(g_node, "aula")
                aula_node.text = str(g_data["aula_codigo"])
            else:
                if aula_node is not None:
                    g_node.remove(aula_node)

            # Actualizar tutor
            tutor_node = g_node.find("profesorTutor")
            if g_data.get("tutor_id"):
                if tutor_node is None:
                    tutor_node = ET.SubElement(g_node, "profesorTutor")
                tutor_node.text = str(g_data["tutor_id"])
            else:
                if tutor_node is not None:
                    g_node.remove(tutor_node)

            # Actualizar claveDeExportacion
            clave_exp = g_data.get("clave_itaca") or g_data.get("clave_xghc")
            if clave_exp and clave_exp != "—":
                clave_node = g_node.find("claveDeExportacion")
                if clave_node is None:
                    clave_node = ET.SubElement(g_node, "claveDeExportacion")
                clave_node.text = str(clave_exp)

            # Actualizar plantilla
            plantilla_node = g_node.find("plantilla")
            if plantilla_node is None:
                plantilla_node = ET.SubElement(g_node, "plantilla")
            else:
                plantilla_node.clear()

            plantilla_dict = g_data.get("plantilla", {})
            for key, estado in sorted(plantilla_dict.items()):
                if estado and estado != "disponible":
                    try:
                        dia_str, tramo_idx_str = key.split("_")
                        t_elem = ET.SubElement(plantilla_node, "tramo", {
                            "dia": dia_str,
                            "indice": tramo_idx_str,
                            "marco": "A"
                        })
                        t_elem.text = estado
                    except ValueError:
                        pass
        else:
            grupos_elem.remove(g_node)

    # Añadir grupos nuevos si no existían en el XML base
    for cod, g_data in grupos_db_map.items():
        if cod not in grupos_existentes_codigos:
            new_g = ET.SubElement(grupos_elem, "grupo", {"submarco": "A"})
            ET.SubElement(new_g, "nombre").text = cod
            ET.SubElement(new_g, "abreviatura").text = cod
            curso_val = g_data.get("curso_id") or g_data.get("curso_codigo")
            if curso_val:
                final_curso = mapa_curso_nombre.get(curso_val, curso_val)
                ET.SubElement(new_g, "cursoPerteneciente").text = str(final_curso)
            if g_data.get("aula_codigo"):
                ET.SubElement(new_g, "aula").text = str(g_data["aula_codigo"])
            if g_data.get("tutor_id"):
                ET.SubElement(new_g, "profesorTutor").text = str(g_data["tutor_id"])
            clave_exp = g_data.get("clave_itaca") or g_data.get("clave_xghc")
            if clave_exp and clave_exp != "—":
                ET.SubElement(new_g, "claveDeExportacion").text = str(clave_exp)
            ET.SubElement(new_g, "huecosEnNoPreferentes").text = "true"
            ET.SubElement(new_g, "eliminarHuecos").text = "true"
            plantilla_node = ET.SubElement(new_g, "plantilla")
            plantilla_dict = g_data.get("plantilla", {})
            for key, estado in sorted(plantilla_dict.items()):
                if estado and estado != "disponible":
                    try:
                        dia_str, tramo_idx_str = key.split("_")
                        t_elem = ET.SubElement(plantilla_node, "tramo", {
                            "dia": dia_str,
                            "indice": tramo_idx_str,
                            "marco": "A"
                        })
                        t_elem.text = estado
                    except ValueError:
                        continue

    # 5. Sincronizar sesiones / tramos de horario en el XML base si existen en trabajo
    sesiones_db = listar_sesiones_trabajo()
    if sesiones_db:
        sesiones_db_map = {(s["dia_num"], s["indice_xghc"]): s for s in sesiones_db}
        marcos_elem = root.find(".//marcosDeHorario")
        if marcos_elem is not None:
            for m in marcos_elem:
                for t in m.findall("tramo"):
                    try:
                        d = int(t.findtext("dia", "0"))
                        idx = int(t.findtext("indice", "0"))
                        s_data = sesiones_db_map.get((d, idx))
                        if s_data:
                            if s_data.get("hora_desde"):
                                h_ent = t.find("horaEntrada")
                                if h_ent is not None:
                                    h_ent.text = f"{s_data['hora_desde']}:00" if len(s_data['hora_desde']) == 5 else s_data['hora_desde']
                            if s_data.get("hora_hasta"):
                                h_sal = t.find("horaSalida")
                                if h_sal is not None:
                                    h_sal.text = f"{s_data['hora_hasta']}:00" if len(s_data['hora_hasta']) == 5 else s_data['hora_hasta']
                            clave = s_data.get("clave_itaca") or s_data.get("clave_xghc")
                            if clave and clave != "—":
                                clav_node = t.find("clavX")
                                if clav_node is None:
                                    clav_node = ET.SubElement(t, "clavX")
                                clav_node.text = str(clave)
                    except ValueError:
                        pass

    # 5.5 Sincronizar <tareas> (Ocupaciones) en el XML base
    ocupaciones_db = listar_ocupaciones_trabajo()
    if ocupaciones_db:
        ocupaciones_db_map = {o["codigo"]: o for o in ocupaciones_db}
        tareas_elem = root.find("tareas")
        if tareas_elem is None:
            tareas_elem = ET.SubElement(root, "tareas")

        tareas_existentes = set()
        for t_node in list(tareas_elem.findall("tarea")):
            cod = t_node.findtext("nombre", "")
            if cod in ocupaciones_db_map:
                tareas_existentes.add(cod)
                o_data = ocupaciones_db_map[cod]

                nc_node = t_node.find("nombreCompleto")
                if o_data.get("nombre"):
                    if nc_node is None:
                        nc_node = ET.SubElement(t_node, "nombreCompleto")
                    nc_node.text = str(o_data["nombre"])

                clave_exp = o_data.get("clave_itaca") or o_data.get("clave_xghc")
                if clave_exp and clave_exp != "—":
                    clave_node = t_node.find("claveDeExportacion")
                    if clave_node is None:
                        clave_node = ET.SubElement(t_node, "claveDeExportacion")
                    clave_node.text = str(clave_exp)

                # Sincronizar <plantilla> de la tarea (ocupación)
                plantilla_node = t_node.find("plantilla")
                if plantilla_node is None:
                    plantilla_node = ET.SubElement(t_node, "plantilla")
                for child in list(plantilla_node):
                    plantilla_node.remove(child)
                for key, estado in sorted((o_data.get("plantilla") or {}).items()):
                    if estado and estado != "disponible":
                        try:
                            dia_str, tramo_idx_str = key.split("_")
                            t_elem = ET.SubElement(plantilla_node, "tramo", {
                                "dia": dia_str,
                                "indice": tramo_idx_str,
                                "marco": "A"
                            })
                            t_elem.text = str(estado)
                        except ValueError:
                            continue

        # Añadir tareas nuevas si no existían
        for cod, o_data in ocupaciones_db_map.items():
            if cod not in tareas_existentes:
                new_t = ET.SubElement(tareas_elem, "tarea")
                ET.SubElement(new_t, "nombre").text = str(cod)
                ET.SubElement(new_t, "nombreCompleto").text = str(o_data.get("nombre", cod))
                clave_exp = o_data.get("clave_itaca") or o_data.get("clave_xghc")
                if clave_exp and clave_exp != "—":
                    ET.SubElement(new_t, "claveDeExportacion").text = str(clave_exp)
                plantilla_node = ET.SubElement(new_t, "plantilla")
                for key, estado in sorted((o_data.get("plantilla") or {}).items()):
                    if estado and estado != "disponible":
                        try:
                            dia_str, tramo_idx_str = key.split("_")
                            t_elem = ET.SubElement(plantilla_node, "tramo", {
                                "dia": dia_str,
                                "indice": tramo_idx_str,
                                "marco": "A"
                            })
                            t_elem.text = str(estado)
                        except ValueError:
                            continue

    # 5.6 Sincronizar <aulas> en el XML base si existen en trabajo
    aulas_db = listar_aulas_trabajo(solo_seleccionados=True)
    if not aulas_db:
        aulas_db = listar_aulas_trabajo(solo_seleccionados=False)
    if aulas_db:
        aulas_db_map = {a["codigo"]: a for a in aulas_db}
        aulas_elem = root.find("aulas")
        if aulas_elem is None:
            aulas_elem = ET.SubElement(root, "aulas")

        aulas_existentes = set()
        for a_node in list(aulas_elem.findall("aula")):
            cod = a_node.findtext("nombre", "")
            if cod in aulas_db_map:
                aulas_existentes.add(cod)
                a_data = aulas_db_map[cod]

                abrev_node = a_node.find("abreviatura")
                if a_data.get("abreviatura"):
                    if abrev_node is None:
                        abrev_node = ET.SubElement(a_node, "abreviatura")
                    abrev_node.text = str(a_data["abreviatura"])

                dedicada_node = a_node.find("dedicada")
                if dedicada_node is None:
                    dedicada_node = ET.SubElement(a_node, "dedicada")
                dedicada_node.text = "true" if a_data.get("dedicada", True) else "false"

                clave_exp = a_data.get("clave_itaca") or a_data.get("clave_xghc")
                if clave_exp and clave_exp != "—":
                    clave_node = a_node.find("claveDeExportacion")
                    if clave_node is None:
                        clave_node = ET.SubElement(a_node, "claveDeExportacion")
                    clave_node.text = str(clave_exp)

                # Sincronizar <plantilla> del aula (solo horas prohibidas)
                plantilla_node = a_node.find("plantilla")
                if plantilla_node is None:
                    plantilla_node = ET.SubElement(a_node, "plantilla")
                for child in list(plantilla_node):
                    plantilla_node.remove(child)
                for key, estado in sorted((a_data.get("plantilla") or {}).items()):
                    if estado and estado != "disponible":
                        try:
                            dia_str, tramo_idx_str = key.split("_")
                            t_elem = ET.SubElement(plantilla_node, "tramo", {
                                "dia": dia_str,
                                "indice": tramo_idx_str,
                                "marco": "A"
                            })
                            t_elem.text = "prohibido" if estado != "disponible" else estado
                        except ValueError:
                            continue
            else:
                aulas_elem.remove(a_node)

        # Añadir aulas nuevas si no existían en el XML
        for cod, a_data in aulas_db_map.items():
            if cod not in aulas_existentes:
                new_a = ET.SubElement(aulas_elem, "aula")
                ET.SubElement(new_a, "nombre").text = str(cod)
                ET.SubElement(new_a, "abreviatura").text = str(a_data.get("abreviatura", cod))
                ET.SubElement(new_a, "dedicada").text = "true" if a_data.get("dedicada", True) else "false"
                clave_exp = a_data.get("clave_itaca") or a_data.get("clave_xghc")
                if clave_exp and clave_exp != "—":
                    ET.SubElement(new_a, "claveDeExportacion").text = str(clave_exp)
                plantilla_node = ET.SubElement(new_a, "plantilla")
                for key, estado in sorted((a_data.get("plantilla") or {}).items()):
                    if estado and estado != "disponible":
                        try:
                            dia_str, tramo_idx_str = key.split("_")
                            t_elem = ET.SubElement(plantilla_node, "tramo", {
                                "dia": dia_str,
                                "indice": tramo_idx_str,
                                "marco": "A"
                            })
                            t_elem.text = "prohibido"
                        except ValueError:
                            continue

    # 5.7 Sincronizar <materias> en el XML base si existen en trabajo
    materias_db = listar_materias_trabajo(solo_seleccionados=True)
    if not materias_db:
        materias_db = listar_materias_trabajo(solo_seleccionados=False)
    if materias_db:
        materias_db_map = {m["codigo"]: m for m in materias_db}
        materias_elem = root.find("materias")
        if materias_elem is None:
            materias_elem = ET.SubElement(root, "materias")

        materias_existentes = set()
        for m_node in list(materias_elem.findall("materia")):
            cod = m_node.findtext("nombre", "")
            if cod in materias_db_map:
                materias_existentes.add(cod)
                m_data = materias_db_map[cod]

                abrev_node = m_node.find("abreviatura")
                if m_data.get("abreviatura"):
                    if abrev_node is None:
                        abrev_node = ET.SubElement(m_node, "abreviatura")
                    abrev_node.text = str(m_data["abreviatura"])

                nc_node = m_node.find("nombreCompleto")
                if m_data.get("nombre_completo"):
                    if nc_node is None:
                        nc_node = ET.SubElement(m_node, "nombreCompleto")
                    nc_node.text = str(m_data["nombre_completo"])

                dpto_node = m_node.find("departamento")
                if m_data.get("departamento"):
                    if dpto_node is None:
                        dpto_node = ET.SubElement(m_node, "departamento")
                    dpto_node.text = str(m_data["departamento"])

                clave_exp = m_data.get("clave_itaca") or m_data.get("clave_xghc")
                if clave_exp and clave_exp != "—":
                    clave_node = m_node.find("claveDeExportacion")
                    if clave_node is None:
                        clave_node = ET.SubElement(m_node, "claveDeExportacion")
                    clave_node.text = str(clave_exp)
            else:
                materias_elem.remove(m_node)

        # Añadir materias nuevas si no existían en el XML
        for cod, m_data in materias_db_map.items():
            if cod not in materias_existentes:
                new_m = ET.SubElement(materias_elem, "materia")
                ET.SubElement(new_m, "nombre").text = str(cod)
                ET.SubElement(new_m, "abreviatura").text = str(m_data.get("abreviatura", cod))
                ET.SubElement(new_m, "nombreCompleto").text = str(m_data.get("nombre_completo", cod))
                if m_data.get("departamento"):
                    ET.SubElement(new_m, "departamento").text = str(m_data["departamento"])
                clave_exp = m_data.get("clave_itaca") or m_data.get("clave_xghc")
                if clave_exp and clave_exp != "—":
                    ET.SubElement(new_m, "claveDeExportacion").text = str(clave_exp)

    # 5.8 Sincronizar <profesores> en el XML base si existen en trabajo
    docentes_db = listar_docentes_trabajo(solo_seleccionados=True)
    if not docentes_db:
        docentes_db = listar_docentes_trabajo(solo_seleccionados=False)
    if docentes_db:
        docentes_db_map = {d["codigo"]: d for d in docentes_db}
        profes_elem = root.find("profesores")
        if profes_elem is None:
            profes_elem = ET.SubElement(root, "profesores")

        profes_existentes = set()
        for p_node in list(profes_elem.findall("profesor")):
            cod = p_node.findtext("nombre", "")
            if cod in docentes_db_map:
                profes_existentes.add(cod)
                d_data = docentes_db_map[cod]

                abrev_node = p_node.find("abreviatura")
                if d_data.get("abreviatura"):
                    if abrev_node is None:
                        abrev_node = ET.SubElement(p_node, "abreviatura")
                    abrev_node.text = str(d_data["abreviatura"])

                nc_node = p_node.find("nombreCompleto")
                if d_data.get("nombre_completo"):
                    if nc_node is None:
                        nc_node = ET.SubElement(p_node, "nombreCompleto")
                    nc_node.text = str(d_data["nombre_completo"])

                dpto_node = p_node.find("departamento")
                if d_data.get("departamento"):
                    if dpto_node is None:
                        dpto_node = ET.SubElement(p_node, "departamento")
                    dpto_node.text = str(d_data["departamento"])

                clave_exp = d_data.get("clave_itaca") or d_data.get("clave_xghc")
                if clave_exp and clave_exp != "—":
                    clave_node = p_node.find("claveDeExportacion")
                    if clave_node is None:
                        clave_node = ET.SubElement(p_node, "claveDeExportacion")
                    clave_node.text = str(clave_exp)

                # Sincronizar <plantilla> del profesor
                plantilla_node = p_node.find("plantilla")
                if plantilla_node is None:
                    plantilla_node = ET.SubElement(p_node, "plantilla")
                for child in list(plantilla_node):
                    plantilla_node.remove(child)
                for key, estado in sorted((d_data.get("plantilla") or {}).items()):
                    if estado and estado != "disponible":
                        try:
                            dia_str, tramo_idx_str = key.split("_")
                            t_elem = ET.SubElement(plantilla_node, "tramo", {
                                "dia": dia_str,
                                "indice": tramo_idx_str,
                                "marco": "A"
                            })
                            t_elem.text = estado
                        except ValueError:
                            continue
            else:
                profes_elem.remove(p_node)

        # Añadir profesores nuevos si no existían en el XML
        for cod, d_data in docentes_db_map.items():
            if cod not in profes_existentes:
                new_p = ET.SubElement(profes_elem, "profesor")
                ET.SubElement(new_p, "nombre").text = str(cod)
                ET.SubElement(new_p, "abreviatura").text = str(d_data.get("abreviatura", cod))
                ET.SubElement(new_p, "nombreCompleto").text = str(d_data.get("nombre_completo", cod))
                if d_data.get("departamento"):
                    ET.SubElement(new_p, "departamento").text = str(d_data["departamento"])
                clave_exp = d_data.get("clave_itaca") or d_data.get("clave_xghc")
                if clave_exp and clave_exp != "—":
                    ET.SubElement(new_p, "claveDeExportacion").text = str(clave_exp)
                plantilla_node = ET.SubElement(new_p, "plantilla")
                for key, estado in sorted((d_data.get("plantilla") or {}).items()):
                    if estado and estado != "disponible":
                        try:
                            dia_str, tramo_idx_str = key.split("_")
                            t_elem = ET.SubElement(plantilla_node, "tramo", {
                                "dia": dia_str,
                                "indice": tramo_idx_str,
                                "marco": "A"
                            })
                            t_elem.text = estado
                        except ValueError:
                            continue

    # 5h. Sincronizar nodos <departamentos> desde prep_departamentos_trabajo
    departamentos_trabajo = listar_departamentos_trabajo(solo_seleccionados=True)
    departamentos_elem = root.find("departamentos")
    if departamentos_elem is None and departamentos_trabajo:
        departamentos_elem = ET.SubElement(root, "departamentos")
    if departamentos_elem is not None and departamentos_trabajo:
        for child in list(departamentos_elem):
            departamentos_elem.remove(child)
        for d_data in departamentos_trabajo:
            d_node = ET.SubElement(departamentos_elem, "departamento")
            ET.SubElement(d_node, "nombre").text = str(d_data.get("nombre") or d_data["codigo"])
            ET.SubElement(d_node, "nombreCompleto").text = str(d_data.get("nombre_completo") or d_data.get("nombre") or d_data["codigo"])

    # 5i. Sincronizar integrantes de <guardias> desde prep_guardias_trabajo
    guardias_trabajo = listar_guardias_trabajo(solo_seleccionados=True)
    if guardias_trabajo:
        guardias_db_map = {g["codigo"]: g for g in guardias_trabajo}
        guardias_elem = root.find("guardias")
        if guardias_elem is not None:
            for g_node in guardias_elem.findall("guardia"):
                nom_g = (g_node.findtext("nombre", "") or "").strip()
                if nom_g not in guardias_db_map:
                    continue
                g_data = guardias_db_map[nom_g]

                # Sincronizar <plantilla> de la guardia
                g_pl_node = g_node.find("plantilla")
                if g_pl_node is None:
                    g_pl_node = ET.SubElement(g_node, "plantilla")
                for child in list(g_pl_node):
                    g_pl_node.remove(child)
                for key, estado in sorted((g_data.get("plantilla") or {}).items()):
                    if estado and estado != "disponible":
                        try:
                            dia_str, idx_str = key.split("_")
                            t_elem = ET.SubElement(g_pl_node, "tramo", {
                                "dia": dia_str,
                                "indice": idx_str,
                                "marco": str(g_data.get("submarco") or "A")
                            })
                            t_elem.text = "prohibido"
                        except ValueError:
                            continue

                integ_elem = g_node.find("integrantes")
                if integ_elem is None:
                    integ_elem = ET.SubElement(g_node, "integrantes")
                for child in list(integ_elem):
                    integ_elem.remove(child)
                for integ in (g_data.get("integrantes") or []):
                    prof_cod = (integ.get("profesor") or "").strip()
                    if not prof_cod:
                        continue
                    i_node = ET.SubElement(integ_elem, "integrante")
                    ET.SubElement(i_node, "nombre").text = prof_cod
                    ET.SubElement(i_node, "numeroDeGuardias").text = str(int(integ.get("numeroDeGuardias", 1) or 0))
                    pl_node = ET.SubElement(i_node, "plantilla")
                    for key, estado in sorted((integ.get("plantilla") or {}).items()):
                        if estado:
                            try:
                                dia_str, idx_str = key.split("_")
                                t_elem = ET.SubElement(pl_node, "tramo", {
                                    "dia": dia_str,
                                    "indice": idx_str,
                                    "marco": str(g_data.get("submarco") or "A")
                                })
                                t_elem.text = str(estado)
                            except ValueError:
                                continue

    # 5j. Sincronizar <reuniones> desde prep_reuniones_trabajo
    reuniones_trabajo = listar_reuniones_trabajo(solo_seleccionados=True)
    if reuniones_trabajo:
        reuniones_db_map = {r["codigo"]: r for r in reuniones_trabajo}
        reuniones_elem = root.find("reuniones")
        if reuniones_elem is None:
            reuniones_elem = ET.SubElement(root, "reuniones")
        reuniones_existentes = set()
        for r_node in list(reuniones_elem.findall("reunion")):
            nom_r = (r_node.findtext("nombre", "") or "").strip()
            if nom_r not in reuniones_db_map:
                reuniones_elem.remove(r_node)
                continue
            reuniones_existentes.add(nom_r)
            r_data = reuniones_db_map[nom_r]

            def _set_reunion_text(parent, tag, val):
                el = parent.find(tag)
                if el is None:
                    el = ET.SubElement(parent, tag)
                el.text = str(val)

            _set_reunion_text(r_node, "numeroDeReuniones", int(r_data.get("numero_reuniones", 1) or 1))
            _set_reunion_text(r_node, "dobleDuracion", "true" if r_data.get("doble_duracion") else "false")
            _set_reunion_text(r_node, "tipoDeTarea", r_data.get("tipo_tarea", "") or "")
            _set_reunion_text(r_node, "lectiva", "true" if r_data.get("lectiva") else "false")

            # Sincronizar <plantilla> de la reunión
            r_pl_node = r_node.find("plantilla")
            if r_pl_node is None:
                r_pl_node = ET.SubElement(r_node, "plantilla")
            for child in list(r_pl_node):
                r_pl_node.remove(child)
            for key, estado in sorted((r_data.get("plantilla") or {}).items()):
                if estado and estado != "disponible":
                    try:
                        dia_str, idx_str = key.split("_")
                        t_elem = ET.SubElement(r_pl_node, "tramo", {
                            "dia": dia_str,
                            "indice": idx_str,
                            "marco": str(r_data.get("submarco") or "A")
                        })
                        t_elem.text = str(estado)
                    except ValueError:
                        continue

            integ_elem = r_node.find("integrantes")
            if integ_elem is None:
                integ_elem = ET.SubElement(r_node, "integrantes")
            for child in list(integ_elem):
                integ_elem.remove(child)
            for prof_cod in (r_data.get("integrantes") or []):
                if str(prof_cod).strip():
                    ET.SubElement(integ_elem, "integrante").text = str(prof_cod).strip()

        for cod, r_data in reuniones_db_map.items():
            if cod not in reuniones_existentes:
                new_r = ET.SubElement(reuniones_elem, "reunion", {"subMarco": str(r_data.get("submarco") or "A")})
                ET.SubElement(new_r, "nombre").text = str(r_data.get("nombre") or cod)
                ET.SubElement(new_r, "numeroDeReuniones").text = str(int(r_data.get("numero_reuniones", 1) or 1))
                ET.SubElement(new_r, "dobleDuracion").text = "true" if r_data.get("doble_duracion") else "false"
                ET.SubElement(new_r, "tipoDeTarea").text = str(r_data.get("tipo_tarea", "") or "")
                ET.SubElement(new_r, "lectiva").text = "true" if r_data.get("lectiva") else "false"
                r_pl_node = ET.SubElement(new_r, "plantilla")
                for key, estado in sorted((r_data.get("plantilla") or {}).items()):
                    if estado and estado != "disponible":
                        try:
                            dia_str, idx_str = key.split("_")
                            t_elem = ET.SubElement(r_pl_node, "tramo", {
                                "dia": dia_str,
                                "indice": idx_str,
                                "marco": str(r_data.get("submarco") or "A")
                            })
                            t_elem.text = str(estado)
                        except ValueError:
                            continue
                integ_elem = ET.SubElement(new_r, "integrantes")
                for prof_cod in (r_data.get("integrantes") or []):
                    if str(prof_cod).strip():
                        ET.SubElement(integ_elem, "integrante").text = str(prof_cod).strip()

    # 5k. Sincronizar <conjuntoDeAulas> desde prep_conjuntos_aulas_trabajo
    conjuntos_trabajo = listar_conjuntos_aulas_trabajo(solo_seleccionados=True)
    if conjuntos_trabajo:
        ca_elem = root.find("conjuntoDeAulas")
        if ca_elem is None:
            ca_elem = ET.SubElement(root, "conjuntoDeAulas")
        for child in list(ca_elem):
            ca_elem.remove(child)
        for c_data in conjuntos_trabajo:
            tag = c_data.get("tipo_tag") or "otroConjunto"
            attrs = {"nombre": str(c_data.get("nombre") or c_data["codigo"])}
            if tag == "general":
                attrs["sinDeclarar"] = str(c_data.get("sin_declarar") or "0")
            c_node = ET.SubElement(ca_elem, tag, attrs)
            for a_cod in (c_data.get("aulas") or []):
                if str(a_cod).strip():
                    ET.SubElement(c_node, "aula").text = str(a_cod).strip()

    # 5l. Sincronizar <complementarias> desde prep_complementarias_trabajo
    comp_trabajo = listar_complementarias_trabajo(solo_seleccionados=True)
    if comp_trabajo:
        comp_elem = root.find("complementarias")
        if comp_elem is None:
            comp_elem = ET.SubElement(root, "complementarias")
        for child in list(comp_elem):
            comp_elem.remove(child)
        for idx_c, c_data in enumerate(comp_trabajo):
            c_node = ET.SubElement(comp_elem, "complementaria", {"subMarco": str(c_data.get("submarco") or "A")})
            ET.SubElement(c_node, "identificador").text = str(idx_c)
            ET.SubElement(c_node, "tarea").text = str(c_data["tarea"])
            ET.SubElement(c_node, "profesor").text = str(c_data["profesor"])
            ET.SubElement(c_node, "lectiva").text = "true" if c_data.get("lectiva") else "false"
            pl_node = ET.SubElement(c_node, "plantilla")
            for key, estado in sorted((c_data.get("plantilla") or {}).items()):
                if estado:
                    try:
                        dia_str, idx_str = key.split("_")
                        t_elem = ET.SubElement(pl_node, "tramo", {
                            "dia": dia_str,
                            "indice": idx_str,
                            "marco": str(c_data.get("submarco") or "A")
                        })
                        t_elem.text = str(estado)
                    except ValueError:
                        continue
            ds_node = ET.SubElement(c_node, "distribucionSemanal")
            dv_node = ET.SubElement(ds_node, "distribucionVariable")
            ET.SubElement(dv_node, "numSesiones").text = f"{float(c_data.get('num_sesiones', 1.0) or 1.0):.2f}"
            ET.SubElement(dv_node, "numMaximoDeSesiones").text = str(int(c_data.get("max_diario", 1) or 1))
            ET.SubElement(dv_node, "numMinimoDeSesiones").text = str(int(c_data.get("min_diario", 1) or 0))
            ET.SubElement(dv_node, "admitirBloquesDiscontinuos").text = "true" if c_data.get("discontinuos", True) else "false"

    # 5m. Sincronizar <sesionesLectivas> y <listasDeRelacion><simultaneas>
    ses_lect_trabajo = listar_sesiones_lectivas_trabajo(solo_seleccionados=True)
    if ses_lect_trabajo:
        sl_elem = root.find("sesionesLectivas")
        if sl_elem is None:
            sl_elem = ET.SubElement(root, "sesionesLectivas")
        for child in list(sl_elem):
            sl_elem.remove(child)

        xids_activos = set()
        for s_data in ses_lect_trabajo:
            xid = str(s_data.get("xghc_id") or s_data["id"])
            xids_activos.add(xid)
            s_node = ET.SubElement(sl_elem, "sesion", {"id": xid})
            ET.SubElement(s_node, "materia").text = str(s_data["materia"])
            ET.SubElement(s_node, "grupo").text = str(s_data["grupo"])
            if s_data.get("profesor"):
                ET.SubElement(s_node, "profesor").text = str(s_data["profesor"])
            ET.SubElement(s_node, "duracionSemanal").text = f"{float(s_data.get('duracion_semanal', 1.0) or 1.0):.2f}"

            ds_node = ET.SubElement(s_node, "distribucionSemanal")
            patrones = s_data.get("distribucion_patrones") or [[1]]
            if s_data.get("distribucion_tipo") == "personalizada" or len(patrones) > 1:
                dp_node = ET.SubElement(ds_node, "distribucionPersonalizada")
                for p in patrones:
                    d_sub = ET.SubElement(dp_node, "distribucion")
                    for n in p:
                        ET.SubElement(d_sub, "numSesiones").text = str(int(n))
            else:
                df_node = ET.SubElement(ds_node, "distribucionFija")
                for n in (patrones[0] if patrones else [1]):
                    ET.SubElement(df_node, "numSesiones").text = str(int(n))

            la_node = ET.SubElement(s_node, "listaDeAulas")
            for a_cod in (s_data.get("aulas") or []):
                if str(a_cod).strip():
                    ET.SubElement(la_node, "aula").text = str(a_cod).strip()

            otras_aulas = s_data.get("otras_aulas") or []
            if otras_aulas:
                oa_node = ET.SubElement(s_node, "otrasAulas")
                for oa in otras_aulas:
                    if isinstance(oa, dict):
                        a_txt = str(oa.get("aula") or "").strip()
                        orig_a = str(oa.get("origen_aula") or "1")
                    else:
                        a_txt = str(oa).strip()
                        orig_a = "1"
                    if a_txt:
                        oa_sub = ET.SubElement(oa_node, "otraAula", {"origenAula": orig_a})
                        ET.SubElement(oa_sub, "aula").text = a_txt

            lalt_node = ET.SubElement(s_node, "listaDeAlternativas")
            for c_alt in (s_data.get("conjuntos_aulas") or ["general"]):
                if str(c_alt).strip():
                    ET.SubElement(lalt_node, "conjuntoAlternativo").text = str(c_alt).strip()

            ET.SubElement(s_node, "tarea").text = str(s_data.get("tarea") or "LEC")
            gm_node = ET.SubElement(s_node, "grupoMateria", {"tipo": str(s_data.get("grupo_materia_tipo") or "N")})
            gm_node.text = str(s_data.get("grupo_materia") or f"{s_data['materia']}/{s_data['grupo']}")

            if s_data.get("departamento"):
                ET.SubElement(s_node, "departamento").text = str(s_data["departamento"])

            opc_node = ET.SubElement(s_node, "opciones")
            opciones_val = dict(DEFAULT_OPCIONES_SESION)
            opciones_val.update(s_data.get("opciones") or {})
            for ok_tag, ov_val in opciones_val.items():
                ET.SubElement(opc_node, ok_tag).text = str(ov_val)

            pl_node = ET.SubElement(s_node, "plantilla")
            for key, estado in sorted((s_data.get("plantilla") or {}).items()):
                if estado and estado != "disponible":
                    try:
                        dia_str, idx_str = key.split("_")
                        estado_xml = "preferentementeNo1" if estado == "preferentementeNo" else str(estado)
                        t_elem = ET.SubElement(pl_node, "tramo", {
                            "dia": dia_str,
                            "indice": idx_str,
                            "marco": "A"
                        })
                        t_elem.text = estado_xml
                    except ValueError:
                        continue

            if s_data.get("otros_grupos"):
                og_node = ET.SubElement(s_node, "otrosGrupos")
                for g_ext in s_data["otros_grupos"]:
                    if str(g_ext).strip():
                        ET.SubElement(og_node, "grupo").text = str(g_ext).strip()

            if s_data.get("otros_profesores"):
                op_node = ET.SubElement(s_node, "otrosProfesores")
                for p_ext in s_data["otros_profesores"]:
                    if str(p_ext).strip():
                        ET.SubElement(op_node, "profesor").text = str(p_ext).strip()

            if s_data.get("otras_materias_grupos"):
                omg_node = ET.SubElement(s_node, "otrasMateriasGrupos")
                for mg in s_data["otras_materias_grupos"]:
                    mg_sub = ET.SubElement(omg_node, "materiaGrupo", {"claveX": str(mg.get("claveX") or "")})
                    ET.SubElement(mg_sub, "materia").text = str(mg.get("materia") or "")
                    ET.SubElement(mg_sub, "grupo").text = str(mg.get("grupo") or "")

            if s_data.get("bloque_simultaneo"):
                ET.SubElement(s_node, "sesionesSimultaneas").text = str(s_data["bloque_simultaneo"])

            if s_data.get("consecutivas"):
                ET.SubElement(s_node, "consecutivas").text = str(s_data["consecutivas"])

            if s_data.get("no_consecutivas"):
                nc_node = ET.SubElement(s_node, "noConsecutivas")
                for ncid in s_data["no_consecutivas"]:
                    ET.SubElement(nc_node, "sesion").text = str(ncid)

            ed_dict = s_data.get("en_distinto_dia") or {}
            if ed_dict.get("sesiones") or ed_dict.get("enDiasSeguidos"):
                ed_node = ET.SubElement(s_node, "enDistintoDia")
                if ed_dict.get("sesiones"):
                    eds_node = ET.SubElement(ed_node, "sesiones")
                    for edsid in ed_dict["sesiones"]:
                        ET.SubElement(eds_node, "sesion").text = str(edsid)
                if ed_dict.get("enDiasSeguidos"):
                    ET.SubElement(ed_node, "enDiasSeguidos").text = str(ed_dict["enDiasSeguidos"])

        # Sincronizar <listasDeRelacion><simultaneas>
        simultaneas_trabajo = listar_simultaneas_trabajo()
        ldr_elem = root.find("listasDeRelacion")
        if ldr_elem is None:
            ldr_elem = ET.SubElement(root, "listasDeRelacion")
        sim_elem = ldr_elem.find("simultaneas")
        if sim_elem is None:
            sim_elem = ET.SubElement(ldr_elem, "simultaneas")
        for child in list(sim_elem):
            sim_elem.remove(child)
        for b_data in simultaneas_trabajo:
            sids_b = [str(x) for x in (b_data.get("sesiones") or []) if str(x) in xids_activos]
            if len(sids_b) < 2:
                continue
            b_node = ET.SubElement(sim_elem, "bloqueDeSesiones", {
                "id": str(b_data["id"]),
                "submarco": str(b_data.get("submarco") or "A")
            })
            bs_node = ET.SubElement(b_node, "sesiones")
            for xid in sids_b:
                ET.SubElement(bs_node, "sesion").text = xid
            bpl_node = ET.SubElement(b_node, "plantilla")
            for key, estado in sorted((b_data.get("plantilla") or {}).items()):
                if estado and estado != "disponible":
                    try:
                        dia_str, idx_str = key.split("_")
                        t_elem = ET.SubElement(bpl_node, "tramo", {
                            "dia": dia_str,
                            "indice": idx_str,
                            "marco": str(b_data.get("submarco") or "A")
                        })
                        t_elem.text = str(estado)
                    except ValueError:
                        continue

    # 6. Serializar XML en ISO-8859-1
    xml_body = ET.tostring(root, encoding="ISO-8859-1")
    if not xml_body.startswith(b"<?xml"):
        xml_body = b'<?xml version="1.0" encoding="ISO-8859-1"?>\r\n' + xml_body

    # 6. Prefijo binario Peñalara: b'M\x06\xc0' + uint32 LE con len(xml_body) + 1
    prefix = b"M\x06\xc0" + struct.pack("<I", len(xml_body) + 1)

    # 7. Sufijo
    if not suffix_bytes:
        suffix_bytes = b"\n" + struct.pack("<I", 0)

    # 8. Unir y comprimir gzip
    raw_payload = prefix + xml_body + suffix_bytes
    return gzip.compress(raw_payload)
