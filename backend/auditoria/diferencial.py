"""
Módulo de Auditoría Diferencial entre Versiones de Horario.
Calcula las diferencias exactas entre dos versiones (v_anterior vs v_actual):
- Incidencias resueltas (solucionadas con respecto a la anterior)
- Incidencias nuevas (regresiones generadas por los cambios)
- Incidencias persistentes (que continúan existiendo)
- Movimiento y reubicación de tramos horarios
"""

from typing import Dict, List, Any


def generar_clave_incidencia(inc: Dict[str, Any]) -> str:
    """
    Genera un identificador unívoco de la incidencia para rastrearla entre versiones.
    """
    regla = inc.get("reglaId", "")
    entidad = inc.get("entidadId", "")
    detalles = inc.get("detalles", {})
    detalles_str = "_".join(f"{k}:{v}" for k, v in sorted(detalles.items()))
    return f"{regla}|{entidad}|{detalles_str}"


def comparar_auditorias_calidad(calidad_ant: Dict[str, Any], calidad_act: Dict[str, Any]) -> Dict[str, Any]:
    """
    Compara los resultados de dos auditorías de calidad.
    """
    incidencias_ant = calidad_ant.get("incidencias", [])
    incidencias_act = calidad_act.get("incidencias", [])

    map_ant = {generar_clave_incidencia(i): i for i in incidencias_ant}
    map_act = {generar_clave_incidencia(i): i for i in incidencias_act}

    keys_ant = set(map_ant.keys())
    keys_act = set(map_act.keys())

    keys_resueltas = keys_ant - keys_act
    keys_nuevas = keys_act - keys_ant
    keys_persistentes = keys_act & keys_ant

    resueltas = [map_ant[k] for k in keys_resueltas]
    nuevas = [map_act[k] for k in keys_nuevas]
    persistentes = [map_act[k] for k in keys_persistentes]

    # Marcar estado en cada una
    for r in resueltas:
        r["estadoDiferencial"] = "RESUELTA"
    for n in nuevas:
        n["estadoDiferencial"] = "NUEVA"
    for p in persistentes:
        p["estadoDiferencial"] = "PERSISTENTE"

    # Deltas en los totales
    resumen_ant = calidad_ant.get("resumen", {})
    resumen_act = calidad_act.get("resumen", {})

    total_ant = resumen_ant.get("totalIncidencias", 0)
    total_act = resumen_act.get("totalIncidencias", 0)
    delta_total = total_act - total_ant

    criticos_ant = resumen_ant.get("criticos", 0)
    criticos_act = resumen_act.get("criticos", 0)
    delta_criticos = criticos_act - criticos_ant

    adv_ant = resumen_ant.get("advertencias", 0)
    adv_act = resumen_act.get("advertencias", 0)
    delta_adv = adv_act - adv_ant

    return {
        "resumenDiferencial": {
            "totalAnterior": total_ant,
            "totalActual": total_act,
            "deltaTotal": delta_total,
            "deltaCriticos": delta_criticos,
            "deltaAdvertencias": delta_adv,
            "totalResueltas": len(resueltas),
            "totalNuevas": len(nuevas),
            "totalPersistentes": len(persistentes)
        },
        "resueltas": resueltas,
        "nuevas": nuevas,
        "persistentes": persistentes,
        # Todas las incidencias actuales enriquecidas con su estado diferencial
        "todasConDiferencial": nuevas + persistentes
    }


def comparar_auditorias_cantidad(cantidad_ant: Dict[str, Any], cantidad_act: Dict[str, Any]) -> Dict[str, Any]:
    """
    Compara las tablas de cantidad de grupos y profesores entre dos versiones.
    """
    profes_ant = {p["id"]: p for p in cantidad_ant.get("profesores", [])}
    profes_act = {p["id"]: p for p in cantidad_act.get("profesores", [])}

    profes_diff = []
    for p_id, p_act in profes_act.items():
        p_prev = profes_ant.get(p_id)
        if p_prev:
            delta_lect = p_act["lectivas"] - p_prev["lectivas"]
            delta_guard = p_act["guardias"] - p_prev["guardias"]
            delta_presenc = p_act["totalPresencia"] - p_prev["totalPresencia"]
            cambio_estado = p_act["estado"] != p_prev["estado"]

            profes_diff.append({
                **p_act,
                "deltaLectivas": delta_lect,
                "deltaGuardias": delta_guard,
                "deltaPresencia": delta_presenc,
                "estadoAnterior": p_prev["estado"],
                "cambioEstado": cambio_estado
            })
        else:
            profes_diff.append({
                **p_act,
                "deltaLectivas": p_act["lectivas"],
                "deltaGuardias": p_act["guardias"],
                "deltaPresencia": p_act["totalPresencia"],
                "estadoAnterior": "NO_EXISTE",
                "cambioEstado": True
            })

    # Grupos diff
    grupos_ant = {g["grupo"]: g for g in cantidad_ant.get("grupos", [])}
    grupos_act = {g["grupo"]: g for g in cantidad_act.get("grupos", [])}

    grupos_diff = []
    for g_nom, g_act in grupos_act.items():
        g_prev = grupos_ant.get(g_nom)
        if g_prev:
            delta_h = g_act["horasAsignadas"] - g_prev["horasAsignadas"]
            grupos_diff.append({
                **g_act,
                "deltaHoras": delta_h,
                "estadoAnterior": g_prev["estado"],
                "cambioEstado": g_act["estado"] != g_prev["estado"]
            })
        else:
            grupos_diff.append({
                **g_act,
                "deltaHoras": g_act["horasAsignadas"],
                "estadoAnterior": "NO_EXISTE",
                "cambioEstado": True
            })

    return {
        "profesoresDiff": profes_diff,
        "gruposDiff": grupos_diff
    }


def comparar_rejilla_horario(horario_ant: List[Dict[str, Any]], horario_act: List[Dict[str, Any]], entidad_tipo: str, entidad_id: str) -> Dict[str, Any]:
    """
    Compara tramo a tramo el horario de una entidad concreta (profesor, grupo o aula).
    Devuelve los tramos modificados, eliminados o añadidos.
    """
    def extraer_tramos_entidad(tramos):
        grid = {}
        for tramo in tramos:
            d = tramo.get("dia")
            idx = tramo.get("indice")
            key = (d, idx)

            items = []
            if entidad_tipo == "profesor":
                for c in tramo.get("clases", []):
                    if c.get("profesor") == entidad_id:
                        items.append(f"Clase: {c.get('materia')} en {c.get('aula')} ({c.get('grupo')})")
                for g in tramo.get("guardias", []):
                    if g.get("profesor") == entidad_id:
                        items.append(f"Guardia: {g.get('nombre')}")
                for r in tramo.get("reuniones", []):
                    if entidad_id in r.get("profesores", []):
                        items.append(f"Reunión: {r.get('nombre')}")
                for comp in tramo.get("complementarias", []):
                    if comp.get("profesor") == entidad_id:
                        items.append(f"Complementaria: {comp.get('tarea')}")

            elif entidad_tipo == "grupo":
                for c in tramo.get("clases", []):
                    if c.get("grupo") == entidad_id:
                        items.append(f"Clase: {c.get('materia')} con {c.get('profesor')} en {c.get('aula')}")

            elif entidad_tipo == "aula":
                for c in tramo.get("clases", []):
                    if c.get("aula") == entidad_id:
                        items.append(f"Ocupada: {c.get('grupo')} - {c.get('materia')} ({c.get('profesor')})")

            if items:
                grid[key] = sorted(items)
        return grid

    grid_ant = extraer_tramos_entidad(horario_ant)
    grid_act = extraer_tramos_entidad(horario_act)

    all_keys = set(grid_ant.keys()) | set(grid_act.keys())
    cambios_por_tramo = {}

    for (d, idx) in all_keys:
        act_items = grid_act.get((d, idx), [])
        ant_items = grid_ant.get((d, idx), [])

        if act_items != ant_items:
            cambios_por_tramo[f"{d}_{idx}"] = {
                "dia": d,
                "indice": idx,
                "anterior": ant_items,
                "actual": act_items,
                "tipoCambio": "MODIFICADO" if (act_items and ant_items) else ("NUEVO" if act_items else "ELIMINADO")
            }

    return {
        "entidadTipo": entidad_tipo,
        "entidadId": entidad_id,
        "totalCambios": len(cambios_por_tramo),
        "cambios": cambios_por_tramo
    }
