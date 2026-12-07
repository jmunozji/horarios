"""
Gestión de Base de Datos SQLite en modo WAL (Write-Ahead Logging)
para soporte multiusuario concurrente sin bloqueos.
"""

import sqlite3
import json
import os
from typing import Dict, List, Any, Optional

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "horarios_centro.db")


def get_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=10.0)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    conn.execute("PRAGMA busy_timeout=5000;")
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    with conn:
        # Tabla de versiones de horarios importados
        conn.execute("""
            CREATE TABLE IF NOT EXISTS versiones_horario (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                codigo TEXT UNIQUE NOT NULL,
                nombre_fichero TEXT NOT NULL,
                fecha_creacion DATETIME DEFAULT CURRENT_TIMESTAMP,
                notas TEXT,
                es_activa INTEGER DEFAULT 0,
                datos_json TEXT NOT NULL
            );
        """)

        # Parámetros globales del centro
        conn.execute("""
            CREATE TABLE IF NOT EXISTS parametros_centro (
                clave TEXT PRIMARY KEY,
                valor_json TEXT NOT NULL,
                fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # Configuración personalizada de aulas (Sede, Tipo, etc.)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS aulas_config (
                aula_id TEXT PRIMARY KEY,
                sede TEXT DEFAULT 'Sede A',
                tipo_aula TEXT DEFAULT 'ordinaria',
                es_dedicada INTEGER DEFAULT 0
            );
        """)

        # Configuración personalizada de grupos (Aula referencia, horas esperadas, turno)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS grupos_config (
                grupo_id TEXT PRIMARY KEY,
                aula_referencia TEXT,
                horas_presenciales INTEGER DEFAULT 30,
                horas_tutoria INTEGER DEFAULT 0,
                turno TEXT DEFAULT 'mañana'
            );
        """)

        # Configuración personalizada de profesores (jornada, reducciones, etc.)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS profesores_config (
                profesor_id TEXT PRIMARY KEY,
                jornada_lectiva REAL DEFAULT 18.0,
                guardias_esperadas INTEGER DEFAULT 3,
                turno_esperado TEXT DEFAULT 'mañana'
            );
        """)

    conn.close()


def guardar_nueva_version(codigo: str, nombre_fichero: str, notas: str, datos: Dict[str, Any], activar: bool = True) -> int:
    """
    Guarda una nueva versión del horario en la base de datos.
    """
    conn = get_db()
    datos_json = json.dumps(datos, ensure_ascii=False)
    with conn:
        if activar:
            conn.execute("UPDATE versiones_horario SET es_activa = 0;")
        
        cur = conn.execute("""
            INSERT INTO versiones_horario (codigo, nombre_fichero, notas, es_activa, datos_json)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(codigo) DO UPDATE SET
                nombre_fichero = excluded.nombre_fichero,
                notas = excluded.notas,
                es_activa = excluded.es_activa,
                datos_json = excluded.datos_json,
                fecha_creacion = CURRENT_TIMESTAMP;
        """, (codigo, nombre_fichero, notas, 1 if activar else 0, datos_json))
        version_id = cur.lastrowid
    conn.close()
    return version_id


def listar_versiones() -> List[Dict[str, Any]]:
    conn = get_db()
    rows = conn.execute("""
        SELECT id, codigo, nombre_fichero, fecha_creacion, notas, es_activa
        FROM versiones_horario
        ORDER BY id DESC;
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def obtener_version(codigo_o_id: str) -> Optional[Dict[str, Any]]:
    conn = get_db()
    if str(codigo_o_id).isdigit():
        row = conn.execute("SELECT * FROM versiones_horario WHERE id = ?;", (int(codigo_o_id),)).fetchone()
    else:
        row = conn.execute("SELECT * FROM versiones_horario WHERE codigo = ?;", (codigo_o_id,)).fetchone()
    conn.close()

    if not row:
        return None
    res = dict(row)
    res["datos"] = json.loads(res["datos_json"])
    del res["datos_json"]
    return res


def obtener_version_activa() -> Optional[Dict[str, Any]]:
    conn = get_db()
    row = conn.execute("SELECT * FROM versiones_horario WHERE es_activa = 1 LIMIT 1;").fetchone()
    if not row:
        row = conn.execute("SELECT * FROM versiones_horario ORDER BY id DESC LIMIT 1;").fetchone()
    conn.close()

    if not row:
        return None
    res = dict(row)
    res["datos"] = json.loads(res["datos_json"])
    del res["datos_json"]
    return res


def establecer_version_activa(codigo_o_id: str):
    conn = get_db()
    with conn:
        conn.execute("UPDATE versiones_horario SET es_activa = 0;")
        if str(codigo_o_id).isdigit():
            conn.execute("UPDATE versiones_horario SET es_activa = 1 WHERE id = ?;", (int(codigo_o_id),))
        else:
            conn.execute("UPDATE versiones_horario SET es_activa = 1 WHERE codigo = ?;", (codigo_o_id,))
    conn.close()


def obtener_parametro(clave: str, default: Any = None) -> Any:
    conn = get_db()
    row = conn.execute("SELECT valor_json FROM parametros_centro WHERE clave = ?;", (clave,)).fetchone()
    conn.close()
    if not row:
        return default
    return json.loads(row["valor_json"])


def guardar_parametro(clave: str, valor: Any):
    conn = get_db()
    valor_json = json.dumps(valor, ensure_ascii=False)
    with conn:
        conn.execute("""
            INSERT INTO parametros_centro (clave, valor_json, fecha_actualizacion)
            VALUES (?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(clave) DO UPDATE SET
                valor_json = excluded.valor_json,
                fecha_actualizacion = CURRENT_TIMESTAMP;
        """, (clave, valor_json))
    conn.close()


def obtener_todos_parametros() -> Dict[str, Any]:
    conn = get_db()
    rows = conn.execute("SELECT clave, valor_json FROM parametros_centro;").fetchall()
    conn.close()
    params = {}
    for r in rows:
        params[r["clave"]] = json.loads(r["valor_json"])
    return params
