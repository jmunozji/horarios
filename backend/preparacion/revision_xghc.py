"""
Módulo de Revisión de Preparación (.xghc).
Ejecuta comprobaciones sobre las tablas de trabajo que se exportarán a .xghc,
empezando por las consultas de cantidad de Horarios de Grupos y Horarios de Profesores.
"""

from typing import Any, Dict, List, Optional, Set, Tuple

from backend.config_parametros import cargar_parametros, evaluar_permanencia_profesor
from backend.parser_xrho import clasificar_etapa_y_familia, resolver_nivel_grupo
from backend.preparacion.database_preparacion import (
    listar_complementarias_trabajo,
    listar_docentes_trabajo,
    listar_grupos_trabajo,
    listar_guardias_trabajo,
    listar_materias_trabajo,
    listar_ocupaciones_trabajo,
    listar_reuniones_trabajo,
    listar_sesiones_lectivas_trabajo,
    obtener_resumen_fuentes,
)
from backend.preparacion.servicio_preparacion import (
    _calcular_horas_grupo,
    _grupos_de_sesion,
    _profesores_de_sesion,
    inicializar_fuentes_si_no_existen,
)


def _fmt_num(val: float) -> Any:
    """Convierte floats enteros (e.g. 30.0) a int para respuestas limpias."""
    r = round(float(val or 0.0), 2)
    return int(r) if r.is_integer() else r


def _grupos_de_sesion_revision(s: Dict[str, Any], nombres_grupos: Set[str]) -> Set[str]:
    """Extrae todos los códigos de grupo vinculados a una sesión lectiva de .xghc."""
    grupos = _grupos_de_sesion(s)
    gm = str(s.get("grupo_materia") or "").strip()
    if gm:
        for part in gm.split("/"):
            clean = part.split("#")[0].strip()
            if clean in nombres_grupos:
                grupos.add(clean)
    return grupos


def _clasificar_grupo_xghc(g: Dict[str, Any]) -> Tuple[str, str, str, Optional[str]]:
    """
    Determina (etapa, nivel, modalidad, familia_profesional) para un grupo de .xghc.
    Cubre el caso de aulas específicas como EESOA ('EESO-Unidad específica en ESO').
    """
    g_nom = str(g.get("codigo") or "")
    abrev = str(g.get("nombre") or g_nom)
    c_cod = str(g.get("curso_codigo") or "")
    c_nom = str(g.get("curso_nombre") or "")
    aula = str(g.get("aula_codigo") or "")

    etapa, familia = clasificar_etapa_y_familia(c_cod, c_nom, g_nom)
    nivel = resolver_nivel_grupo(g_nom, c_cod, c_nom)

    cur_upper = c_nom.upper()
    grp_upper = g_nom.upper()
    if "EESO" in cur_upper or "EESO" in grp_upper or "UNIDAD ESPEC" in cur_upper or "UECO" in grp_upper:
        etapa = "UECO"
        nivel = "UECO"

    is_semi = (
        "SEMIPRESENCIAL" in cur_upper
        or "DISTANCIA" in cur_upper
        or aula.startswith("Fict")
        or "CESCIB" in abrev.upper()
        or "Fict" in g_nom
    )
    modalidad = "Semipresencial" if is_semi else "Presencial"
    return etapa, nivel, modalidad, familia


def _horas_esperadas_grupo(nivel: str, etapa: str, modalidad: str, params: Dict[str, Any]) -> float:
    """Obtiene las horas lectivas semanales esperadas según nivel, modalidad y parámetros del centro."""
    mapa_niveles = {
        item.get("nivel"): item
        for item in params.get("horas_por_nivel", [])
        if item.get("nivel")
    }
    horas_etapa = params.get("horas_presenciales_por_etapa", {})

    h_esp = None
    if nivel in mapa_niveles:
        cfg = mapa_niveles[nivel]
        if modalidad == "Semipresencial" and cfg.get("horas_semipresencial") is not None:
            h_esp = cfg.get("horas_semipresencial")
        elif cfg.get("horas_presencial") is not None:
            h_esp = cfg.get("horas_presencial")
        elif cfg.get("horas") is not None:
            h_esp = cfg.get("horas")

    if h_esp is None:
        h_esp = horas_etapa.get(nivel, horas_etapa.get(etapa, 30))
    return float(h_esp)


def _es_tarea_intrinsicamente_lectiva(t_nom_upper: str) -> bool:
    """Replica el criterio de parser_xrho para complementarias intrínsecamente lectivas."""
    return (
        "(L)" in t_nom_upper
        or "LECTIVAS AUTORIZADAS" in t_nom_upper
        or "2º HORA TUTORÍA" in t_nom_upper
        or "2ª HORA TUTORIA" in t_nom_upper
        or "2ª HORA TUTORÍA" in t_nom_upper
    )


def _clasificar_complementaria(
    c: Dict[str, Any],
    ocup_map: Dict[str, str],
) -> Tuple[str, float]:
    """Clasifica una actividad complementaria de .xghc en su categoría contable."""
    t_cod = str(c.get("tarea") or "").strip()
    t_nom = ocup_map.get(t_cod, t_cod)
    t_upper = t_nom.upper()
    num = float(c.get("num_sesiones") or 0.0)

    if bool(c.get("lectiva")) or _es_tarea_intrinsicamente_lectiva(t_upper):
        return "lectivas", num
    if "FAMILIA" in t_upper:
        return "atencion_familias", num
    if "REUNIÓN DEPARTAMENTO" in t_upper or "REUNION DEPARTAMENTO" in t_upper or "RDD" in t_upper:
        return "reunion_dpto", num
    if "GUARDIA" in t_upper:
        return "guardias", num
    if any(
        kw in t_upper
        for kw in ("AUTORIZAD", "TUTORÍA", "TUTORIA", "DIRECCIÓN", "DIRECTIVA", "COORDIN", "ERASMUS")
    ):
        return "autorizadas", num
    return "otras_comp", num


def _detectar_roles_profesores(
    grupos: List[Dict[str, Any]],
    sesiones: List[Dict[str, Any]],
    reuniones: List[Dict[str, Any]],
    guardias: List[Dict[str, Any]],
    complementarias: List[Dict[str, Any]],
    ocup_map: Dict[str, str],
) -> Tuple[Set[str], Set[str]]:
    """Identifica conjuntos de códigos de profesores que son tutores de FP o miembros del equipo directivo."""
    fp_etapas = {"FPB", "GM", "GS", "CE", "FP"}
    grupos_fp: Set[str] = set()
    tutores_fp: Set[str] = set()

    for g in grupos:
        etapa, _, _, _ = _clasificar_grupo_xghc(g)
        if etapa in fp_etapas:
            g_cod = g["codigo"]
            grupos_fp.add(g_cod)
            if g.get("tutor_id"):
                tutores_fp.add(g["tutor_id"])

    for s in sesiones:
        mat_upper = str(s.get("materia") or "").upper()
        if ("TU0" in mat_upper or "TUT" in mat_upper) and (s.get("grupo") in grupos_fp):
            for p_cod in _profesores_de_sesion(s):
                tutores_fp.add(p_cod)

    equipo_directivo: Set[str] = set()
    for c in complementarias:
        t_cod = str(c.get("tarea") or "").strip()
        t_upper = ocup_map.get(t_cod, t_cod).upper()
        if (
            "FUNCIONES DIRECTIVAS" in t_upper
            or "FUNCIÓN DIRECTIVA" in t_upper
            or "FUNCION DIRECTIVA" in t_upper
        ):
            if c.get("profesor"):
                equipo_directivo.add(c["profesor"])

    for r in reuniones:
        if "DIRECTI" in str(r.get("nombre") or "").upper():
            for p_cod in r.get("integrantes") or []:
                if p_cod:
                    equipo_directivo.add(p_cod)

    for g in guardias:
        if "DIRECTI" in str(g.get("nombre") or "").upper():
            for item in g.get("integrantes") or []:
                p_cod = item.get("profesor") or ""
                if p_cod:
                    equipo_directivo.add(p_cod)

    return tutores_fp, equipo_directivo


def _cargar_contexto_revision() -> Dict[str, Any]:
    """Carga todas las tablas seleccionadas para exportación a .xghc."""
    inicializar_fuentes_si_no_existen()

    grupos = listar_grupos_trabajo(solo_seleccionados=True)
    if not grupos:
        grupos = listar_grupos_trabajo(solo_seleccionados=False)

    docentes = listar_docentes_trabajo(solo_seleccionados=True)
    if not docentes:
        docentes = listar_docentes_trabajo(solo_seleccionados=False)

    sesiones = listar_sesiones_lectivas_trabajo(solo_seleccionados=True)
    guardias = listar_guardias_trabajo(solo_seleccionados=True)
    reuniones = listar_reuniones_trabajo(solo_seleccionados=True)
    complementarias = listar_complementarias_trabajo(solo_seleccionados=True)
    ocupaciones = listar_ocupaciones_trabajo(solo_seleccionados=False)
    materias = listar_materias_trabajo(solo_seleccionados=False)

    ocup_map = {
        str(o.get("codigo") or "").strip(): (o.get("nombre_completo") or o.get("nombre") or str(o.get("codigo") or ""))
        for o in ocupaciones
        if o.get("codigo")
    }
    if "LEC" not in ocup_map:
        ocup_map["LEC"] = "LECTIVAS AUTORIZADAS"

    mat_map = {
        m["codigo"]: {
            "nombre": m.get("nombre_completo") or m.get("nombre") or m["codigo"],
            "abreviatura": m.get("abreviatura") or m["codigo"],
        }
        for m in materias
    }

    return {
        "grupos": grupos,
        "docentes": docentes,
        "sesiones": sesiones,
        "guardias": guardias,
        "reuniones": reuniones,
        "complementarias": complementarias,
        "ocup_map": ocup_map,
        "mat_map": mat_map,
    }


def revisar_cantidad_xghc(params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Evalúa la cantidad de horas asignadas en la preparación (.xghc) para:
    - Horarios de Grupos (sesiones lectivas vs horas esperadas por nivel/modalidad)
    - Horarios de Profesores (lectivas, guardias, complementarias y permanencia)
    """
    ctx = _cargar_contexto_revision()
    params = params or cargar_parametros()

    grupos = ctx["grupos"]
    docentes = ctx["docentes"]
    sesiones = ctx["sesiones"]
    guardias = ctx["guardias"]
    reuniones = ctx["reuniones"]
    complementarias = ctx["complementarias"]
    ocup_map = ctx["ocup_map"]

    nombres_grupos = {g["codigo"] for g in grupos}
    ses_por_grupo: Dict[str, List[Dict[str, Any]]] = {g["codigo"]: [] for g in grupos}
    for s in sesiones:
        for g_cod in _grupos_de_sesion_revision(s, nombres_grupos):
            if g_cod in ses_por_grupo:
                ses_por_grupo[g_cod].append(s)

    # 1. Consolidación de Grupos
    rev_grupos: List[Dict[str, Any]] = []
    grupos_correctos = 0
    grupos_incidencias = 0

    for g in sorted(grupos, key=lambda x: str(x.get("nombre") or x["codigo"]).lower()):
        g_cod = g["codigo"]
        etapa, nivel, modalidad, familia = _clasificar_grupo_xghc(g)
        h_esp = _horas_esperadas_grupo(nivel, etapa, modalidad, params)
        g_ses = ses_por_grupo.get(g_cod, [])
        h_asig = _calcular_horas_grupo(g_ses)
        diff = round(h_asig - h_esp, 2)

        if diff < 0:
            estado = "DEFICIT"
            grupos_incidencias += 1
        elif diff > 0:
            estado = "EXCESO"
            grupos_incidencias += 1
        else:
            estado = "OK"
            grupos_correctos += 1

        rev_grupos.append({
            "grupo": g_cod,
            "abreviatura": g.get("nombre") or g_cod,
            "cursoNombre": g.get("curso_nombre") or "",
            "aula": g.get("aula_codigo") or "",
            "tutorNombre": g.get("tutor_nombre") or "",
            "etapa": etapa,
            "nivel": nivel,
            "modalidad": modalidad,
            "familia": familia,
            "numSesiones": len(g_ses),
            "horasAsignadas": _fmt_num(h_asig),
            "horasEsperadas": _fmt_num(h_esp),
            "diferencia": _fmt_num(diff),
            "estado": estado,
        })

    # 2. Conteo de Profesores
    tutores_fp, equipo_directivo = _detectar_roles_profesores(
        grupos, sesiones, reuniones, guardias, complementarias, ocup_map
    )

    stats: Dict[str, Dict[str, Any]] = {
        d["codigo"]: {
            "lectivas": 0.0,
            "guardias": 0.0,
            "atencion_familias": 0.0,
            "reunion_dpto": 0.0,
            "autorizadas": 0.0,
            "otras_comp": 0.0,
            "num_sesiones": 0,
        }
        for d in docentes
    }

    for s in sesiones:
        dur = float(s.get("duracion_semanal") or 0.0)
        for p_cod in _profesores_de_sesion(s):
            if p_cod in stats:
                stats[p_cod]["lectivas"] += dur
                stats[p_cod]["num_sesiones"] += 1

    for g in guardias:
        es_lec = bool(g.get("lectiva"))
        for item in g.get("integrantes") or []:
            p_cod = item.get("profesor") or ""
            n_g = float(item.get("numeroDeGuardias") or 0)
            if p_cod in stats:
                if es_lec:
                    stats[p_cod]["lectivas"] += n_g
                else:
                    stats[p_cod]["guardias"] += n_g

    for r in reuniones:
        r_nom = str(r.get("nombre") or "").upper()
        es_dpto = "RDD" in r_nom or "DEPART" in r_nom
        es_lec = False if es_dpto else bool(r.get("lectiva"))
        nr = float(int(r.get("numero_reuniones") or 1) * (2 if r.get("doble_duracion") else 1))
        for p_cod in r.get("integrantes") or []:
            if p_cod in stats:
                if es_lec:
                    stats[p_cod]["lectivas"] += nr
                elif es_dpto:
                    stats[p_cod]["reunion_dpto"] += nr
                else:
                    stats[p_cod]["autorizadas"] += nr

    for c in complementarias:
        p_cod = c.get("profesor") or ""
        if p_cod in stats:
            cat, num = _clasificar_complementaria(c, ocup_map)
            stats[p_cod][cat] += num

    rev_profes: List[Dict[str, Any]] = []
    profes_correctos = 0
    profes_incidencias = 0

    for d in sorted(docentes, key=lambda x: str(x.get("abreviatura") or x["codigo"]).lower()):
        p_cod = d["codigo"]
        st = stats[p_cod]
        lect = round(st["lectivas"], 2)
        guards = round(st["guardias"], 2)
        fam = round(st["atencion_familias"], 2)
        dpto = round(st["reunion_dpto"], 2)
        autoriz = round(st["autorizadas"], 2)
        otras = round(st["otras_comp"], 2)

        tot_comp = round(guards + fam + dpto + autoriz + otras, 2)
        tot_presenc = round(lect + tot_comp, 2)

        es_eq_dir = p_cod in equipo_directivo
        es_tutor_fp = p_cod in tutores_fp
        evaluacion = evaluar_permanencia_profesor(
            lectivas=lect,
            guardias=guards,
            atencion_familias=fam,
            reunion_dpto=dpto,
            autorizadas=autoriz,
            otras=otras,
            total_presencia=tot_presenc,
            es_tutor_fp=es_tutor_fp,
            es_equipo_directivo=es_eq_dir,
            params=params,
        )
        es_completo = evaluacion["es_completo"]
        estado = evaluacion["estado"]
        alertas = evaluacion["alertas"]
        guards_esperadas = evaluacion["guardias_esperadas"]
        perm_prof_esperada = evaluacion["permanencia_esperada"]

        if alertas and estado != "OK":
            profes_incidencias += 1
        else:
            profes_correctos += 1

        rev_profes.append({
            "id": p_cod,
            "abreviatura": d.get("abreviatura") or p_cod,
            "nombreCompleto": d.get("nombre_completo") or p_cod,
            "departamento": d.get("departamento") or "",
            "tutorFP": es_tutor_fp,
            "equipoDirectivo": es_eq_dir,
            "numSesiones": st["num_sesiones"],
            "lectivas": _fmt_num(lect),
            "guardias": _fmt_num(guards),
            "guardiasEsperadas": guards_esperadas,
            "atencionFamilias": _fmt_num(fam),
            "reunionDepartamento": _fmt_num(dpto),
            "autorizadas": _fmt_num(autoriz),
            "otras": _fmt_num(otras),
            "totalComplementarias": _fmt_num(tot_comp),
            "totalPresencia": _fmt_num(tot_presenc),
            "permanenciaEsperada": perm_prof_esperada,
            "esperadas": evaluacion.get("esperadas"),
            "esCompleto": es_completo,
            "estado": estado,
            "alertas": alertas,
        })

    fuentes = obtener_resumen_fuentes()
    return {
        "fuente_xghc": fuentes.get("xghc"),
        "resumen": {
            "totalGrupos": len(rev_grupos),
            "gruposCorrectos": grupos_correctos,
            "gruposIncidencias": grupos_incidencias,
            "totalProfesores": len(rev_profes),
            "profesoresCorrectos": profes_correctos,
            "profesoresIncidencias": profes_incidencias,
            "totalGuardiasPlanificadas": _fmt_num(sum(float(p["guardias"]) for p in rev_profes)),
            "totalReunionesDpto": _fmt_num(sum(float(p["reunionDepartamento"]) for p in rev_profes)),
        },
        "grupos": rev_grupos,
        "profesores": rev_profes,
    }


def obtener_detalle_cantidad_xghc(tipo: str, codigo: str) -> Dict[str, Any]:
    """Devuelve el desglose de sesiones y actividades que suman las horas de un grupo o profesor."""
    ctx = _cargar_contexto_revision()
    tipo_norm = (tipo or "").strip().lower()
    cod = (codigo or "").strip()

    mat_map = ctx["mat_map"]
    ocup_map = ctx["ocup_map"]
    prof_map = {d["codigo"]: d for d in ctx["docentes"]}

    if tipo_norm == "grupo":
        grp = next((g for g in ctx["grupos"] if g["codigo"] == cod), None)
        if not grp:
            raise ValueError(f"Grupo '{cod}' no encontrado.")
        nombres_grupos = {g["codigo"] for g in ctx["grupos"]}
        ses_g = [s for s in ctx["sesiones"] if cod in _grupos_de_sesion_revision(s, nombres_grupos)]
        items = []
        for s in sorted(ses_g, key=lambda x: (x.get("materia") or "", x.get("id") or 0)):
            m_info = mat_map.get(s.get("materia") or "", {})
            p_cod = s.get("profesor") or ""
            p_abrev = (prof_map.get(p_cod) or {}).get("abreviatura") or p_cod or "Sin asignar"
            otros_p = [
                (prof_map.get(op) or {}).get("abreviatura") or op
                for op in (s.get("otros_profesores") or [])
            ]
            items.append({
                "id": s["id"],
                "materia": m_info.get("abreviatura") or s.get("materia"),
                "materiaNombre": m_info.get("nombre") or s.get("materia"),
                "profesor": p_abrev,
                "otrosProfesores": otros_p,
                "horas": _fmt_num(s.get("duracion_semanal") or 0),
                "bloqueSimultaneo": s.get("bloque_simultaneo") or "",
                "otrosGrupos": s.get("otros_grupos") or [],
            })
        return {
            "tipo": "grupo",
            "codigo": cod,
            "nombre": grp.get("nombre") or cod,
            "horasCalculadas": _fmt_num(_calcular_horas_grupo(ses_g)),
            "sesiones": items,
        }

    if tipo_norm == "profesor":
        prof = prof_map.get(cod)
        if not prof:
            raise ValueError(f"Profesor '{cod}' no encontrado.")
        ses_p = []
        for s in ctx["sesiones"]:
            if cod in _profesores_de_sesion(s):
                m_info = mat_map.get(s.get("materia") or "", {})
                ses_p.append({
                    "id": s["id"],
                    "grupo": s.get("grupo") or "",
                    "materia": m_info.get("abreviatura") or s.get("materia"),
                    "materiaNombre": m_info.get("nombre") or s.get("materia"),
                    "coDocencia": s.get("profesor") != cod,
                    "horas": _fmt_num(s.get("duracion_semanal") or 0),
                })

        guard_p = []
        for g in ctx["guardias"]:
            for item in g.get("integrantes") or []:
                if (item.get("profesor") or "") == cod:
                    guard_p.append({
                        "nombre": g.get("nombre") or g["codigo"],
                        "horas": int(item.get("numeroDeGuardias") or 0),
                        "lectiva": bool(g.get("lectiva")),
                    })

        reun_p = []
        for r in ctx["reuniones"]:
            if cod in (r.get("integrantes") or []):
                nr = int(r.get("numero_reuniones") or 1) * (2 if r.get("doble_duracion") else 1)
                r_nom = str(r.get("nombre") or "").upper()
                es_dpto = "RDD" in r_nom or "DEPART" in r_nom
                reun_p.append({
                    "nombre": r.get("nombre") or r["codigo"],
                    "horas": nr,
                    "lectiva": False if es_dpto else bool(r.get("lectiva")),
                    "esDpto": es_dpto,
                })

        comp_p = []
        for c in ctx["complementarias"]:
            if (c.get("profesor") or "") == cod:
                cat, num = _clasificar_complementaria(c, ocup_map)
                t_cod = str(c.get("tarea") or "").strip()
                comp_p.append({
                    "tarea": ocup_map.get(t_cod, t_cod),
                    "categoria": cat,
                    "horas": _fmt_num(num),
                })

        return {
            "tipo": "profesor",
            "codigo": cod,
            "abreviatura": prof.get("abreviatura") or cod,
            "nombreCompleto": prof.get("nombre_completo") or cod,
            "departamento": prof.get("departamento") or "",
            "sesiones": ses_p,
            "guardias": guard_p,
            "reuniones": reun_p,
            "complementarias": comp_p,
        }

    raise ValueError("El parámetro 'tipo' debe ser 'grupo' o 'profesor'.")
