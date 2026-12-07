"""
Servidor Principal FastAPI para la Plataforma de Gestión y Auditoría de Horarios.
Provee la API REST y sirve la interfaz web para los 3 jefes de estudios.
"""

import os
import shutil
from collections import defaultdict
from typing import Optional, Dict, Any, List
from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Query, Body
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse, Response
from fastapi.middleware.cors import CORSMiddleware

from .database import (
    init_db,
    guardar_nueva_version,
    listar_versiones,
    obtener_version,
    obtener_version_activa,
    establecer_version_activa
)
from .config_parametros import (
    cargar_parametros,
    actualizar_parametro,
    inicializar_parametros_si_no_existen
)
from .parser_xrho import parse_xrho_file
from .auditoria.cantidad import auditar_cantidad
from .auditoria.calidad import auditar_calidad
from .auditoria.diferencial import (
    comparar_auditorias_calidad,
    comparar_auditorias_cantidad,
    comparar_rejilla_horario
)
from .preparacion.servicio_preparacion import (
    inicializar_fuentes_si_no_existen,
    obtener_comparativa_grupos,
    generar_tabla_grupos_desde_seleccion,
    obtener_recursos_disponibles,
    obtener_plantilla_grupo_para_visor,
    alternar_estado_tramo,
    cambiar_bloque_plantilla,
    aplicar_patron_horario,
    obtener_plantilla_docente_para_visor,
    alternar_estado_tramo_docente,
    cambiar_bloque_plantilla_docente,
    aplicar_patron_horario_docente,
    obtener_plantilla_aula_para_visor,
    alternar_estado_tramo_aula,
    cambiar_bloque_plantilla_aula,
    aplicar_patron_horario_aula,
    obtener_plantilla_guardia_para_visor,
    alternar_estado_tramo_guardia,
    cambiar_bloque_plantilla_guardia,
    aplicar_patron_horario_guardia,
    obtener_plantilla_ocupacion_para_visor,
    alternar_estado_tramo_ocupacion,
    cambiar_bloque_plantilla_ocupacion,
    aplicar_patron_horario_ocupacion,
    obtener_plantilla_complementaria_para_visor,
    alternar_estado_tramo_complementaria,
    cambiar_bloque_plantilla_complementaria,
    aplicar_patron_horario_complementaria,
    obtener_plantilla_reunion_para_visor,
    alternar_estado_tramo_reunion,
    cambiar_bloque_plantilla_reunion,
    aplicar_patron_horario_reunion,
    reiniciar_preparacion,
    cargar_xghc_a_base_datos,
    exportar_xghc_desde_base_datos,
    actualizar_grupos_desde_seleccion,
    obtener_comparativa_sesiones,
    actualizar_sesiones_desde_seleccion,
    obtener_comparativa_cursos,
    actualizar_cursos_desde_seleccion,
    obtener_comparativa_ocupaciones,
    actualizar_ocupaciones_desde_seleccion,
    listar_ocupaciones_trabajo_enriquecidas,
    obtener_comparativa_aulas,
    actualizar_aulas_desde_seleccion,
    obtener_comparativa_materias,
    actualizar_materias_desde_seleccion,
    obtener_comparativa_docentes,
    actualizar_docentes_desde_seleccion,
    listar_guardias_trabajo_enriquecidas,
    agregar_integrante_guardia,
    actualizar_integrante_guardia,
    eliminar_integrante_guardia,
    listar_reuniones_trabajo_enriquecidas,
    agregar_integrante_reunion,
    eliminar_integrante_reunion,
    listar_conjuntos_aulas_trabajo_enriquecidos,
    agregar_aula_a_conjunto,
    eliminar_aula_de_conjunto,
    listar_complementarias_trabajo_enriquecidas,
    listar_departamentos_trabajo_enriquecidos,
    obtener_resumen_sesiones_lectivas,
    listar_sesiones_lectivas_por_filtro,
    parsear_distribucion_tmp,
    agregar_simultanea_a_sesion,
    agregar_otro_grupo_a_sesion,
    eliminar_otro_grupo_de_sesion,
    agregar_otro_profesor_a_sesion,
    reemplazar_otro_profesor_en_sesion,
    eliminar_otro_profesor_de_sesion,
    agregar_otra_aula_a_sesion,
    eliminar_otra_aula_de_sesion,
    agregar_otra_materia_a_sesion,
    eliminar_otra_materia_de_sesion,
    obtener_plantilla_sesion_lectiva_para_visor,
    alternar_estado_tramo_sesion_lectiva,
    cambiar_bloque_plantilla_sesion_lectiva,
    aplicar_patron_horario_sesion_lectiva
)
from .preparacion.database_preparacion import (
    listar_grupos_trabajo,
    actualizar_grupo_trabajo,
    guardar_fuente_datos,
    listar_sesiones_trabajo,
    actualizar_sesion_trabajo,
    listar_cursos_trabajo,
    actualizar_curso_trabajo,
    listar_ocupaciones_trabajo,
    actualizar_ocupacion_trabajo,
    listar_aulas_trabajo,
    actualizar_aula_trabajo,
    listar_materias_trabajo,
    actualizar_materia_trabajo,
    listar_docentes_trabajo,
    actualizar_docente_trabajo,
    listar_departamentos_trabajo,
    crear_departamento_trabajo,
    actualizar_departamento_trabajo,
    eliminar_departamento_trabajo,
    asignar_profesor_a_departamento,
    quitar_profesor_de_departamento,
    crear_reunion_trabajo,
    actualizar_reunion_trabajo,
    eliminar_reunion_trabajo,
    crear_conjunto_aulas_trabajo,
    actualizar_conjunto_aulas_trabajo,
    eliminar_conjunto_aulas_trabajo,
    crear_complementaria_trabajo,
    actualizar_complementaria_trabajo,
    eliminar_complementaria_trabajo,
    crear_sesion_lectiva_trabajo,
    actualizar_sesion_lectiva_trabajo,
    eliminar_sesion_lectiva_trabajo,
    desvincular_sesion_simultanea_db,
    obtener_resumen_fuentes
)
from .preparacion.parser_itaca import parse_itaca_xml
from .preparacion.parser_xghc import parse_xghc
from .preparacion.revision_xghc import (
    revisar_cantidad_xghc,
    obtener_detalle_cantidad_xghc,
)

app = FastAPI(title="Gestor y Auditor de Horarios GHC Peñalara", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FRONTEND_DIR = os.path.join(BASE_DIR, "frontend")
FUENTES_DIR = os.path.join(BASE_DIR, "Fuentes")


@app.on_event("startup")
def startup_event():
    init_db()
    inicializar_parametros_si_no_existen()
    inicializar_fuentes_si_no_existen()

    # Si no hay versiones guardadas, poblar automáticamente con el fichero inicial de Fuentes
    versiones = listar_versiones()
    if not versiones:
        fichero_inicial = os.path.join(FUENTES_DIR, "Hor26_27_20261105_v1.xrho")
        if os.path.exists(fichero_inicial):
            print(f"Poblando versión inicial v1 desde {fichero_inicial}...")
            datos = parse_xrho_file(fichero_inicial)
            guardar_nueva_version(
                codigo="v1",
                nombre_fichero="Hor26_27_20261105_v1.xrho",
                notas="Versión inicial del curso 2026-2027",
                datos=datos,
                activar=True
            )
            print("Versión inicial v1 cargada con éxito.")


# -----------------------------------------------------------------------------
# Endpoints de Versiones
# -----------------------------------------------------------------------------

@app.get("/api/versiones")
def api_listar_versiones():
    return listar_versiones()


@app.post("/api/versiones/activar")
def api_activar_version(payload: Dict[str, str]):
    codigo = payload.get("codigo")
    if not codigo:
        raise HTTPException(status_code=400, detail="Debe indicar el código de versión")
    establecer_version_activa(codigo)
    return {"status": "ok", "versionActiva": codigo}


@app.post("/api/versiones/importar")
async def api_importar_version(
    file: UploadFile = File(...),
    codigo: Optional[str] = Form(None),
    notas: Optional[str] = Form("")
):
    if not file.filename.endswith(".xrho"):
        raise HTTPException(status_code=400, detail="El archivo debe tener extensión .xrho")

    # Si no se indica código, calcular siguiente v2, v3...
    if not codigo:
        vers = listar_versiones()
        codigo = f"v{len(vers) + 1}"

    # Guardar archivo temporalmente para parsear
    temp_path = os.path.join(BASE_DIR, "data", f"temp_{file.filename}")
    os.makedirs(os.path.dirname(temp_path), exist_ok=True)
    with open(temp_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        datos = parse_xrho_file(temp_path)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)

    v_id = guardar_nueva_version(
        codigo=codigo,
        nombre_fichero=file.filename,
        notas=notas or f"Importación de {file.filename}",
        datos=datos,
        activar=True
    )

    return {
        "status": "ok",
        "versionId": v_id,
        "codigo": codigo,
        "profesores": len(datos.get("profesores", [])),
        "grupos": len(datos.get("grupos", [])),
        "aulas": len(datos.get("aulas", []))
    }


# -----------------------------------------------------------------------------
# Endpoints de Auditoría y Cuadro de Mando
# -----------------------------------------------------------------------------

def _resolver_versiones(version_actual_cod: Optional[str], comparar_con_cod: Optional[str]):
    if version_actual_cod:
        v_act = obtener_version(version_actual_cod)
    else:
        v_act = obtener_version_activa()

    if not v_act:
        raise HTTPException(status_code=404, detail="No hay ninguna versión de horario disponible")

    v_comp = None
    if comparar_con_cod and comparar_con_cod != "ninguna" and comparar_con_cod != v_act["codigo"]:
        v_comp = obtener_version(comparar_con_cod)

    return v_act, v_comp


@app.get("/api/dashboard")
def api_dashboard(
    version: Optional[str] = None,
    comparar_con: Optional[str] = None
):
    v_act, v_comp = _resolver_versiones(version, comparar_con)
    params = cargar_parametros()
    datos_act = v_act["datos"]

    # Auditorías de cantidad y calidad
    aud_cant_act = auditar_cantidad(datos_act, params)
    aud_cal_act = auditar_calidad(datos_act, params)

    # 1. Conteo de Horas por Profesor (para completos vs parciales usando auditoría consolidada)
    profesores_list = datos_act.get("profesores", [])
    prof_aud_map = {p["id"]: p for p in aud_cant_act.get("profesores", [])}

    # Conteo por departamento encontrado con normalización de nombres
    dptos_raw_list = datos_act.get("departamentos", [])
    dept_map = {d["nombre"]: d.get("nombreCompleto", d["nombre"]) for d in dptos_raw_list}
    for d in dptos_raw_list:
        dept_map[d.get("nombreCompleto", d["nombre"])] = d.get("nombreCompleto", d["nombre"])

    dept_profes_encontrados = defaultdict(lambda: {"completos": 0, "parciales": defaultdict(int), "profes": []})
    total_completos = 0
    total_parciales = 0
    desglose_parciales_global = defaultdict(int)

    for p in profesores_list:
        pid = p["id"]
        p_aud = prof_aud_map.get(pid, {})
        d_raw = p.get("departamento") or "Sin Departamento"
        d = dept_map.get(d_raw, d_raw)
        dept_profes_encontrados[d]["profes"].append(p)

        es_comp = p_aud.get("esCompleto", False)
        h_lec = p_aud.get("lectivas", 0)

        if es_comp:
            dept_profes_encontrados[d]["completos"] += 1
            total_completos += 1
        else:
            dept_profes_encontrados[d]["parciales"][h_lec] += 1
            total_parciales += 1
            desglose_parciales_global[h_lec] += 1

    # Departamentos encontrados (ordenados de mayor a menor número de profesores)
    departamentos_detalle = []
    for d_nom, enc in sorted(dept_profes_encontrados.items(), key=lambda x: -len(x[1]["profes"])):
        completos_enc = enc["completos"]
        parciales_enc_list = []
        for h_parc, count_parc in sorted(enc["parciales"].items()):
            parciales_enc_list.append({"horas": h_parc, "cantidad": count_parc})
        tot_enc = len(enc["profes"])

        departamentos_detalle.append({
            "nombre": d_nom,
            "completosEncontrados": completos_enc,
            "parcialesEncontrados": parciales_enc_list,
            "totalEncontrados": tot_enc
        })

    # 2. Grupos por Macro-Etapas y Sub-etapas apiladas (ESO, BACH, FP)
    macro_grupos = {"ESO": 0, "BACH": 0, "FP": 0}
    desglose_etapas = defaultdict(int)
    for g in datos_act.get("grupos", []):
        etapa = g.get("etapa", "OTROS")
        desglose_etapas[etapa] += 1
        if etapa in ["1ESO", "2ESO", "3ESO", "4ESO", "UECO"]:
            macro_grupos["ESO"] += 1
        elif etapa in ["1BACH", "2BACH"]:
            macro_grupos["BACH"] += 1
        elif etapa in ["FPB", "GM", "GS", "CE"]:
            macro_grupos["FP"] += 1

    grupos_macro_detalle = {
        "categorias": ["ESO", "Bachillerato", "Formación Profesional"],
        "totales": [macro_grupos["ESO"], macro_grupos["BACH"], macro_grupos["FP"]],
        "desglose": {
            "ESO": [
                {"nombre": "1º ESO", "grupos": desglose_etapas.get("1ESO", 0), "color": "#38bdf8"},
                {"nombre": "2º ESO", "grupos": desglose_etapas.get("2ESO", 0), "color": "#0ea5e9"},
                {"nombre": "3º ESO", "grupos": desglose_etapas.get("3ESO", 0), "color": "#0284c7"},
                {"nombre": "4º ESO", "grupos": desglose_etapas.get("4ESO", 0), "color": "#0369a1"},
                {"nombre": "UECO", "grupos": desglose_etapas.get("UECO", 0), "color": "#bae6fd"}
            ],
            "BACH": [
                {"nombre": "1º Bachillerato", "grupos": desglose_etapas.get("1BACH", 0), "color": "#a855f7"},
                {"nombre": "2º Bachillerato", "grupos": desglose_etapas.get("2BACH", 0), "color": "#7e22ce"}
            ],
            "FP": [
                {"nombre": "FP Básica", "grupos": desglose_etapas.get("FPB", 0), "color": "#34d399"},
                {"nombre": "Grado Medio", "grupos": desglose_etapas.get("GM", 0), "color": "#10b981"},
                {"nombre": "Grado Superior", "grupos": desglose_etapas.get("GS", 0), "color": "#059669"},
                {"nombre": "Cursos Especialización", "grupos": desglose_etapas.get("CE", 0), "color": "#047857"}
            ]
        }
    }

    # 3. Aulas: encontradas, usadas y distribución por sede
    aulas_list = datos_act.get("aulas", [])
    aulas_usadas_set = set()
    for t in datos_act.get("horario", []):
        for c in t.get("clases", []):
            if c.get("aula"):
                aulas_usadas_set.add(c["aula"])

    aulas_por_sede = defaultdict(lambda: {"total": 0, "usadas": 0, "aulas": []})
    for a in aulas_list:
        aid = a["id"]
        sede = "Sede A"
        if aid.startswith("B"):
            sede = "Sede B"
        elif aid.startswith("E") or aid.startswith("Fict") or aid.startswith("LABORA"):
            sede = "Específicas / Otras"
        elif aid.startswith("P001") or "DPTO" in aid or "SALA" in aid:
            sede = "Instalaciones / Dptos"

        aulas_por_sede[sede]["total"] += 1
        aulas_por_sede[sede]["aulas"].append(aid)
        if aid in aulas_usadas_set:
            aulas_por_sede[sede]["usadas"] += 1

    aulas_sede_detalle = sorted([
        {"sede": k, "total": v["total"], "usadas": v["usadas"], "noUsadas": v["total"] - v["usadas"]}
        for k, v in aulas_por_sede.items()
    ], key=lambda x: -x["total"])

    # 4. Guardias: ordenadas de mayor a menor número de horas
    guardias_horas_enc = defaultdict(int)
    for t in datos_act.get("horario", []):
        for g in t.get("guardias", []):
            guardias_horas_enc[g.get("nombre", "Guardia")] += 1

    guardias_detalle = sorted([
        {"nombre": g_nom, "horas": h}
        for g_nom, h in guardias_horas_enc.items()
    ], key=lambda x: -x["horas"])
    tot_guardias_enc = sum(guardias_horas_enc.values())

    # 5. Reuniones: tabla con integrantes y horas
    reuniones_detalle = []
    reun_def = datos_act.get("reunionesDef", {})
    reun_horas_map = defaultdict(int)
    reun_tramos_map = defaultdict(list)

    for t in datos_act.get("horario", []):
        d = t.get("dia")
        idx = t.get("indice")
        for r in t.get("reuniones", []):
            r_nom = r.get("nombre")
            reun_horas_map[r_nom] += 1
            reun_tramos_map[r_nom].append({"dia": d, "indice": idx})

    for r_nom, r_info in reun_def.items():
        integrantes = r_info.get("integrantes", [])
        es_dpto = "RDD" in r_nom.upper() or "DEPART" in r_nom.upper()
        reuniones_detalle.append({
            "nombre": r_nom,
            "tipo": "Departamento" if es_dpto else "Coordinación / General",
            "integrantes": len(integrantes),
            "horasSemanales": reun_horas_map.get(r_nom, 0),
            "tramos": reun_tramos_map.get(r_nom, [])
        })

    reuniones_detalle.sort(key=lambda x: -x["integrantes"])
    tot_horas_reuniones = sum(r["horasSemanales"] for r in reuniones_detalle)

    # 6. Horas Globales
    tot_horas_lectivas = sum(p["lectivas"] for p in aud_cant_act["profesores"])
    tot_horas_comp = sum(p["totalComplementarias"] for p in aud_cant_act["profesores"])

    # 7. Resumen de 8 KPIs Globales en 2 niveles (orden estricto sin esperados)
    parciales_sub_str = ", ".join([f"{count} a {h}h" for h, count in sorted(desglose_parciales_global.items())])
    sedes_sub_str = " • ".join([f"{s['sede']}: {s['total']} ({s['usadas']} usadas)" for s in aulas_sede_detalle])

    kpis_globales = [
        {
            "id": "departamentos",
            "titulo": "Departamentos",
            "icono": "fa-sitemap",
            "valorPrincipal": len(dept_profes_encontrados),
            "nivel2Texto": "22 departamentos activos en el centro",
            "estado": "OK"
        },
        {
            "id": "profesores",
            "titulo": "Profesores",
            "icono": "fa-chalkboard-user",
            "valorPrincipal": len(profesores_list),
            "nivel2Texto": f"A tiempo completo: {total_completos} • A tiempo parcial ({total_parciales}): {parciales_sub_str}",
            "estado": "OK"
        },
        {
            "id": "grupos",
            "titulo": "Grupos",
            "icono": "fa-users-rectangle",
            "valorPrincipal": len(datos_act.get("grupos", [])),
            "nivel2Texto": f"ESO: {macro_grupos['ESO']} • BACH: {macro_grupos['BACH']} • FP: {macro_grupos['FP']}",
            "estado": "OK"
        },
        {
            "id": "aulas",
            "titulo": "Aulas",
            "icono": "fa-door-open",
            "valorPrincipal": len(aulas_list),
            "nivel2Texto": f"{len(aulas_usadas_set)} usadas en horario • {sedes_sub_str}",
            "estado": "OK"
        },
        {
            "id": "guardias",
            "titulo": "Guardias",
            "icono": "fa-shield",
            "valorPrincipal": f"{tot_guardias_enc}h",
            "nivel2Texto": f"{len(guardias_detalle)} tipos de guardia en horario",
            "estado": "OK"
        },
        {
            "id": "reuniones",
            "titulo": "Horas Reuniones",
            "icono": "fa-handshake",
            "valorPrincipal": f"{tot_horas_reuniones}h",
            "nivel2Texto": f"{len(reuniones_detalle)} reuniones planificadas",
            "estado": "OK"
        },
        {
            "id": "horas_lectivas",
            "titulo": "Horas Lectivas",
            "icono": "fa-book-open",
            "valorPrincipal": f"{tot_horas_lectivas}h",
            "nivel2Texto": f"Media de {round(tot_horas_lectivas / max(1, len(profesores_list)), 1)}h lectivas por profesor",
            "estado": "OK"
        },
        {
            "id": "horas_complementarias",
            "titulo": "Horas Complementarias",
            "icono": "fa-briefcase",
            "valorPrincipal": f"{tot_horas_comp}h",
            "nivel2Texto": f"Permanencia total plantilla: {tot_horas_lectivas + tot_horas_comp}h",
            "estado": "OK"
        }
    ]

    # Comparativa con versión anterior (si aplica)
    resumen_comparativo = None
    if v_comp:
        datos_comp = v_comp["datos"]
        aud_cant_comp = auditar_cantidad(datos_comp, params)
        aud_cal_comp = auditar_calidad(datos_comp, params)
        diff_cal = comparar_auditorias_calidad(aud_cal_comp, aud_cal_act)
        resumen_comparativo = {
            "versionComparada": v_comp["codigo"],
            "diferencialCalidad": diff_cal["resumenDiferencial"]
        }

    return {
        "version": {
            "codigo": v_act["codigo"],
            "nombreFichero": v_act["nombre_fichero"],
            "fecha": v_act["fecha_creacion"],
            "notas": v_act["notas"]
        },
        "resumenComparativo": resumen_comparativo,
        "kpisGlobales": kpis_globales,
        "auditoriaCalidadResumen": aud_cal_act["resumen"],
        "auditoriaCantidadResumen": aud_cant_act["resumen"],
        "departamentosDetalle": departamentos_detalle,
        "gruposMacroDetalle": grupos_macro_detalle,
        "aulasSedeDetalle": aulas_sede_detalle,
        "guardiasDetalle": guardias_detalle,
        "reunionesDetalle": reuniones_detalle
    }


@app.get("/api/auditoria/cantidad")
def api_auditoria_cantidad(
    version: Optional[str] = None,
    comparar_con: Optional[str] = None
):
    v_act, v_comp = _resolver_versiones(version, comparar_con)
    params = cargar_parametros()
    aud_act = auditar_cantidad(v_act["datos"], params)

    if v_comp:
        aud_comp = auditar_cantidad(v_comp["datos"], params)
        diff_cant = comparar_auditorias_cantidad(aud_comp, aud_act)
        return {
            "versionActiva": v_act["codigo"],
            "versionComparada": v_comp["codigo"],
            "resumen": aud_act["resumen"],
            "profesores": diff_cant["profesoresDiff"],
            "grupos": diff_cant["gruposDiff"]
        }

    return {
        "versionActiva": v_act["codigo"],
        "versionComparada": None,
        "resumen": aud_act["resumen"],
        "profesores": aud_act["profesores"],
        "grupos": aud_act["grupos"]
    }


@app.get("/api/auditoria/calidad")
def api_auditoria_calidad(
    version: Optional[str] = None,
    comparar_con: Optional[str] = None
):
    v_act, v_comp = _resolver_versiones(version, comparar_con)
    params = cargar_parametros()
    aud_act = auditar_calidad(v_act["datos"], params)

    if v_comp:
        aud_comp = auditar_calidad(v_comp["datos"], params)
        diff_cal = comparar_auditorias_calidad(aud_comp, aud_act)
        return {
            "versionActiva": v_act["codigo"],
            "versionComparada": v_comp["codigo"],
            "resumen": aud_act["resumen"],
            "consultas": aud_act.get("consultas", []),
            "consultasGrupos": aud_act.get("consultasGrupos", []),
            "consultasProfesores": aud_act.get("consultasProfesores", []),
            "resumenDiferencial": diff_cal["resumenDiferencial"],
            "incidencias": diff_cal["todasConDiferencial"],
            "resueltas": diff_cal["resueltas"],
            "nuevas": diff_cal["nuevas"],
            "persistentes": diff_cal["persistentes"]
        }

    return {
        "versionActiva": v_act["codigo"],
        "versionComparada": None,
        "resumen": aud_act["resumen"],
        "consultas": aud_act.get("consultas", []),
        "consultasGrupos": aud_act.get("consultasGrupos", []),
        "consultasProfesores": aud_act.get("consultasProfesores", []),
        "resumenDiferencial": None,
        "incidencias": aud_act["incidencias"]
    }


# -----------------------------------------------------------------------------
# Endpoints de Visor de Horarios y Entidades
# -----------------------------------------------------------------------------

@app.get("/api/entidades")
def api_entidades(version: Optional[str] = None):
    v_act, _ = _resolver_versiones(version, None)
    datos = v_act["datos"]
    return {
        "profesores": sorted([{"id": p["id"], "nombre": f"{p['abreviatura']} - {p['nombreCompleto']}", "departamento": p.get("departamento", "")} for p in datos.get("profesores", [])], key=lambda x: x["nombre"]),
        "grupos": sorted([{"id": g["nombre"], "nombre": f"{g['abreviatura']} ({g['etapa']})", "etapa": g["etapa"]} for g in datos.get("grupos", [])], key=lambda x: x["nombre"]),
        "aulas": sorted([{"id": a["id"], "nombre": f"{a['abreviatura']} ({a['sedeSugerida']})"} for a in datos.get("aulas", [])], key=lambda x: x["nombre"])
    }


@app.get("/api/horarios/{tipo}/{entidad_id}")
def api_obtener_horario(
    tipo: str,
    entidad_id: str,
    version: Optional[str] = None,
    comparar_con: Optional[str] = None
):
    if tipo not in ["profesor", "grupo", "aula"]:
        raise HTTPException(status_code=400, detail="El tipo debe ser profesor, grupo o aula")

    v_act, v_comp = _resolver_versiones(version, comparar_con)
    datos_act = v_act["datos"]
    tramos_act = datos_act.get("horario", [])
    marcos = datos_act.get("marcos", [])

    # Obtener configuración de tramos horarios del marco A
    marco_tramos = marcos[0].get("tramos", []) if marcos else []
    tramos_dia_info = {t["indice"]: t for t in marco_tramos if t["dia"] == 0}

    # Estructura de la rejilla semanal (5 días x 17 tramos)
    rejilla = defaultdict(lambda: defaultdict(list))
    for tramo in tramos_act:
        d = tramo.get("dia")
        idx = tramo.get("indice")

        if tipo == "profesor":
            for c in tramo.get("clases", []):
                if c.get("profesor") == entidad_id:
                    rejilla[d][idx].append({
                        "tipo": "clase",
                        "materia": c.get("materia"),
                        "aula": c.get("aula"),
                        "grupo": c.get("grupo")
                    })
            for g in tramo.get("guardias", []):
                if g.get("profesor") == entidad_id:
                    rejilla[d][idx].append({
                        "tipo": "guardia",
                        "nombre": g.get("nombre")
                    })
            for r in tramo.get("reuniones", []):
                if entidad_id in r.get("profesores", []):
                    rejilla[d][idx].append({
                        "tipo": "reunion",
                        "nombre": r.get("nombre")
                    })
            for comp in tramo.get("complementarias", []):
                if comp.get("profesor") == entidad_id:
                    rejilla[d][idx].append({
                        "tipo": "complementaria",
                        "tarea": comp.get("tarea")
                    })

        elif tipo == "grupo":
            for c in tramo.get("clases", []):
                clase_grupos = c.get("grupos") or ([c.get("grupo")] if c.get("grupo") else [])
                if entidad_id == c.get("grupo") or entidad_id in clase_grupos:
                    rejilla[d][idx].append({
                        "tipo": "clase",
                        "materia": c.get("materia"),
                        "profesor": c.get("profesor"),
                        "aula": c.get("aula")
                    })

        elif tipo == "aula":
            for c in tramo.get("clases", []):
                if c.get("aula") == entidad_id:
                    rejilla[d][idx].append({
                        "tipo": "clase",
                        "materia": c.get("materia"),
                        "profesor": c.get("profesor"),
                        "grupo": c.get("grupo")
                    })

    # Si hay comparación con otra versión, obtener tramos modificados
    diferencial = None
    if v_comp:
        tramos_comp = v_comp["datos"].get("horario", [])
        diferencial = comparar_rejilla_horario(tramos_comp, tramos_act, tipo, entidad_id)

    return {
        "entidadTipo": tipo,
        "entidadId": entidad_id,
        "versionActiva": v_act["codigo"],
        "versionComparada": v_comp["codigo"] if v_comp else None,
        "tramosHorarios": [tramos_dia_info.get(i, {"indice": i, "horaEntrada": "", "horaSalida": "", "tipo": "lectivo"}) for i in range(17)],
        "rejilla": {d: dict(rejilla[d]) for d in range(5)},
        "diferencial": diferencial
    }


# -----------------------------------------------------------------------------
# Endpoints de Parámetros
# -----------------------------------------------------------------------------

@app.get("/api/parametros")
def api_obtener_parametros():
    return cargar_parametros()


@app.put("/api/parametros")
def api_guardar_parametros(payload: Dict[str, Any]):
    from .config_parametros import (
        obtener_horas_lectivas_estandar_tabla,
        obtener_permanencia_maxima_tabla,
    )

    for k, v in payload.items():
        if k == "horarios_parciales":
            # Ignorar clave legacy para evitar que pestañas antiguas sobrescriban horas_permanencia
            continue
        if k == "reduccion_guardias_tutor_fp":
            try:
                red_val = max(0, int(float(v or 0)))
            except (ValueError, TypeError):
                red_val = 1
            actualizar_parametro("reduccion_guardias_tutor_fp", red_val)
            continue
        if k == "horas_permanencia" and isinstance(v, list):
            limpia = []
            for fila in v:
                if not isinstance(fila, dict):
                    continue
                row_clean = {}
                for campo in ("lectivas", "guardias", "atencion_familias", "reunion_dpto", "autorizadas"):
                    try:
                        val_int = max(0, int(float(fila.get(campo, 0) or 0)))
                    except (ValueError, TypeError):
                        val_int = 0
                    row_clean[campo] = val_int
                limpia.append(row_clean)
            limpia.sort(key=lambda x: x["lectivas"])
            actualizar_parametro("horas_permanencia", limpia)

            # Sincronizar parámetros derivados de la tabla para compatibilidad
            tmp_p = {"horas_permanencia": limpia}
            perm_max = obtener_permanencia_maxima_tabla(tmp_p)
            h_std = obtener_horas_lectivas_estandar_tabla(tmp_p)
            actualizar_parametro("permanencia_maxima", perm_max)
            actualizar_parametro("horas_lectivas_completas", h_std)
            fila_comp = next((f for f in limpia if f["lectivas"] == h_std), None)
            if fila_comp:
                actualizar_parametro("guardias_estandar", fila_comp["guardias"])
                actualizar_parametro("atencion_familias_estandar", fila_comp["atencion_familias"])
                actualizar_parametro("reunion_dpto_estandar", fila_comp["reunion_dpto"])
                actualizar_parametro("autorizadas_estandar", fila_comp["autorizadas"])
            continue

        actualizar_parametro(k, v)
        if k == "horas_por_nivel" and isinstance(v, list):
            # Sincronizar el diccionario horas_presenciales_por_etapa
            mapa_horas = {}
            for item in v:
                nivel_key = item.get("nivel")
                h_val = item.get("horas_presencial")
                if h_val is None:
                    h_val = item.get("horas", 30)
                try:
                    h_val = int(h_val)
                except (ValueError, TypeError):
                    h_val = 30
                if nivel_key:
                    mapa_horas[nivel_key] = h_val
                    if nivel_key == "CFGM":
                        mapa_horas["GM"] = h_val
                    elif nivel_key == "CFGS":
                        mapa_horas["GS"] = h_val
            actualizar_parametro("horas_presenciales_por_etapa", mapa_horas)

    return {"status": "ok", "parametros": cargar_parametros()}


# -----------------------------------------------------------------------------
# Endpoints de Preparación de Horarios (.xghc)
# -----------------------------------------------------------------------------

@app.get("/api/preparacion/comparativa-grupos")
def api_comparativa_grupos():
    """Devuelve la comparativa de grupos entre ITACA y .xghc anterior con sus claves externas."""
    return obtener_comparativa_grupos()


@app.post("/api/preparacion/actualizar-grupos")
def api_actualizar_grupos(payload: Dict[str, Any]):
    """
    Ejecuta el procedimiento estándar de actualización para los grupos seleccionados:
    - Añade los grupos de ITACA seleccionados
    - Actualiza la clave externa oficial de ITACA en los grupos en ambos (preservando aula/tutor/plantilla)
    - Notifica los grupos solo en .xghc que no se borran
    """
    codigos = payload.get("codigos", [])
    if not codigos:
        raise HTTPException(status_code=400, detail="Debe seleccionar al menos un grupo para actualizar")
    return actualizar_grupos_desde_seleccion(codigos)


@app.post("/api/preparacion/generar-grupos-trabajo")
def api_generar_grupos_trabajo(payload: Dict[str, Any]):
    """Compatibilidad: ejecuta la actualización de grupos seleccionados."""
    codigos = payload.get("codigos", [])
    if not codigos:
        raise HTTPException(status_code=400, detail="Debe seleccionar al menos un grupo")
    return actualizar_grupos_desde_seleccion(codigos)


@app.get("/api/preparacion/grupos-trabajo")
def api_listar_grupos_trabajo(solo_seleccionados: bool = Query(False)):
    """Devuelve la tabla de grupos de trabajo guardados para el nuevo .xghc."""
    return listar_grupos_trabajo(solo_seleccionados=solo_seleccionados)


@app.put("/api/preparacion/grupos-trabajo/{codigo}")
def api_actualizar_grupo_trabajo(codigo: str, payload: Dict[str, Any]):
    """Actualiza tutor, aula, selección o nombre/código de un grupo de trabajo."""
    nuevo_codigo = payload.get("nuevo_codigo")
    nombre = payload.get("nombre")
    aula_codigo = payload.get("aula_codigo")
    tutor_id = payload.get("tutor_id")
    tutor_nombre = payload.get("tutor_nombre")
    seleccionado = payload.get("seleccionado")

    try:
        ok = actualizar_grupo_trabajo(
            codigo=codigo,
            nuevo_codigo=nuevo_codigo,
            nombre=nombre,
            aula_codigo=aula_codigo,
            tutor_id=tutor_id,
            tutor_nombre=tutor_nombre,
            seleccionado=seleccionado
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    if not ok:
        raise HTTPException(status_code=404, detail=f"Grupo {codigo} no encontrado")
    return {"status": "ok", "codigo": nuevo_codigo or codigo}


@app.get("/api/preparacion/comparativa-sesiones")
def api_comparativa_sesiones():
    """Devuelve la comparativa de sesiones entre ITACA y .xghc anterior con sus claves externas."""
    return obtener_comparativa_sesiones()


@app.post("/api/preparacion/actualizar-sesiones")
def api_actualizar_sesiones(payload: Dict[str, Any]):
    """
    Ejecuta el procedimiento estándar de actualización para las sesiones seleccionadas:
    - Añade las sesiones de ITACA seleccionadas
    - Actualiza la clave externa oficial de ITACA en las sesiones en ambos
    - Notifica las sesiones solo en .xghc que no se borran
    """
    codigos = payload.get("codigos", [])
    if not codigos:
        raise HTTPException(status_code=400, detail="Debe seleccionar al menos una sesión para actualizar")
    return actualizar_sesiones_desde_seleccion(codigos)


@app.get("/api/preparacion/sesiones-trabajo")
def api_listar_sesiones_trabajo():
    """Devuelve la tabla de sesiones de trabajo guardadas en la base de datos interna."""
    return listar_sesiones_trabajo()


@app.put("/api/preparacion/sesiones-trabajo/{codigo}")
def api_actualizar_sesion_trabajo(codigo: str, payload: Dict[str, Any]):
    """Actualiza campos (hora_desde, hora_hasta, tipo, seleccionado) de una sesión de trabajo."""
    hora_desde = payload.get("hora_desde")
    hora_hasta = payload.get("hora_hasta")
    tipo = payload.get("tipo")
    seleccionado = payload.get("seleccionado")

    try:
        ok = actualizar_sesion_trabajo(
            codigo=codigo,
            hora_desde=hora_desde,
            hora_hasta=hora_hasta,
            tipo=tipo,
            seleccionado=seleccionado
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    if not ok:
        raise HTTPException(status_code=404, detail=f"Sesión {codigo} no encontrada")
    return {"status": "ok", "codigo": codigo}


@app.get("/api/preparacion/comparativa-cursos")
def api_comparativa_cursos():
    """Devuelve la comparativa de cursos entre ITACA y .xghc con sus claves externas."""
    return obtener_comparativa_cursos()


@app.post("/api/preparacion/actualizar-cursos")
def api_actualizar_cursos(payload: Dict[str, Any]):
    """
    Ejecuta el procedimiento estándar de actualización para los cursos seleccionados:
    - Añade los cursos de ITACA seleccionados
    - Actualiza la clave externa oficial de ITACA en los cursos en ambos (y sincroniza grupos)
    - Notifica los cursos solo en .xghc que no se borran
    """
    codigos = payload.get("codigos", [])
    if not codigos:
        raise HTTPException(status_code=400, detail="Debe seleccionar al menos un curso para actualizar")
    return actualizar_cursos_desde_seleccion(codigos)


@app.get("/api/preparacion/cursos")
def api_listar_cursos_trabajo():
    """Devuelve la tabla de cursos de trabajo guardados en la base de datos interna."""
    return listar_cursos_trabajo()


@app.put("/api/preparacion/cursos/{codigo}")
def api_actualizar_curso_trabajo(codigo: str, payload: Dict[str, Any]):
    """Permite renombrar o modificar un curso en los datos internos."""
    nuevo_codigo = payload.get("nuevo_codigo")
    nombre = payload.get("nombre")
    seleccionado = payload.get("seleccionado")

    try:
        ok = actualizar_curso_trabajo(
            codigo=codigo,
            nuevo_codigo=nuevo_codigo,
            nombre=nombre,
            seleccionado=seleccionado
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    if not ok:
        raise HTTPException(status_code=404, detail=f"Curso {codigo} no encontrado")
    return {"status": "ok", "codigo": codigo}


@app.get("/api/preparacion/comparativa-ocupaciones")
def api_comparativa_ocupaciones():
    """Devuelve la comparativa de ocupaciones entre ITACA y .xghc con sus claves externas."""
    return obtener_comparativa_ocupaciones()


@app.post("/api/preparacion/actualizar-ocupaciones")
def api_actualizar_ocupaciones(payload: Dict[str, Any]):
    """
    Ejecuta el procedimiento estándar de actualización para las ocupaciones seleccionadas:
    - Añade las ocupaciones de ITACA seleccionadas
    - Actualiza la clave externa oficial de ITACA en las ocupaciones en ambos
    - Notifica las ocupaciones solo en .xghc que no se borran
    """
    codigos = payload.get("codigos", [])
    if not isinstance(codigos, list):
        raise HTTPException(status_code=400, detail="El payload debe incluir una lista de 'codigos'")
    return actualizar_ocupaciones_desde_seleccion(codigos)


@app.get("/api/preparacion/ocupaciones")
def api_listar_ocupaciones_trabajo():
    """Devuelve la tabla de ocupaciones de trabajo guardadas en la base de datos interna con metadatos de vinculación ITACA."""
    return listar_ocupaciones_trabajo_enriquecidas()


@app.put("/api/preparacion/ocupaciones/{codigo}")
def api_actualizar_ocupacion_trabajo(codigo: str, payload: Dict[str, Any]):
    """Permite modificar una ocupación en los datos internos."""
    nombre = payload.get("nombre")
    seleccionado = payload.get("seleccionado")

    kwargs = {}
    if nombre is not None:
        kwargs["nombre"] = nombre
        kwargs["nombre_completo"] = nombre
    if seleccionado is not None:
        kwargs["seleccionado"] = seleccionado

    ok = actualizar_ocupacion_trabajo(codigo, **kwargs)
    if not ok:
        raise HTTPException(status_code=404, detail=f"Ocupación {codigo} no encontrada")
    return {"status": "ok", "codigo": codigo}


@app.get("/api/preparacion/comparativa-aulas")
def api_comparativa_aulas():
    """Devuelve la comparativa de aulas entre ITACA y .xghc con sus claves externas."""
    return obtener_comparativa_aulas()


@app.post("/api/preparacion/actualizar-aulas")
def api_actualizar_aulas(payload: Dict[str, Any]):
    """
    Ejecuta el procedimiento estándar de actualización para las aulas seleccionadas:
    - Añade las aulas de ITACA seleccionadas
    - Actualiza la clave externa oficial de ITACA en las aulas en ambos
    - Notifica las aulas solo en .xghc que no se borran
    """
    codigos = payload.get("codigos", [])
    if not isinstance(codigos, list):
        raise HTTPException(status_code=400, detail="El payload debe incluir una lista de 'codigos'")
    return actualizar_aulas_desde_seleccion(codigos)


@app.get("/api/preparacion/aulas")
def api_listar_aulas_trabajo():
    """Devuelve la tabla de aulas de trabajo guardadas en la base de datos interna."""
    inicializar_fuentes_si_no_existen()
    return listar_aulas_trabajo()


@app.put("/api/preparacion/aulas/{codigo}")
def api_actualizar_aula_trabajo(codigo: str, payload: Dict[str, Any]):
    """Permite renombrar o modificar un aula en los datos internos."""
    nuevo_codigo = payload.get("nuevo_codigo")
    nombre = payload.get("nombre")
    abreviatura = payload.get("abreviatura")
    capacidad = payload.get("capacidad")
    observaciones = payload.get("observaciones")
    dedicada = payload.get("dedicada")
    seleccionado = payload.get("seleccionado")
    clave_itaca = payload.get("clave_itaca")
    clave_xghc = payload.get("clave_xghc")

    try:
        ok = actualizar_aula_trabajo(
            codigo=codigo,
            nuevo_codigo=nuevo_codigo,
            nombre=nombre,
            abreviatura=abreviatura,
            capacidad=capacidad,
            observaciones=observaciones,
            dedicada=dedicada,
            seleccionado=seleccionado,
            clave_itaca=clave_itaca,
            clave_xghc=clave_xghc
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    if not ok:
        raise HTTPException(status_code=404, detail=f"Aula {codigo} no encontrada")
    return {"status": "ok", "codigo": nuevo_codigo or codigo}


@app.get("/api/preparacion/comparativa-materias")
def api_comparativa_materias():
    """Devuelve la comparativa de materias entre ITACA y .xghc con sus claves externas."""
    return obtener_comparativa_materias()


@app.post("/api/preparacion/actualizar-materias")
def api_actualizar_materias(payload: Dict[str, Any]):
    """
    Ejecuta el procedimiento estándar de actualización para las materias seleccionadas:
    - Añade las materias de ITACA seleccionadas (Regla A)
    - Actualiza la clave externa oficial de ITACA en las materias en ambos (Regla B)
    - Notifica las materias solo en .xghc que no se borran (Regla C)
    """
    codigos = payload.get("codigos", [])
    if not isinstance(codigos, list):
        raise HTTPException(status_code=400, detail="El payload debe incluir una lista de 'codigos'")
    return actualizar_materias_desde_seleccion(codigos)


@app.get("/api/preparacion/materias")
def api_listar_materias_trabajo():
    """Devuelve la tabla de materias de trabajo guardadas en la base de datos interna."""
    inicializar_fuentes_si_no_existen()
    return listar_materias_trabajo()


@app.put("/api/preparacion/materias/{codigo}")
def api_actualizar_materia_trabajo(codigo: str, payload: Dict[str, Any]):
    """Permite renombrar o modificar una materia en los datos internos."""
    nuevo_codigo = payload.get("nuevo_codigo")
    nombre = payload.get("nombre")
    abreviatura = payload.get("abreviatura")
    nombre_completo = payload.get("nombre_completo")
    departamento = payload.get("departamento")
    curso_id = payload.get("curso_id")
    curso_codigo = payload.get("curso_codigo")
    curso_nombre = payload.get("curso_nombre")
    ensenanza = payload.get("ensenanza")
    seleccionado = payload.get("seleccionado")
    clave_itaca = payload.get("clave_itaca")
    clave_xghc = payload.get("clave_xghc")
    contenido_id_itaca = payload.get("contenido_id_itaca")

    try:
        ok = actualizar_materia_trabajo(
            codigo=codigo,
            nuevo_codigo=nuevo_codigo,
            nombre=nombre,
            abreviatura=abreviatura,
            nombre_completo=nombre_completo,
            departamento=departamento,
            curso_id=curso_id,
            curso_codigo=curso_codigo,
            curso_nombre=curso_nombre,
            ensenanza=ensenanza,
            seleccionado=seleccionado,
            clave_itaca=clave_itaca,
            clave_xghc=clave_xghc,
            contenido_id_itaca=contenido_id_itaca
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    if not ok:
        raise HTTPException(status_code=404, detail=f"Materia {codigo} no encontrada")
    return {"status": "ok", "codigo": nuevo_codigo or codigo}


@app.get("/api/preparacion/comparativa-docentes")
def api_comparativa_docentes():
    """Devuelve la comparativa entre los docentes de ITACA y los de la base de datos interna (.xghc)."""
    return obtener_comparativa_docentes()


@app.post("/api/preparacion/actualizar-docentes")
def api_actualizar_docentes(payload: Dict[str, Any]):
    """
    Aplica las 3 Reglas del procedimiento estándar para docentes:
    - Regla A: Nuevos de ITACA -> INSERT en prep_docentes_trabajo
    - Regla B: En ambos -> UPDATE de clave externa ITACA preservando configuración interna
    - Regla C: Solo en .xghc -> NO se borran (aviso informativo)
    """
    codigos = payload.get("codigos", [])
    return actualizar_docentes_desde_seleccion(codigos)


@app.get("/api/preparacion/docentes")
def api_listar_docentes_trabajo():
    """Devuelve la tabla de docentes de trabajo guardados en la base de datos interna."""
    inicializar_fuentes_si_no_existen()
    return listar_docentes_trabajo()


@app.put("/api/preparacion/docentes/{codigo}")
def api_actualizar_docente_trabajo(codigo: str, payload: Dict[str, Any]):
    """Permite renombrar o modificar un docente en los datos internos con propagación en cascada de tutores."""
    try:
        ok = actualizar_docente_trabajo(codigo=codigo, datos=payload)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    if not ok:
        raise HTTPException(status_code=404, detail=f"Docente {codigo} no encontrado")
    return {"status": "ok", "codigo": payload.get("nuevo_codigo") or codigo}


@app.get("/api/preparacion/departamentos")
def api_listar_departamentos_trabajo():
    """Devuelve la tabla de departamentos enriquecida con sus profesores asignados."""
    inicializar_fuentes_si_no_existen()
    return listar_departamentos_trabajo_enriquecidos()


@app.post("/api/preparacion/departamentos")
def api_crear_departamento_trabajo(payload: Dict[str, Any]):
    """Crea un nuevo departamento en los datos internos."""
    nombre = payload.get("nombre") or payload.get("codigo") or ""
    nombre_completo = payload.get("nombre_completo")
    try:
        creado = crear_departamento_trabajo(nombre=nombre, nombre_completo=nombre_completo)
        return {"status": "ok", "departamento": creado}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.put("/api/preparacion/departamentos/{codigo}")
def api_actualizar_departamento_trabajo(codigo: str, payload: Dict[str, Any]):
    """Permite renombrar o modificar un departamento en los datos internos."""
    nuevo_codigo = payload.get("nuevo_codigo")
    nombre = payload.get("nombre")
    nombre_completo = payload.get("nombre_completo")
    try:
        ok = actualizar_departamento_trabajo(
            codigo=codigo,
            nuevo_codigo=nuevo_codigo,
            nombre=nombre,
            nombre_completo=nombre_completo
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    if not ok:
        raise HTTPException(status_code=404, detail=f"Departamento {codigo} no encontrado")
    return {"status": "ok", "codigo": nuevo_codigo or nombre or codigo}


@app.delete("/api/preparacion/departamentos/{codigo}")
def api_eliminar_departamento_trabajo(codigo: str):
    """Elimina un departamento de los datos internos."""
    ok = eliminar_departamento_trabajo(codigo)
    if not ok:
        raise HTTPException(status_code=404, detail=f"Departamento {codigo} no encontrado")
    return {"status": "ok", "codigo": codigo}


@app.post("/api/preparacion/departamentos/{codigo}/profesores")
def api_asignar_profesor_departamento(codigo: str, payload: Dict[str, Any]):
    """Asigna un profesor a un departamento."""
    profesor = (payload.get("profesor") or "").strip()
    if not profesor:
        raise HTTPException(status_code=400, detail="Debes seleccionar un profesor")
    try:
        asignar_profesor_a_departamento(codigo, profesor)
        dptos = listar_departamentos_trabajo_enriquecidos()
        dpto = next((d for d in dptos if d["codigo"] == codigo), None)
        return {"status": "ok", "departamento": dpto}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.delete("/api/preparacion/departamentos/{codigo}/profesores/{profesor}")
def api_quitar_profesor_departamento(codigo: str, profesor: str):
    """Quita un profesor de un departamento."""
    ok = quitar_profesor_de_departamento(codigo, profesor)
    if not ok:
        raise HTTPException(status_code=404, detail=f"El profesor {profesor} no pertenece al departamento {codigo}")
    dptos = listar_departamentos_trabajo_enriquecidos()
    dpto = next((d for d in dptos if d["codigo"] == codigo), None)
    return {"status": "ok", "departamento": dpto}


@app.get("/api/preparacion/guardias")
def api_listar_guardias_trabajo():
    """Devuelve los servicios de guardias con profesores asignados, guardias asignadas y huecos a cubrir."""
    inicializar_fuentes_si_no_existen()
    return listar_guardias_trabajo_enriquecidas()


@app.post("/api/preparacion/guardias/{codigo}/integrantes")
def api_agregar_integrante_guardia(codigo: str, payload: Dict[str, Any]):
    """Añade un profesor a un servicio de guardia con un número de sesiones."""
    profesor = payload.get("profesor") or ""
    numero_guardias = payload.get("numeroDeGuardias", 1)
    try:
        guardia = agregar_integrante_guardia(codigo, profesor, numero_guardias)
        return {"status": "ok", "guardia": guardia}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.put("/api/preparacion/guardias/{codigo}/integrantes/{profesor}")
def api_actualizar_integrante_guardia(codigo: str, profesor: str, payload: Dict[str, Any]):
    """Actualiza el número de sesiones asignadas a un profesor en un servicio de guardia."""
    numero_guardias = payload.get("numeroDeGuardias")
    try:
        guardia = actualizar_integrante_guardia(codigo, profesor, numero_guardias)
        return {"status": "ok", "guardia": guardia}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.delete("/api/preparacion/guardias/{codigo}/integrantes/{profesor}")
def api_eliminar_integrante_guardia(codigo: str, profesor: str):
    """Elimina un profesor de un servicio de guardia."""
    try:
        guardia = eliminar_integrante_guardia(codigo, profesor)
        return {"status": "ok", "guardia": guardia}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.get("/api/preparacion/reuniones")
def api_listar_reuniones_trabajo():
    """Devuelve las reuniones con su ocupación, sesiones, flags y profesores asignados."""
    inicializar_fuentes_si_no_existen()
    return listar_reuniones_trabajo_enriquecidas()


@app.post("/api/preparacion/reuniones")
def api_crear_reunion_trabajo(payload: Dict[str, Any]):
    """Crea una nueva reunión en los datos internos."""
    nombre = payload.get("nombre") or ""
    try:
        creada = crear_reunion_trabajo(
            nombre=nombre,
            numero_reuniones=payload.get("numero_reuniones", 1),
            doble_duracion=bool(payload.get("doble_duracion", False)),
            tipo_tarea=payload.get("tipo_tarea", ""),
            lectiva=bool(payload.get("lectiva", False)),
        )
        reuniones = listar_reuniones_trabajo_enriquecidas()
        enriq = next((r for r in reuniones if r["codigo"] == creada["codigo"]), creada)
        return {"status": "ok", "reunion": enriq}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.put("/api/preparacion/reuniones/{codigo}")
def api_actualizar_reunion_trabajo(codigo: str, payload: Dict[str, Any]):
    """Actualiza propiedades de una reunión (sesiones, doble duración, tipo de tarea, lectiva)."""
    ok = actualizar_reunion_trabajo(
        codigo=codigo,
        numero_reuniones=payload.get("numero_reuniones"),
        doble_duracion=payload.get("doble_duracion"),
        tipo_tarea=payload.get("tipo_tarea"),
        lectiva=payload.get("lectiva"),
    )
    if not ok:
        raise HTTPException(status_code=404, detail=f"Reunión {codigo} no encontrada")
    reuniones = listar_reuniones_trabajo_enriquecidas()
    enriq = next((r for r in reuniones if r["codigo"] == codigo), None)
    return {"status": "ok", "reunion": enriq}


@app.delete("/api/preparacion/reuniones/{codigo}")
def api_eliminar_reunion_trabajo(codigo: str):
    """Elimina una reunión de los datos internos."""
    ok = eliminar_reunion_trabajo(codigo)
    if not ok:
        raise HTTPException(status_code=404, detail=f"Reunión {codigo} no encontrada")
    return {"status": "ok", "codigo": codigo}


@app.post("/api/preparacion/reuniones/{codigo}/integrantes")
def api_agregar_integrante_reunion(codigo: str, payload: Dict[str, Any]):
    """Añade un profesor a una reunión."""
    profesor = payload.get("profesor") or ""
    try:
        reunion = agregar_integrante_reunion(codigo, profesor)
        return {"status": "ok", "reunion": reunion}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.delete("/api/preparacion/reuniones/{codigo}/integrantes/{profesor}")
def api_eliminar_integrante_reunion(codigo: str, profesor: str):
    """Elimina un profesor de una reunión."""
    try:
        reunion = eliminar_integrante_reunion(codigo, profesor)
        return {"status": "ok", "reunion": reunion}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.get("/api/preparacion/conjuntos-aulas")
def api_listar_conjuntos_aulas_trabajo():
    """Devuelve los conjuntos de aulas con su detalle de aulas."""
    inicializar_fuentes_si_no_existen()
    return listar_conjuntos_aulas_trabajo_enriquecidos()


@app.post("/api/preparacion/conjuntos-aulas")
def api_crear_conjunto_aulas_trabajo(payload: Dict[str, Any]):
    """Crea un nuevo conjunto de aulas."""
    nombre = payload.get("nombre") or ""
    try:
        creado = crear_conjunto_aulas_trabajo(nombre)
        conjuntos = listar_conjuntos_aulas_trabajo_enriquecidos()
        enriq = next((c for c in conjuntos if c["codigo"] == creado["codigo"]), creado)
        return {"status": "ok", "conjunto": enriq}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.put("/api/preparacion/conjuntos-aulas/{codigo}")
def api_actualizar_conjunto_aulas_trabajo(codigo: str, payload: Dict[str, Any]):
    """Renombra un conjunto de aulas."""
    nuevo_nombre = payload.get("nombre") or payload.get("nuevo_nombre")
    try:
        ok = actualizar_conjunto_aulas_trabajo(codigo=codigo, nuevo_nombre=nuevo_nombre)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    if not ok:
        raise HTTPException(status_code=404, detail=f"Conjunto de aulas {codigo} no encontrado")
    target_cod = (nuevo_nombre or codigo).strip()
    conjuntos = listar_conjuntos_aulas_trabajo_enriquecidos()
    enriq = next((c for c in conjuntos if c["codigo"] == target_cod), None)
    return {"status": "ok", "conjunto": enriq}


@app.delete("/api/preparacion/conjuntos-aulas/{codigo}")
def api_eliminar_conjunto_aulas_trabajo(codigo: str):
    """Elimina un conjunto de aulas."""
    try:
        ok = eliminar_conjunto_aulas_trabajo(codigo)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    if not ok:
        raise HTTPException(status_code=404, detail=f"Conjunto de aulas {codigo} no encontrado")
    return {"status": "ok", "codigo": codigo}


@app.post("/api/preparacion/conjuntos-aulas/{codigo}/aulas")
def api_agregar_aula_a_conjunto(codigo: str, payload: Dict[str, Any]):
    """Añade un aula a un conjunto de aulas."""
    aula = payload.get("aula") or ""
    try:
        conjunto = agregar_aula_a_conjunto(codigo, aula)
        return {"status": "ok", "conjunto": conjunto}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.delete("/api/preparacion/conjuntos-aulas/{codigo}/aulas/{aula}")
def api_eliminar_aula_de_conjunto(codigo: str, aula: str):
    """Elimina un aula de un conjunto de aulas."""
    try:
        conjunto = eliminar_aula_de_conjunto(codigo, aula)
        return {"status": "ok", "conjunto": conjunto}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.get("/api/preparacion/complementarias")
def api_listar_complementarias_trabajo():
    """Devuelve las actividades complementarias agrupadas por ocupación y por profesor."""
    inicializar_fuentes_si_no_existen()
    return listar_complementarias_trabajo_enriquecidas()


@app.post("/api/preparacion/complementarias")
def api_crear_complementaria_trabajo(payload: Dict[str, Any]):
    """Asigna una ocupación complementaria a un profesor."""
    try:
        creada = crear_complementaria_trabajo(
            tarea=payload.get("tarea") or "",
            profesor=payload.get("profesor") or "",
            num_sesiones=payload.get("num_sesiones", 1.0),
            max_diario=payload.get("max_diario", 1),
            min_diario=payload.get("min_diario", 1),
            discontinuos=bool(payload.get("discontinuos", True)),
            lectiva=bool(payload.get("lectiva", False)),
        )
        return {"status": "ok", "complementaria": creada}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.put("/api/preparacion/complementarias/{comp_id}")
def api_actualizar_complementaria_trabajo(comp_id: int, payload: Dict[str, Any]):
    """Actualiza los parámetros de una actividad complementaria."""
    try:
        ok = actualizar_complementaria_trabajo(
            comp_id=comp_id,
            num_sesiones=payload.get("num_sesiones"),
            max_diario=payload.get("max_diario"),
            min_diario=payload.get("min_diario"),
            discontinuos=payload.get("discontinuos"),
            lectiva=payload.get("lectiva"),
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    if not ok:
        raise HTTPException(status_code=404, detail=f"Complementaria {comp_id} no encontrada")
    return {"status": "ok", "id": comp_id}


@app.delete("/api/preparacion/complementarias/{comp_id}")
def api_eliminar_complementaria_trabajo(comp_id: int):
    """Elimina una actividad complementaria."""
    ok = eliminar_complementaria_trabajo(comp_id)
    if not ok:
        raise HTTPException(status_code=404, detail=f"Complementaria {comp_id} no encontrada")
    return {"status": "ok", "id": comp_id}


# -----------------------------------------------------------------------------
# Sesiones Lectivas (<sesionesLectivas>)
# -----------------------------------------------------------------------------

@app.get("/api/preparacion/sesiones-lectivas/resumen")
def api_resumen_sesiones_lectivas():
    """Devuelve resúmenes por grupo y por profesor y catálogos para la edición de sesiones lectivas."""
    return obtener_resumen_sesiones_lectivas()


@app.get("/api/preparacion/sesiones-lectivas")
def api_listar_sesiones_lectivas(modo: str = Query("por_grupo"), codigo: str = Query("")):
    """Lista las sesiones lectivas filtradas por grupo de alumnos o por profesor."""
    return listar_sesiones_lectivas_por_filtro(modo, codigo)


@app.post("/api/preparacion/sesiones-lectivas")
def api_crear_sesion_lectiva(payload: Dict[str, Any]):
    """Crea una nueva sesión lectiva."""
    try:
        tmp_str = (payload.get("tmp") or "").strip()
        if tmp_str:
            dist_tipo, dist_patrones, dur = parsear_distribucion_tmp(tmp_str)
        else:
            dist_tipo = payload.get("distribucion_tipo", "fija")
            dist_patrones = payload.get("distribucion_patrones")
            dur = float(payload.get("duracion_semanal", 1.0) or 1.0)
        aulas = payload.get("aulas")
        if isinstance(aulas, str):
            aulas = [aulas] if aulas.strip() else []
        elif aulas is None:
            aula_s = (payload.get("aula") or "").strip()
            aulas = [aula_s] if aula_s else []
        conjuntos = payload.get("conjuntos_aulas")
        if isinstance(conjuntos, str):
            conjuntos = [conjuntos] if conjuntos.strip() else ["general"]
        creada = crear_sesion_lectiva_trabajo(
            materia=payload.get("materia") or "",
            grupo=payload.get("grupo") or "",
            profesor=payload.get("profesor") or "",
            duracion_semanal=dur,
            distribucion_tipo=dist_tipo,
            distribucion_patrones=dist_patrones,
            aulas=aulas,
            conjuntos_aulas=conjuntos,
            tarea=payload.get("tarea") or "LEC",
            departamento=payload.get("departamento") or "",
            grupo_materia=payload.get("grupo_materia") or "",
            en_dias_seguidos=payload.get("en_dias_seguidos") or "prohibido",
        )
        return {"status": "ok", "sesion": creada}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.put("/api/preparacion/sesiones-lectivas/{sesion_id}")
def api_actualizar_sesion_lectiva(sesion_id: int, payload: Dict[str, Any]):
    """Actualiza campos inline de una sesión lectiva (materia, grupo, profesor, tmp, aula, etc.)."""
    campos = dict(payload)
    try:
        if "tmp" in campos and campos["tmp"] is not None:
            dist_tipo, dist_patrones, dur = parsear_distribucion_tmp(str(campos.pop("tmp")))
            campos["distribucion_tipo"] = dist_tipo
            campos["distribucion_patrones"] = dist_patrones
            campos["duracion_semanal"] = dur
        if "aula" in campos and "aulas" not in campos:
            a_val = (campos.pop("aula") or "").strip()
            campos["aulas"] = [a_val] if a_val else []
        if "conjunto_aulas" in campos and "conjuntos_aulas" not in campos:
            c_val = (campos.pop("conjunto_aulas") or "").strip()
            campos["conjuntos_aulas"] = [c_val] if c_val else ["general"]
        actualizada = actualizar_sesion_lectiva_trabajo(sesion_id, campos)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    if not actualizada:
        raise HTTPException(status_code=404, detail=f"Sesión lectiva {sesion_id} no encontrada")
    return {"status": "ok", "sesion": actualizada}


@app.delete("/api/preparacion/sesiones-lectivas/{sesion_id}")
def api_eliminar_sesion_lectiva(sesion_id: int):
    """Elimina una sesión lectiva."""
    ok = eliminar_sesion_lectiva_trabajo(sesion_id)
    if not ok:
        raise HTTPException(status_code=404, detail=f"Sesión lectiva {sesion_id} no encontrada")
    return {"status": "ok", "id": sesion_id}


@app.post("/api/preparacion/sesiones-lectivas/{sesion_id}/simultanea")
def api_agregar_simultanea_sesion(sesion_id: int, payload: Dict[str, Any]):
    """Situación 1: Añade o vincula una sesión simultánea en otra aula."""
    try:
        return agregar_simultanea_a_sesion(sesion_id, payload)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.delete("/api/preparacion/sesiones-lectivas/{sesion_id}/simultanea")
def api_desvincular_simultanea_sesion(sesion_id: int):
    """Desvincula una sesión de su bloque simultáneo."""
    ok = desvincular_sesion_simultanea_db(sesion_id)
    if not ok:
        raise HTTPException(status_code=404, detail=f"Sesión lectiva {sesion_id} no encontrada")
    return {"status": "ok", "id": sesion_id}


@app.post("/api/preparacion/sesiones-lectivas/{sesion_id}/otros-grupos")
def api_agregar_otro_grupo_sesion(sesion_id: int, payload: Dict[str, Any]):
    """Situación 2: Añade otro grupo en el aula."""
    try:
        return agregar_otro_grupo_a_sesion(sesion_id, payload.get("grupo") or "")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.delete("/api/preparacion/sesiones-lectivas/{sesion_id}/otros-grupos/{grupo}")
def api_eliminar_otro_grupo_sesion(sesion_id: int, grupo: str):
    """Elimina otro grupo en el aula de la sesión."""
    try:
        return eliminar_otro_grupo_de_sesion(sesion_id, grupo)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.post("/api/preparacion/sesiones-lectivas/{sesion_id}/otros-profesores")
def api_agregar_otro_profesor_sesion(sesion_id: int, payload: Dict[str, Any]):
    """Situación 3: Añade otro profesor en el aula."""
    try:
        return agregar_otro_profesor_a_sesion(sesion_id, payload.get("profesor") or "")
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.put("/api/preparacion/sesiones-lectivas/{sesion_id}/otros-profesores/{profesor}")
def api_actualizar_otro_profesor_sesion(sesion_id: int, profesor: str, payload: Dict[str, Any]):
    """Reemplaza un profesor en <otrosProfesores> de la sesión."""
    try:
        return reemplazar_otro_profesor_en_sesion(
            sesion_id,
            profesor,
            payload.get("nuevo_profesor") or payload.get("profesor") or "",
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.delete("/api/preparacion/sesiones-lectivas/{sesion_id}/otros-profesores/{profesor}")
def api_eliminar_otro_profesor_sesion(sesion_id: int, profesor: str):
    """Elimina otro profesor en el aula de la sesión."""
    try:
        return eliminar_otro_profesor_de_sesion(sesion_id, profesor)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.post("/api/preparacion/sesiones-lectivas/{sesion_id}/otras-aulas")
def api_agregar_otra_aula_sesion(sesion_id: int, payload: Dict[str, Any]):
    """Situación 4: Añade otra aula al profesor."""
    try:
        return agregar_otra_aula_a_sesion(
            sesion_id,
            payload.get("aula") or "",
            payload.get("origen_aula") or "1",
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.delete("/api/preparacion/sesiones-lectivas/{sesion_id}/otras-aulas/{aula}")
def api_eliminar_otra_aula_sesion(sesion_id: int, aula: str):
    """Elimina otra aula al profesor de la sesión."""
    try:
        return eliminar_otra_aula_de_sesion(sesion_id, aula)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.post("/api/preparacion/sesiones-lectivas/{sesion_id}/otras-materias")
def api_agregar_otra_materia_sesion(sesion_id: int, payload: Dict[str, Any]):
    """Situación 5: Añade otra materia (y grupo) en el aula."""
    try:
        return agregar_otra_materia_a_sesion(
            sesion_id,
            payload.get("materia") or "",
            payload.get("grupo") or "",
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.delete("/api/preparacion/sesiones-lectivas/{sesion_id}/otras-materias")
def api_eliminar_otra_materia_sesion(sesion_id: int, materia: str = Query(...), grupo: str = Query(...)):
    """Elimina otra materia (y grupo) en el aula de la sesión."""
    try:
        return eliminar_otra_materia_de_sesion(sesion_id, materia, grupo)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.get("/api/preparacion/sesiones-lectivas/plantilla/{sesion_id}")
def api_obtener_plantilla_sesion_lectiva(sesion_id: int):
    """Devuelve la rejilla de disponibilidad semanal de la sesión lectiva."""
    try:
        return obtener_plantilla_sesion_lectiva_para_visor(sesion_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.post("/api/preparacion/sesiones-lectivas/plantilla/{sesion_id}/alternar")
def api_alternar_celda_plantilla_sesion_lectiva(sesion_id: int, payload: Dict[str, Any]):
    """Alterna el estado de una celda de la plantilla de la sesión lectiva."""
    dia = payload.get("dia")
    tramo_idx = payload.get("tramo_idx")
    nuevo_estado = payload.get("nuevo_estado")
    if dia is None or tramo_idx is None:
        raise HTTPException(status_code=400, detail="Debe indicar dia y tramo_idx")
    return alternar_estado_tramo_sesion_lectiva(sesion_id, int(dia), int(tramo_idx), nuevo_estado)


@app.post("/api/preparacion/sesiones-lectivas/plantilla/{sesion_id}/bloque")
def api_cambiar_bloque_plantilla_sesion_lectiva(sesion_id: int, payload: Dict[str, Any]):
    """Cambia en bloque (todo, columna, fila) la plantilla de la sesión lectiva."""
    tipo = payload.get("tipo")
    valor = payload.get("valor")
    nuevo_estado = payload.get("nuevo_estado")
    if not tipo or tipo not in ["todo", "columna", "fila"]:
        raise HTTPException(status_code=400, detail="Debe indicar tipo: 'todo', 'columna' o 'fila'")
    return cambiar_bloque_plantilla_sesion_lectiva(sesion_id, tipo, valor, nuevo_estado)


@app.post("/api/preparacion/sesiones-lectivas/plantilla/{sesion_id}/patron")
def api_aplicar_patron_sesion_lectiva(sesion_id: int, payload: Dict[str, Any]):
    """Aplica un patrón rápido ('solo_manana', 'solo_tarde', 'todo_disponible') a la sesión lectiva."""
    patron = payload.get("patron")
    if not patron:
        raise HTTPException(status_code=400, detail="Debe indicar el patrón a aplicar")
    return aplicar_patron_horario_sesion_lectiva(sesion_id, patron)


@app.get("/api/preparacion/recursos")
def api_obtener_recursos():
    """Devuelve las listas de aulas y docentes disponibles para los desplegables."""
    return obtener_recursos_disponibles()


@app.get("/api/preparacion/plantilla/{codigo}")
def api_obtener_plantilla_grupo(codigo: str):
    """Devuelve la rejilla de disponibilidad semanal (L-V x 13 horas) del grupo."""
    return obtener_plantilla_grupo_para_visor(codigo)


@app.post("/api/preparacion/plantilla/{codigo}/alternar")
def api_alternar_celda_plantilla(codigo: str, payload: Dict[str, Any]):
    """Cicla o cambia el estado de una celda de la plantilla del grupo."""
    dia = payload.get("dia")
    tramo_idx = payload.get("tramo_idx")
    nuevo_estado = payload.get("nuevo_estado")

    if dia is None or tramo_idx is None:
        raise HTTPException(status_code=400, detail="Debe indicar dia y tramo_idx")

    return alternar_estado_tramo(codigo, int(dia), int(tramo_idx), nuevo_estado)


@app.post("/api/preparacion/plantilla/{codigo}/bloque")
def api_cambiar_bloque_plantilla(codigo: str, payload: Dict[str, Any]):
    """Cambia en bloque toda la tabla, toda una columna o toda una fila."""
    tipo = payload.get("tipo")  # 'todo', 'columna', 'fila'
    valor = payload.get("valor")
    nuevo_estado = payload.get("nuevo_estado")

    if not tipo or tipo not in ["todo", "columna", "fila"]:
        raise HTTPException(status_code=400, detail="Debe indicar tipo: 'todo', 'columna' o 'fila'")

    return cambiar_bloque_plantilla(codigo, tipo, valor, nuevo_estado)


@app.post("/api/preparacion/plantilla/{codigo}/patron")
def api_aplicar_patron(codigo: str, payload: Dict[str, Any]):
    """Aplica un patrón rápido ('solo_manana', 'solo_tarde', 'todo_disponible') al grupo."""
    patron = payload.get("patron")
    if not patron:
        raise HTTPException(status_code=400, detail="Debe indicar el patrón a aplicar")
    return aplicar_patron_horario(codigo, patron)


@app.get("/api/preparacion/docentes/plantilla/{codigo}")
def api_obtener_plantilla_docente(codigo: str):
    """Devuelve la rejilla de disponibilidad semanal (L-V x 13 horas) del docente."""
    return obtener_plantilla_docente_para_visor(codigo)


@app.post("/api/preparacion/docentes/plantilla/{codigo}/alternar")
def api_alternar_celda_plantilla_docente(codigo: str, payload: Dict[str, Any]):
    """Cicla o cambia el estado de una celda de la plantilla del docente."""
    dia = payload.get("dia")
    tramo_idx = payload.get("tramo_idx")
    nuevo_estado = payload.get("nuevo_estado")

    if dia is None or tramo_idx is None:
        raise HTTPException(status_code=400, detail="Debe indicar dia y tramo_idx")

    return alternar_estado_tramo_docente(codigo, int(dia), int(tramo_idx), nuevo_estado)


@app.post("/api/preparacion/docentes/plantilla/{codigo}/bloque")
def api_cambiar_bloque_plantilla_docente(codigo: str, payload: Dict[str, Any]):
    """Cambia en bloque toda la tabla, toda una columna o toda una fila del docente."""
    tipo = payload.get("tipo")
    valor = payload.get("valor")
    nuevo_estado = payload.get("nuevo_estado")

    if not tipo or tipo not in ["todo", "columna", "fila"]:
        raise HTTPException(status_code=400, detail="Debe indicar tipo: 'todo', 'columna' o 'fila'")

    return cambiar_bloque_plantilla_docente(codigo, tipo, valor, nuevo_estado)


@app.post("/api/preparacion/docentes/plantilla/{codigo}/patron")
def api_aplicar_patron_docente(codigo: str, payload: Dict[str, Any]):
    """Aplica un patrón rápido ('solo_manana', 'solo_tarde', 'todo_disponible') al docente."""
    patron = payload.get("patron")
    if not patron:
        raise HTTPException(status_code=400, detail="Debe indicar el patrón a aplicar")
    return aplicar_patron_horario_docente(codigo, patron)


@app.get("/api/preparacion/aulas/plantilla/{codigo}")
def api_obtener_plantilla_aula(codigo: str):
    """Devuelve la rejilla de disponibilidad semanal (L-V x 13 horas) del aula."""
    return obtener_plantilla_aula_para_visor(codigo)


@app.post("/api/preparacion/aulas/plantilla/{codigo}/alternar")
def api_alternar_celda_plantilla_aula(codigo: str, payload: Dict[str, Any]):
    """Alterna entre disponible y prohibido una celda de la plantilla del aula."""
    dia = payload.get("dia")
    tramo_idx = payload.get("tramo_idx")
    nuevo_estado = payload.get("nuevo_estado")

    if dia is None or tramo_idx is None:
        raise HTTPException(status_code=400, detail="Debe indicar dia y tramo_idx")

    return alternar_estado_tramo_aula(codigo, int(dia), int(tramo_idx), nuevo_estado)


@app.post("/api/preparacion/aulas/plantilla/{codigo}/bloque")
def api_cambiar_bloque_plantilla_aula(codigo: str, payload: Dict[str, Any]):
    """Cambia en bloque (todo, columna, fila) entre disponible y prohibido para un aula."""
    tipo = payload.get("tipo")
    valor = payload.get("valor")
    nuevo_estado = payload.get("nuevo_estado")

    if not tipo or tipo not in ["todo", "columna", "fila"]:
        raise HTTPException(status_code=400, detail="Debe indicar tipo: 'todo', 'columna' o 'fila'")

    return cambiar_bloque_plantilla_aula(codigo, tipo, valor, nuevo_estado)


@app.post("/api/preparacion/aulas/plantilla/{codigo}/patron")
def api_aplicar_patron_aula(codigo: str, payload: Dict[str, Any]):
    """Aplica un patrón rápido ('solo_manana', 'solo_tarde', 'todo_disponible') al aula."""
    patron = payload.get("patron")
    if not patron:
        raise HTTPException(status_code=400, detail="Debe indicar el patrón a aplicar")
    return aplicar_patron_horario_aula(codigo, patron)


@app.get("/api/preparacion/guardias/plantilla/{codigo}")
def api_obtener_plantilla_guardia(codigo: str):
    """Devuelve la rejilla de disponibilidad semanal de la guardia (lectiva o de recreos)."""
    return obtener_plantilla_guardia_para_visor(codigo)


@app.post("/api/preparacion/guardias/plantilla/{codigo}/alternar")
def api_alternar_celda_plantilla_guardia(codigo: str, payload: Dict[str, Any]):
    """Alterna entre disponible y prohibido una celda de la plantilla de la guardia."""
    dia = payload.get("dia")
    tramo_idx = payload.get("tramo_idx")
    nuevo_estado = payload.get("nuevo_estado")

    if dia is None or tramo_idx is None:
        raise HTTPException(status_code=400, detail="Debe indicar dia y tramo_idx")

    return alternar_estado_tramo_guardia(codigo, int(dia), int(tramo_idx), nuevo_estado)


@app.post("/api/preparacion/guardias/plantilla/{codigo}/bloque")
def api_cambiar_bloque_plantilla_guardia(codigo: str, payload: Dict[str, Any]):
    """Cambia en bloque (todo, columna, fila) entre disponible y prohibido para una guardia."""
    tipo = payload.get("tipo")
    valor = payload.get("valor")
    nuevo_estado = payload.get("nuevo_estado")

    if not tipo or tipo not in ["todo", "columna", "fila"]:
        raise HTTPException(status_code=400, detail="Debe indicar tipo: 'todo', 'columna' o 'fila'")

    return cambiar_bloque_plantilla_guardia(codigo, tipo, valor, nuevo_estado)


@app.post("/api/preparacion/guardias/plantilla/{codigo}/patron")
def api_aplicar_patron_guardia(codigo: str, payload: Dict[str, Any]):
    """Aplica un patrón rápido ('solo_manana', 'solo_tarde', 'todo_disponible') a la guardia."""
    patron = payload.get("patron")
    if not patron:
        raise HTTPException(status_code=400, detail="Debe indicar el patrón a aplicar")
    return aplicar_patron_horario_guardia(codigo, patron)


@app.get("/api/preparacion/ocupaciones/plantilla/{codigo}")
def api_obtener_plantilla_ocupacion(codigo: str):
    """Devuelve la rejilla de disponibilidad semanal (L-V x 13 horas) de la ocupación."""
    return obtener_plantilla_ocupacion_para_visor(codigo)


@app.post("/api/preparacion/ocupaciones/plantilla/{codigo}/alternar")
def api_alternar_celda_plantilla_ocupacion(codigo: str, payload: Dict[str, Any]):
    """Cicla o cambia el estado de una celda de la plantilla de la ocupación."""
    dia = payload.get("dia")
    tramo_idx = payload.get("tramo_idx")
    nuevo_estado = payload.get("nuevo_estado")

    if dia is None or tramo_idx is None:
        raise HTTPException(status_code=400, detail="Debe indicar dia y tramo_idx")

    return alternar_estado_tramo_ocupacion(codigo, int(dia), int(tramo_idx), nuevo_estado)


@app.post("/api/preparacion/ocupaciones/plantilla/{codigo}/bloque")
def api_cambiar_bloque_plantilla_ocupacion(codigo: str, payload: Dict[str, Any]):
    """Cambia en bloque toda la tabla, toda una columna o toda una fila de la ocupación."""
    tipo = payload.get("tipo")
    valor = payload.get("valor")
    nuevo_estado = payload.get("nuevo_estado")

    if not tipo or tipo not in ["todo", "columna", "fila"]:
        raise HTTPException(status_code=400, detail="Debe indicar tipo: 'todo', 'columna' o 'fila'")

    return cambiar_bloque_plantilla_ocupacion(codigo, tipo, valor, nuevo_estado)


@app.post("/api/preparacion/ocupaciones/plantilla/{codigo}/patron")
def api_aplicar_patron_ocupacion(codigo: str, payload: Dict[str, Any]):
    """Aplica un patrón rápido ('solo_manana', 'solo_tarde', 'todo_disponible') a la ocupación."""
    patron = payload.get("patron")
    if not patron:
        raise HTTPException(status_code=400, detail="Debe indicar el patrón a aplicar")
    return aplicar_patron_horario_ocupacion(codigo, patron)


@app.get("/api/preparacion/complementarias/plantilla/{comp_id}")
def api_obtener_plantilla_complementaria(comp_id: int):
    """Devuelve la rejilla de disponibilidad semanal de la actividad complementaria."""
    return obtener_plantilla_complementaria_para_visor(comp_id)


@app.post("/api/preparacion/complementarias/plantilla/{comp_id}/alternar")
def api_alternar_celda_plantilla_complementaria(comp_id: int, payload: Dict[str, Any]):
    """Cicla entre disponible, prohibido y fijado una celda de la complementaria."""
    dia = payload.get("dia")
    tramo_idx = payload.get("tramo_idx")
    nuevo_estado = payload.get("nuevo_estado")

    if dia is None or tramo_idx is None:
        raise HTTPException(status_code=400, detail="Debe indicar dia y tramo_idx")

    return alternar_estado_tramo_complementaria(comp_id, int(dia), int(tramo_idx), nuevo_estado)


@app.post("/api/preparacion/complementarias/plantilla/{comp_id}/bloque")
def api_cambiar_bloque_plantilla_complementaria(comp_id: int, payload: Dict[str, Any]):
    """Cambia en bloque (todo, columna, fila) la disponibilidad de la complementaria."""
    tipo = payload.get("tipo")
    valor = payload.get("valor")
    nuevo_estado = payload.get("nuevo_estado")

    if not tipo or tipo not in ["todo", "columna", "fila"]:
        raise HTTPException(status_code=400, detail="Debe indicar tipo: 'todo', 'columna' o 'fila'")

    return cambiar_bloque_plantilla_complementaria(comp_id, tipo, valor, nuevo_estado)


@app.post("/api/preparacion/complementarias/plantilla/{comp_id}/patron")
def api_aplicar_patron_complementaria(comp_id: int, payload: Dict[str, Any]):
    """Aplica un patrón rápido ('solo_manana', 'solo_tarde', 'todo_disponible') a la complementaria."""
    patron = payload.get("patron")
    if not patron:
        raise HTTPException(status_code=400, detail="Debe indicar el patrón a aplicar")
    return aplicar_patron_horario_complementaria(comp_id, patron)


@app.get("/api/preparacion/reuniones/plantilla/{codigo}")
def api_obtener_plantilla_reunion(codigo: str):
    """Devuelve la rejilla de disponibilidad semanal de la reunión."""
    return obtener_plantilla_reunion_para_visor(codigo)


@app.post("/api/preparacion/reuniones/plantilla/{codigo}/alternar")
def api_alternar_celda_plantilla_reunion(codigo: str, payload: Dict[str, Any]):
    """Cicla entre disponible, prohibido y fijado una celda de la reunión."""
    dia = payload.get("dia")
    tramo_idx = payload.get("tramo_idx")
    nuevo_estado = payload.get("nuevo_estado")

    if dia is None or tramo_idx is None:
        raise HTTPException(status_code=400, detail="Debe indicar dia y tramo_idx")

    return alternar_estado_tramo_reunion(codigo, int(dia), int(tramo_idx), nuevo_estado)


@app.post("/api/preparacion/reuniones/plantilla/{codigo}/bloque")
def api_cambiar_bloque_plantilla_reunion(codigo: str, payload: Dict[str, Any]):
    """Cambia en bloque (todo, columna, fila) la disponibilidad de la reunión."""
    tipo = payload.get("tipo")
    valor = payload.get("valor")
    nuevo_estado = payload.get("nuevo_estado")

    if not tipo or tipo not in ["todo", "columna", "fila"]:
        raise HTTPException(status_code=400, detail="Debe indicar tipo: 'todo', 'columna' o 'fila'")

    return cambiar_bloque_plantilla_reunion(codigo, tipo, valor, nuevo_estado)


@app.post("/api/preparacion/reuniones/plantilla/{codigo}/patron")
def api_aplicar_patron_reunion(codigo: str, payload: Dict[str, Any]):
    """Aplica un patrón rápido ('solo_manana', 'solo_tarde', 'todo_disponible') a la reunión."""
    patron = payload.get("patron")
    if not patron:
        raise HTTPException(status_code=400, detail="Debe indicar el patrón a aplicar")
    return aplicar_patron_horario_reunion(codigo, patron)


@app.post("/api/preparacion/subir-fichero")
async def api_subir_fichero_preparacion(
    file: UploadFile = File(...),
    tipo: str = Form(...)  # 'itaca' o 'xghc'
):
    """Permite subir un nuevo archivo de ITACA XML o Peñalara .xghc."""
    if tipo not in ["itaca", "xghc"]:
        raise HTTPException(status_code=400, detail="El tipo debe ser 'itaca' o 'xghc'")

    content = await file.read()
    if tipo == "itaca":
        if not file.filename.endswith(".xml"):
            raise HTTPException(status_code=400, detail="El fichero de ITACA debe ser un archivo .xml")
        datos = parse_itaca_xml(content)
        guardar_fuente_datos("itaca", file.filename, datos)
        return {
            "status": "ok",
            "tipo": tipo,
            "fichero": file.filename,
            "grupos": len(datos.get("grupos", [])),
            "docentes": len(datos.get("docentes", [])),
            "aulas": len(datos.get("aulas", []))
        }
    else:
        if not file.filename.endswith(".xghc"):
            raise HTTPException(status_code=400, detail="El fichero de Peñalara debe ser un archivo .xghc")
        datos = parse_xghc(content)
        guardar_fuente_datos("xghc", file.filename, datos)
        return {
            "status": "ok",
            "tipo": tipo,
            "fichero": file.filename,
            "grupos": len(datos.get("grupos", [])),
            "profesores": len(datos.get("profesores", [])),
            "aulas": len(datos.get("aulas", []))
        }


@app.post("/api/preparacion/nuevo")
def api_preparacion_nuevo():
    """
    Borra todas las entidades de preparación de horarios para iniciar un horario nuevo en blanco.
    """
    return reiniciar_preparacion()


@app.post("/api/preparacion/cargar-xghc")
async def api_preparacion_cargar_xghc(file: UploadFile = File(...)):
    """
    Carga un nuevo fichero .xghc (o .xhrc) en la base de datos interna de preparación.
    """
    fn_lower = file.filename.lower()
    if not (fn_lower.endswith(".xghc") or fn_lower.endswith(".xhrc") or fn_lower.endswith(".xml")):
        raise HTTPException(status_code=400, detail="El archivo debe tener extensión .xghc (o .xhrc)")

    content = await file.read()
    try:
        resultado = cargar_xghc_a_base_datos(content, file.filename)
        return resultado
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error al procesar el archivo .xghc: {str(e)}")


@app.get("/api/preparacion/exportar-xghc")
def api_preparacion_exportar_xghc():
    """
    Exporta toda la información de preparación de horarios a un fichero binario .xghc válido para Peñalara GHC.
    """
    try:
        contenido_bin = exportar_xghc_desde_base_datos()
        nombre_fichero = "Horario_Preparacion_2026.xghc"
        return Response(
            content=contenido_bin,
            media_type="application/octet-stream",
            headers={
                "Content-Disposition": f'attachment; filename="{nombre_fichero}"'
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error al generar el fichero .xghc: {str(e)}")


# -----------------------------------------------------------------------------
# Estado del Portal Principal y Rutas de Frontend
# -----------------------------------------------------------------------------

_NO_CACHE_HEADERS = {
    "Cache-Control": "no-cache, no-store, must-revalidate",
    "Pragma": "no-cache",
    "Expires": "0",
}


@app.get("/api/portal/estado")
def api_portal_estado():
    """Devuelve el estado actual de los ficheros cargados (ITACA, .xghc y versión .xrho activa)."""
    inicializar_fuentes_si_no_existen()
    resumen_prep = obtener_resumen_fuentes()
    version_activa = obtener_version_activa()
    xrho_resumen = None
    if version_activa:
        xrho_resumen = {
            "id": version_activa.get("id"),
            "codigo": version_activa.get("codigo"),
            "nombre_fichero": version_activa.get("nombre_fichero"),
            "fecha_creacion": version_activa.get("fecha_creacion"),
            "notas": version_activa.get("notas"),
        }
    versiones = listar_versiones()
    return {
        "itaca": resumen_prep.get("itaca"),
        "xghc": resumen_prep.get("xghc"),
        "grupos_trabajo": resumen_prep.get("grupos_trabajo", 0),
        "sesiones_lectivas": resumen_prep.get("sesiones_lectivas", 0),
        "xrho_activa": xrho_resumen,
        "total_versiones_xrho": len(versiones),
    }


@app.get("/api/preparacion/revision/cantidad")
def api_preparacion_revision_cantidad():
    """Revisión de cantidad de Horarios de Grupos y Horarios de Profesores sobre el .xghc en preparación."""
    return revisar_cantidad_xghc()


@app.get("/api/preparacion/revision/cantidad/detalle")
def api_preparacion_revision_cantidad_detalle(tipo: str, codigo: str):
    """Devuelve el desglose de sesiones/actividades para un grupo o profesor de la revisión .xghc."""
    try:
        return obtener_detalle_cantidad_xghc(tipo, codigo)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.get("/")
def serve_index():
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"), headers=_NO_CACHE_HEADERS)


@app.get("/parametros")
def serve_parametros():
    return FileResponse(os.path.join(FRONTEND_DIR, "parametros.html"), headers=_NO_CACHE_HEADERS)


@app.get("/revision")
def serve_revision():
    return FileResponse(os.path.join(FRONTEND_DIR, "revision.html"), headers=_NO_CACHE_HEADERS)


@app.get("/app")
def serve_app():
    return FileResponse(os.path.join(FRONTEND_DIR, "app.html"), headers=_NO_CACHE_HEADERS)


@app.get("/preparacion")
def serve_preparacion():
    return FileResponse(os.path.join(FRONTEND_DIR, "preparacion.html"), headers=_NO_CACHE_HEADERS)


# Montar estáticos para CSS, JS, etc.
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")
