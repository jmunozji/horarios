"""
Configuración y gestión de parámetros de auditoría del centro educativo.
Define los valores predeterminados y provee funciones para actualizarlos.
"""

from typing import Dict, Any, List, Optional
from .database import obtener_parametro, guardar_parametro, obtener_todos_parametros

# Departamentos por defecto pre-poblados con los 22 departamentos del centro
DEPARTAMENTOS_INICIALES = [
    {"nombre": "Administració", "completos": 22, "parciales": [{"horas": 9, "descripcion": "1 a 9h lectivas"}]},
    {"nombre": "Anglés", "completos": 11, "parciales": []},
    {"nombre": "Biologia i Geologia", "completos": 3, "parciales": []},
    {"nombre": "Comerç", "completos": 22, "parciales": []},
    {"nombre": "Cultura Clàssica", "completos": 1, "parciales": []},
    {"nombre": "Dibuix", "completos": 2, "parciales": []},
    {"nombre": "Economia", "completos": 1, "parciales": []},
    {"nombre": "Educació Física", "completos": 2, "parciales": []},
    {"nombre": "Filosofia", "completos": 1, "parciales": []},
    {"nombre": "Formació i Orientació Laboral", "completos": 8, "parciales": [{"horas": 9, "descripcion": "1 a 9h lectivas"}]},
    {"nombre": "Francés", "completos": 2, "parciales": []},
    {"nombre": "Física i Química", "completos": 4, "parciales": [{"horas": 9, "descripcion": "1 a 9h lectivas"}]},
    {"nombre": "Geografia i Història", "completos": 4, "parciales": [{"horas": 12, "descripcion": "1 a 12h lectivas"}]},
    {"nombre": "Informàtica", "completos": 44, "parciales": [{"horas": 9, "descripcion": "1 a 9h lectivas"}, {"horas": 16, "descripcion": "1 a 16h lectivas"}]},
    {"nombre": "Llengua Castellana i Literatura", "completos": 5, "parciales": []},
    {"nombre": "Llengua i Literatura Valenciana", "completos": 5, "parciales": []},
    {"nombre": "Matemàtiques", "completos": 7, "parciales": []},
    {"nombre": "Música", "completos": 2, "parciales": []},
    {"nombre": "Orientació Educativa", "completos": 9, "parciales": []},
    {"nombre": "Procesos y Productos De Vidrio y Cerámica", "completos": 12, "parciales": [{"horas": 12, "descripcion": "1 a 12h lectivas"}]},
    {"nombre": "Religión", "completos": 0, "parciales": [{"horas": 4, "descripcion": "1 a 4h lectivas"}]},
    {"nombre": "Tecnologia", "completos": 3, "parciales": []}
]

# Horas requeridas iniciales por nivel educativo (Presencial y Semipresencial)
NIVELES_HORAS_INICIALES = [
    {"nivel": "1ESO", "nombre": "1º ESO", "horas_presencial": 30, "horas_semipresencial": None},
    {"nivel": "2ESO", "nombre": "2º ESO", "horas_presencial": 30, "horas_semipresencial": None},
    {"nivel": "3ESO", "nombre": "3º ESO", "horas_presencial": 32, "horas_semipresencial": None},
    {"nivel": "4ESO", "nombre": "4º ESO", "horas_presencial": 32, "horas_semipresencial": None},
    {"nivel": "1BACH", "nombre": "1º Bachillerato", "horas_presencial": 32, "horas_semipresencial": None},
    {"nivel": "2BACH", "nombre": "2º Bachillerato", "horas_presencial": 32, "horas_semipresencial": None},
    {"nivel": "FPB", "nombre": "FP Básica", "horas_presencial": 30, "horas_semipresencial": None},
    {"nivel": "CFGM", "nombre": "Ciclos Formativos Grado Medio", "horas_presencial": 31, "horas_semipresencial": 26},
    {"nivel": "CFGS", "nombre": "Ciclos Formativos Grado Superior", "horas_presencial": 31, "horas_semipresencial": 26},
    {"nivel": "CESCI", "nombre": "Curso Especialización Ciberseguridad (CESCI / CESCIB)", "horas_presencial": 24, "horas_semipresencial": 24},
    {"nivel": "CESDPSC", "nombre": "Curso Especialización Des. Software Contenedores (CESDPSC)", "horas_presencial": 22, "horas_semipresencial": None},
    {"nivel": "CESVJ", "nombre": "Curso Especialización Videojuegos (CESVJ)", "horas_presencial": 20, "horas_semipresencial": None},
    {"nivel": "CESBIA", "nombre": "Curso Especialización Big Data / IA (CESBIA)", "horas_presencial": 20, "horas_semipresencial": None},
    {"nivel": "UECO", "nombre": "UECO (Unidad Específica)", "horas_presencial": 30, "horas_semipresencial": None}
]

# Guardias esperadas iniciales
GUARDIAS_INICIALES = [
    {"nombre": "Matí", "horasEsperadas": 204},
    {"nombre": "Vesprada", "horasEsperadas": 110},
    {"nombre": "EquipoDirectivo", "horasEsperadas": 61},
    {"nombre": "Pati", "horasEsperadas": 43},
    {"nombre": "Labora", "horasEsperadas": 29},
    {"nombre": "AulaConvivència", "horasEsperadas": 25},
    {"nombre": "PatiOrientació", "horasEsperadas": 5},
    {"nombre": "PatiUECO", "horasEsperadas": 5},
    {"nombre": "Biblioteca", "horasEsperadas": 5}
]

# Expectativas iniciales de horas de permanencia (jornadas parciales y completas)
HORAS_PERMANENCIA_INICIALES = [
    {"lectivas": 4, "guardias": 1, "atencion_familias": 1, "reunion_dpto": 0, "autorizadas": 0},
    {"lectivas": 8, "guardias": 1, "atencion_familias": 1, "reunion_dpto": 1, "autorizadas": 0},
    {"lectivas": 9, "guardias": 1, "atencion_familias": 1, "reunion_dpto": 1, "autorizadas": 0},
    {"lectivas": 12, "guardias": 1, "atencion_familias": 1, "reunion_dpto": 1, "autorizadas": 0},
    {"lectivas": 15, "guardias": 2, "atencion_familias": 1, "reunion_dpto": 1, "autorizadas": 0},
    {"lectivas": 16, "guardias": 2, "atencion_familias": 1, "reunion_dpto": 1, "autorizadas": 1},
    {"lectivas": 17, "guardias": 4, "atencion_familias": 1, "reunion_dpto": 1, "autorizadas": 2},
    {"lectivas": 18, "guardias": 3, "atencion_familias": 1, "reunion_dpto": 1, "autorizadas": 2},
    {"lectivas": 19, "guardias": 2, "atencion_familias": 1, "reunion_dpto": 1, "autorizadas": 2},
]

PARAMETROS_POR_DEFECTO = {
    # 1. Expectativas de Departamentos y Plantilla
    "departamentos_esperados": DEPARTAMENTOS_INICIALES,

    # 2. Expectativas de Grupos por macro-etapas
    "grupos_esperados": {
        "ESO": 17,    # 1ESO a 4ESO + UECO
        "BACH": 4,    # Primeros y segundos
        "FP": 62      # FPB, GM, GS, CE
    },

    # 3. Expectativas de Guardias
    "guardias_esperadas": GUARDIAS_INICIALES,

    # 3b. Tabla unificada de Horas de Permanencia (parciales y completas)
    "horas_permanencia": HORAS_PERMANENCIA_INICIALES,

    # 4. Parámetros laborales generales
    "horas_lectivas_completas": 18,
    "permanencia_maxima": 25,
    "max_horas_lectivas_dia": 5,
    "min_horas_lectivas_dia": 2,
    "guardias_estandar": 3,
    "reduccion_guardias_tutor_fp": 1,
    "guardias_equipo_directivo": 0,
    "atencion_familias_estandar": 1,
    "reunion_dpto_estandar": 1,
    "autorizadas_estandar": 2,
    "compensacion_guardias_19h": 1,
    "compensacion_guardias_20h": 2,
    "computar_hueco_reunion_dpto": False,
    "umbral_sesiones_sin_alumnos_extremos": 2,

    # 5. Parámetros de turnos y franjas horarias
    "hora_corte_tarde": "15:00:00",
    "franja_tutoria_inicio": "14:05:00",
    "franja_tutoria_fin": "15:00:00",

    # 6. Parámetros de horas de grupo por nivel / etapa
    "horas_por_nivel": NIVELES_HORAS_INICIALES,
    "horas_presenciales_por_etapa": {
        "1ESO": 30,
        "2ESO": 30,
        "3ESO": 32,
        "4ESO": 32,
        "1BACH": 32,
        "2BACH": 32,
        "FPB": 30,
        "CFGM": 31,
        "GM": 31,
        "CFGS": 31,
        "GS": 31,
        "CESCI": 24,
        "CESDPSC": 22,
        "CESVJ": 20,
        "CESBIA": 20,
        "CE": 20,
        "UECO": 30,
        "OTROS": 30
    },
    "horas_tutoria_por_etapa": {
        "1ESO": 0,
        "2ESO": 0,
        "3ESO": 0,
        "4ESO": 0,
        "1BACH": 1,
        "2BACH": 1,
        "FPB": 0,
        "GM": 1,
        "GS": 1,
        "CE": 0,
        "UECO": 0,
        "OTROS": 0
    },

    # 7. Sedes del centro
    "sedes": ["Sede A", "Sede B"],
    "min_sesiones_traslado_sedes": 1,

    # 8. Aulas de referencia de grupos personalizadas
    "aulas_referencia_grupos": {}
}


def cargar_parametros() -> Dict[str, Any]:
    """
    Carga los parámetros actuales desde la BD, completando con los valores por defecto.
    """
    params = dict(PARAMETROS_POR_DEFECTO)
    from_db = obtener_todos_parametros()
    for k, v in from_db.items():
        params[k] = v

    if "horas_permanencia" not in from_db and isinstance(from_db.get("horarios_parciales"), list):
        # Migración automática desde el parámetro antiguo horarios_parciales añadiendo 17/18/19 si faltan
        existentes = list(from_db["horarios_parciales"])
        lecs = {int(float(f.get("lectivas", -1))) for f in existentes}
        for fila_def in HORAS_PERMANENCIA_INICIALES:
            if fila_def["lectivas"] >= 17 and fila_def["lectivas"] not in lecs:
                existentes.append(dict(fila_def))
        existentes.sort(key=lambda x: int(float(x.get("lectivas", 0))))
        params["horas_permanencia"] = existentes

    return params


def actualizar_parametro(clave: str, valor: Any):
    """
    Actualiza un parámetro específico en la BD.
    """
    guardar_parametro(clave, valor)


def inicializar_parametros_si_no_existen():
    """
    Guarda los parámetros por defecto si la tabla está vacía o faltan claves clave.
    """
    actuales = obtener_todos_parametros()
    for k, v in PARAMETROS_POR_DEFECTO.items():
        if k not in actuales:
            guardar_parametro(k, v)


def _fmt_hora_perm(val: float) -> Any:
    r = round(float(val or 0.0), 2)
    return int(r) if r.is_integer() else r


def _obtener_tabla_permanencia(params: Dict[str, Any]) -> List[Dict[str, Any]]:
    return list(params.get("horas_permanencia") or params.get("horarios_parciales") or [])


def _total_fila_permanencia(fila: Dict[str, Any]) -> float:
    return round(
        float(fila.get("lectivas") or 0)
        + float(fila.get("guardias") or 0)
        + float(fila.get("atencion_familias") or 0)
        + float(fila.get("reunion_dpto") or 0)
        + float(fila.get("autorizadas") or 0),
        2,
    )


def obtener_permanencia_maxima_tabla(params: Dict[str, Any]) -> int:
    """Obtiene la permanencia máxima semanal leyendo los totales de 'horas_permanencia'."""
    tabla = _obtener_tabla_permanencia(params)
    totales = [_total_fila_permanencia(f) for f in tabla]
    if totales:
        return int(round(max(totales)))
    return int(params.get("permanencia_maxima", 25))


def obtener_min_lectivas_completo_tabla(params: Dict[str, Any]) -> float:
    """Obtiene el mínimo de horas lectivas que alcanzan la permanencia máxima en 'horas_permanencia'."""
    tabla = _obtener_tabla_permanencia(params)
    perm_max = obtener_permanencia_maxima_tabla(params)
    lecs_completas = [
        float(f.get("lectivas") or 0)
        for f in tabla
        if abs(_total_fila_permanencia(f) - perm_max) < 0.01
    ]
    if lecs_completas:
        return min(lecs_completas)
    return float(params.get("horas_lectivas_minimas_completo", 17))


def obtener_horas_lectivas_estandar_tabla(params: Dict[str, Any]) -> int:
    """Obtiene la jornada lectiva estándar de referencia a partir de 'horas_permanencia'."""
    tabla = _obtener_tabla_permanencia(params)
    perm_max = obtener_permanencia_maxima_tabla(params)
    lecs_completas = sorted(
        int(round(float(f.get("lectivas") or 0)))
        for f in tabla
        if abs(_total_fila_permanencia(f) - perm_max) < 0.01
    )
    if lecs_completas:
        if 18 in lecs_completas:
            return 18
        return lecs_completas[len(lecs_completas) // 2]
    return int(params.get("horas_lectivas_completas", 18))


def obtener_guardias_fila_tabla(lectivas: float, params: Dict[str, Any]) -> Optional[int]:
    """Devuelve las guardias definidas en 'horas_permanencia' para un número exacto de lectivas."""
    for fila in _obtener_tabla_permanencia(params):
        try:
            if abs(float(fila.get("lectivas", -1)) - float(lectivas)) < 0.01:
                return int(round(float(fila.get("guardias") or 0)))
        except (TypeError, ValueError):
            continue
    return None


def obtener_reduccion_guardias_tutor_fp(params: Dict[str, Any]) -> int:
    """Devuelve cuántas guardias se reducen a los tutores de FP (por defecto 1)."""
    if params.get("reduccion_guardias_tutor_fp") is not None:
        return max(0, int(params.get("reduccion_guardias_tutor_fp")))
    if params.get("guardias_tutor_fp") is not None:
        h_std = obtener_horas_lectivas_estandar_tabla(params)
        g_std = obtener_guardias_fila_tabla(h_std, params)
        if g_std is None:
            g_std = int(params.get("guardias_estandar", 3))
        return max(0, int(g_std) - int(params.get("guardias_tutor_fp")))
    return 1


def evaluar_permanencia_profesor(
    lectivas: float,
    guardias: float,
    atencion_familias: float,
    reunion_dpto: float,
    autorizadas: float,
    otras: float,
    total_presencia: float,
    es_tutor_fp: bool,
    es_equipo_directivo: bool,
    params: Dict[str, Any],
    perm_min_tolerada: Optional[float] = None,
) -> Dict[str, Any]:
    """
    Evalúa la carga horaria de un profesor (parcial o completo) leyendo las expectativas
    desde la tabla unificada 'horas_permanencia' de los parámetros del centro.
    """
    tabla = _obtener_tabla_permanencia(params)
    min_lect_completo = obtener_min_lectivas_completo_tabla(params)
    es_completo = float(lectivas) >= min_lect_completo
    perm_max_tabla = float(obtener_permanencia_maxima_tabla(params))
    h_std_tabla = obtener_horas_lectivas_estandar_tabla(params)
    red_tfp = float(obtener_reduccion_guardias_tutor_fp(params))

    regla = None
    for fila in tabla:
        try:
            f_lec = float(fila.get("lectivas", -1))
        except (TypeError, ValueError):
            continue
        if abs(f_lec - float(lectivas)) < 0.01:
            regla = fila
            break

    # Caso sin fila coincidente en la tabla
    if regla is None:
        if float(lectivas) == 0:
            return {
                "es_completo": False,
                "estado": "SIN_DOCENCIA",
                "alertas": ["Sin horas lectivas asignadas"],
                "guardias_esperadas": 0,
                "permanencia_esperada": None,
                "esperadas": None,
            }
        if not es_completo:
            return {
                "es_completo": False,
                "estado": "NO_DEFINIDO",
                "alertas": [
                    f"Jornada de {_fmt_hora_perm(lectivas)}h lectivas no definida en Parámetros -> Horas de permanencia"
                ],
                "guardias_esperadas": None,
                "permanencia_esperada": None,
                "esperadas": None,
            }

        # Completo sin fila explícita en 'horas_permanencia'
        g_std = obtener_guardias_fila_tabla(h_std_tabla, params)
        if g_std is None:
            g_std = int(params.get("guardias_estandar", 3))
        g_eqd = int(params.get("guardias_equipo_directivo", 0))
        comp_19 = int(params.get("compensacion_guardias_19h", 1))
        comp_20 = int(params.get("compensacion_guardias_20h", 2))

        comp = comp_20 if float(lectivas) >= 20 else (comp_19 if float(lectivas) >= 19 else 0)
        g_base = max(0, g_std - comp)
        if es_equipo_directivo:
            g_esp = float(g_eqd)
        elif es_tutor_fp:
            g_esp = float(max(0.0, g_base - red_tfp))
        else:
            g_esp = float(g_base)

        fila_std = next(
            (f for f in tabla if abs(float(f.get("lectivas", -1)) - h_std_tabla) < 0.01),
            None,
        )
        fam_esp = float(fila_std.get("atencion_familias") if fila_std else params.get("atencion_familias_estandar", 1))
        rdd_esp = float(fila_std.get("reunion_dpto") if fila_std else params.get("reunion_dpto_estandar", 1))
        aut_esp = float(fila_std.get("autorizadas") if fila_std else params.get("autorizadas_estandar", 2))
        tot_comp_esp = round(g_esp + fam_esp + rdd_esp + aut_esp, 2)

        alertas: List[str] = []
        hay_deficit = False
        hay_exceso = False
        for etiqueta, val_act, val_esp in (
            ("Guardias", guardias, g_esp),
            ("At. Familias", atencion_familias, fam_esp),
            ("Reunión Dpto", reunion_dpto, rdd_esp),
            ("Comp. Autorizadas", autorizadas, aut_esp),
        ):
            if float(val_act) < val_esp - 0.01:
                hay_deficit = True
                alertas.append(f"{etiqueta}: {_fmt_hora_perm(val_act)}h (esperadas: {_fmt_hora_perm(val_esp)}h)")
            elif float(val_act) > val_esp + 0.01:
                hay_exceso = True
                alertas.append(f"{etiqueta}: {_fmt_hora_perm(val_act)}h (esperadas: {_fmt_hora_perm(val_esp)}h)")

        if float(otras) >= 0.01:
            hay_exceso = True
            alertas.append(f"Otras complementarias: {_fmt_hora_perm(otras)}h")

        if float(total_presencia) < perm_max_tabla - 0.01:
            hay_deficit = True
        elif float(total_presencia) > perm_max_tabla + 0.01:
            hay_exceso = True

        if not hay_deficit and not hay_exceso:
            estado = "OK"
        elif hay_deficit and hay_exceso:
            estado = "DESCUADRE"
        elif hay_exceso:
            estado = "EXCESO"
        else:
            estado = "DEFICIT"

        return {
            "es_completo": True,
            "estado": estado,
            "alertas": alertas,
            "guardias_esperadas": _fmt_hora_perm(g_esp),
            "permanencia_esperada": _fmt_hora_perm(perm_max_tabla),
            "esperadas": {
                "guardias": _fmt_hora_perm(g_esp),
                "atencion_familias": _fmt_hora_perm(fam_esp),
                "reunion_dpto": _fmt_hora_perm(rdd_esp),
                "autorizadas": _fmt_hora_perm(aut_esp),
                "total_complementarias": _fmt_hora_perm(tot_comp_esp),
                "permanencia": _fmt_hora_perm(perm_max_tabla),
            },
        }

    # Regla encontrada en la tabla 'horas_permanencia'
    g_esp = float(regla.get("guardias") or 0)
    fam_esp = float(regla.get("atencion_familias") or 0)
    rdd_esp = float(regla.get("reunion_dpto") or 0)
    aut_esp = float(regla.get("autorizadas") or 0)

    # Ajustes por rol específico en jornada completa (Equipo Directivo / Tutor FP)
    if es_completo:
        if es_equipo_directivo:
            g_eqd = float(params.get("guardias_equipo_directivo", 0))
            if g_esp > g_eqd:
                aut_esp += (g_esp - g_eqd)
                g_esp = g_eqd
        elif es_tutor_fp and red_tfp > 0:
            g_nueva = max(0.0, g_esp - red_tfp)
            aut_esp += (g_esp - g_nueva)
            g_esp = g_nueva

    tot_comp_esp = round(g_esp + fam_esp + rdd_esp + aut_esp, 2)
    perm_esp = round(float(lectivas) + tot_comp_esp, 2)

    alertas = []
    hay_deficit = False
    hay_exceso = False

    for etiqueta, val_act, val_esp in (
        ("Guardias", guardias, g_esp),
        ("At. Familias", atencion_familias, fam_esp),
        ("Reunión Dpto", reunion_dpto, rdd_esp),
        ("Comp. Autorizadas", autorizadas, aut_esp),
    ):
        if float(val_act) < val_esp - 0.01:
            hay_deficit = True
            alertas.append(f"{etiqueta}: {_fmt_hora_perm(val_act)}h (esperadas: {_fmt_hora_perm(val_esp)}h)")
        elif float(val_act) > val_esp + 0.01:
            hay_exceso = True
            alertas.append(f"{etiqueta}: {_fmt_hora_perm(val_act)}h (esperadas: {_fmt_hora_perm(val_esp)}h)")

    if float(otras) >= 0.01:
        hay_exceso = True
        alertas.append(f"Otras complementarias: {_fmt_hora_perm(otras)}h")

    if not hay_deficit and not hay_exceso:
        estado = "OK"
    elif hay_deficit and hay_exceso:
        estado = "DESCUADRE"
    elif hay_exceso:
        estado = "EXCESO"
    else:
        estado = "DEFICIT"

    return {
        "es_completo": es_completo,
        "estado": estado,
        "alertas": alertas,
        "guardias_esperadas": _fmt_hora_perm(g_esp),
        "permanencia_esperada": _fmt_hora_perm(perm_esp),
        "esperadas": {
            "guardias": _fmt_hora_perm(g_esp),
            "atencion_familias": _fmt_hora_perm(fam_esp),
            "reunion_dpto": _fmt_hora_perm(rdd_esp),
            "autorizadas": _fmt_hora_perm(aut_esp),
            "total_complementarias": _fmt_hora_perm(tot_comp_esp),
            "permanencia": _fmt_hora_perm(perm_esp),
        },
    }


def evaluar_horario_parcial(
    lectivas: float,
    guardias: float,
    atencion_familias: float,
    reunion_dpto: float,
    autorizadas: float,
    otras: float,
    total_presencia: float,
    params: Dict[str, Any],
) -> Dict[str, Any]:
    """Alias retrocompatible que delega en evaluar_permanencia_profesor."""
    return evaluar_permanencia_profesor(
        lectivas=lectivas,
        guardias=guardias,
        atencion_familias=atencion_familias,
        reunion_dpto=reunion_dpto,
        autorizadas=autorizadas,
        otras=otras,
        total_presencia=total_presencia,
        es_tutor_fp=False,
        es_equipo_directivo=False,
        params=params,
    )
