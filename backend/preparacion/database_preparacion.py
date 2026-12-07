"""
Módulo de Base de Datos SQLite para la Preparación de Horarios (.xghc).
Permite persistencia compartida y concurrente (WAL) entre los 3 jefes de estudios.
"""

import sqlite3
import json
import os
from typing import Dict, List, Any, Optional

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data", "horarios_centro.db")


def get_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH, timeout=10.0)
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    conn.execute("PRAGMA busy_timeout=5000;")
    conn.row_factory = sqlite3.Row
    return conn


def init_db_preparacion():
    """
    Crea las tablas necesarias para el módulo de preparación de horarios si no existen.
    """
    conn = get_db()
    with conn:
        # Fuentes cargadas (ITACA y XGHC anterior)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS prep_fuentes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tipo TEXT UNIQUE NOT NULL, -- 'itaca' o 'xghc'
                nombre_fichero TEXT NOT NULL,
                fecha_carga DATETIME DEFAULT CURRENT_TIMESTAMP,
                datos_json TEXT NOT NULL,
                xml_crudo TEXT,
                sufijo_bytes BLOB
            );
        """)

        # Tabla de Grupos Seleccionados para el nuevo .xghc
        conn.execute("""
            CREATE TABLE IF NOT EXISTS prep_grupos_trabajo (
                codigo TEXT PRIMARY KEY,
                nombre TEXT NOT NULL,
                curso_codigo TEXT,
                curso_nombre TEXT,
                ensenanza TEXT,
                clave_itaca TEXT,
                clave_xghc TEXT,
                aula_codigo TEXT,
                tutor_id TEXT,
                tutor_nombre TEXT,
                plantilla_json TEXT,
                seleccionado INTEGER DEFAULT 1,
                origen TEXT DEFAULT 'ambos',
                fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # Tabla de Sesiones / Tramos de Trabajo para el nuevo .xghc
        conn.execute("""
            CREATE TABLE IF NOT EXISTS prep_sesiones_trabajo (
                codigo TEXT PRIMARY KEY,
                dia_semana TEXT NOT NULL,
                dia_num INTEGER NOT NULL,
                sesion_orden INTEGER NOT NULL,
                hora_desde TEXT NOT NULL,
                hora_hasta TEXT NOT NULL,
                tipo TEXT NOT NULL DEFAULT 'lectivo',
                submarco TEXT DEFAULT 'A',
                indice_xghc INTEGER DEFAULT 0,
                clave_itaca TEXT DEFAULT '',
                clave_xghc TEXT DEFAULT '',
                seleccionado INTEGER DEFAULT 1,
                origen TEXT DEFAULT 'xghc',
                fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # Tabla de Cursos de Trabajo para el nuevo .xghc
        conn.execute("""
            CREATE TABLE IF NOT EXISTS prep_cursos_trabajo (
                codigo TEXT PRIMARY KEY,
                codigo_itaca TEXT,
                nombre TEXT NOT NULL,
                nombre_completo TEXT,
                ensenanza TEXT,
                ensenanza_id TEXT,
                jerarquia TEXT,
                clave_itaca TEXT DEFAULT '',
                clave_xghc TEXT DEFAULT '',
                curso_id_itaca TEXT DEFAULT '',
                seleccionado INTEGER DEFAULT 1,
                origen TEXT DEFAULT 'ambos',
                fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # Tabla de Ocupaciones / Tareas de Trabajo para el nuevo .xghc
        conn.execute("""
            CREATE TABLE IF NOT EXISTS prep_ocupaciones_trabajo (
                codigo TEXT PRIMARY KEY,
                nombre TEXT NOT NULL,
                nombre_completo TEXT,
                ensenanza TEXT,
                ensenanza_id TEXT,
                clave_itaca TEXT DEFAULT '',
                clave_xghc TEXT DEFAULT '',
                ocupacion_id_itaca TEXT DEFAULT '',
                plantilla_json TEXT DEFAULT '{}',
                seleccionado INTEGER DEFAULT 1,
                origen TEXT DEFAULT 'ambos',
                fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # Tabla de Aulas de Trabajo para el nuevo .xghc
        conn.execute("""
            CREATE TABLE IF NOT EXISTS prep_aulas_trabajo (
                codigo TEXT PRIMARY KEY,
                nombre TEXT NOT NULL,
                abreviatura TEXT,
                aula_id_itaca TEXT DEFAULT '',
                clave_itaca TEXT DEFAULT '',
                clave_xghc TEXT DEFAULT '',
                capacidad INTEGER DEFAULT 0,
                observaciones TEXT DEFAULT '',
                dedicada INTEGER DEFAULT 1,
                plantilla_json TEXT DEFAULT '{}',
                seleccionado INTEGER DEFAULT 1,
                origen TEXT DEFAULT 'ambos',
                fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # Tabla de Materias de Trabajo para el nuevo .xghc
        conn.execute("""
            CREATE TABLE IF NOT EXISTS prep_materias_trabajo (
                codigo TEXT PRIMARY KEY,
                nombre TEXT NOT NULL,
                abreviatura TEXT,
                nombre_completo TEXT,
                departamento TEXT DEFAULT '',
                curso_id TEXT DEFAULT '',
                curso_codigo TEXT DEFAULT '',
                curso_nombre TEXT DEFAULT '',
                ensenanza TEXT DEFAULT '',
                contenido_id_itaca TEXT DEFAULT '',
                clave_itaca TEXT DEFAULT '',
                clave_xghc TEXT DEFAULT '',
                seleccionado INTEGER DEFAULT 1,
                origen TEXT DEFAULT 'ambos',
                fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # Tabla de Docentes de Trabajo para el nuevo .xghc
        conn.execute("""
            CREATE TABLE IF NOT EXISTS prep_docentes_trabajo (
                codigo TEXT PRIMARY KEY,
                nombre TEXT NOT NULL,
                abreviatura TEXT,
                nombre_completo TEXT,
                departamento TEXT DEFAULT '',
                documento TEXT DEFAULT '',
                docente_id_itaca TEXT DEFAULT '',
                tipo_doc TEXT DEFAULT 'N',
                tipo_docente TEXT DEFAULT 'D',
                ensenanza TEXT DEFAULT '',
                idiomas TEXT DEFAULT '',
                clave_itaca TEXT DEFAULT '',
                clave_xghc TEXT DEFAULT '',
                plantilla_json TEXT DEFAULT '{}',
                seleccionado INTEGER DEFAULT 1,
                origen TEXT DEFAULT 'ambos',
                fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # Tabla de Departamentos de Trabajo para el nuevo .xghc
        conn.execute("""
            CREATE TABLE IF NOT EXISTS prep_departamentos_trabajo (
                codigo TEXT PRIMARY KEY,
                nombre TEXT NOT NULL,
                nombre_completo TEXT,
                seleccionado INTEGER DEFAULT 1,
                origen TEXT DEFAULT 'xghc',
                fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # Tabla de Servicios de Guardias de Trabajo para el nuevo .xghc
        conn.execute("""
            CREATE TABLE IF NOT EXISTS prep_guardias_trabajo (
                codigo TEXT PRIMARY KEY,
                nombre TEXT NOT NULL,
                submarco TEXT DEFAULT 'A',
                tipo_tarea TEXT DEFAULT 'G',
                en_recreos INTEGER DEFAULT 0,
                lectiva INTEGER DEFAULT 0,
                cantidad_defecto INTEGER DEFAULT 1,
                por_tramo_json TEXT DEFAULT '{}',
                plantilla_json TEXT DEFAULT '{}',
                integrantes_json TEXT DEFAULT '[]',
                seleccionado INTEGER DEFAULT 1,
                origen TEXT DEFAULT 'xghc',
                fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # Tabla de Reuniones de Trabajo para el nuevo .xghc
        conn.execute("""
            CREATE TABLE IF NOT EXISTS prep_reuniones_trabajo (
                codigo TEXT PRIMARY KEY,
                nombre TEXT NOT NULL,
                submarco TEXT DEFAULT 'A',
                numero_reuniones INTEGER DEFAULT 1,
                doble_duracion INTEGER DEFAULT 0,
                tipo_tarea TEXT DEFAULT '',
                lectiva INTEGER DEFAULT 0,
                plantilla_json TEXT DEFAULT '{}',
                integrantes_json TEXT DEFAULT '[]',
                seleccionado INTEGER DEFAULT 1,
                origen TEXT DEFAULT 'xghc',
                fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # Tabla de Conjuntos de Aulas de Trabajo para el nuevo .xghc
        conn.execute("""
            CREATE TABLE IF NOT EXISTS prep_conjuntos_aulas_trabajo (
                codigo TEXT PRIMARY KEY,
                nombre TEXT NOT NULL,
                tipo_tag TEXT DEFAULT 'otroConjunto',
                sin_declarar TEXT DEFAULT '',
                aulas_json TEXT DEFAULT '[]',
                seleccionado INTEGER DEFAULT 1,
                origen TEXT DEFAULT 'xghc',
                fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # Tabla de Actividades Complementarias (Ocupaciones asignadas a Profesores)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS prep_complementarias_trabajo (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                identificador INTEGER DEFAULT 0,
                submarco TEXT DEFAULT 'A',
                tarea TEXT NOT NULL,
                profesor TEXT NOT NULL,
                lectiva INTEGER DEFAULT 0,
                num_sesiones REAL DEFAULT 1.0,
                max_diario INTEGER DEFAULT 1,
                min_diario INTEGER DEFAULT 1,
                discontinuos INTEGER DEFAULT 1,
                plantilla_json TEXT DEFAULT '{}',
                seleccionado INTEGER DEFAULT 1,
                origen TEXT DEFAULT 'xghc',
                fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # Tabla de Sesiones Lectivas (<sesionesLectivas>) para el nuevo .xghc
        conn.execute("""
            CREATE TABLE IF NOT EXISTS prep_sesiones_lectivas_trabajo (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                xghc_id TEXT NOT NULL,
                materia TEXT NOT NULL,
                grupo TEXT NOT NULL,
                profesor TEXT DEFAULT '',
                duracion_semanal REAL DEFAULT 1.0,
                distribucion_tipo TEXT DEFAULT 'fija',
                distribucion_json TEXT DEFAULT '[[1]]',
                aulas_json TEXT DEFAULT '[]',
                otras_aulas_json TEXT DEFAULT '[]',
                conjuntos_aulas_json TEXT DEFAULT '["general"]',
                tarea TEXT DEFAULT 'LEC',
                grupo_materia TEXT DEFAULT '',
                grupo_materia_tipo TEXT DEFAULT 'N',
                departamento TEXT DEFAULT '',
                otros_grupos_json TEXT DEFAULT '[]',
                otros_profesores_json TEXT DEFAULT '[]',
                otras_materias_grupos_json TEXT DEFAULT '[]',
                bloque_simultaneo TEXT DEFAULT '',
                consecutivas TEXT DEFAULT '',
                no_consecutivas_json TEXT DEFAULT '[]',
                en_distinto_dia_json TEXT DEFAULT '{}',
                opciones_json TEXT DEFAULT '{}',
                plantilla_json TEXT DEFAULT '{}',
                seleccionado INTEGER DEFAULT 1,
                origen TEXT DEFAULT 'xghc',
                fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # Tabla de Bloques de Sesiones Simultáneas (<listasDeRelacion><simultaneas>)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS prep_simultaneas_trabajo (
                id TEXT PRIMARY KEY,
                submarco TEXT DEFAULT 'A',
                sesiones_json TEXT DEFAULT '[]',
                plantilla_json TEXT DEFAULT '{}',
                fecha_actualizacion DATETIME DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # Migración de columnas adicionales para exportación fidedigna de .xghc
        cursor = conn.execute("PRAGMA table_info(prep_fuentes);")
        columnas = [row["name"] for row in cursor.fetchall()]
        if "xml_crudo" not in columnas:
            conn.execute("ALTER TABLE prep_fuentes ADD COLUMN xml_crudo TEXT;")
        if "sufijo_bytes" not in columnas:
            conn.execute("ALTER TABLE prep_fuentes ADD COLUMN sufijo_bytes BLOB;")

        cursor_g = conn.execute("PRAGMA table_info(prep_grupos_trabajo);")
        columnas_g = [row["name"] for row in cursor_g.fetchall()]
        if "curso_id" not in columnas_g:
            conn.execute("ALTER TABLE prep_grupos_trabajo ADD COLUMN curso_id TEXT;")

        # Limpieza defensiva de posibles cabeceras/cursos espurios cargados previamente
        conn.execute("""
            DELETE FROM prep_cursos_trabajo 
            WHERE LOWER(codigo) LIKE '%imparte%' 
               OR LOWER(nombre) LIKE '%imparte%' 
               OR LOWER(codigo) = 'cursos'
               OR LOWER(nombre) = 'cursos';
        """)

        # Limpieza defensiva de posibles duplicados por inicialización concurrente
        conn.execute("""
            DELETE FROM prep_sesiones_lectivas_trabajo
            WHERE xghc_id != ''
              AND id NOT IN (
                  SELECT MIN(id)
                  FROM prep_sesiones_lectivas_trabajo
                  WHERE xghc_id != ''
                  GROUP BY xghc_id
              );
        """)
        conn.execute("""
            CREATE UNIQUE INDEX IF NOT EXISTS idx_prep_sesiones_lectivas_xghc_id
            ON prep_sesiones_lectivas_trabajo(xghc_id)
            WHERE xghc_id != '';
        """)
        conn.execute("""
            DELETE FROM prep_complementarias_trabajo
            WHERE origen = 'xghc'
              AND id NOT IN (
                  SELECT MIN(id)
                  FROM prep_complementarias_trabajo
                  WHERE origen = 'xghc'
                  GROUP BY identificador, tarea, profesor
              );
        """)
    conn.close()


def reiniciar_tablas_preparacion():
    """
    Borra todas las entidades de las tablas de preparación de horarios:
    - prep_grupos_trabajo
    - prep_sesiones_trabajo
    - prep_cursos_trabajo
    - prep_ocupaciones_trabajo
    - prep_aulas_trabajo
    - prep_materias_trabajo
    - prep_docentes_trabajo
    - prep_fuentes
    """
    init_db_preparacion()
    conn = get_db()
    with conn:
        conn.execute("DELETE FROM prep_grupos_trabajo;")
        conn.execute("DELETE FROM prep_sesiones_trabajo;")
        conn.execute("DELETE FROM prep_cursos_trabajo;")
        conn.execute("DELETE FROM prep_ocupaciones_trabajo;")
        conn.execute("DELETE FROM prep_aulas_trabajo;")
        conn.execute("DELETE FROM prep_materias_trabajo;")
        conn.execute("DELETE FROM prep_docentes_trabajo;")
        conn.execute("DELETE FROM prep_departamentos_trabajo;")
        conn.execute("DELETE FROM prep_guardias_trabajo;")
        conn.execute("DELETE FROM prep_reuniones_trabajo;")
        conn.execute("DELETE FROM prep_conjuntos_aulas_trabajo;")
        conn.execute("DELETE FROM prep_complementarias_trabajo;")
        conn.execute("DELETE FROM prep_sesiones_lectivas_trabajo;")
        conn.execute("DELETE FROM prep_simultaneas_trabajo;")
        conn.execute("DELETE FROM prep_fuentes;")
    conn.close()


def limpiar_grupos_trabajo():
    """
    Elimina todos los registros de la tabla de trabajo prep_grupos_trabajo
    al recargar un fichero .xghc, sin alterar las fuentes en prep_fuentes (ej. ITACA).
    """
    init_db_preparacion()
    conn = get_db()
    with conn:
        conn.execute("DELETE FROM prep_grupos_trabajo;")
    conn.close()


def limpiar_cursos_trabajo():
    """
    Elimina todos los registros de la tabla de trabajo prep_cursos_trabajo
    al recargar un fichero .xghc, sin alterar las fuentes en prep_fuentes (ej. ITACA).
    """
    init_db_preparacion()
    conn = get_db()
    with conn:
        conn.execute("DELETE FROM prep_cursos_trabajo;")
    conn.close()


def guardar_fuente_datos(
    tipo: str,
    nombre_fichero: str,
    datos: Dict[str, Any],
    xml_crudo: Optional[str] = None,
    sufijo_bytes: Optional[bytes] = None
):
    """
    Guarda o actualiza la fuente de datos cargada ('itaca' o 'xghc'),
    almacenando también el XML crudo y el sufijo binario para regeneración.
    """
    init_db_preparacion()
    conn = get_db()
    if xml_crudo is None:
        xml_crudo = datos.get("xml_crudo")
    if sufijo_bytes is None:
        sufijo_bytes = datos.get("suffix_bytes")

    # Guardar copia de datos sin los campos pesados en datos_json
    datos_limpios = {k: v for k, v in datos.items() if k not in ("xml_crudo", "suffix_bytes")}
    datos_json = json.dumps(datos_limpios, ensure_ascii=False)
    with conn:
        conn.execute("""
            INSERT INTO prep_fuentes (tipo, nombre_fichero, datos_json, xml_crudo, sufijo_bytes, fecha_carga)
            VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(tipo) DO UPDATE SET
                nombre_fichero = excluded.nombre_fichero,
                datos_json = excluded.datos_json,
                xml_crudo = COALESCE(excluded.xml_crudo, prep_fuentes.xml_crudo),
                sufijo_bytes = COALESCE(excluded.sufijo_bytes, prep_fuentes.sufijo_bytes),
                fecha_carga = CURRENT_TIMESTAMP;
        """, (tipo, nombre_fichero, datos_json, xml_crudo, sufijo_bytes))
    conn.close()


def obtener_fuente_datos(tipo: str) -> Optional[Dict[str, Any]]:
    """
    Recupera los datos parseados de una fuente ('itaca' o 'xghc'),
    incluyendo xml_crudo y suffix_bytes si existen.
    """
    conn = get_db()
    row = conn.execute("SELECT datos_json, xml_crudo, sufijo_bytes FROM prep_fuentes WHERE tipo = ?", (tipo,)).fetchone()
    conn.close()
    if row and row["datos_json"]:
        d = json.loads(row["datos_json"])
        if row["xml_crudo"]:
            d["xml_crudo"] = row["xml_crudo"]
        if row["sufijo_bytes"]:
            d["suffix_bytes"] = row["sufijo_bytes"]
        return d
    return None


def obtener_resumen_fuentes() -> Dict[str, Any]:
    """Devuelve metadatos ligeros de las fuentes cargadas ('itaca', 'xghc') y conteos básicos."""
    init_db_preparacion()
    conn = get_db()
    rows = conn.execute("SELECT tipo, nombre_fichero, fecha_carga FROM prep_fuentes;").fetchall()
    fuentes = {r["tipo"]: {"nombre_fichero": r["nombre_fichero"], "fecha_carga": r["fecha_carga"]} for r in rows}
    grupos_count = conn.execute("SELECT COUNT(*) FROM prep_grupos_trabajo;").fetchone()[0]
    sesiones_count = conn.execute("SELECT COUNT(*) FROM prep_sesiones_lectivas_trabajo;").fetchone()[0]
    conn.close()
    return {
        "itaca": fuentes.get("itaca"),
        "xghc": fuentes.get("xghc"),
        "grupos_trabajo": grupos_count,
        "sesiones_lectivas": sesiones_count,
    }


def guardar_grupos_trabajo(grupos: List[Dict[str, Any]], sobrescribir_plantilla: bool = False):
    """
    Inserta o actualiza en bloque los grupos de trabajo seleccionados.
    """
    conn = get_db()
    with conn:
        for g in grupos:
            plantilla_str = json.dumps(g.get("plantilla", {}), ensure_ascii=False)
            plantilla_clause = "excluded.plantilla_json" if sobrescribir_plantilla else """
                CASE WHEN prep_grupos_trabajo.plantilla_json IS NOT NULL AND prep_grupos_trabajo.plantilla_json != '{}' 
                     THEN prep_grupos_trabajo.plantilla_json 
                     ELSE excluded.plantilla_json END
            """
            conn.execute(f"""
                INSERT INTO prep_grupos_trabajo (
                    codigo, nombre, curso_codigo, curso_nombre, ensenanza, curso_id,
                    clave_itaca, clave_xghc, aula_codigo, tutor_id, tutor_nombre,
                    plantilla_json, seleccionado, origen, fecha_actualizacion
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(codigo) DO UPDATE SET
                    nombre = excluded.nombre,
                    curso_codigo = excluded.curso_codigo,
                    curso_nombre = excluded.curso_nombre,
                    ensenanza = excluded.ensenanza,
                    curso_id = COALESCE(NULLIF(excluded.curso_id, ''), prep_grupos_trabajo.curso_id),
                    clave_itaca = excluded.clave_itaca,
                    clave_xghc = excluded.clave_xghc,
                    aula_codigo = COALESCE(excluded.aula_codigo, prep_grupos_trabajo.aula_codigo),
                    tutor_id = COALESCE(excluded.tutor_id, prep_grupos_trabajo.tutor_id),
                    tutor_nombre = COALESCE(excluded.tutor_nombre, prep_grupos_trabajo.tutor_nombre),
                    plantilla_json = {plantilla_clause},
                    seleccionado = excluded.seleccionado,
                    origen = excluded.origen,
                    fecha_actualizacion = CURRENT_TIMESTAMP;
            """, (
                g.get("codigo"),
                g.get("nombre", g.get("codigo")),
                g.get("curso_codigo", ""),
                g.get("curso_nombre", ""),
                g.get("ensenanza", ""),
                g.get("curso_id", ""),
                g.get("clave_itaca", ""),
                g.get("clave_xghc", ""),
                g.get("aula_codigo", ""),
                g.get("tutor_id", ""),
                g.get("tutor_nombre", ""),
                plantilla_str,
                1 if g.get("seleccionado", True) else 0,
                g.get("origen", "ambos")
            ))
    conn.close()


def listar_grupos_trabajo(solo_seleccionados: bool = False) -> List[Dict[str, Any]]:
    """
    Devuelve la lista de grupos de trabajo guardados, resolviendo dinámicamente
    la denominación humana del curso a partir de prep_cursos_trabajo si existe.
    """
    conn = get_db()
    query = """
        SELECT g.codigo,
               g.nombre,
               g.curso_codigo,
               COALESCE(
                   (SELECT NULLIF(c.nombre_completo, '') FROM prep_cursos_trabajo c WHERE c.codigo = g.curso_id OR (c.curso_id_itaca != '' AND c.curso_id_itaca = g.curso_id) OR c.codigo = g.curso_codigo LIMIT 1),
                   (SELECT NULLIF(c.nombre, '') FROM prep_cursos_trabajo c WHERE c.codigo = g.curso_id OR (c.curso_id_itaca != '' AND c.curso_id_itaca = g.curso_id) OR c.codigo = g.curso_codigo LIMIT 1),
                   NULLIF(g.curso_nombre, ''),
                   ''
               ) AS curso_nombre,
               g.ensenanza,
               g.curso_id,
               g.clave_itaca,
               g.clave_xghc,
               g.aula_codigo,
               g.tutor_id,
               g.tutor_nombre,
               g.plantilla_json,
               g.seleccionado,
               g.origen,
               g.fecha_actualizacion
        FROM prep_grupos_trabajo g
    """
    if solo_seleccionados:
        query += " WHERE g.seleccionado = 1"
    query += " ORDER BY g.codigo ASC;"
    
    rows = conn.execute(query).fetchall()
    conn.close()
    
    res = []
    for r in rows:
        d = dict(r)
        d["plantilla"] = json.loads(d["plantilla_json"]) if d.get("plantilla_json") else {}
        res.append(d)
    return res


def actualizar_grupo_trabajo(
    codigo: str,
    nuevo_codigo: Optional[str] = None,
    nombre: Optional[str] = None,
    aula_codigo: Optional[str] = None,
    tutor_id: Optional[str] = None,
    tutor_nombre: Optional[str] = None,
    seleccionado: Optional[bool] = None
) -> bool:
    """
    Actualiza aula, tutor, estado de selección o nombre/código de un grupo específico.
    Si se modifica el código del grupo, comprueba que no colisione con otro existente.
    """
    conn = get_db()
    try:
        with conn:
            row = conn.execute("SELECT * FROM prep_grupos_trabajo WHERE codigo = ?", (codigo,)).fetchone()
            if not row:
                return False

            # Si se solicita renombrar el código del grupo
            if nuevo_codigo and nuevo_codigo.strip() and nuevo_codigo.strip() != codigo:
                nuevo_codigo = nuevo_codigo.strip()
                existente = conn.execute("SELECT codigo FROM prep_grupos_trabajo WHERE codigo = ?", (nuevo_codigo,)).fetchone()
                if existente:
                    raise ValueError(f"Ya existe un grupo con el código '{nuevo_codigo}'")

                nombre_final = nombre.strip() if nombre and nombre.strip() else nuevo_codigo
                conn.execute("""
                    UPDATE prep_grupos_trabajo
                    SET codigo = ?, nombre = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE codigo = ?;
                """, (nuevo_codigo, nombre_final, codigo))
                codigo = nuevo_codigo

            updates = []
            params = []
            if nombre is not None and (not nuevo_codigo or nuevo_codigo == codigo):
                updates.append("nombre = ?")
                params.append(nombre.strip())
            if aula_codigo is not None:
                updates.append("aula_codigo = ?")
                params.append(aula_codigo)
            if tutor_id is not None:
                updates.append("tutor_id = ?")
                params.append(tutor_id)
            if tutor_nombre is not None:
                updates.append("tutor_nombre = ?")
                params.append(tutor_nombre)
            if seleccionado is not None:
                updates.append("seleccionado = ?")
                params.append(1 if seleccionado else 0)

            if updates:
                updates.append("fecha_actualizacion = CURRENT_TIMESTAMP")
                params.append(codigo)
                conn.execute(f"UPDATE prep_grupos_trabajo SET {', '.join(updates)} WHERE codigo = ?", params)

        return True
    finally:
        conn.close()


def actualizar_plantilla_grupo(codigo: str, plantilla: Dict[str, str]) -> bool:
    """
    Actualiza la matriz de plantilla horaria de un grupo.
    """
    conn = get_db()
    plantilla_json = json.dumps(plantilla, ensure_ascii=False)
    with conn:
        cur = conn.execute("""
            UPDATE prep_grupos_trabajo 
            SET plantilla_json = ?, fecha_actualizacion = CURRENT_TIMESTAMP
            WHERE codigo = ?;
        """, (plantilla_json, codigo))
        updated = cur.rowcount > 0
    conn.close()
    return updated


def actualizar_clave_externa_itaca(codigo: str, clave_itaca: str, clave_xghc: str, curso_codigo: str = "", curso_nombre: str = "", ensenanza: str = "", curso_id: str = "") -> bool:
    """
    Actualiza la clave externa de ITACA (y datos de curso/enseñanza) de un grupo en prep_grupos_trabajo,
    garantizando que aula_codigo, tutor_id, tutor_nombre y plantilla_json permanezcan intactos.
    """
    conn = get_db()
    with conn:
        cur = conn.execute("""
            UPDATE prep_grupos_trabajo
            SET clave_itaca = ?,
                clave_xghc = COALESCE(NULLIF(?, ''), clave_xghc),
                curso_codigo = COALESCE(NULLIF(?, ''), curso_codigo),
                curso_nombre = COALESCE(NULLIF(?, ''), curso_nombre),
                ensenanza = COALESCE(NULLIF(?, ''), ensenanza),
                curso_id = COALESCE(NULLIF(?, ''), curso_id),
                origen = 'ambos',
                fecha_actualizacion = CURRENT_TIMESTAMP
            WHERE codigo = ?;
        """, (clave_itaca, clave_xghc, curso_codigo, curso_nombre, ensenanza, curso_id, codigo))
        updated = cur.rowcount > 0
    conn.close()
    return updated


def insertar_grupo_desde_itaca(g: Dict[str, Any]) -> bool:
    """
    Inserta un nuevo grupo proveniente de ITACA en prep_grupos_trabajo con plantilla vacía (100% disponible).
    """
    conn = get_db()
    with conn:
        conn.execute("""
            INSERT INTO prep_grupos_trabajo (
                codigo, nombre, curso_codigo, curso_nombre, ensenanza, curso_id,
                clave_itaca, clave_xghc, aula_codigo, tutor_id, tutor_nombre,
                plantilla_json, seleccionado, origen, fecha_actualizacion
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, '', '', '', '{}', 1, 'solo_itaca', CURRENT_TIMESTAMP)
            ON CONFLICT(codigo) DO UPDATE SET
                clave_itaca = excluded.clave_itaca,
                clave_xghc = COALESCE(NULLIF(excluded.clave_xghc, ''), prep_grupos_trabajo.clave_xghc),
                curso_codigo = excluded.curso_codigo,
                curso_nombre = excluded.curso_nombre,
                ensenanza = excluded.ensenanza,
                curso_id = excluded.curso_id,
                fecha_actualizacion = CURRENT_TIMESTAMP;
        """, (
            g["codigo"],
            g.get("nombre", g["codigo"]),
            g.get("curso_codigo", ""),
            g.get("curso_nombre", ""),
            g.get("ensenanza", ""),
            g.get("curso_id", ""),
            g.get("clave_itaca", ""),
            g.get("clave_xghc", g.get("clave_itaca", ""))
        ))
    conn.close()
    return True



def actualizar_departamento_trabajo(
    codigo: str,
    nuevo_codigo: Optional[str] = None,
    nombre: Optional[str] = None,
    nombre_completo: Optional[str] = None,
) -> bool:
    """Actualiza un departamento de trabajo y propaga el cambio de nombre a docentes y materias."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            actual = conn.execute("SELECT * FROM prep_departamentos_trabajo WHERE codigo = ?;", (codigo,)).fetchone()
            if not actual:
                return False

            nuevo_cod_val = (nuevo_codigo or nombre or "").strip() if (nuevo_codigo is not None or nombre is not None) else None
            if nuevo_cod_val is not None and nuevo_cod_val != codigo:
                if not nuevo_cod_val:
                    raise ValueError("El nombre del departamento no puede estar vacío.")
                existe = conn.execute("SELECT 1 FROM prep_departamentos_trabajo WHERE codigo = ?;", (nuevo_cod_val,)).fetchone()
                if existe:
                    raise ValueError(f"Ya existe un departamento con el nombre '{nuevo_cod_val}'.")
                nom_comp_val = (nombre_completo if nombre_completo is not None else actual["nombre_completo"] or nuevo_cod_val)
                if actual["nombre_completo"] == codigo and nombre_completo is None:
                    nom_comp_val = nuevo_cod_val
                conn.execute("""
                    UPDATE prep_departamentos_trabajo
                    SET codigo = ?, nombre = ?, nombre_completo = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE codigo = ?;
                """, (nuevo_cod_val, nuevo_cod_val, nom_comp_val, codigo))
                # Propagación en cascada a docentes y materias
                conn.execute("""
                    UPDATE prep_docentes_trabajo
                    SET departamento = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE departamento = ?;
                """, (nuevo_cod_val, codigo))
                conn.execute("""
                    UPDATE prep_materias_trabajo
                    SET departamento = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE departamento = ?;
                """, (nuevo_cod_val, codigo))
            elif nombre_completo is not None:
                conn.execute("""
                    UPDATE prep_departamentos_trabajo
                    SET nombre_completo = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE codigo = ?;
                """, (nombre_completo, codigo))
        return True
    finally:
        conn.close()


def eliminar_departamento_trabajo(codigo: str) -> bool:
    """Elimina un departamento de prep_departamentos_trabajo."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            cur = conn.execute("DELETE FROM prep_departamentos_trabajo WHERE codigo = ?;", (codigo,))
            return cur.rowcount > 0
    finally:
        conn.close()




# -----------------------------------------------------------------------------
# Funciones CRUD para prep_sesiones_trabajo
# -----------------------------------------------------------------------------

def limpiar_sesiones_trabajo():
    """
    Elimina todos los registros de la tabla de trabajo prep_sesiones_trabajo
    al recargar un fichero .xghc, sin alterar las fuentes en prep_fuentes.
    """
    conn = get_db()
    with conn:
        conn.execute("DELETE FROM prep_sesiones_trabajo;")
    conn.close()


def guardar_sesiones_trabajo(sesiones: List[Dict[str, Any]], sobrescribir: bool = True):
    """
    Inserta o actualiza en bloque las sesiones/tramos de trabajo.
    """
    if not sesiones:
        return

    conn = get_db()
    with conn:
        for s in sesiones:
            codigo = s["codigo"]
            dia_semana = s.get("dia_semana", "L")
            dia_num = int(s.get("dia_num", 0))
            sesion_orden = int(s.get("sesion_orden", 0))
            hora_desde = s.get("hora_desde", "")
            hora_hasta = s.get("hora_hasta", "")
            tipo = s.get("tipo", "lectivo")
            submarco = s.get("submarco", "A")
            indice_xghc = int(s.get("indice_xghc", 0))
            clave_itaca = s.get("clave_itaca", "")
            clave_xghc = s.get("clave_xghc", "")
            seleccionado = 1 if s.get("seleccionado", True) else 0
            origen = s.get("origen", "xghc")

            if sobrescribir:
                conn.execute("""
                    INSERT INTO prep_sesiones_trabajo (
                        codigo, dia_semana, dia_num, sesion_orden,
                        hora_desde, hora_hasta, tipo, submarco, indice_xghc,
                        clave_itaca, clave_xghc, seleccionado, origen, fecha_actualizacion
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                    ON CONFLICT(codigo) DO UPDATE SET
                        dia_semana = excluded.dia_semana,
                        dia_num = excluded.dia_num,
                        sesion_orden = excluded.sesion_orden,
                        hora_desde = excluded.hora_desde,
                        hora_hasta = excluded.hora_hasta,
                        tipo = excluded.tipo,
                        submarco = excluded.submarco,
                        indice_xghc = excluded.indice_xghc,
                        clave_itaca = CASE WHEN excluded.clave_itaca != '' THEN excluded.clave_itaca ELSE prep_sesiones_trabajo.clave_itaca END,
                        clave_xghc = CASE WHEN excluded.clave_xghc != '' THEN excluded.clave_xghc ELSE prep_sesiones_trabajo.clave_xghc END,
                        seleccionado = excluded.seleccionado,
                        origen = excluded.origen,
                        fecha_actualizacion = CURRENT_TIMESTAMP;
                """, (
                    codigo, dia_semana, dia_num, sesion_orden,
                    hora_desde, hora_hasta, tipo, submarco, indice_xghc,
                    clave_itaca, clave_xghc, seleccionado, origen
                ))
            else:
                conn.execute("""
                    INSERT OR IGNORE INTO prep_sesiones_trabajo (
                        codigo, dia_semana, dia_num, sesion_orden,
                        hora_desde, hora_hasta, tipo, submarco, indice_xghc,
                        clave_itaca, clave_xghc, seleccionado, origen, fecha_actualizacion
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP);
                """, (
                    codigo, dia_semana, dia_num, sesion_orden,
                    hora_desde, hora_hasta, tipo, submarco, indice_xghc,
                    clave_itaca, clave_xghc, seleccionado, origen
                ))
    conn.close()


def listar_sesiones_trabajo(solo_seleccionados: bool = False) -> List[Dict[str, Any]]:
    """
    Retorna la lista de sesiones de trabajo ordenadas por dia_num y sesion_orden/indice_xghc.
    """
    conn = get_db()
    query = "SELECT * FROM prep_sesiones_trabajo"
    if solo_seleccionados:
        query += " WHERE seleccionado = 1"
    query += " ORDER BY dia_num ASC, indice_xghc ASC, sesion_orden ASC"
    cursor = conn.execute(query)
    rows = cursor.fetchall()
    conn.close()

    resultado = []
    for r in rows:
        resultado.append({
            "codigo": r["codigo"],
            "dia": r["dia_semana"],
            "dia_semana": r["dia_semana"],
            "dia_num": r["dia_num"],
            "sesion_orden": r["sesion_orden"],
            "hora_desde": r["hora_desde"],
            "hora_hasta": r["hora_hasta"],
            "tipo": r["tipo"],
            "submarco": r["submarco"],
            "indice_xghc": r["indice_xghc"],
            "clave_itaca": r["clave_itaca"] or "",
            "clave_xghc": r["clave_xghc"] or "",
            "seleccionado": bool(r["seleccionado"]),
            "origen": r["origen"],
            "fecha_actualizacion": r["fecha_actualizacion"]
        })
    return resultado


def actualizar_sesion_trabajo(
    codigo: str,
    nuevo_codigo: Optional[str] = None,
    hora_desde: Optional[str] = None,
    hora_hasta: Optional[str] = None,
    tipo: Optional[str] = None,
    clave_itaca: Optional[str] = None,
    clave_xghc: Optional[str] = None,
    seleccionado: Optional[bool] = None,
    origen: Optional[str] = None
) -> bool:
    """
    Actualiza campos específicos de una sesión de trabajo.
    """
    conn = get_db()
    try:
        with conn:
            cursor = conn.execute("SELECT * FROM prep_sesiones_trabajo WHERE codigo = ?", (codigo,))
            actual = cursor.fetchone()
            if not actual:
                return False

            if nuevo_codigo and nuevo_codigo != codigo:
                cursor_dup = conn.execute("SELECT 1 FROM prep_sesiones_trabajo WHERE codigo = ?", (nuevo_codigo,))
                if cursor_dup.fetchone():
                    raise ValueError(f"Ya existe una sesión con el código '{nuevo_codigo}'.")
                codigo_a_actualizar = nuevo_codigo
            else:
                codigo_a_actualizar = codigo

            updates = ["codigo = ?"]
            params = [codigo_a_actualizar]

            if hora_desde is not None:
                updates.append("hora_desde = ?")
                params.append(hora_desde)
            if hora_hasta is not None:
                updates.append("hora_hasta = ?")
                params.append(hora_hasta)
            if tipo is not None:
                updates.append("tipo = ?")
                params.append(tipo)
            if clave_itaca is not None:
                updates.append("clave_itaca = ?")
                params.append(clave_itaca)
            if clave_xghc is not None:
                updates.append("clave_xghc = ?")
                params.append(clave_xghc)
            if seleccionado is not None:
                updates.append("seleccionado = ?")
                params.append(1 if seleccionado else 0)
            if origen is not None:
                updates.append("origen = ?")
                params.append(origen)

            updates.append("fecha_actualizacion = CURRENT_TIMESTAMP")
            params.append(codigo)

            sql = f"UPDATE prep_sesiones_trabajo SET {', '.join(updates)} WHERE codigo = ?"
            conn.execute(sql, params)
            return True
    finally:
        conn.close()


def insertar_sesion_desde_itaca(s: Dict[str, Any]) -> bool:
    """
    Inserta una nueva sesión proveniente de ITACA en prep_sesiones_trabajo.
    """
    conn = get_db()
    dia_map = {0: "L", 1: "M", 2: "X", 3: "J", 4: "V"}
    dia_semana = s.get("dia_letra") or dia_map.get(s.get("dia_semana", 0), "L")
    dia_num = int(s.get("dia_semana", 0)) if str(s.get("dia_semana", "")).isdigit() else 0
    sesion_orden = int(s.get("sesion_orden", 1))
    codigo = f"{dia_semana}_{sesion_orden}"
    clave_itaca = s.get("clave_itaca", "")

    with conn:
        conn.execute("""
            INSERT INTO prep_sesiones_trabajo (
                codigo, dia_semana, dia_num, sesion_orden,
                hora_desde, hora_hasta, tipo, submarco, indice_xghc,
                clave_itaca, clave_xghc, seleccionado, origen, fecha_actualizacion
            ) VALUES (?, ?, ?, ?, ?, ?, ?, 'A', ?, ?, ?, 1, 'ambos', CURRENT_TIMESTAMP)
            ON CONFLICT(codigo) DO UPDATE SET
                clave_itaca = excluded.clave_itaca,
                clave_xghc = excluded.clave_xghc,
                hora_desde = excluded.hora_desde,
                hora_hasta = excluded.hora_hasta,
                origen = excluded.origen,
                fecha_actualizacion = CURRENT_TIMESTAMP;
        """, (
            codigo,
            dia_semana,
            dia_num,
            sesion_orden,
            s.get("hora_desde", ""),
            s.get("hora_hasta", ""),
            "lectivo" if s.get("lectiva", True) else "recreo",
            sesion_orden - 1,
            clave_itaca,
            s.get("clave_xghc", clave_itaca)
        ))
    conn.close()
    return True



def actualizar_departamento_trabajo(
    codigo: str,
    nuevo_codigo: Optional[str] = None,
    nombre: Optional[str] = None,
    nombre_completo: Optional[str] = None,
) -> bool:
    """Actualiza un departamento de trabajo y propaga el cambio de nombre a docentes y materias."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            actual = conn.execute("SELECT * FROM prep_departamentos_trabajo WHERE codigo = ?;", (codigo,)).fetchone()
            if not actual:
                return False

            nuevo_cod_val = (nuevo_codigo or nombre or "").strip() if (nuevo_codigo is not None or nombre is not None) else None
            if nuevo_cod_val is not None and nuevo_cod_val != codigo:
                if not nuevo_cod_val:
                    raise ValueError("El nombre del departamento no puede estar vacío.")
                existe = conn.execute("SELECT 1 FROM prep_departamentos_trabajo WHERE codigo = ?;", (nuevo_cod_val,)).fetchone()
                if existe:
                    raise ValueError(f"Ya existe un departamento con el nombre '{nuevo_cod_val}'.")
                nom_comp_val = (nombre_completo if nombre_completo is not None else actual["nombre_completo"] or nuevo_cod_val)
                if actual["nombre_completo"] == codigo and nombre_completo is None:
                    nom_comp_val = nuevo_cod_val
                conn.execute("""
                    UPDATE prep_departamentos_trabajo
                    SET codigo = ?, nombre = ?, nombre_completo = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE codigo = ?;
                """, (nuevo_cod_val, nuevo_cod_val, nom_comp_val, codigo))
                # Propagación en cascada a docentes y materias
                conn.execute("""
                    UPDATE prep_docentes_trabajo
                    SET departamento = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE departamento = ?;
                """, (nuevo_cod_val, codigo))
                conn.execute("""
                    UPDATE prep_materias_trabajo
                    SET departamento = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE departamento = ?;
                """, (nuevo_cod_val, codigo))
            elif nombre_completo is not None:
                conn.execute("""
                    UPDATE prep_departamentos_trabajo
                    SET nombre_completo = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE codigo = ?;
                """, (nombre_completo, codigo))
        return True
    finally:
        conn.close()


def eliminar_departamento_trabajo(codigo: str) -> bool:
    """Elimina un departamento de prep_departamentos_trabajo."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            cur = conn.execute("DELETE FROM prep_departamentos_trabajo WHERE codigo = ?;", (codigo,))
            return cur.rowcount > 0
    finally:
        conn.close()




# -----------------------------------------------------------------------------
# Funciones CRUD para prep_cursos_trabajo
# -----------------------------------------------------------------------------

def guardar_cursos_trabajo(cursos: List[Dict[str, Any]]):
    """
    Inserta o actualiza en bloque los cursos de trabajo.
    """
    init_db_preparacion()
    conn = get_db()
    with conn:
        for c in cursos:
            conn.execute("""
                INSERT INTO prep_cursos_trabajo (
                    codigo, codigo_itaca, nombre, nombre_completo,
                    ensenanza, ensenanza_id, jerarquia,
                    clave_itaca, clave_xghc, curso_id_itaca,
                    seleccionado, origen, fecha_actualizacion
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(codigo) DO UPDATE SET
                    codigo_itaca = excluded.codigo_itaca,
                    nombre = excluded.nombre,
                    nombre_completo = COALESCE(NULLIF(excluded.nombre_completo, ''), prep_cursos_trabajo.nombre_completo),
                    ensenanza = COALESCE(NULLIF(excluded.ensenanza, ''), prep_cursos_trabajo.ensenanza),
                    ensenanza_id = COALESCE(NULLIF(excluded.ensenanza_id, ''), prep_cursos_trabajo.ensenanza_id),
                    jerarquia = COALESCE(NULLIF(excluded.jerarquia, ''), prep_cursos_trabajo.jerarquia),
                    clave_itaca = excluded.clave_itaca,
                    clave_xghc = excluded.clave_xghc,
                    curso_id_itaca = COALESCE(NULLIF(excluded.curso_id_itaca, ''), prep_cursos_trabajo.curso_id_itaca),
                    seleccionado = excluded.seleccionado,
                    origen = excluded.origen,
                    fecha_actualizacion = CURRENT_TIMESTAMP;
            """, (
                c["codigo"],
                c.get("codigo_itaca", ""),
                c.get("nombre", c["codigo"]),
                c.get("nombre_completo", ""),
                c.get("ensenanza", ""),
                c.get("ensenanza_id", ""),
                c.get("jerarquia", ""),
                c.get("clave_itaca", ""),
                c.get("clave_xghc", ""),
                c.get("curso_id_itaca", ""),
                1 if c.get("seleccionado", True) else 0,
                c.get("origen", "ambos")
            ))
    conn.close()


def listar_cursos_trabajo(solo_seleccionados: bool = False) -> List[Dict[str, Any]]:
    """
    Devuelve la lista de cursos de trabajo registrados en la base de datos interna,
    incluyendo la lista de grupos asociados.
    """
    init_db_preparacion()
    conn = get_db()
    query = """
        SELECT c.*,
               (SELECT GROUP_CONCAT(g.codigo, ',') 
                FROM prep_grupos_trabajo g 
                WHERE g.curso_id = c.codigo OR g.curso_codigo = c.codigo OR (c.curso_id_itaca != '' AND g.curso_id = c.curso_id_itaca)) as grupos_str
        FROM prep_cursos_trabajo c
    """
    if solo_seleccionados:
        query += " WHERE c.seleccionado = 1"
    query += " ORDER BY c.ensenanza ASC, c.nombre ASC;"
    rows = conn.execute(query).fetchall()
    conn.close()
    resultado = []
    for r in rows:
        d = dict(r)
        g_str = d.pop("grupos_str", None)
        d["grupos_asociados"] = [g.strip() for g in g_str.split(",") if g.strip()] if g_str else []
        resultado.append(d)
    return resultado


def obtener_curso_trabajo(codigo: str) -> Optional[Dict[str, Any]]:
    """
    Recupera un curso de trabajo por su código.
    """
    init_db_preparacion()
    conn = get_db()
    row = conn.execute("SELECT * FROM prep_cursos_trabajo WHERE codigo = ?", (codigo,)).fetchone()
    conn.close()
    return dict(row) if row else None


def actualizar_curso_trabajo(
    codigo: str,
    nuevo_codigo: Optional[str] = None,
    nombre: Optional[str] = None,
    seleccionado: Optional[bool] = None,
    clave_itaca: Optional[str] = None,
    clave_xghc: Optional[str] = None,
    curso_id_itaca: Optional[str] = None
) -> bool:
    """
    Actualiza datos de un curso de trabajo (permite cambiar nombre o código con validación de colisión).
    """
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            if nuevo_codigo and nuevo_codigo != codigo:
                existente = conn.execute("SELECT 1 FROM prep_cursos_trabajo WHERE codigo = ?", (nuevo_codigo,)).fetchone()
                if existente:
                    raise ValueError(f"Ya existe un curso con el código '{nuevo_codigo}'.")
                codigo_a_actualizar = nuevo_codigo
            else:
                codigo_a_actualizar = codigo

            updates = ["codigo = ?"]
            params = [codigo_a_actualizar]

            if nombre is not None:
                updates.append("nombre = ?")
                params.append(nombre)
            if clave_itaca is not None:
                updates.append("clave_itaca = ?")
                params.append(clave_itaca)
            if clave_xghc is not None:
                updates.append("clave_xghc = ?")
                params.append(clave_xghc)
            if curso_id_itaca is not None:
                updates.append("curso_id_itaca = ?")
                params.append(curso_id_itaca)
            if seleccionado is not None:
                updates.append("seleccionado = ?")
                params.append(1 if seleccionado else 0)

            updates.append("fecha_actualizacion = CURRENT_TIMESTAMP")
            params.append(codigo)

            sql = f"UPDATE prep_cursos_trabajo SET {', '.join(updates)} WHERE codigo = ?"
            conn.execute(sql, params)

            # Si cambió el código, actualizar también referencias en prep_grupos_trabajo
            if nuevo_codigo and nuevo_codigo != codigo:
                conn.execute("""
                    UPDATE prep_grupos_trabajo
                    SET curso_codigo = ?
                    WHERE curso_codigo = ?;
                """, (nuevo_codigo, codigo))
                conn.execute("""
                    UPDATE prep_grupos_trabajo
                    SET curso_id = ?
                    WHERE curso_id = ?;
                """, (nuevo_codigo, codigo))

            # Si cambió el nombre, sincronizar curso_nombre en prep_grupos_trabajo
            if nombre is not None:
                conn.execute("""
                    UPDATE prep_grupos_trabajo
                    SET curso_nombre = ?
                    WHERE curso_id = ? OR curso_codigo = ?;
                """, (nombre, codigo_a_actualizar, codigo_a_actualizar))

            # Si cambió la clave externa o el ID de curso, sincronizar curso_id en grupos
            nuevo_cid = curso_id_itaca
            if not nuevo_cid and clave_itaca:
                partes_c = [p for p in clave_itaca.split("#") if p]
                if len(partes_c) >= 3 and partes_c[2]:
                    nuevo_cid = partes_c[2]
            if nuevo_cid and nuevo_cid != codigo:
                conn.execute("""
                    UPDATE prep_grupos_trabajo
                    SET curso_id = ?,
                        curso_codigo = ?
                    WHERE curso_id = ? OR curso_codigo = ?;
                """, (nuevo_cid, nuevo_cid, codigo, codigo))

            return True
    finally:
        conn.close()


def actualizar_clave_externa_curso(codigo: str, clave_itaca: str, clave_xghc: str, curso_id_itaca: str = "") -> bool:
    """
    Actualiza la clave externa oficial de ITACA para un curso existente (Regla B).
    """
    init_db_preparacion()
    conn = get_db()
    with conn:
        cur = conn.execute("""
            UPDATE prep_cursos_trabajo
            SET clave_itaca = ?,
                clave_xghc = COALESCE(NULLIF(?, ''), clave_xghc),
                curso_id_itaca = COALESCE(NULLIF(?, ''), curso_id_itaca),
                origen = 'ambos',
                fecha_actualizacion = CURRENT_TIMESTAMP
            WHERE codigo = ?;
        """, (clave_itaca, clave_xghc, curso_id_itaca, codigo))
        updated = cur.rowcount > 0
    conn.close()
    return updated


def insertar_curso_desde_itaca(c: Dict[str, Any]) -> bool:
    """
    Inserta un nuevo curso proveniente de ITACA en prep_cursos_trabajo (Regla A).
    """
    init_db_preparacion()
    conn = get_db()
    with conn:
        conn.execute("""
            INSERT INTO prep_cursos_trabajo (
                codigo, codigo_itaca, nombre, nombre_completo,
                ensenanza, ensenanza_id, jerarquia,
                clave_itaca, clave_xghc, curso_id_itaca,
                seleccionado, origen, fecha_actualizacion
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, 'solo_itaca', CURRENT_TIMESTAMP)
            ON CONFLICT(codigo) DO UPDATE SET
                clave_itaca = excluded.clave_itaca,
                clave_xghc = COALESCE(NULLIF(excluded.clave_xghc, ''), prep_cursos_trabajo.clave_xghc),
                curso_id_itaca = excluded.curso_id_itaca,
                fecha_actualizacion = CURRENT_TIMESTAMP;
        """, (
            c["codigo"],
            c.get("codigo_itaca", c["codigo"]),
            c.get("nombre", c["codigo"]),
            c.get("nombre_completo", c.get("nombre", "")),
            c.get("ensenanza", ""),
            c.get("ensenanza_id", ""),
            c.get("jerarquia", ""),
            c.get("clave_itaca", ""),
            c.get("clave_xghc", c.get("clave_itaca", "")),
            c.get("curso_id_itaca", c.get("curso_id", ""))
        ))
    conn.close()
    return True



def actualizar_departamento_trabajo(
    codigo: str,
    nuevo_codigo: Optional[str] = None,
    nombre: Optional[str] = None,
    nombre_completo: Optional[str] = None,
) -> bool:
    """Actualiza un departamento de trabajo y propaga el cambio de nombre a docentes y materias."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            actual = conn.execute("SELECT * FROM prep_departamentos_trabajo WHERE codigo = ?;", (codigo,)).fetchone()
            if not actual:
                return False

            nuevo_cod_val = (nuevo_codigo or nombre or "").strip() if (nuevo_codigo is not None or nombre is not None) else None
            if nuevo_cod_val is not None and nuevo_cod_val != codigo:
                if not nuevo_cod_val:
                    raise ValueError("El nombre del departamento no puede estar vacío.")
                existe = conn.execute("SELECT 1 FROM prep_departamentos_trabajo WHERE codigo = ?;", (nuevo_cod_val,)).fetchone()
                if existe:
                    raise ValueError(f"Ya existe un departamento con el nombre '{nuevo_cod_val}'.")
                nom_comp_val = (nombre_completo if nombre_completo is not None else actual["nombre_completo"] or nuevo_cod_val)
                if actual["nombre_completo"] == codigo and nombre_completo is None:
                    nom_comp_val = nuevo_cod_val
                conn.execute("""
                    UPDATE prep_departamentos_trabajo
                    SET codigo = ?, nombre = ?, nombre_completo = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE codigo = ?;
                """, (nuevo_cod_val, nuevo_cod_val, nom_comp_val, codigo))
                # Propagación en cascada a docentes y materias
                conn.execute("""
                    UPDATE prep_docentes_trabajo
                    SET departamento = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE departamento = ?;
                """, (nuevo_cod_val, codigo))
                conn.execute("""
                    UPDATE prep_materias_trabajo
                    SET departamento = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE departamento = ?;
                """, (nuevo_cod_val, codigo))
            elif nombre_completo is not None:
                conn.execute("""
                    UPDATE prep_departamentos_trabajo
                    SET nombre_completo = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE codigo = ?;
                """, (nombre_completo, codigo))
        return True
    finally:
        conn.close()


def eliminar_departamento_trabajo(codigo: str) -> bool:
    """Elimina un departamento de prep_departamentos_trabajo."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            cur = conn.execute("DELETE FROM prep_departamentos_trabajo WHERE codigo = ?;", (codigo,))
            return cur.rowcount > 0
    finally:
        conn.close()




def sincronizar_curso_en_grupos(
    codigo_curso_antiguo: str,
    nuevo_curso_id: str,
    codigos_alternativos: Optional[List[str]] = None,
    nuevo_nombre_curso: Optional[str] = None
) -> int:
    """
    Actualiza la referencia de curso_id, curso_codigo (y opcionalmente curso_nombre)
    en prep_grupos_trabajo para los grupos cuyo curso_id o curso_codigo
    coincide con codigo_curso_antiguo o cualquiera de los codigos_alternativos.
    """
    init_db_preparacion()
    conn = get_db()
    with conn:
        targets = [codigo_curso_antiguo]
        if codigos_alternativos:
            for c_alt in codigos_alternativos:
                if c_alt and c_alt not in targets:
                    targets.append(c_alt)

        placeholders = ", ".join(["?"] * len(targets))
        if nuevo_nombre_curso:
            sql = f"""
                UPDATE prep_grupos_trabajo
                SET curso_id = ?,
                    curso_codigo = ?,
                    curso_nombre = ?,
                    fecha_actualizacion = CURRENT_TIMESTAMP
                WHERE curso_id IN ({placeholders}) OR curso_codigo IN ({placeholders});
            """
            params = [nuevo_curso_id, nuevo_curso_id, nuevo_nombre_curso] + targets + targets
        else:
            sql = f"""
                UPDATE prep_grupos_trabajo
                SET curso_id = ?,
                    curso_codigo = ?,
                    fecha_actualizacion = CURRENT_TIMESTAMP
                WHERE curso_id IN ({placeholders}) OR curso_codigo IN ({placeholders});
            """
            params = [nuevo_curso_id, nuevo_curso_id] + targets + targets

        cur = conn.execute(sql, params)
        count = cur.rowcount
    conn.close()
    return count


# ----------------------------------------------------------------------------
# CRUD para Ocupaciones / Tareas de Trabajo (prep_ocupaciones_trabajo)
# ----------------------------------------------------------------------------

def limpiar_ocupaciones_trabajo():
    """Elimina todos los registros de la tabla prep_ocupaciones_trabajo."""
    init_db_preparacion()
    conn = get_db()
    with conn:
        conn.execute("DELETE FROM prep_ocupaciones_trabajo;")
    conn.close()


def guardar_ocupaciones_trabajo(ocupaciones: List[Dict[str, Any]], sobrescribir: bool = False):
    """Inserta o actualiza una lista de ocupaciones de trabajo."""
    init_db_preparacion()
    conn = get_db()
    with conn:
        if sobrescribir:
            conn.execute("DELETE FROM prep_ocupaciones_trabajo;")
        for o in ocupaciones:
            plantilla_str = o.get("plantilla_json", "{}")
            if isinstance(plantilla_str, dict):
                plantilla_str = json.dumps(plantilla_str)
            conn.execute("""
                INSERT INTO prep_ocupaciones_trabajo (
                    codigo, nombre, nombre_completo,
                    ensenanza, ensenanza_id,
                    clave_itaca, clave_xghc, ocupacion_id_itaca,
                    plantilla_json, seleccionado, origen, fecha_actualizacion
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(codigo) DO UPDATE SET
                    nombre = excluded.nombre,
                    nombre_completo = excluded.nombre_completo,
                    ensenanza = COALESCE(NULLIF(excluded.ensenanza, ''), prep_ocupaciones_trabajo.ensenanza),
                    ensenanza_id = COALESCE(NULLIF(excluded.ensenanza_id, ''), prep_ocupaciones_trabajo.ensenanza_id),
                    clave_itaca = COALESCE(NULLIF(excluded.clave_itaca, ''), prep_ocupaciones_trabajo.clave_itaca),
                    clave_xghc = COALESCE(NULLIF(excluded.clave_xghc, ''), prep_ocupaciones_trabajo.clave_xghc),
                    ocupacion_id_itaca = COALESCE(NULLIF(excluded.ocupacion_id_itaca, ''), prep_ocupaciones_trabajo.ocupacion_id_itaca),
                    plantilla_json = COALESCE(NULLIF(excluded.plantilla_json, '{}'), prep_ocupaciones_trabajo.plantilla_json),
                    seleccionado = excluded.seleccionado,
                    origen = excluded.origen,
                    fecha_actualizacion = CURRENT_TIMESTAMP;
            """, (
                o["codigo"],
                o.get("nombre", o["codigo"]),
                o.get("nombre_completo", o.get("nombre", "")),
                o.get("ensenanza", ""),
                o.get("ensenanza_id", ""),
                o.get("clave_itaca", ""),
                o.get("clave_xghc", ""),
                o.get("ocupacion_id_itaca", ""),
                plantilla_str or "{}",
                1 if o.get("seleccionado", True) else 0,
                o.get("origen", "ambos")
            ))
    conn.close()


def listar_ocupaciones_trabajo(solo_seleccionados: bool = False) -> List[Dict[str, Any]]:
    """Devuelve la lista de ocupaciones de trabajo."""
    init_db_preparacion()
    conn = get_db()
    sql = "SELECT * FROM prep_ocupaciones_trabajo"
    params = []
    if solo_seleccionados:
        sql += " WHERE seleccionado = 1"
    sql += " ORDER BY nombre ASC, codigo ASC;"
    cur = conn.execute(sql, params)
    rows = cur.fetchall()
    conn.close()
    
    resultado = []
    for r in rows:
        d = dict(r)
        d["seleccionado"] = bool(d.get("seleccionado", 1))
        p_raw = d.get("plantilla_json")
        try:
            d["plantilla"] = json.loads(p_raw) if p_raw else {}
        except Exception:
            d["plantilla"] = {}
        resultado.append(d)
    return resultado


def actualizar_plantilla_ocupacion(codigo: str, plantilla: Dict[str, str]) -> bool:
    """Actualiza la matriz de plantilla horaria de una ocupación en prep_ocupaciones_trabajo."""
    init_db_preparacion()
    conn = get_db()
    plantilla_json = json.dumps(plantilla, ensure_ascii=False)
    with conn:
        cur = conn.execute("""
            UPDATE prep_ocupaciones_trabajo
            SET plantilla_json = ?, fecha_actualizacion = CURRENT_TIMESTAMP
            WHERE codigo = ?;
        """, (plantilla_json, codigo))
        updated = cur.rowcount > 0
    conn.close()
    return updated


def obtener_ocupacion_trabajo(codigo: str) -> Optional[Dict[str, Any]]:
    """Obtiene una ocupación específica por su código."""
    init_db_preparacion()
    conn = get_db()
    cur = conn.execute("SELECT * FROM prep_ocupaciones_trabajo WHERE codigo = ?;", (codigo,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    d = dict(row)
    d["seleccionado"] = bool(d.get("seleccionado", 1))
    p_raw = d.get("plantilla_json")
    try:
        d["plantilla"] = json.loads(p_raw) if p_raw else {}
    except Exception:
        d["plantilla"] = {}
    return d


def actualizar_ocupacion_trabajo(codigo: str, **kwargs) -> bool:
    """Actualiza campos de una ocupación de trabajo."""
    init_db_preparacion()
    conn = get_db()
    sets = []
    params = []
    
    campos_permitidos = [
        "nombre", "nombre_completo", "ensenanza", "ensenanza_id",
        "clave_itaca", "clave_xghc", "ocupacion_id_itaca",
        "seleccionado", "origen", "plantilla_json"
    ]
    for k, v in kwargs.items():
        if k in campos_permitidos:
            sets.append(f"{k} = ?")
            if k == "seleccionado":
                params.append(1 if v else 0)
            elif k == "plantilla_json" and isinstance(v, dict):
                params.append(json.dumps(v))
            else:
                params.append(v)
                
    if not sets:
        conn.close()
        return False
        
    sets.append("fecha_actualizacion = CURRENT_TIMESTAMP")
    sql = f"UPDATE prep_ocupaciones_trabajo SET {', '.join(sets)} WHERE codigo = ?;"
    params.append(codigo)
    
    with conn:
        cur = conn.execute(sql, params)
        updated = cur.rowcount > 0
    conn.close()
    return updated


def actualizar_clave_externa_ocupacion(codigo: str, clave_itaca: str, clave_xghc: Optional[str] = None) -> bool:
    """Actualiza la clave externa oficial de una ocupación de trabajo."""
    init_db_preparacion()
    conn = get_db()
    with conn:
        if clave_xghc is not None:
            conn.execute("""
                UPDATE prep_ocupaciones_trabajo
                SET clave_itaca = ?,
                    clave_xghc = ?,
                    origen = 'ambos',
                    fecha_actualizacion = CURRENT_TIMESTAMP
                WHERE codigo = ?;
            """, (clave_itaca, clave_xghc, codigo))
        else:
            conn.execute("""
                UPDATE prep_ocupaciones_trabajo
                SET clave_itaca = ?,
                    fecha_actualizacion = CURRENT_TIMESTAMP
                WHERE codigo = ?;
            """, (clave_itaca, codigo))
    conn.close()
    return True



def actualizar_departamento_trabajo(
    codigo: str,
    nuevo_codigo: Optional[str] = None,
    nombre: Optional[str] = None,
    nombre_completo: Optional[str] = None,
) -> bool:
    """Actualiza un departamento de trabajo y propaga el cambio de nombre a docentes y materias."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            actual = conn.execute("SELECT * FROM prep_departamentos_trabajo WHERE codigo = ?;", (codigo,)).fetchone()
            if not actual:
                return False

            nuevo_cod_val = (nuevo_codigo or nombre or "").strip() if (nuevo_codigo is not None or nombre is not None) else None
            if nuevo_cod_val is not None and nuevo_cod_val != codigo:
                if not nuevo_cod_val:
                    raise ValueError("El nombre del departamento no puede estar vacío.")
                existe = conn.execute("SELECT 1 FROM prep_departamentos_trabajo WHERE codigo = ?;", (nuevo_cod_val,)).fetchone()
                if existe:
                    raise ValueError(f"Ya existe un departamento con el nombre '{nuevo_cod_val}'.")
                nom_comp_val = (nombre_completo if nombre_completo is not None else actual["nombre_completo"] or nuevo_cod_val)
                if actual["nombre_completo"] == codigo and nombre_completo is None:
                    nom_comp_val = nuevo_cod_val
                conn.execute("""
                    UPDATE prep_departamentos_trabajo
                    SET codigo = ?, nombre = ?, nombre_completo = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE codigo = ?;
                """, (nuevo_cod_val, nuevo_cod_val, nom_comp_val, codigo))
                # Propagación en cascada a docentes y materias
                conn.execute("""
                    UPDATE prep_docentes_trabajo
                    SET departamento = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE departamento = ?;
                """, (nuevo_cod_val, codigo))
                conn.execute("""
                    UPDATE prep_materias_trabajo
                    SET departamento = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE departamento = ?;
                """, (nuevo_cod_val, codigo))
            elif nombre_completo is not None:
                conn.execute("""
                    UPDATE prep_departamentos_trabajo
                    SET nombre_completo = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE codigo = ?;
                """, (nombre_completo, codigo))
        return True
    finally:
        conn.close()


def eliminar_departamento_trabajo(codigo: str) -> bool:
    """Elimina un departamento de prep_departamentos_trabajo."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            cur = conn.execute("DELETE FROM prep_departamentos_trabajo WHERE codigo = ?;", (codigo,))
            return cur.rowcount > 0
    finally:
        conn.close()




def insertar_ocupacion_desde_itaca(ocupacion: Dict[str, Any]) -> bool:
    """Inserta una ocupación directamente desde ITACA (Regla A)."""
    init_db_preparacion()
    conn = get_db()
    with conn:
        conn.execute("""
            INSERT INTO prep_ocupaciones_trabajo (
                codigo, nombre, nombre_completo,
                ensenanza, ensenanza_id,
                clave_itaca, clave_xghc, ocupacion_id_itaca,
                plantilla_json, seleccionado, origen, fecha_actualizacion
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, '{}', 1, 'ambos', CURRENT_TIMESTAMP)
            ON CONFLICT(codigo) DO UPDATE SET
                clave_itaca = excluded.clave_itaca,
                clave_xghc = COALESCE(NULLIF(excluded.clave_xghc, ''), prep_ocupaciones_trabajo.clave_xghc),
                ocupacion_id_itaca = excluded.ocupacion_id_itaca,
                fecha_actualizacion = CURRENT_TIMESTAMP;
        """, (
            ocupacion["codigo"],
            ocupacion.get("nombre", ocupacion["codigo"]),
            ocupacion.get("nombre_completo", ocupacion.get("nombre", "")),
            ocupacion.get("ensenanza", ""),
            ocupacion.get("ensenanza_id", ""),
            ocupacion.get("clave_itaca", ""),
            ocupacion.get("clave_xghc", ocupacion.get("clave_itaca", "")),
            ocupacion.get("ocupacion_id_itaca", ocupacion["codigo"])
        ))
    conn.close()
    return True



def actualizar_departamento_trabajo(
    codigo: str,
    nuevo_codigo: Optional[str] = None,
    nombre: Optional[str] = None,
    nombre_completo: Optional[str] = None,
) -> bool:
    """Actualiza un departamento de trabajo y propaga el cambio de nombre a docentes y materias."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            actual = conn.execute("SELECT * FROM prep_departamentos_trabajo WHERE codigo = ?;", (codigo,)).fetchone()
            if not actual:
                return False

            nuevo_cod_val = (nuevo_codigo or nombre or "").strip() if (nuevo_codigo is not None or nombre is not None) else None
            if nuevo_cod_val is not None and nuevo_cod_val != codigo:
                if not nuevo_cod_val:
                    raise ValueError("El nombre del departamento no puede estar vacío.")
                existe = conn.execute("SELECT 1 FROM prep_departamentos_trabajo WHERE codigo = ?;", (nuevo_cod_val,)).fetchone()
                if existe:
                    raise ValueError(f"Ya existe un departamento con el nombre '{nuevo_cod_val}'.")
                nom_comp_val = (nombre_completo if nombre_completo is not None else actual["nombre_completo"] or nuevo_cod_val)
                if actual["nombre_completo"] == codigo and nombre_completo is None:
                    nom_comp_val = nuevo_cod_val
                conn.execute("""
                    UPDATE prep_departamentos_trabajo
                    SET codigo = ?, nombre = ?, nombre_completo = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE codigo = ?;
                """, (nuevo_cod_val, nuevo_cod_val, nom_comp_val, codigo))
                # Propagación en cascada a docentes y materias
                conn.execute("""
                    UPDATE prep_docentes_trabajo
                    SET departamento = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE departamento = ?;
                """, (nuevo_cod_val, codigo))
                conn.execute("""
                    UPDATE prep_materias_trabajo
                    SET departamento = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE departamento = ?;
                """, (nuevo_cod_val, codigo))
            elif nombre_completo is not None:
                conn.execute("""
                    UPDATE prep_departamentos_trabajo
                    SET nombre_completo = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE codigo = ?;
                """, (nombre_completo, codigo))
        return True
    finally:
        conn.close()


def eliminar_departamento_trabajo(codigo: str) -> bool:
    """Elimina un departamento de prep_departamentos_trabajo."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            cur = conn.execute("DELETE FROM prep_departamentos_trabajo WHERE codigo = ?;", (codigo,))
            return cur.rowcount > 0
    finally:
        conn.close()




# ==============================================================================
# CRUD para Aulas de Trabajo (prep_aulas_trabajo)
# ==============================================================================

def limpiar_aulas_trabajo():
    """Elimina todos los registros de la tabla prep_aulas_trabajo."""
    init_db_preparacion()
    conn = get_db()
    with conn:
        conn.execute("DELETE FROM prep_aulas_trabajo;")
    conn.close()


def guardar_aulas_trabajo(aulas: List[Dict[str, Any]], sobrescribir: bool = False):
    """Inserta o actualiza una lista de aulas de trabajo."""
    init_db_preparacion()
    conn = get_db()
    with conn:
        if sobrescribir:
            conn.execute("DELETE FROM prep_aulas_trabajo;")
        for a in aulas:
            p_json = a.get("plantilla_json", {})
            if isinstance(p_json, dict):
                p_json = json.dumps(p_json)
            conn.execute("""
                INSERT INTO prep_aulas_trabajo (
                    codigo, nombre, abreviatura,
                    clave_itaca, clave_xghc, aula_id_itaca,
                    capacidad, observaciones, dedicada,
                    plantilla_json, seleccionado, origen, fecha_actualizacion
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(codigo) DO UPDATE SET
                    nombre = COALESCE(NULLIF(excluded.nombre, ''), prep_aulas_trabajo.nombre),
                    abreviatura = COALESCE(NULLIF(excluded.abreviatura, ''), prep_aulas_trabajo.abreviatura),
                    clave_itaca = COALESCE(NULLIF(excluded.clave_itaca, ''), prep_aulas_trabajo.clave_itaca),
                    clave_xghc = COALESCE(NULLIF(excluded.clave_xghc, ''), prep_aulas_trabajo.clave_xghc),
                    aula_id_itaca = COALESCE(NULLIF(excluded.aula_id_itaca, ''), prep_aulas_trabajo.aula_id_itaca),
                    capacidad = CASE WHEN excluded.capacidad > 0 THEN excluded.capacidad ELSE prep_aulas_trabajo.capacidad END,
                    observaciones = COALESCE(NULLIF(excluded.observaciones, ''), prep_aulas_trabajo.observaciones),
                    dedicada = excluded.dedicada,
                    plantilla_json = COALESCE(NULLIF(excluded.plantilla_json, '{}'), prep_aulas_trabajo.plantilla_json),
                    seleccionado = excluded.seleccionado,
                    origen = excluded.origen,
                    fecha_actualizacion = CURRENT_TIMESTAMP;
            """, (
                a["codigo"],
                a.get("nombre", a["codigo"]),
                a.get("abreviatura", a.get("nombre", a["codigo"])),
                a.get("clave_itaca", ""),
                a.get("clave_xghc", ""),
                a.get("aula_id_itaca", ""),
                int(a.get("capacidad", 0) or 0),
                a.get("observaciones", "") or "",
                1 if a.get("dedicada", True) else 0,
                p_json,
                1 if a.get("seleccionado", True) else 0,
                a.get("origen", "ambos")
            ))
    conn.close()


def listar_aulas_trabajo(solo_seleccionados: bool = False) -> List[Dict[str, Any]]:
    """Devuelve la lista de aulas de trabajo de prep_aulas_trabajo."""
    init_db_preparacion()
    conn = get_db()
    sql = "SELECT * FROM prep_aulas_trabajo"
    if solo_seleccionados:
        sql += " WHERE seleccionado = 1"
    sql += " ORDER BY codigo ASC;"
    cur = conn.execute(sql)
    rows = cur.fetchall()

    # Mapa de aula -> conjuntos de aulas a los que pertenece
    aula_conjuntos_map: Dict[str, List[str]] = {}
    try:
        c_rows = conn.execute("SELECT codigo, nombre, aulas_json FROM prep_conjuntos_aulas_trabajo ORDER BY codigo ASC;").fetchall()
        for cr in c_rows:
            c_nom = cr["nombre"] or cr["codigo"]
            try:
                aulas_c = json.loads(cr["aulas_json"] or "[]")
            except Exception:
                aulas_c = []
            for a_cod in aulas_c:
                if a_cod:
                    aula_conjuntos_map.setdefault(str(a_cod), []).append(c_nom)
    except Exception:
        pass

    res = []
    for r in rows:
        d = dict(r)
        d["seleccionado"] = bool(d.get("seleccionado", 1))
        d["dedicada"] = bool(d.get("dedicada", 1))
        conjs = aula_conjuntos_map.get(d["codigo"], [])
        d["conjuntos"] = conjs
        d["en_conjuntos"] = ", ".join(conjs)
        p_raw = d.get("plantilla_json")
        try:
            d["plantilla"] = json.loads(p_raw) if p_raw else {}
        except Exception:
            d["plantilla"] = {}
        res.append(d)
    conn.close()
    return res


def actualizar_plantilla_aula(codigo: str, plantilla: Dict[str, str]) -> bool:
    """Actualiza la matriz de plantilla horaria de un aula en prep_aulas_trabajo."""
    init_db_preparacion()
    conn = get_db()
    plantilla_json = json.dumps(plantilla, ensure_ascii=False)
    with conn:
        cur = conn.execute("""
            UPDATE prep_aulas_trabajo
            SET plantilla_json = ?, fecha_actualizacion = CURRENT_TIMESTAMP
            WHERE codigo = ?;
        """, (plantilla_json, codigo))
        updated = cur.rowcount > 0
    conn.close()
    return updated


def obtener_aula_trabajo(codigo: str) -> Optional[Dict[str, Any]]:
    """Devuelve un aula de trabajo por su código."""
    init_db_preparacion()
    conn = get_db()
    cur = conn.execute("SELECT * FROM prep_aulas_trabajo WHERE codigo = ?;", (codigo,))
    row = cur.fetchone()
    conn.close()
    if not row:
        return None
    d = dict(row)
    d["seleccionado"] = bool(d.get("seleccionado", 1))
    d["dedicada"] = bool(d.get("dedicada", 1))
    p_raw = d.get("plantilla_json")
    try:
        d["plantilla"] = json.loads(p_raw) if p_raw else {}
    except Exception:
        d["plantilla"] = {}
    return d


def actualizar_aula_trabajo(
    codigo: str,
    nuevo_codigo: Optional[str] = None,
    nombre: Optional[str] = None,
    abreviatura: Optional[str] = None,
    capacidad: Optional[int] = None,
    observaciones: Optional[str] = None,
    dedicada: Optional[bool] = None,
    seleccionado: Optional[bool] = None,
    clave_itaca: Optional[str] = None,
    clave_xghc: Optional[str] = None,
    aula_id_itaca: Optional[str] = None
) -> bool:
    """
    Actualiza campos de un aula de trabajo. Permite renombrar (nuevo_codigo),
    validando colisiones de clave primaria y propagando el cambio a los grupos que la referencian.
    """
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            row = conn.execute("SELECT * FROM prep_aulas_trabajo WHERE codigo = ?", (codigo,)).fetchone()
            if not row:
                return False

            if nuevo_codigo and nuevo_codigo.strip() and nuevo_codigo.strip() != codigo:
                nuevo_codigo = nuevo_codigo.strip()
                existente = conn.execute("SELECT codigo FROM prep_aulas_trabajo WHERE codigo = ?", (nuevo_codigo,)).fetchone()
                if existente:
                    raise ValueError(f"Ya existe un aula con el código '{nuevo_codigo}'")

                nombre_final = nombre.strip() if nombre and nombre.strip() else nuevo_codigo
                conn.execute("""
                    UPDATE prep_aulas_trabajo
                    SET codigo = ?, nombre = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE codigo = ?;
                """, (nuevo_codigo, nombre_final, codigo))

                # Propagación en cascada a los grupos que tenían asignada esta aula
                conn.execute("""
                    UPDATE prep_grupos_trabajo
                    SET aula_codigo = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE aula_codigo = ?;
                """, (nuevo_codigo, codigo))

                codigo = nuevo_codigo

            updates = []
            params = []
            if nombre is not None and (not nuevo_codigo or nuevo_codigo == codigo):
                updates.append("nombre = ?")
                params.append(nombre)
            if abreviatura is not None:
                updates.append("abreviatura = ?")
                params.append(abreviatura)
            if capacidad is not None:
                updates.append("capacidad = ?")
                params.append(int(capacidad))
            if observaciones is not None:
                updates.append("observaciones = ?")
                params.append(observaciones)
            if dedicada is not None:
                updates.append("dedicada = ?")
                params.append(1 if dedicada else 0)
            if seleccionado is not None:
                updates.append("seleccionado = ?")
                params.append(1 if seleccionado else 0)
            if clave_itaca is not None:
                updates.append("clave_itaca = ?")
                params.append(clave_itaca)
            if clave_xghc is not None:
                updates.append("clave_xghc = ?")
                params.append(clave_xghc)
            if aula_id_itaca is not None:
                updates.append("aula_id_itaca = ?")
                params.append(aula_id_itaca)

            if updates:
                updates.append("fecha_actualizacion = CURRENT_TIMESTAMP")
                sql = f"UPDATE prep_aulas_trabajo SET {', '.join(updates)} WHERE codigo = ?"
                params.append(codigo)
                conn.execute(sql, params)

        return True
    finally:
        conn.close()


def actualizar_clave_externa_aula(codigo: str, clave_itaca: str, clave_xghc: Optional[str] = None, aula_id_itaca: Optional[str] = None) -> bool:
    """Actualiza la clave externa ITACA y .xghc de un aula en prep_aulas_trabajo."""
    init_db_preparacion()
    conn = get_db()
    with conn:
        if clave_xghc is not None:
            conn.execute("""
                UPDATE prep_aulas_trabajo
                SET clave_itaca = ?,
                    clave_xghc = ?,
                    aula_id_itaca = COALESCE(NULLIF(?, ''), aula_id_itaca),
                    origen = 'ambos',
                    fecha_actualizacion = CURRENT_TIMESTAMP
                WHERE codigo = ?;
            """, (clave_itaca, clave_xghc, aula_id_itaca or "", codigo))
        else:
            conn.execute("""
                UPDATE prep_aulas_trabajo
                SET clave_itaca = ?,
                    aula_id_itaca = COALESCE(NULLIF(?, ''), aula_id_itaca),
                    origen = 'ambos',
                    fecha_actualizacion = CURRENT_TIMESTAMP
                WHERE codigo = ?;
            """, (clave_itaca, aula_id_itaca or "", codigo))
    conn.close()
    return True



def actualizar_departamento_trabajo(
    codigo: str,
    nuevo_codigo: Optional[str] = None,
    nombre: Optional[str] = None,
    nombre_completo: Optional[str] = None,
) -> bool:
    """Actualiza un departamento de trabajo y propaga el cambio de nombre a docentes y materias."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            actual = conn.execute("SELECT * FROM prep_departamentos_trabajo WHERE codigo = ?;", (codigo,)).fetchone()
            if not actual:
                return False

            nuevo_cod_val = (nuevo_codigo or nombre or "").strip() if (nuevo_codigo is not None or nombre is not None) else None
            if nuevo_cod_val is not None and nuevo_cod_val != codigo:
                if not nuevo_cod_val:
                    raise ValueError("El nombre del departamento no puede estar vacío.")
                existe = conn.execute("SELECT 1 FROM prep_departamentos_trabajo WHERE codigo = ?;", (nuevo_cod_val,)).fetchone()
                if existe:
                    raise ValueError(f"Ya existe un departamento con el nombre '{nuevo_cod_val}'.")
                nom_comp_val = (nombre_completo if nombre_completo is not None else actual["nombre_completo"] or nuevo_cod_val)
                if actual["nombre_completo"] == codigo and nombre_completo is None:
                    nom_comp_val = nuevo_cod_val
                conn.execute("""
                    UPDATE prep_departamentos_trabajo
                    SET codigo = ?, nombre = ?, nombre_completo = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE codigo = ?;
                """, (nuevo_cod_val, nuevo_cod_val, nom_comp_val, codigo))
                # Propagación en cascada a docentes y materias
                conn.execute("""
                    UPDATE prep_docentes_trabajo
                    SET departamento = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE departamento = ?;
                """, (nuevo_cod_val, codigo))
                conn.execute("""
                    UPDATE prep_materias_trabajo
                    SET departamento = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE departamento = ?;
                """, (nuevo_cod_val, codigo))
            elif nombre_completo is not None:
                conn.execute("""
                    UPDATE prep_departamentos_trabajo
                    SET nombre_completo = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE codigo = ?;
                """, (nombre_completo, codigo))
        return True
    finally:
        conn.close()


def eliminar_departamento_trabajo(codigo: str) -> bool:
    """Elimina un departamento de prep_departamentos_trabajo."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            cur = conn.execute("DELETE FROM prep_departamentos_trabajo WHERE codigo = ?;", (codigo,))
            return cur.rowcount > 0
    finally:
        conn.close()




def insertar_aula_desde_itaca(aula: Dict[str, Any]) -> bool:
    """Inserta un aula directamente desde ITACA (Regla A)."""
    init_db_preparacion()
    conn = get_db()
    with conn:
        conn.execute("""
            INSERT INTO prep_aulas_trabajo (
                codigo, nombre, abreviatura,
                clave_itaca, clave_xghc, aula_id_itaca,
                capacidad, observaciones, dedicada,
                plantilla_json, seleccionado, origen, fecha_actualizacion
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, '{}', 1, 'ambos', CURRENT_TIMESTAMP)
            ON CONFLICT(codigo) DO UPDATE SET
                clave_itaca = excluded.clave_itaca,
                clave_xghc = COALESCE(NULLIF(excluded.clave_xghc, ''), prep_aulas_trabajo.clave_xghc),
                aula_id_itaca = excluded.aula_id_itaca,
                capacidad = CASE WHEN excluded.capacidad > 0 THEN excluded.capacidad ELSE prep_aulas_trabajo.capacidad END,
                observaciones = COALESCE(NULLIF(excluded.observaciones, ''), prep_aulas_trabajo.observaciones),
                fecha_actualizacion = CURRENT_TIMESTAMP;
        """, (
            aula["codigo"],
            aula.get("nombre", aula["codigo"]),
            aula.get("abreviatura", aula.get("nombre", aula["codigo"])),
            aula.get("clave_itaca", ""),
            aula.get("clave_xghc", aula.get("clave_itaca", "")),
            aula.get("aula_id_itaca", aula.get("aula_id", "")),
            int(aula.get("capacidad", 0) or 0),
            aula.get("observaciones", "") or "",
            1 if aula.get("dedicada", True) else 0
        ))
    conn.close()
    return True



def actualizar_departamento_trabajo(
    codigo: str,
    nuevo_codigo: Optional[str] = None,
    nombre: Optional[str] = None,
    nombre_completo: Optional[str] = None,
) -> bool:
    """Actualiza un departamento de trabajo y propaga el cambio de nombre a docentes y materias."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            actual = conn.execute("SELECT * FROM prep_departamentos_trabajo WHERE codigo = ?;", (codigo,)).fetchone()
            if not actual:
                return False

            nuevo_cod_val = (nuevo_codigo or nombre or "").strip() if (nuevo_codigo is not None or nombre is not None) else None
            if nuevo_cod_val is not None and nuevo_cod_val != codigo:
                if not nuevo_cod_val:
                    raise ValueError("El nombre del departamento no puede estar vacío.")
                existe = conn.execute("SELECT 1 FROM prep_departamentos_trabajo WHERE codigo = ?;", (nuevo_cod_val,)).fetchone()
                if existe:
                    raise ValueError(f"Ya existe un departamento con el nombre '{nuevo_cod_val}'.")
                nom_comp_val = (nombre_completo if nombre_completo is not None else actual["nombre_completo"] or nuevo_cod_val)
                if actual["nombre_completo"] == codigo and nombre_completo is None:
                    nom_comp_val = nuevo_cod_val
                conn.execute("""
                    UPDATE prep_departamentos_trabajo
                    SET codigo = ?, nombre = ?, nombre_completo = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE codigo = ?;
                """, (nuevo_cod_val, nuevo_cod_val, nom_comp_val, codigo))
                # Propagación en cascada a docentes y materias
                conn.execute("""
                    UPDATE prep_docentes_trabajo
                    SET departamento = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE departamento = ?;
                """, (nuevo_cod_val, codigo))
                conn.execute("""
                    UPDATE prep_materias_trabajo
                    SET departamento = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE departamento = ?;
                """, (nuevo_cod_val, codigo))
            elif nombre_completo is not None:
                conn.execute("""
                    UPDATE prep_departamentos_trabajo
                    SET nombre_completo = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE codigo = ?;
                """, (nombre_completo, codigo))
        return True
    finally:
        conn.close()


def eliminar_departamento_trabajo(codigo: str) -> bool:
    """Elimina un departamento de prep_departamentos_trabajo."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            cur = conn.execute("DELETE FROM prep_departamentos_trabajo WHERE codigo = ?;", (codigo,))
            return cur.rowcount > 0
    finally:
        conn.close()




# =============================================================================
# OPERACIONES PARA MATERIAS DE TRABAJO (prep_materias_trabajo)
# =============================================================================

def guardar_materias_trabajo(materias: List[Dict[str, Any]]) -> int:
    """Inserta o reemplaza un lote de materias en prep_materias_trabajo."""
    if not materias:
        return 0
    init_db_preparacion()
    conn = get_db()
    with conn:
        for m in materias:
            cod = m["codigo"]
            nom = m.get("nombre") or cod
            abrev = m.get("abreviatura") or nom
            nom_comp = m.get("nombre_completo") or m.get("nombreCompleto") or nom
            dpto = m.get("departamento") or ""
            cid = m.get("curso_id") or ""
            c_cod = m.get("curso_codigo") or ""
            c_nom = m.get("curso_nombre") or ""
            ens = m.get("ensenanza") or ""
            cnt_id = m.get("contenido_id_itaca") or m.get("contenido_id") or ""
            c_itaca = m.get("clave_itaca") or ""
            c_xghc = m.get("clave_xghc") or m.get("claveDeExportacion") or ""
            sel = 1 if m.get("seleccionado", True) else 0
            origen = m.get("origen", "ambos")

            conn.execute("""
                INSERT INTO prep_materias_trabajo (
                    codigo, nombre, abreviatura, nombre_completo, departamento,
                    curso_id, curso_codigo, curso_nombre, ensenanza,
                    contenido_id_itaca, clave_itaca, clave_xghc,
                    seleccionado, origen, fecha_actualizacion
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(codigo) DO UPDATE SET
                    nombre = excluded.nombre,
                    abreviatura = excluded.abreviatura,
                    nombre_completo = excluded.nombre_completo,
                    departamento = COALESCE(NULLIF(excluded.departamento, ''), prep_materias_trabajo.departamento),
                    curso_id = COALESCE(NULLIF(excluded.curso_id, ''), prep_materias_trabajo.curso_id),
                    curso_codigo = COALESCE(NULLIF(excluded.curso_codigo, ''), prep_materias_trabajo.curso_codigo),
                    curso_nombre = COALESCE(NULLIF(excluded.curso_nombre, ''), prep_materias_trabajo.curso_nombre),
                    ensenanza = COALESCE(NULLIF(excluded.ensenanza, ''), prep_materias_trabajo.ensenanza),
                    contenido_id_itaca = COALESCE(NULLIF(excluded.contenido_id_itaca, ''), prep_materias_trabajo.contenido_id_itaca),
                    clave_itaca = COALESCE(NULLIF(excluded.clave_itaca, ''), prep_materias_trabajo.clave_itaca),
                    clave_xghc = COALESCE(NULLIF(excluded.clave_xghc, ''), prep_materias_trabajo.clave_xghc),
                    seleccionado = excluded.seleccionado,
                    origen = excluded.origen,
                    fecha_actualizacion = CURRENT_TIMESTAMP;
            """, (cod, nom, abrev, nom_comp, dpto, cid, c_cod, c_nom, ens, cnt_id, c_itaca, c_xghc, sel, origen))
    conn.close()
    return len(materias)


def limpiar_materias_trabajo() -> int:
    """Vacía la tabla prep_materias_trabajo al recargar un fichero .xghc."""
    init_db_preparacion()
    conn = get_db()
    with conn:
        cursor = conn.execute("DELETE FROM prep_materias_trabajo;")
        count = cursor.rowcount
    conn.close()
    return count


def listar_materias_trabajo(solo_seleccionados: bool = False) -> List[Dict[str, Any]]:
    """Devuelve la lista de materias de trabajo almacenadas en la base de datos interna."""
    init_db_preparacion()
    conn = get_db()
    conn.row_factory = sqlite3.Row
    query = "SELECT * FROM prep_materias_trabajo"
    params = ()
    if solo_seleccionados:
        query += " WHERE seleccionado = 1"
    query += " ORDER BY codigo ASC;"
    rows = conn.execute(query, params).fetchall()
    cursos_rows = conn.execute("SELECT codigo, curso_id_itaca, nombre, nombre_completo FROM prep_cursos_trabajo;").fetchall()
    conn.close()

    cursos_map = {}
    for c in cursos_rows:
        nom_c = c["nombre_completo"] or c["nombre"] or ""
        if c["codigo"]:
            cursos_map[str(c["codigo"])] = nom_c
        if c["curso_id_itaca"]:
            cursos_map[str(c["curso_id_itaca"])] = nom_c

    res = []
    for row in rows:
        d = dict(row)
        d["seleccionado"] = bool(d.get("seleccionado", 1))
        if not d.get("curso_nombre"):
            cid = str(d.get("curso_id") or "")
            if cid and cid in cursos_map:
                d["curso_nombre"] = cursos_map[cid]
        res.append(d)
    return res


def obtener_materia_trabajo(codigo: str) -> Optional[Dict[str, Any]]:
    """Devuelve los datos de una materia específica por su código."""
    init_db_preparacion()
    conn = get_db()
    conn.row_factory = sqlite3.Row
    row = conn.execute("SELECT * FROM prep_materias_trabajo WHERE codigo = ?", (codigo,)).fetchone()
    conn.close()
    if not row:
        return None
    d = dict(row)
    d["seleccionado"] = bool(d.get("seleccionado", 1))
    return d


def actualizar_materia_trabajo(
    codigo: str,
    nuevo_codigo: Optional[str] = None,
    nombre: Optional[str] = None,
    abreviatura: Optional[str] = None,
    nombre_completo: Optional[str] = None,
    departamento: Optional[str] = None,
    curso_id: Optional[str] = None,
    curso_codigo: Optional[str] = None,
    curso_nombre: Optional[str] = None,
    ensenanza: Optional[str] = None,
    seleccionado: Optional[bool] = None,
    clave_itaca: Optional[str] = None,
    clave_xghc: Optional[str] = None,
    contenido_id_itaca: Optional[str] = None
) -> bool:
    """
    Actualiza campos de una materia de trabajo. Permite renombrar (nuevo_codigo),
    validando colisiones de clave primaria.
    """
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            row = conn.execute("SELECT * FROM prep_materias_trabajo WHERE codigo = ?", (codigo,)).fetchone()
            if not row:
                return False

            if nuevo_codigo and nuevo_codigo.strip() and nuevo_codigo.strip() != codigo:
                nuevo_codigo = nuevo_codigo.strip()
                existente = conn.execute("SELECT codigo FROM prep_materias_trabajo WHERE codigo = ?", (nuevo_codigo,)).fetchone()
                if existente:
                    raise ValueError(f"Ya existe una materia con el código '{nuevo_codigo}'")

                conn.execute("""
                    UPDATE prep_materias_trabajo
                    SET codigo = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE codigo = ?;
                """, (nuevo_codigo, codigo))
                codigo = nuevo_codigo

            updates = []
            params = []
            if nombre is not None:
                updates.append("nombre = ?")
                params.append(nombre)
            if abreviatura is not None:
                updates.append("abreviatura = ?")
                params.append(abreviatura)
            if nombre_completo is not None:
                updates.append("nombre_completo = ?")
                params.append(nombre_completo)
            if departamento is not None:
                updates.append("departamento = ?")
                params.append(departamento)
            if curso_id is not None:
                updates.append("curso_id = ?")
                params.append(curso_id)
            if curso_codigo is not None:
                updates.append("curso_codigo = ?")
                params.append(curso_codigo)
            if curso_nombre is not None:
                updates.append("curso_nombre = ?")
                params.append(curso_nombre)
            if ensenanza is not None:
                updates.append("ensenanza = ?")
                params.append(ensenanza)
            if seleccionado is not None:
                updates.append("seleccionado = ?")
                params.append(1 if seleccionado else 0)
            if clave_itaca is not None:
                updates.append("clave_itaca = ?")
                params.append(clave_itaca)
            if clave_xghc is not None:
                updates.append("clave_xghc = ?")
                params.append(clave_xghc)
            if contenido_id_itaca is not None:
                updates.append("contenido_id_itaca = ?")
                params.append(contenido_id_itaca)

            if updates:
                updates.append("fecha_actualizacion = CURRENT_TIMESTAMP")
                sql = f"UPDATE prep_materias_trabajo SET {', '.join(updates)} WHERE codigo = ?"
                params.append(codigo)
                conn.execute(sql, params)

        return True
    finally:
        conn.close()


def actualizar_clave_externa_materia(codigo: str, clave_itaca: str, clave_xghc: Optional[str] = None, contenido_id_itaca: Optional[str] = None) -> bool:
    """Actualiza la clave externa ITACA y .xghc de una materia en prep_materias_trabajo."""
    init_db_preparacion()
    conn = get_db()
    with conn:
        if clave_xghc is not None:
            conn.execute("""
                UPDATE prep_materias_trabajo
                SET clave_itaca = ?,
                    clave_xghc = ?,
                    contenido_id_itaca = COALESCE(NULLIF(?, ''), contenido_id_itaca),
                    origen = 'ambos',
                    fecha_actualizacion = CURRENT_TIMESTAMP
                WHERE codigo = ?;
            """, (clave_itaca, clave_xghc, contenido_id_itaca or "", codigo))
        else:
            conn.execute("""
                UPDATE prep_materias_trabajo
                SET clave_itaca = ?,
                    contenido_id_itaca = COALESCE(NULLIF(?, ''), contenido_id_itaca),
                    origen = 'ambos',
                    fecha_actualizacion = CURRENT_TIMESTAMP
                WHERE codigo = ?;
            """, (clave_itaca, contenido_id_itaca or "", codigo))
    conn.close()
    return True



def actualizar_departamento_trabajo(
    codigo: str,
    nuevo_codigo: Optional[str] = None,
    nombre: Optional[str] = None,
    nombre_completo: Optional[str] = None,
) -> bool:
    """Actualiza un departamento de trabajo y propaga el cambio de nombre a docentes y materias."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            actual = conn.execute("SELECT * FROM prep_departamentos_trabajo WHERE codigo = ?;", (codigo,)).fetchone()
            if not actual:
                return False

            nuevo_cod_val = (nuevo_codigo or nombre or "").strip() if (nuevo_codigo is not None or nombre is not None) else None
            if nuevo_cod_val is not None and nuevo_cod_val != codigo:
                if not nuevo_cod_val:
                    raise ValueError("El nombre del departamento no puede estar vacío.")
                existe = conn.execute("SELECT 1 FROM prep_departamentos_trabajo WHERE codigo = ?;", (nuevo_cod_val,)).fetchone()
                if existe:
                    raise ValueError(f"Ya existe un departamento con el nombre '{nuevo_cod_val}'.")
                nom_comp_val = (nombre_completo if nombre_completo is not None else actual["nombre_completo"] or nuevo_cod_val)
                if actual["nombre_completo"] == codigo and nombre_completo is None:
                    nom_comp_val = nuevo_cod_val
                conn.execute("""
                    UPDATE prep_departamentos_trabajo
                    SET codigo = ?, nombre = ?, nombre_completo = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE codigo = ?;
                """, (nuevo_cod_val, nuevo_cod_val, nom_comp_val, codigo))
                # Propagación en cascada a docentes y materias
                conn.execute("""
                    UPDATE prep_docentes_trabajo
                    SET departamento = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE departamento = ?;
                """, (nuevo_cod_val, codigo))
                conn.execute("""
                    UPDATE prep_materias_trabajo
                    SET departamento = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE departamento = ?;
                """, (nuevo_cod_val, codigo))
            elif nombre_completo is not None:
                conn.execute("""
                    UPDATE prep_departamentos_trabajo
                    SET nombre_completo = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE codigo = ?;
                """, (nombre_completo, codigo))
        return True
    finally:
        conn.close()


def eliminar_departamento_trabajo(codigo: str) -> bool:
    """Elimina un departamento de prep_departamentos_trabajo."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            cur = conn.execute("DELETE FROM prep_departamentos_trabajo WHERE codigo = ?;", (codigo,))
            return cur.rowcount > 0
    finally:
        conn.close()




def insertar_materia_desde_itaca(materia: Dict[str, Any]) -> bool:
    """Inserta una materia directamente desde ITACA (Regla A)."""
    init_db_preparacion()
    conn = get_db()
    with conn:
        conn.execute("""
            INSERT INTO prep_materias_trabajo (
                codigo, nombre, abreviatura, nombre_completo, departamento,
                curso_id, curso_codigo, curso_nombre, ensenanza,
                contenido_id_itaca, clave_itaca, clave_xghc,
                seleccionado, origen, fecha_actualizacion
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, 'ambos', CURRENT_TIMESTAMP)
            ON CONFLICT(codigo) DO UPDATE SET
                clave_itaca = excluded.clave_itaca,
                clave_xghc = COALESCE(NULLIF(excluded.clave_xghc, ''), prep_materias_trabajo.clave_xghc),
                contenido_id_itaca = excluded.contenido_id_itaca,
                curso_id = COALESCE(NULLIF(excluded.curso_id, ''), prep_materias_trabajo.curso_id),
                curso_codigo = COALESCE(NULLIF(excluded.curso_codigo, ''), prep_materias_trabajo.curso_codigo),
                curso_nombre = COALESCE(NULLIF(excluded.curso_nombre, ''), prep_materias_trabajo.curso_nombre),
                fecha_actualizacion = CURRENT_TIMESTAMP;
        """, (
            materia["codigo"],
            materia.get("nombre", materia["codigo"]),
            materia.get("abreviatura", materia.get("nombre", materia["codigo"])),
            materia.get("nombre_completo", materia.get("nombre", materia["codigo"])),
            materia.get("departamento", "") or "",
            materia.get("curso_id", "") or "",
            materia.get("curso_codigo", "") or "",
            materia.get("curso_nombre", "") or "",
            materia.get("ensenanza", "") or "",
            materia.get("contenido_id_itaca", materia.get("contenido_id", "")) or "",
            materia.get("clave_itaca", "") or "",
            materia.get("clave_xghc", materia.get("clave_itaca", "")) or ""
        ))
    conn.close()
    return True



def actualizar_departamento_trabajo(
    codigo: str,
    nuevo_codigo: Optional[str] = None,
    nombre: Optional[str] = None,
    nombre_completo: Optional[str] = None,
) -> bool:
    """Actualiza un departamento de trabajo y propaga el cambio de nombre a docentes y materias."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            actual = conn.execute("SELECT * FROM prep_departamentos_trabajo WHERE codigo = ?;", (codigo,)).fetchone()
            if not actual:
                return False

            nuevo_cod_val = (nuevo_codigo or nombre or "").strip() if (nuevo_codigo is not None or nombre is not None) else None
            if nuevo_cod_val is not None and nuevo_cod_val != codigo:
                if not nuevo_cod_val:
                    raise ValueError("El nombre del departamento no puede estar vacío.")
                existe = conn.execute("SELECT 1 FROM prep_departamentos_trabajo WHERE codigo = ?;", (nuevo_cod_val,)).fetchone()
                if existe:
                    raise ValueError(f"Ya existe un departamento con el nombre '{nuevo_cod_val}'.")
                nom_comp_val = (nombre_completo if nombre_completo is not None else actual["nombre_completo"] or nuevo_cod_val)
                if actual["nombre_completo"] == codigo and nombre_completo is None:
                    nom_comp_val = nuevo_cod_val
                conn.execute("""
                    UPDATE prep_departamentos_trabajo
                    SET codigo = ?, nombre = ?, nombre_completo = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE codigo = ?;
                """, (nuevo_cod_val, nuevo_cod_val, nom_comp_val, codigo))
                # Propagación en cascada a docentes y materias
                conn.execute("""
                    UPDATE prep_docentes_trabajo
                    SET departamento = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE departamento = ?;
                """, (nuevo_cod_val, codigo))
                conn.execute("""
                    UPDATE prep_materias_trabajo
                    SET departamento = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE departamento = ?;
                """, (nuevo_cod_val, codigo))
            elif nombre_completo is not None:
                conn.execute("""
                    UPDATE prep_departamentos_trabajo
                    SET nombre_completo = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE codigo = ?;
                """, (nombre_completo, codigo))
        return True
    finally:
        conn.close()


def eliminar_departamento_trabajo(codigo: str) -> bool:
    """Elimina un departamento de prep_departamentos_trabajo."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            cur = conn.execute("DELETE FROM prep_departamentos_trabajo WHERE codigo = ?;", (codigo,))
            return cur.rowcount > 0
    finally:
        conn.close()




# ============================================================================
# OPERACIONES PARA DOCENTES DE TRABAJO (prep_docentes_trabajo)
# ============================================================================

def guardar_docentes_trabajo(docentes: List[Dict[str, Any]]) -> int:
    """Inserta o reemplaza un lote de docentes en prep_docentes_trabajo preservando configuraciones previas."""
    init_db_preparacion()
    conn = get_db()
    with conn:
        for d in docentes:
            conn.execute("""
                INSERT INTO prep_docentes_trabajo (
                    codigo, nombre, abreviatura, nombre_completo, departamento,
                    documento, docente_id_itaca, tipo_doc, tipo_docente, ensenanza, idiomas,
                    clave_itaca, clave_xghc, plantilla_json, seleccionado, origen, fecha_actualizacion
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(codigo) DO UPDATE SET
                    nombre = excluded.nombre,
                    abreviatura = excluded.abreviatura,
                    nombre_completo = excluded.nombre_completo,
                    departamento = COALESCE(NULLIF(excluded.departamento, ''), prep_docentes_trabajo.departamento),
                    documento = COALESCE(NULLIF(excluded.documento, ''), prep_docentes_trabajo.documento),
                    docente_id_itaca = COALESCE(NULLIF(excluded.docente_id_itaca, ''), prep_docentes_trabajo.docente_id_itaca),
                    tipo_doc = COALESCE(NULLIF(excluded.tipo_doc, ''), prep_docentes_trabajo.tipo_doc),
                    tipo_docente = COALESCE(NULLIF(excluded.tipo_docente, ''), prep_docentes_trabajo.tipo_docente),
                    ensenanza = COALESCE(NULLIF(excluded.ensenanza, ''), prep_docentes_trabajo.ensenanza),
                    idiomas = COALESCE(NULLIF(excluded.idiomas, ''), prep_docentes_trabajo.idiomas),
                    clave_itaca = COALESCE(NULLIF(excluded.clave_itaca, ''), prep_docentes_trabajo.clave_itaca),
                    clave_xghc = COALESCE(NULLIF(excluded.clave_xghc, ''), prep_docentes_trabajo.clave_xghc),
                    plantilla_json = COALESCE(NULLIF(excluded.plantilla_json, '{}'), prep_docentes_trabajo.plantilla_json),
                    fecha_actualizacion = CURRENT_TIMESTAMP;
            """, (
                d["codigo"],
                d.get("nombre", d["codigo"]),
                d.get("abreviatura", ""),
                d.get("nombre_completo", d.get("nombre", d["codigo"])),
                d.get("departamento", "") or "",
                d.get("documento", "") or "",
                d.get("docente_id_itaca", d.get("docente_id", "")) or "",
                d.get("tipo_doc", "N") or "N",
                d.get("tipo_docente", "D") or "D",
                d.get("ensenanza", "") or "",
                d.get("idiomas", "") or "",
                d.get("clave_itaca", "") or "",
                d.get("clave_xghc", "") or "",
                d.get("plantilla_json") if isinstance(d.get("plantilla_json"), str) else json.dumps(d.get("plantilla", {})),
                1 if d.get("seleccionado", True) else 0,
                d.get("origen", "xghc")
            ))
    conn.close()
    return len(docentes)


def limpiar_docentes_trabajo() -> int:
    """Vacía la tabla prep_docentes_trabajo al recargar un fichero .xghc."""
    init_db_preparacion()
    conn = get_db()
    with conn:
        cursor = conn.execute("DELETE FROM prep_docentes_trabajo;")
        eliminados = cursor.rowcount
    conn.close()
    return eliminados


def listar_docentes_trabajo(solo_seleccionados: bool = False) -> List[Dict[str, Any]]:
    """Devuelve la lista de docentes de trabajo."""
    init_db_preparacion()
    conn = get_db()
    query = "SELECT * FROM prep_docentes_trabajo"
    params = []
    if solo_seleccionados:
        query += " WHERE seleccionado = 1"
    query += " ORDER BY CASE WHEN nombre_completo != '' THEN nombre_completo ELSE codigo END ASC"
    rows = conn.execute(query, params).fetchall()
    grupos_tutores = conn.execute(
        "SELECT codigo, tutor_id FROM prep_grupos_trabajo WHERE tutor_id IS NOT NULL AND tutor_id != '';"
    ).fetchall()
    conn.close()

    tutorias_por_id = {}
    for g in grupos_tutores:
        tid = str(g["tutor_id"]).strip()
        if tid:
            tutorias_por_id.setdefault(tid, []).append(g["codigo"])

    docentes = []
    for r in rows:
        d = dict(r)
        try:
            d["plantilla"] = json.loads(d.get("plantilla_json") or "{}")
        except Exception:
            d["plantilla"] = {}
        claves_match = {
            str(d.get("codigo") or "").strip(),
            str(d.get("clave_xghc") or "").strip(),
            str(d.get("clave_itaca") or "").strip(),
            str(d.get("documento") or "").strip(),
            str(d.get("docente_id_itaca") or "").strip(),
        }
        claves_match.discard("")
        tut_set = []
        for k in claves_match:
            for g_cod in tutorias_por_id.get(k, []):
                if g_cod not in tut_set:
                    tut_set.append(g_cod)
        d["tutorias"] = ", ".join(sorted(tut_set))
        docentes.append(d)
    return docentes


def actualizar_plantilla_docente(codigo: str, plantilla: Dict[str, str]) -> bool:
    """Actualiza la matriz de plantilla horaria de un docente."""
    init_db_preparacion()
    conn = get_db()
    plantilla_json = json.dumps(plantilla, ensure_ascii=False)
    with conn:
        cur = conn.execute("""
            UPDATE prep_docentes_trabajo
            SET plantilla_json = ?, fecha_actualizacion = CURRENT_TIMESTAMP
            WHERE codigo = ?;
        """, (plantilla_json, codigo))
        updated = cur.rowcount > 0
    conn.close()
    return updated


def obtener_docente_trabajo(codigo: str) -> Optional[Dict[str, Any]]:
    """Obtiene un docente por su código."""
    init_db_preparacion()
    conn = get_db()
    row = conn.execute("SELECT * FROM prep_docentes_trabajo WHERE codigo = ?", (codigo,)).fetchone()
    conn.close()
    return dict(row) if row else None


def actualizar_docente_trabajo(codigo: str, datos: Dict[str, Any]) -> bool:
    """
    Actualiza los datos de un docente de trabajo.
    Si se cambia el código (identificador), valida colisión y propaga en cascada
    a prep_grupos_trabajo.tutor_id.
    """
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            row = conn.execute("SELECT * FROM prep_docentes_trabajo WHERE codigo = ?", (codigo,)).fetchone()
            if not row:
                return False

            nuevo_codigo = datos.get("nuevo_codigo")
            if nuevo_codigo and nuevo_codigo != codigo:
                existente = conn.execute("SELECT codigo FROM prep_docentes_trabajo WHERE codigo = ?", (nuevo_codigo,)).fetchone()
                if existente:
                    raise ValueError(f"Ya existe un docente con el código '{nuevo_codigo}'.")
                
                conn.execute("""
                    UPDATE prep_docentes_trabajo
                    SET codigo = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE codigo = ?;
                """, (nuevo_codigo, codigo))

                # Propagar en cascada a tutor_id en prep_grupos_trabajo
                conn.execute("""
                    UPDATE prep_grupos_trabajo
                    SET tutor_id = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE tutor_id = ?;
                """, (nuevo_codigo, codigo))

                codigo = nuevo_codigo

            updates = []
            params = []
            for campo in ["nombre", "abreviatura", "nombre_completo", "departamento", "documento",
                          "docente_id_itaca", "tipo_doc", "tipo_docente", "ensenanza", "idiomas",
                          "clave_itaca", "clave_xghc", "plantilla_json", "origen"]:
                if campo in datos:
                    val = datos[campo]
                    if campo == "plantilla_json" and isinstance(val, dict):
                        val = json.dumps(val)
                    updates.append(f"{campo} = ?")
                    params.append(val)

            if "seleccionado" in datos:
                updates.append("seleccionado = ?")
                params.append(1 if datos["seleccionado"] else 0)

            # Si se actualiza el nombre completo, actualizar tutor_nombre en grupos correspondientes
            if "nombre_completo" in datos or "nombre" in datos:
                nombre_mostrar = datos.get("nombre_completo") or datos.get("nombre")
                if nombre_mostrar:
                    conn.execute("""
                        UPDATE prep_grupos_trabajo
                        SET tutor_nombre = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                        WHERE tutor_id = ?;
                    """, (nombre_mostrar, codigo))

            if updates:
                updates.append("fecha_actualizacion = CURRENT_TIMESTAMP")
                params.append(codigo)
                sql = f"UPDATE prep_docentes_trabajo SET {', '.join(updates)} WHERE codigo = ?"
                conn.execute(sql, params)

        return True
    finally:
        conn.close()


def actualizar_clave_externa_docente(
    codigo: str,
    clave_itaca: str,
    clave_xghc: Optional[str] = None,
    docente_id_itaca: Optional[str] = None,
    documento: Optional[str] = None,
    tipo_doc: Optional[str] = None,
    tipo_docente: Optional[str] = None,
    ensenanza: Optional[str] = None,
    idiomas: Optional[str] = None
) -> bool:
    """Actualiza la clave externa ITACA y .xghc de un docente en prep_docentes_trabajo."""
    init_db_preparacion()
    conn = get_db()
    with conn:
        if clave_xghc is not None:
            conn.execute("""
                UPDATE prep_docentes_trabajo
                SET clave_itaca = ?,
                    clave_xghc = ?,
                    docente_id_itaca = COALESCE(?, docente_id_itaca),
                    documento = COALESCE(?, documento),
                    tipo_doc = COALESCE(?, tipo_doc),
                    tipo_docente = COALESCE(?, tipo_docente),
                    ensenanza = COALESCE(?, ensenanza),
                    idiomas = COALESCE(?, idiomas),
                    fecha_actualizacion = CURRENT_TIMESTAMP
                WHERE codigo = ?;
            """, (clave_itaca, clave_xghc, docente_id_itaca, documento, tipo_doc, tipo_docente, ensenanza, idiomas, codigo))
        else:
            conn.execute("""
                UPDATE prep_docentes_trabajo
                SET clave_itaca = ?,
                    docente_id_itaca = COALESCE(?, docente_id_itaca),
                    documento = COALESCE(?, documento),
                    tipo_doc = COALESCE(?, tipo_doc),
                    tipo_docente = COALESCE(?, tipo_docente),
                    ensenanza = COALESCE(?, ensenanza),
                    idiomas = COALESCE(?, idiomas),
                    fecha_actualizacion = CURRENT_TIMESTAMP
                WHERE codigo = ?;
            """, (clave_itaca, docente_id_itaca, documento, tipo_doc, tipo_docente, ensenanza, idiomas, codigo))
    conn.close()
    return True



def actualizar_departamento_trabajo(
    codigo: str,
    nuevo_codigo: Optional[str] = None,
    nombre: Optional[str] = None,
    nombre_completo: Optional[str] = None,
) -> bool:
    """Actualiza un departamento de trabajo y propaga el cambio de nombre a docentes y materias."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            actual = conn.execute("SELECT * FROM prep_departamentos_trabajo WHERE codigo = ?;", (codigo,)).fetchone()
            if not actual:
                return False

            nuevo_cod_val = (nuevo_codigo or nombre or "").strip() if (nuevo_codigo is not None or nombre is not None) else None
            if nuevo_cod_val is not None and nuevo_cod_val != codigo:
                if not nuevo_cod_val:
                    raise ValueError("El nombre del departamento no puede estar vacío.")
                existe = conn.execute("SELECT 1 FROM prep_departamentos_trabajo WHERE codigo = ?;", (nuevo_cod_val,)).fetchone()
                if existe:
                    raise ValueError(f"Ya existe un departamento con el nombre '{nuevo_cod_val}'.")
                nom_comp_val = (nombre_completo if nombre_completo is not None else actual["nombre_completo"] or nuevo_cod_val)
                if actual["nombre_completo"] == codigo and nombre_completo is None:
                    nom_comp_val = nuevo_cod_val
                conn.execute("""
                    UPDATE prep_departamentos_trabajo
                    SET codigo = ?, nombre = ?, nombre_completo = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE codigo = ?;
                """, (nuevo_cod_val, nuevo_cod_val, nom_comp_val, codigo))
                # Propagación en cascada a docentes y materias
                conn.execute("""
                    UPDATE prep_docentes_trabajo
                    SET departamento = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE departamento = ?;
                """, (nuevo_cod_val, codigo))
                conn.execute("""
                    UPDATE prep_materias_trabajo
                    SET departamento = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE departamento = ?;
                """, (nuevo_cod_val, codigo))
            elif nombre_completo is not None:
                conn.execute("""
                    UPDATE prep_departamentos_trabajo
                    SET nombre_completo = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE codigo = ?;
                """, (nombre_completo, codigo))
        return True
    finally:
        conn.close()


def eliminar_departamento_trabajo(codigo: str) -> bool:
    """Elimina un departamento de prep_departamentos_trabajo."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            cur = conn.execute("DELETE FROM prep_departamentos_trabajo WHERE codigo = ?;", (codigo,))
            return cur.rowcount > 0
    finally:
        conn.close()




def insertar_docente_desde_itaca(docente: Dict[str, Any]) -> bool:
    """Inserta un nuevo docente procedente de ITACA en prep_docentes_trabajo (Regla A)."""
    init_db_preparacion()
    conn = get_db()
    with conn:
        conn.execute("""
            INSERT INTO prep_docentes_trabajo (
                codigo, nombre, abreviatura, nombre_completo, departamento,
                documento, docente_id_itaca, tipo_doc, tipo_docente, ensenanza, idiomas,
                clave_itaca, clave_xghc, plantilla_json, seleccionado, origen, fecha_actualizacion
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, 'ambos', CURRENT_TIMESTAMP)
            ON CONFLICT(codigo) DO UPDATE SET
                clave_itaca = excluded.clave_itaca,
                clave_xghc = COALESCE(NULLIF(excluded.clave_xghc, ''), prep_docentes_trabajo.clave_xghc),
                docente_id_itaca = excluded.docente_id_itaca,
                documento = excluded.documento,
                tipo_doc = excluded.tipo_doc,
                tipo_docente = excluded.tipo_docente,
                ensenanza = excluded.ensenanza,
                idiomas = excluded.idiomas,
                fecha_actualizacion = CURRENT_TIMESTAMP;
        """, (
            docente["codigo"],
            docente.get("nombre", docente["codigo"]),
            docente.get("abreviatura", docente.get("nombre", docente["codigo"])),
            docente.get("nombre_completo", docente.get("nombre", docente["codigo"])),
            docente.get("departamento", "") or "",
            docente.get("documento", "") or "",
            docente.get("docente_id_itaca", docente.get("docente_id", "")) or "",
            docente.get("tipo_doc", "N") or "N",
            docente.get("tipo_docente", "D") or "D",
            docente.get("ensenanza", "") or "",
            docente.get("idiomas", "") or "",
            docente.get("clave_itaca", "") or "",
            docente.get("clave_xghc", docente.get("clave_itaca", "")) or "",
            "{}"
        ))
    conn.close()
    return True


# -----------------------------------------------------------------------------
# CRUD Departamentos de Trabajo
# -----------------------------------------------------------------------------

def limpiar_departamentos_trabajo():
    """Elimina todos los registros de prep_departamentos_trabajo."""
    init_db_preparacion()
    conn = get_db()
    with conn:
        conn.execute("DELETE FROM prep_departamentos_trabajo;")
    conn.close()


def guardar_departamentos_trabajo(departamentos: List[Dict[str, Any]]):
    """Guarda o actualiza departamentos en prep_departamentos_trabajo."""
    init_db_preparacion()
    conn = get_db()
    with conn:
        for d in departamentos:
            cod = d["codigo"]
            nom = d.get("nombre") or cod
            nom_comp = d.get("nombre_completo") or nom
            conn.execute("""
                INSERT INTO prep_departamentos_trabajo (
                    codigo, nombre, nombre_completo, seleccionado, origen, fecha_actualizacion
                ) VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(codigo) DO UPDATE SET
                    nombre = excluded.nombre,
                    nombre_completo = COALESCE(NULLIF(excluded.nombre_completo, ''), prep_departamentos_trabajo.nombre_completo),
                    seleccionado = excluded.seleccionado,
                    origen = excluded.origen,
                    fecha_actualizacion = CURRENT_TIMESTAMP;
            """, (
                cod,
                nom,
                nom_comp,
                1 if d.get("seleccionado", True) else 0,
                d.get("origen", "xghc"),
            ))
    conn.close()


def listar_departamentos_trabajo(solo_seleccionados: bool = False) -> List[Dict[str, Any]]:
    """Lista los departamentos guardados en prep_departamentos_trabajo ordenados alfabéticamente."""
    init_db_preparacion()
    conn = get_db()
    query = "SELECT * FROM prep_departamentos_trabajo"
    if solo_seleccionados:
        query += " WHERE seleccionado = 1"
    query += " ORDER BY nombre COLLATE NOCASE ASC;"
    rows = conn.execute(query).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def obtener_departamento_trabajo(codigo: str) -> Optional[Dict[str, Any]]:
    """Obtiene un departamento de trabajo por su código."""
    init_db_preparacion()
    conn = get_db()
    row = conn.execute("SELECT * FROM prep_departamentos_trabajo WHERE codigo = ?;", (codigo,)).fetchone()
    conn.close()
    return dict(row) if row else None


def crear_departamento_trabajo(nombre: str, nombre_completo: Optional[str] = None) -> Dict[str, Any]:
    """Crea un nuevo departamento en prep_departamentos_trabajo."""
    cod = (nombre or "").strip()
    if not cod:
        raise ValueError("El nombre del departamento no puede estar vacío.")
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            existe = conn.execute("SELECT 1 FROM prep_departamentos_trabajo WHERE codigo = ?;", (cod,)).fetchone()
            if existe:
                raise ValueError(f"Ya existe un departamento con el nombre '{cod}'.")
            nom_comp = (nombre_completo or cod).strip()
            conn.execute("""
                INSERT INTO prep_departamentos_trabajo (codigo, nombre, nombre_completo, seleccionado, origen, fecha_actualizacion)
                VALUES (?, ?, ?, 1, 'manual', CURRENT_TIMESTAMP);
            """, (cod, cod, nom_comp))
        row = conn.execute("SELECT * FROM prep_departamentos_trabajo WHERE codigo = ?;", (cod,)).fetchone()
        return dict(row)
    finally:
        conn.close()


def actualizar_departamento_trabajo(
    codigo: str,
    nuevo_codigo: Optional[str] = None,
    nombre: Optional[str] = None,
    nombre_completo: Optional[str] = None,
) -> bool:
    """Actualiza un departamento de trabajo y propaga el cambio de nombre a docentes y materias."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            actual = conn.execute("SELECT * FROM prep_departamentos_trabajo WHERE codigo = ?;", (codigo,)).fetchone()
            if not actual:
                return False

            nuevo_cod_val = (nuevo_codigo or nombre or "").strip() if (nuevo_codigo is not None or nombre is not None) else None
            if nuevo_cod_val is not None and nuevo_cod_val != codigo:
                if not nuevo_cod_val:
                    raise ValueError("El nombre del departamento no puede estar vacío.")
                existe = conn.execute("SELECT 1 FROM prep_departamentos_trabajo WHERE codigo = ?;", (nuevo_cod_val,)).fetchone()
                if existe:
                    raise ValueError(f"Ya existe un departamento con el nombre '{nuevo_cod_val}'.")
                nom_comp_val = (nombre_completo if nombre_completo is not None else actual["nombre_completo"] or nuevo_cod_val)
                if actual["nombre_completo"] == codigo and nombre_completo is None:
                    nom_comp_val = nuevo_cod_val
                conn.execute("""
                    UPDATE prep_departamentos_trabajo
                    SET codigo = ?, nombre = ?, nombre_completo = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE codigo = ?;
                """, (nuevo_cod_val, nuevo_cod_val, nom_comp_val, codigo))
                # Propagación en cascada a docentes y materias
                conn.execute("""
                    UPDATE prep_docentes_trabajo
                    SET departamento = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE departamento = ?;
                """, (nuevo_cod_val, codigo))
                conn.execute("""
                    UPDATE prep_materias_trabajo
                    SET departamento = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE departamento = ?;
                """, (nuevo_cod_val, codigo))
            elif nombre_completo is not None:
                conn.execute("""
                    UPDATE prep_departamentos_trabajo
                    SET nombre_completo = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE codigo = ?;
                """, (nombre_completo, codigo))
        return True
    finally:
        conn.close()


def eliminar_departamento_trabajo(codigo: str) -> bool:
    """Elimina un departamento de prep_departamentos_trabajo."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            cur = conn.execute("DELETE FROM prep_departamentos_trabajo WHERE codigo = ?;", (codigo,))
            return cur.rowcount > 0
    finally:
        conn.close()


def asignar_profesor_a_departamento(codigo_dpto: str, profesor_codigo: str) -> bool:
    """Asigna un docente a un departamento en prep_docentes_trabajo."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            dpto = conn.execute("SELECT 1 FROM prep_departamentos_trabajo WHERE codigo = ?;", (codigo_dpto,)).fetchone()
            if not dpto:
                raise ValueError(f"Departamento '{codigo_dpto}' no encontrado.")
            cur = conn.execute("""
                UPDATE prep_docentes_trabajo
                SET departamento = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                WHERE codigo = ?;
            """, (codigo_dpto, profesor_codigo))
            if cur.rowcount == 0:
                raise ValueError(f"Profesor '{profesor_codigo}' no encontrado.")
            return True
    finally:
        conn.close()


def quitar_profesor_de_departamento(codigo_dpto: str, profesor_codigo: str) -> bool:
    """Quita un docente de un departamento (deja su departamento vacío)."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            cur = conn.execute("""
                UPDATE prep_docentes_trabajo
                SET departamento = '', fecha_actualizacion = CURRENT_TIMESTAMP
                WHERE codigo = ? AND departamento = ?;
            """, (profesor_codigo, codigo_dpto))
            return cur.rowcount > 0
    finally:
        conn.close()


# =====================================================================
# CRUD para Servicios de Guardias (prep_guardias_trabajo)
# =====================================================================

def limpiar_guardias_trabajo():
    """Elimina todos los registros de prep_guardias_trabajo."""
    init_db_preparacion()
    conn = get_db()
    with conn:
        conn.execute("DELETE FROM prep_guardias_trabajo;")
    conn.close()


def guardar_guardias_trabajo(guardias: List[Dict[str, Any]]):
    """Inserta o actualiza servicios de guardias en prep_guardias_trabajo."""
    init_db_preparacion()
    conn = get_db()
    with conn:
        for g in guardias:
            codigo = g["codigo"]
            conn.execute("""
                INSERT INTO prep_guardias_trabajo (
                    codigo, nombre, submarco, tipo_tarea, en_recreos, lectiva,
                    cantidad_defecto, por_tramo_json, plantilla_json, integrantes_json,
                    seleccionado, origen, fecha_actualizacion
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(codigo) DO UPDATE SET
                    nombre = excluded.nombre,
                    submarco = excluded.submarco,
                    tipo_tarea = excluded.tipo_tarea,
                    en_recreos = excluded.en_recreos,
                    lectiva = excluded.lectiva,
                    cantidad_defecto = excluded.cantidad_defecto,
                    por_tramo_json = excluded.por_tramo_json,
                    plantilla_json = excluded.plantilla_json,
                    integrantes_json = excluded.integrantes_json,
                    seleccionado = excluded.seleccionado,
                    origen = excluded.origen,
                    fecha_actualizacion = CURRENT_TIMESTAMP;
            """, (
                codigo,
                g.get("nombre", codigo),
                g.get("submarco", "A"),
                g.get("tipo_tarea", "G"),
                1 if g.get("en_recreos") else 0,
                1 if g.get("lectiva") else 0,
                int(g.get("cantidad_defecto", 1) or 1),
                json.dumps(g.get("por_tramo") or {}, ensure_ascii=False),
                json.dumps(g.get("plantilla") or {}, ensure_ascii=False),
                json.dumps(g.get("integrantes") or [], ensure_ascii=False),
                1 if g.get("seleccionado", True) else 0,
                g.get("origen", "xghc"),
            ))
    conn.close()


def _parse_guardia_row(row: sqlite3.Row) -> Dict[str, Any]:
    d = dict(row)
    d["en_recreos"] = bool(d.get("en_recreos"))
    d["lectiva"] = bool(d.get("lectiva"))
    d["seleccionado"] = bool(d.get("seleccionado"))
    try:
        d["por_tramo"] = json.loads(d.get("por_tramo_json") or "{}")
    except (ValueError, TypeError):
        d["por_tramo"] = {}
    try:
        d["plantilla"] = json.loads(d.get("plantilla_json") or "{}")
    except (ValueError, TypeError):
        d["plantilla"] = {}
    try:
        d["integrantes"] = json.loads(d.get("integrantes_json") or "[]")
    except (ValueError, TypeError):
        d["integrantes"] = []
    return d


def listar_guardias_trabajo(solo_seleccionados: bool = False) -> List[Dict[str, Any]]:
    """Lista los servicios de guardias en prep_guardias_trabajo ordenados alfabéticamente."""
    init_db_preparacion()
    conn = get_db()
    query = "SELECT * FROM prep_guardias_trabajo"
    if solo_seleccionados:
        query += " WHERE seleccionado = 1"
    query += " ORDER BY LOWER(nombre) ASC;"
    rows = conn.execute(query).fetchall()
    conn.close()
    return [_parse_guardia_row(r) for r in rows]


def obtener_guardia_trabajo(codigo: str) -> Optional[Dict[str, Any]]:
    """Obtiene un servicio de guardia por su código."""
    init_db_preparacion()
    conn = get_db()
    row = conn.execute("SELECT * FROM prep_guardias_trabajo WHERE codigo = ?;", (codigo,)).fetchone()
    conn.close()
    return _parse_guardia_row(row) if row else None


def actualizar_guardia_integrantes(codigo: str, integrantes: List[Dict[str, Any]]) -> bool:
    """Actualiza la lista de integrantes de un servicio de guardia."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            cur = conn.execute("""
                UPDATE prep_guardias_trabajo
                SET integrantes_json = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                WHERE codigo = ?;
            """, (json.dumps(integrantes, ensure_ascii=False), codigo))
            return cur.rowcount > 0
    finally:
        conn.close()


def actualizar_plantilla_guardia(codigo: str, plantilla: Dict[str, str]) -> bool:
    """Actualiza la matriz de plantilla horaria de un servicio de guardia."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            cur = conn.execute("""
                UPDATE prep_guardias_trabajo
                SET plantilla_json = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                WHERE codigo = ?;
            """, (json.dumps(plantilla, ensure_ascii=False), codigo))
            return cur.rowcount > 0
    finally:
        conn.close()


# =====================================================================
# CRUD para Reuniones (prep_reuniones_trabajo)
# =====================================================================

def limpiar_reuniones_trabajo():
    """Elimina todos los registros de prep_reuniones_trabajo."""
    init_db_preparacion()
    conn = get_db()
    with conn:
        conn.execute("DELETE FROM prep_reuniones_trabajo;")
    conn.close()


def guardar_reuniones_trabajo(reuniones: List[Dict[str, Any]]):
    """Inserta o actualiza reuniones en prep_reuniones_trabajo."""
    init_db_preparacion()
    conn = get_db()
    with conn:
        for r in reuniones:
            codigo = r["codigo"]
            conn.execute("""
                INSERT INTO prep_reuniones_trabajo (
                    codigo, nombre, submarco, numero_reuniones, doble_duracion,
                    tipo_tarea, lectiva, plantilla_json, integrantes_json,
                    seleccionado, origen, fecha_actualizacion
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(codigo) DO UPDATE SET
                    nombre = excluded.nombre,
                    submarco = excluded.submarco,
                    numero_reuniones = excluded.numero_reuniones,
                    doble_duracion = excluded.doble_duracion,
                    tipo_tarea = excluded.tipo_tarea,
                    lectiva = excluded.lectiva,
                    plantilla_json = excluded.plantilla_json,
                    integrantes_json = excluded.integrantes_json,
                    seleccionado = excluded.seleccionado,
                    origen = excluded.origen,
                    fecha_actualizacion = CURRENT_TIMESTAMP;
            """, (
                codigo,
                r.get("nombre", codigo),
                r.get("submarco", "A"),
                int(r.get("numero_reuniones", 1) or 1),
                1 if r.get("doble_duracion") else 0,
                r.get("tipo_tarea", "") or "",
                1 if r.get("lectiva") else 0,
                json.dumps(r.get("plantilla") or {}, ensure_ascii=False),
                json.dumps(r.get("integrantes") or [], ensure_ascii=False),
                1 if r.get("seleccionado", True) else 0,
                r.get("origen", "xghc"),
            ))
    conn.close()


def _parse_reunion_row(row: sqlite3.Row) -> Dict[str, Any]:
    d = dict(row)
    d["doble_duracion"] = bool(d.get("doble_duracion"))
    d["lectiva"] = bool(d.get("lectiva"))
    d["seleccionado"] = bool(d.get("seleccionado"))
    try:
        d["plantilla"] = json.loads(d.get("plantilla_json") or "{}")
    except (ValueError, TypeError):
        d["plantilla"] = {}
    try:
        d["integrantes"] = json.loads(d.get("integrantes_json") or "[]")
    except (ValueError, TypeError):
        d["integrantes"] = []
    return d


def listar_reuniones_trabajo(solo_seleccionados: bool = False) -> List[Dict[str, Any]]:
    """Lista las reuniones en prep_reuniones_trabajo ordenadas alfabéticamente."""
    init_db_preparacion()
    conn = get_db()
    query = "SELECT * FROM prep_reuniones_trabajo"
    if solo_seleccionados:
        query += " WHERE seleccionado = 1"
    query += " ORDER BY LOWER(nombre) ASC;"
    rows = conn.execute(query).fetchall()
    conn.close()
    return [_parse_reunion_row(r) for r in rows]


def obtener_reunion_trabajo(codigo: str) -> Optional[Dict[str, Any]]:
    """Obtiene una reunión por su código."""
    init_db_preparacion()
    conn = get_db()
    row = conn.execute("SELECT * FROM prep_reuniones_trabajo WHERE codigo = ?;", (codigo,)).fetchone()
    conn.close()
    return _parse_reunion_row(row) if row else None


def crear_reunion_trabajo(
    nombre: str,
    numero_reuniones: int = 1,
    doble_duracion: bool = False,
    tipo_tarea: str = "",
    lectiva: bool = False,
) -> Dict[str, Any]:
    """Crea una nueva reunión manualmente en prep_reuniones_trabajo."""
    cod = (nombre or "").strip()
    if not cod:
        raise ValueError("El nombre de la reunión no puede estar vacío.")
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            existe = conn.execute("SELECT 1 FROM prep_reuniones_trabajo WHERE codigo = ?;", (cod,)).fetchone()
            if existe:
                raise ValueError(f"Ya existe una reunión con el nombre '{cod}'.")
            conn.execute("""
                INSERT INTO prep_reuniones_trabajo (
                    codigo, nombre, submarco, numero_reuniones, doble_duracion,
                    tipo_tarea, lectiva, plantilla_json, integrantes_json,
                    seleccionado, origen, fecha_actualizacion
                ) VALUES (?, ?, 'A', ?, ?, ?, ?, '{}', '[]', 1, 'manual', CURRENT_TIMESTAMP);
            """, (
                cod, cod, max(1, int(numero_reuniones or 1)),
                1 if doble_duracion else 0,
                (tipo_tarea or "").strip(),
                1 if lectiva else 0,
            ))
        row = conn.execute("SELECT * FROM prep_reuniones_trabajo WHERE codigo = ?;", (cod,)).fetchone()
        return _parse_reunion_row(row)
    finally:
        conn.close()


def actualizar_reunion_trabajo(
    codigo: str,
    numero_reuniones: Optional[int] = None,
    doble_duracion: Optional[bool] = None,
    tipo_tarea: Optional[str] = None,
    lectiva: Optional[bool] = None,
    integrantes: Optional[List[str]] = None,
) -> bool:
    """Actualiza propiedades o integrantes de una reunión."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            actual = conn.execute("SELECT * FROM prep_reuniones_trabajo WHERE codigo = ?;", (codigo,)).fetchone()
            if not actual:
                return False
            sets = []
            params = []
            if numero_reuniones is not None:
                sets.append("numero_reuniones = ?")
                params.append(max(1, int(numero_reuniones)))
            if doble_duracion is not None:
                sets.append("doble_duracion = ?")
                params.append(1 if doble_duracion else 0)
            if tipo_tarea is not None:
                sets.append("tipo_tarea = ?")
                params.append(str(tipo_tarea).strip())
            if lectiva is not None:
                sets.append("lectiva = ?")
                params.append(1 if lectiva else 0)
            if integrantes is not None:
                sets.append("integrantes_json = ?")
                params.append(json.dumps(integrantes, ensure_ascii=False))
            if not sets:
                return True
            sets.append("fecha_actualizacion = CURRENT_TIMESTAMP")
            params.append(codigo)
            conn.execute(f"UPDATE prep_reuniones_trabajo SET {', '.join(sets)} WHERE codigo = ?;", tuple(params))
        return True
    finally:
        conn.close()


def actualizar_plantilla_reunion(codigo: str, plantilla: Dict[str, str]) -> bool:
    """Actualiza la matriz de plantilla horaria de una reunión."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            cur = conn.execute("""
                UPDATE prep_reuniones_trabajo
                SET plantilla_json = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                WHERE codigo = ?;
            """, (json.dumps(plantilla, ensure_ascii=False), codigo))
            return cur.rowcount > 0
    finally:
        conn.close()


def eliminar_reunion_trabajo(codigo: str) -> bool:
    """Elimina una reunión de prep_reuniones_trabajo."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            cur = conn.execute("DELETE FROM prep_reuniones_trabajo WHERE codigo = ?;", (codigo,))
            return cur.rowcount > 0
    finally:
        conn.close()


# =====================================================================
# CRUD para Conjuntos de Aulas (prep_conjuntos_aulas_trabajo)
# =====================================================================

def limpiar_conjuntos_aulas_trabajo():
    """Elimina todos los registros de prep_conjuntos_aulas_trabajo."""
    init_db_preparacion()
    conn = get_db()
    with conn:
        conn.execute("DELETE FROM prep_conjuntos_aulas_trabajo;")
    conn.close()


def guardar_conjuntos_aulas_trabajo(conjuntos: List[Dict[str, Any]]):
    """Inserta o actualiza conjuntos de aulas en prep_conjuntos_aulas_trabajo."""
    init_db_preparacion()
    conn = get_db()
    with conn:
        for c in conjuntos:
            codigo = c["codigo"]
            conn.execute("""
                INSERT INTO prep_conjuntos_aulas_trabajo (
                    codigo, nombre, tipo_tag, sin_declarar, aulas_json,
                    seleccionado, origen, fecha_actualizacion
                ) VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(codigo) DO UPDATE SET
                    nombre = excluded.nombre,
                    tipo_tag = excluded.tipo_tag,
                    sin_declarar = excluded.sin_declarar,
                    aulas_json = excluded.aulas_json,
                    seleccionado = excluded.seleccionado,
                    origen = excluded.origen,
                    fecha_actualizacion = CURRENT_TIMESTAMP;
            """, (
                codigo,
                c.get("nombre", codigo),
                c.get("tipo_tag", "otroConjunto") or "otroConjunto",
                c.get("sin_declarar", "") or "",
                json.dumps(c.get("aulas") or [], ensure_ascii=False),
                1 if c.get("seleccionado", True) else 0,
                c.get("origen", "xghc"),
            ))
    conn.close()


def _parse_conjunto_aulas_row(row: sqlite3.Row) -> Dict[str, Any]:
    d = dict(row)
    d["seleccionado"] = bool(d.get("seleccionado"))
    try:
        d["aulas"] = json.loads(d.get("aulas_json") or "[]")
    except (ValueError, TypeError):
        d["aulas"] = []
    return d


def listar_conjuntos_aulas_trabajo(solo_seleccionados: bool = False) -> List[Dict[str, Any]]:
    """Lista los conjuntos de aulas en prep_conjuntos_aulas_trabajo (general primero, luego alfabético)."""
    init_db_preparacion()
    conn = get_db()
    query = "SELECT * FROM prep_conjuntos_aulas_trabajo"
    if solo_seleccionados:
        query += " WHERE seleccionado = 1"
    query += " ORDER BY CASE WHEN tipo_tag = 'general' THEN 0 ELSE 1 END, LOWER(nombre) ASC;"
    rows = conn.execute(query).fetchall()
    conn.close()
    return [_parse_conjunto_aulas_row(r) for r in rows]


def obtener_conjunto_aulas_trabajo(codigo: str) -> Optional[Dict[str, Any]]:
    """Obtiene un conjunto de aulas por su código."""
    init_db_preparacion()
    conn = get_db()
    row = conn.execute("SELECT * FROM prep_conjuntos_aulas_trabajo WHERE codigo = ?;", (codigo,)).fetchone()
    conn.close()
    return _parse_conjunto_aulas_row(row) if row else None


def crear_conjunto_aulas_trabajo(nombre: str) -> Dict[str, Any]:
    """Crea un nuevo conjunto de aulas (otroConjunto) manualmente."""
    cod = (nombre or "").strip()
    if not cod:
        raise ValueError("El nombre del conjunto de aulas no puede estar vacío.")
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            existe = conn.execute("SELECT 1 FROM prep_conjuntos_aulas_trabajo WHERE codigo = ?;", (cod,)).fetchone()
            if existe:
                raise ValueError(f"Ya existe un conjunto de aulas con el nombre '{cod}'.")
            conn.execute("""
                INSERT INTO prep_conjuntos_aulas_trabajo (
                    codigo, nombre, tipo_tag, sin_declarar, aulas_json,
                    seleccionado, origen, fecha_actualizacion
                ) VALUES (?, ?, 'otroConjunto', '', '[]', 1, 'manual', CURRENT_TIMESTAMP);
            """, (cod, cod))
        row = conn.execute("SELECT * FROM prep_conjuntos_aulas_trabajo WHERE codigo = ?;", (cod,)).fetchone()
        return _parse_conjunto_aulas_row(row)
    finally:
        conn.close()


def actualizar_conjunto_aulas_trabajo(
    codigo: str,
    nuevo_nombre: Optional[str] = None,
    aulas: Optional[List[str]] = None,
) -> bool:
    """Actualiza el nombre o la lista de aulas de un conjunto de aulas."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            actual = conn.execute("SELECT * FROM prep_conjuntos_aulas_trabajo WHERE codigo = ?;", (codigo,)).fetchone()
            if not actual:
                return False
            if nuevo_nombre is not None:
                nuevo_cod = nuevo_nombre.strip()
                if not nuevo_cod:
                    raise ValueError("El nombre del conjunto de aulas no puede estar vacío.")
                if nuevo_cod != codigo:
                    if actual["tipo_tag"] == "general":
                        raise ValueError("No se puede renombrar el conjunto 'general' del sistema.")
                    existe = conn.execute("SELECT 1 FROM prep_conjuntos_aulas_trabajo WHERE codigo = ?;", (nuevo_cod,)).fetchone()
                    if existe:
                        raise ValueError(f"Ya existe un conjunto de aulas con el nombre '{nuevo_cod}'.")
                    conn.execute("""
                        UPDATE prep_conjuntos_aulas_trabajo
                        SET codigo = ?, nombre = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                        WHERE codigo = ?;
                    """, (nuevo_cod, nuevo_cod, codigo))
                    codigo = nuevo_cod
            if aulas is not None:
                conn.execute("""
                    UPDATE prep_conjuntos_aulas_trabajo
                    SET aulas_json = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE codigo = ?;
                """, (json.dumps(aulas, ensure_ascii=False), codigo))
        return True
    finally:
        conn.close()


def eliminar_conjunto_aulas_trabajo(codigo: str) -> bool:
    """Elimina un conjunto de aulas (protege el conjunto 'general')."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            actual = conn.execute("SELECT tipo_tag FROM prep_conjuntos_aulas_trabajo WHERE codigo = ?;", (codigo,)).fetchone()
            if not actual:
                return False
            if actual["tipo_tag"] == "general":
                raise ValueError("No se puede eliminar el conjunto 'general' del sistema.")
            cur = conn.execute("DELETE FROM prep_conjuntos_aulas_trabajo WHERE codigo = ?;", (codigo,))
            return cur.rowcount > 0
    finally:
        conn.close()


# =====================================================================
# CRUD para Actividades Complementarias (prep_complementarias_trabajo)
# =====================================================================

def limpiar_complementarias_trabajo():
    """Elimina todos los registros de prep_complementarias_trabajo."""
    init_db_preparacion()
    conn = get_db()
    with conn:
        conn.execute("DELETE FROM prep_complementarias_trabajo;")
    conn.close()


def guardar_complementarias_trabajo(complementarias: List[Dict[str, Any]]):
    """Inserta en bloque las actividades complementarias en prep_complementarias_trabajo."""
    init_db_preparacion()
    conn = get_db()
    with conn:
        for c in complementarias:
            conn.execute("""
                INSERT INTO prep_complementarias_trabajo (
                    identificador, submarco, tarea, profesor, lectiva,
                    num_sesiones, max_diario, min_diario, discontinuos,
                    plantilla_json, seleccionado, origen, fecha_actualizacion
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP);
            """, (
                int(c.get("identificador", 0) or 0),
                c.get("submarco", "A") or "A",
                c["tarea"],
                c["profesor"],
                1 if c.get("lectiva") else 0,
                float(c.get("num_sesiones", 1.0) or 1.0),
                int(c.get("max_diario", 1) or 1),
                int(c.get("min_diario", 1) or 0),
                1 if c.get("discontinuos", True) else 0,
                json.dumps(c.get("plantilla") or {}, ensure_ascii=False),
                1 if c.get("seleccionado", True) else 0,
                c.get("origen", "xghc"),
            ))
    conn.close()


def _parse_complementaria_row(row: sqlite3.Row) -> Dict[str, Any]:
    d = dict(row)
    d["lectiva"] = bool(d.get("lectiva"))
    d["discontinuos"] = bool(d.get("discontinuos"))
    d["seleccionado"] = bool(d.get("seleccionado"))
    try:
        d["plantilla"] = json.loads(d.get("plantilla_json") or "{}")
    except (ValueError, TypeError):
        d["plantilla"] = {}
    return d


def listar_complementarias_trabajo(solo_seleccionados: bool = False) -> List[Dict[str, Any]]:
    """Lista las actividades complementarias ordenadas por identificador e id."""
    init_db_preparacion()
    conn = get_db()
    query = "SELECT * FROM prep_complementarias_trabajo"
    if solo_seleccionados:
        query += " WHERE seleccionado = 1"
    query += " ORDER BY identificador ASC, id ASC;"
    rows = conn.execute(query).fetchall()
    conn.close()
    return [_parse_complementaria_row(r) for r in rows]


def obtener_complementaria_trabajo(comp_id: int) -> Optional[Dict[str, Any]]:
    """Obtiene una actividad complementaria por su id."""
    init_db_preparacion()
    conn = get_db()
    row = conn.execute("SELECT * FROM prep_complementarias_trabajo WHERE id = ?;", (comp_id,)).fetchone()
    conn.close()
    return _parse_complementaria_row(row) if row else None


def crear_complementaria_trabajo(
    tarea: str,
    profesor: str,
    num_sesiones: float = 1.0,
    max_diario: int = 1,
    min_diario: int = 1,
    discontinuos: bool = True,
    lectiva: bool = False,
) -> Dict[str, Any]:
    """Crea una nueva asignación de ocupación a un profesor."""
    t_cod = (tarea or "").strip()
    p_cod = (profesor or "").strip()
    if not t_cod:
        raise ValueError("Debes seleccionar una ocupación.")
    if not p_cod:
        raise ValueError("Debes seleccionar un profesor.")
    ses = float(num_sesiones or 1.0)
    if ses < 1:
        raise ValueError("El número de periodos semanales debe ser al menos 1.")
    max_d = max(1, int(max_diario or 1))
    min_d = max(0, int(min_diario if min_diario is not None else 1))
    if min_d > max_d:
        min_d = max_d

    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            row_max = conn.execute("SELECT COALESCE(MAX(identificador), -1) AS m FROM prep_complementarias_trabajo;").fetchone()
            next_ident = (row_max["m"] if row_max else -1) + 1
            cur = conn.execute("""
                INSERT INTO prep_complementarias_trabajo (
                    identificador, submarco, tarea, profesor, lectiva,
                    num_sesiones, max_diario, min_diario, discontinuos,
                    plantilla_json, seleccionado, origen, fecha_actualizacion
                ) VALUES (?, 'A', ?, ?, ?, ?, ?, ?, ?, '{}', 1, 'manual', CURRENT_TIMESTAMP);
            """, (
                next_ident, t_cod, p_cod,
                1 if lectiva else 0,
                ses, max_d, min_d,
                1 if discontinuos else 0,
            ))
            new_id = cur.lastrowid
        row = conn.execute("SELECT * FROM prep_complementarias_trabajo WHERE id = ?;", (new_id,)).fetchone()
        return _parse_complementaria_row(row)
    finally:
        conn.close()


def actualizar_complementaria_trabajo(
    comp_id: int,
    num_sesiones: Optional[float] = None,
    max_diario: Optional[int] = None,
    min_diario: Optional[int] = None,
    discontinuos: Optional[bool] = None,
    lectiva: Optional[bool] = None,
) -> bool:
    """Actualiza los parámetros de una actividad complementaria."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            actual = conn.execute("SELECT * FROM prep_complementarias_trabajo WHERE id = ?;", (comp_id,)).fetchone()
            if not actual:
                return False
            sets = []
            params = []
            if num_sesiones is not None:
                ses = float(num_sesiones)
                if ses < 1:
                    raise ValueError("El número de periodos semanales debe ser al menos 1.")
                sets.append("num_sesiones = ?")
                params.append(ses)
            if max_diario is not None:
                sets.append("max_diario = ?")
                params.append(max(1, int(max_diario)))
            if min_diario is not None:
                sets.append("min_diario = ?")
                params.append(max(0, int(min_diario)))
            if discontinuos is not None:
                sets.append("discontinuos = ?")
                params.append(1 if discontinuos else 0)
            if lectiva is not None:
                sets.append("lectiva = ?")
                params.append(1 if lectiva else 0)
            if not sets:
                return True
            sets.append("fecha_actualizacion = CURRENT_TIMESTAMP")
            params.append(comp_id)
            conn.execute(f"UPDATE prep_complementarias_trabajo SET {', '.join(sets)} WHERE id = ?;", tuple(params))
        return True
    finally:
        conn.close()


def actualizar_plantilla_complementaria(comp_id: int, plantilla: Dict[str, str]) -> bool:
    """Actualiza la matriz de plantilla horaria de una actividad complementaria."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            cur = conn.execute("""
                UPDATE prep_complementarias_trabajo
                SET plantilla_json = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                WHERE id = ?;
            """, (json.dumps(plantilla, ensure_ascii=False), comp_id))
            return cur.rowcount > 0
    finally:
        conn.close()


def eliminar_complementaria_trabajo(comp_id: int) -> bool:
    """Elimina una actividad complementaria por su id."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            cur = conn.execute("DELETE FROM prep_complementarias_trabajo WHERE id = ?;", (comp_id,))
            return cur.rowcount > 0
    finally:
        conn.close()


# =====================================================================
# CRUD para Sesiones Lectivas (prep_sesiones_lectivas_trabajo)
# y Bloques Simultáneos (prep_simultaneas_trabajo)
# =====================================================================

DEFAULT_OPCIONES_SESION = {
    "penaSesionesAPrimera": "true",
    "penaSesionesAUltima": "true",
    "penaSalirUltimaEntrarPrimera": "true",
    "penaSesionMismaHora": "distinta",
    "penaCoincidanPorLaTarde": "true",
    "penaCoincidanDespuesDelRecreo": "true",
    "noPermitirRecreosEntreSesiones": "false",
    "recreosSeparanSesionesContinuas": "false",
    "permitirImpartanEnDiasSeguidos": "prohibido",
    "considerarLunesViernesSeguidos": "false",
    "sinCambioAula": "false",
}


def limpiar_sesiones_lectivas_trabajo():
    """Elimina todos los registros de prep_sesiones_lectivas_trabajo y prep_simultaneas_trabajo."""
    init_db_preparacion()
    conn = get_db()
    with conn:
        conn.execute("DELETE FROM prep_sesiones_lectivas_trabajo;")
        conn.execute("DELETE FROM prep_simultaneas_trabajo;")
    conn.close()


def guardar_sesiones_lectivas_trabajo(
    sesiones: List[Dict[str, Any]],
    simultaneas: Optional[List[Dict[str, Any]]] = None,
):
    """Inserta en bloque las sesiones lectivas y sus bloques simultáneos."""
    init_db_preparacion()
    conn = get_db()
    with conn:
        for s in sesiones:
            conn.execute("""
                INSERT INTO prep_sesiones_lectivas_trabajo (
                    xghc_id, materia, grupo, profesor, duracion_semanal,
                    distribucion_tipo, distribucion_json, aulas_json, otras_aulas_json,
                    conjuntos_aulas_json, tarea, grupo_materia, grupo_materia_tipo,
                    departamento, otros_grupos_json, otros_profesores_json,
                    otras_materias_grupos_json, bloque_simultaneo, consecutivas,
                    no_consecutivas_json, en_distinto_dia_json, opciones_json,
                    plantilla_json, seleccionado, origen, fecha_actualizacion
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP);
            """, (
                str(s.get("xghc_id") or s.get("id") or ""),
                s.get("materia", ""),
                s.get("grupo", ""),
                s.get("profesor", "") or "",
                float(s.get("duracion_semanal", 1.0) or 1.0),
                s.get("distribucion_tipo", "fija") or "fija",
                json.dumps(s.get("distribucion_patrones") or [[1]], ensure_ascii=False),
                json.dumps(s.get("aulas") or [], ensure_ascii=False),
                json.dumps(s.get("otras_aulas") or [], ensure_ascii=False),
                json.dumps(s.get("conjuntos_aulas") or ["general"], ensure_ascii=False),
                s.get("tarea", "LEC") or "LEC",
                s.get("grupo_materia", "") or "",
                s.get("grupo_materia_tipo", "N") or "N",
                s.get("departamento", "") or "",
                json.dumps(s.get("otros_grupos") or [], ensure_ascii=False),
                json.dumps(s.get("otros_profesores") or [], ensure_ascii=False),
                json.dumps(s.get("otras_materias_grupos") or [], ensure_ascii=False),
                str(s.get("bloque_simultaneo") or ""),
                str(s.get("consecutivas") or ""),
                json.dumps(s.get("no_consecutivas") or [], ensure_ascii=False),
                json.dumps(s.get("en_distinto_dia") or {}, ensure_ascii=False),
                json.dumps(s.get("opciones") or DEFAULT_OPCIONES_SESION, ensure_ascii=False),
                json.dumps(s.get("plantilla") or {}, ensure_ascii=False),
                1 if s.get("seleccionado", True) else 0,
                s.get("origen", "xghc"),
            ))
        if simultaneas:
            for b in simultaneas:
                bid = str(b.get("id") or "").strip()
                if not bid:
                    continue
                conn.execute("""
                    INSERT INTO prep_simultaneas_trabajo (id, submarco, sesiones_json, plantilla_json, fecha_actualizacion)
                    VALUES (?, ?, ?, ?, CURRENT_TIMESTAMP)
                    ON CONFLICT(id) DO UPDATE SET
                        submarco = excluded.submarco,
                        sesiones_json = excluded.sesiones_json,
                        plantilla_json = excluded.plantilla_json,
                        fecha_actualizacion = CURRENT_TIMESTAMP;
                """, (
                    bid,
                    b.get("submarco", "A") or "A",
                    json.dumps(b.get("sesiones") or [], ensure_ascii=False),
                    json.dumps(b.get("plantilla") or {}, ensure_ascii=False),
                ))
    conn.close()


def _safe_json(raw: Any, default: Any):
    try:
        val = json.loads(raw) if raw else default
        return val if val is not None else default
    except (ValueError, TypeError):
        return default


def _parse_sesion_lectiva_row(row: sqlite3.Row) -> Dict[str, Any]:
    d = dict(row)
    d["seleccionado"] = bool(d.get("seleccionado"))
    d["distribucion_patrones"] = _safe_json(d.get("distribucion_json"), [[1]])
    d["aulas"] = _safe_json(d.get("aulas_json"), [])
    d["otras_aulas"] = _safe_json(d.get("otras_aulas_json"), [])
    d["conjuntos_aulas"] = _safe_json(d.get("conjuntos_aulas_json"), ["general"])
    d["otros_grupos"] = _safe_json(d.get("otros_grupos_json"), [])
    d["otros_profesores"] = _safe_json(d.get("otros_profesores_json"), [])
    d["otras_materias_grupos"] = _safe_json(d.get("otras_materias_grupos_json"), [])
    d["no_consecutivas"] = _safe_json(d.get("no_consecutivas_json"), [])
    d["en_distinto_dia"] = _safe_json(d.get("en_distinto_dia_json"), {})
    d["opciones"] = _safe_json(d.get("opciones_json"), dict(DEFAULT_OPCIONES_SESION))
    d["plantilla"] = _safe_json(d.get("plantilla_json"), {})
    return d


def listar_sesiones_lectivas_trabajo(solo_seleccionados: bool = False) -> List[Dict[str, Any]]:
    """Lista todas las sesiones lectivas en prep_sesiones_lectivas_trabajo."""
    init_db_preparacion()
    conn = get_db()
    query = "SELECT * FROM prep_sesiones_lectivas_trabajo"
    if solo_seleccionados:
        query += " WHERE seleccionado = 1"
    query += " ORDER BY CAST(NULLIF(xghc_id, '') AS INTEGER) ASC, id ASC;"
    rows = conn.execute(query).fetchall()
    conn.close()
    return [_parse_sesion_lectiva_row(r) for r in rows]


def listar_simultaneas_trabajo() -> List[Dict[str, Any]]:
    """Lista los bloques de sesiones simultáneas."""
    init_db_preparacion()
    conn = get_db()
    rows = conn.execute("SELECT * FROM prep_simultaneas_trabajo ORDER BY CAST(NULLIF(id, '') AS INTEGER) ASC, id ASC;").fetchall()
    conn.close()
    res = []
    for r in rows:
        d = dict(r)
        d["sesiones"] = _safe_json(d.get("sesiones_json"), [])
        d["plantilla"] = _safe_json(d.get("plantilla_json"), {})
        res.append(d)
    return res


def obtener_sesion_lectiva_trabajo(sesion_id: int) -> Optional[Dict[str, Any]]:
    """Obtiene una sesión lectiva por su id interno."""
    init_db_preparacion()
    conn = get_db()
    row = conn.execute("SELECT * FROM prep_sesiones_lectivas_trabajo WHERE id = ?;", (sesion_id,)).fetchone()
    conn.close()
    return _parse_sesion_lectiva_row(row) if row else None


def _siguiente_xghc_id(conn: sqlite3.Connection) -> str:
    rows = conn.execute("SELECT xghc_id FROM prep_sesiones_lectivas_trabajo;").fetchall()
    max_num = 0
    for r in rows:
        try:
            n = int(str(r["xghc_id"] or "0").strip())
            if n > max_num:
                max_num = n
        except ValueError:
            continue
    return str(max_num + 1)


def crear_sesion_lectiva_trabajo(
    materia: str,
    grupo: str,
    profesor: str = "",
    duracion_semanal: float = 1.0,
    distribucion_tipo: str = "fija",
    distribucion_patrones: Optional[List[List[int]]] = None,
    aulas: Optional[List[str]] = None,
    conjuntos_aulas: Optional[List[str]] = None,
    tarea: str = "LEC",
    departamento: str = "",
    grupo_materia: str = "",
    en_dias_seguidos: str = "prohibido",
) -> Dict[str, Any]:
    """Crea una nueva sesión lectiva en prep_sesiones_lectivas_trabajo."""
    mat = (materia or "").strip()
    grp = (grupo or "").strip()
    if not mat:
        raise ValueError("Debes seleccionar una materia.")
    if not grp:
        raise ValueError("Debes seleccionar un grupo.")

    patrones = distribucion_patrones or [[max(1, int(round(float(duracion_semanal or 1.0))))]]
    dur = float(sum(patrones[0])) if patrones and patrones[0] else float(duracion_semanal or 1.0)
    gm = (grupo_materia or "").strip() or f"{mat}/{grp}"
    opciones = dict(DEFAULT_OPCIONES_SESION)
    if en_dias_seguidos:
        opciones["permitirImpartanEnDiasSeguidos"] = en_dias_seguidos

    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            nuevo_xghc_id = _siguiente_xghc_id(conn)
            cur = conn.execute("""
                INSERT INTO prep_sesiones_lectivas_trabajo (
                    xghc_id, materia, grupo, profesor, duracion_semanal,
                    distribucion_tipo, distribucion_json, aulas_json, otras_aulas_json,
                    conjuntos_aulas_json, tarea, grupo_materia, grupo_materia_tipo,
                    departamento, otros_grupos_json, otros_profesores_json,
                    otras_materias_grupos_json, bloque_simultaneo, consecutivas,
                    no_consecutivas_json, en_distinto_dia_json, opciones_json,
                    plantilla_json, seleccionado, origen, fecha_actualizacion
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, '[]', ?, ?, ?, 'N', ?, '[]', '[]', '[]', '', '', '[]', '{}', ?, '{}', 1, 'manual', CURRENT_TIMESTAMP);
            """, (
                nuevo_xghc_id,
                mat,
                grp,
                (profesor or "").strip(),
                dur,
                distribucion_tipo or "fija",
                json.dumps(patrones, ensure_ascii=False),
                json.dumps([a.strip() for a in (aulas or []) if a and a.strip()], ensure_ascii=False),
                json.dumps([c.strip() for c in (conjuntos_aulas or ["general"]) if c and c.strip()] or ["general"], ensure_ascii=False),
                (tarea or "LEC").strip(),
                gm,
                (departamento or "").strip(),
                json.dumps(opciones, ensure_ascii=False),
            ))
            new_id = cur.lastrowid
        row = conn.execute("SELECT * FROM prep_sesiones_lectivas_trabajo WHERE id = ?;", (new_id,)).fetchone()
        return _parse_sesion_lectiva_row(row)
    finally:
        conn.close()


def actualizar_sesion_lectiva_trabajo(sesion_id: int, campos: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Actualiza campos editables de una sesión lectiva."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            actual_row = conn.execute("SELECT * FROM prep_sesiones_lectivas_trabajo WHERE id = ?;", (sesion_id,)).fetchone()
            if not actual_row:
                return None
            actual = _parse_sesion_lectiva_row(actual_row)

            sets = []
            params = []
            mapa_simples = {
                "materia": "materia",
                "grupo": "grupo",
                "profesor": "profesor",
                "tarea": "tarea",
                "departamento": "departamento",
                "grupo_materia": "grupo_materia",
                "distribucion_tipo": "distribucion_tipo",
                "bloque_simultaneo": "bloque_simultaneo",
            }
            for k, col in mapa_simples.items():
                if k in campos and campos[k] is not None:
                    sets.append(f"{col} = ?")
                    params.append(str(campos[k]).strip())

            if "duracion_semanal" in campos and campos["duracion_semanal"] is not None:
                sets.append("duracion_semanal = ?")
                params.append(float(campos["duracion_semanal"]))

            if "distribucion_patrones" in campos and campos["distribucion_patrones"] is not None:
                patrones = campos["distribucion_patrones"]
                sets.append("distribucion_json = ?")
                params.append(json.dumps(patrones, ensure_ascii=False))
                if "duracion_semanal" not in campos and patrones and patrones[0]:
                    sets.append("duracion_semanal = ?")
                    params.append(float(sum(int(x) for x in patrones[0])))
                if "distribucion_tipo" not in campos:
                    sets.append("distribucion_tipo = ?")
                    params.append("personalizada" if len(patrones) > 1 else "fija")

            if "aulas" in campos and campos["aulas"] is not None:
                aulas_clean = [str(a).strip() for a in campos["aulas"] if str(a).strip()]
                sets.append("aulas_json = ?")
                params.append(json.dumps(aulas_clean, ensure_ascii=False))

            if "otras_aulas" in campos and campos["otras_aulas"] is not None:
                sets.append("otras_aulas_json = ?")
                params.append(json.dumps(campos["otras_aulas"], ensure_ascii=False))

            if "conjuntos_aulas" in campos and campos["conjuntos_aulas"] is not None:
                ca_clean = [str(c).strip() for c in campos["conjuntos_aulas"] if str(c).strip()] or ["general"]
                sets.append("conjuntos_aulas_json = ?")
                params.append(json.dumps(ca_clean, ensure_ascii=False))

            if "otros_grupos" in campos and campos["otros_grupos"] is not None:
                sets.append("otros_grupos_json = ?")
                params.append(json.dumps(campos["otros_grupos"], ensure_ascii=False))

            if "otros_profesores" in campos and campos["otros_profesores"] is not None:
                sets.append("otros_profesores_json = ?")
                params.append(json.dumps(campos["otros_profesores"], ensure_ascii=False))

            if "otras_materias_grupos" in campos and campos["otras_materias_grupos"] is not None:
                sets.append("otras_materias_grupos_json = ?")
                params.append(json.dumps(campos["otras_materias_grupos"], ensure_ascii=False))

            if "en_dias_seguidos" in campos and campos["en_dias_seguidos"] is not None:
                opciones = dict(actual.get("opciones") or DEFAULT_OPCIONES_SESION)
                opciones["permitirImpartanEnDiasSeguidos"] = str(campos["en_dias_seguidos"]).strip()
                sets.append("opciones_json = ?")
                params.append(json.dumps(opciones, ensure_ascii=False))
            elif "opciones" in campos and isinstance(campos["opciones"], dict):
                opciones = dict(actual.get("opciones") or DEFAULT_OPCIONES_SESION)
                opciones.update(campos["opciones"])
                sets.append("opciones_json = ?")
                params.append(json.dumps(opciones, ensure_ascii=False))

            if sets:
                sets.append("fecha_actualizacion = CURRENT_TIMESTAMP")
                params.append(sesion_id)
                conn.execute(f"UPDATE prep_sesiones_lectivas_trabajo SET {', '.join(sets)} WHERE id = ?;", tuple(params))

        row = conn.execute("SELECT * FROM prep_sesiones_lectivas_trabajo WHERE id = ?;", (sesion_id,)).fetchone()
        return _parse_sesion_lectiva_row(row) if row else None
    finally:
        conn.close()


def actualizar_plantilla_sesion_lectiva(sesion_id: int, plantilla: Dict[str, str]) -> bool:
    """Actualiza la plantilla de disponibilidad de una sesión lectiva."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            cur = conn.execute("""
                UPDATE prep_sesiones_lectivas_trabajo
                SET plantilla_json = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                WHERE id = ?;
            """, (json.dumps(plantilla, ensure_ascii=False), sesion_id))
            return cur.rowcount > 0
    finally:
        conn.close()


def eliminar_sesion_lectiva_trabajo(sesion_id: int) -> bool:
    """Elimina una sesión lectiva y limpia su referencia en bloques simultáneos."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            row = conn.execute("SELECT xghc_id, bloque_simultaneo FROM prep_sesiones_lectivas_trabajo WHERE id = ?;", (sesion_id,)).fetchone()
            if not row:
                return False
            xid = str(row["xghc_id"] or "")
            bid = str(row["bloque_simultaneo"] or "")
            conn.execute("DELETE FROM prep_sesiones_lectivas_trabajo WHERE id = ?;", (sesion_id,))
            if bid:
                _limpiar_sesion_de_bloque_conn(conn, bid, xid)
            return True
    finally:
        conn.close()


def _limpiar_sesion_de_bloque_conn(conn: sqlite3.Connection, bloque_id: str, xghc_id: str):
    """Quita xghc_id de un bloque simultáneo; si quedan <2 sesiones, disuelve el bloque."""
    b_row = conn.execute("SELECT * FROM prep_simultaneas_trabajo WHERE id = ?;", (bloque_id,)).fetchone()
    if not b_row:
        return
    sids = [s for s in _safe_json(b_row["sesiones_json"], []) if str(s) != str(xghc_id)]
    if len(sids) < 2:
        conn.execute("DELETE FROM prep_simultaneas_trabajo WHERE id = ?;", (bloque_id,))
        conn.execute("""
            UPDATE prep_sesiones_lectivas_trabajo
            SET bloque_simultaneo = '', fecha_actualizacion = CURRENT_TIMESTAMP
            WHERE bloque_simultaneo = ?;
        """, (bloque_id,))
    else:
        conn.execute("""
            UPDATE prep_simultaneas_trabajo
            SET sesiones_json = ?, fecha_actualizacion = CURRENT_TIMESTAMP
            WHERE id = ?;
        """, (json.dumps(sids, ensure_ascii=False), bloque_id))
        if bloque_id == xghc_id:
            # Si el ID del bloque era el de la sesión eliminada, mantenemos bloque_id o lo reasignamos al primero
            nuevo_bid = sids[0]
            existe = conn.execute("SELECT 1 FROM prep_simultaneas_trabajo WHERE id = ?;", (nuevo_bid,)).fetchone()
            if not existe:
                conn.execute("UPDATE prep_simultaneas_trabajo SET id = ? WHERE id = ?;", (nuevo_bid, bloque_id))
                conn.execute("""
                    UPDATE prep_sesiones_lectivas_trabajo
                    SET bloque_simultaneo = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE bloque_simultaneo = ?;
                """, (nuevo_bid, bloque_id))


def vincular_sesiones_simultaneas_db(sesion_origen_id: int, sesion_destino_id: int) -> str:
    """Vincula dos sesiones lectivas en el mismo bloque simultáneo. Devuelve el bloque_id."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            r1 = conn.execute("SELECT * FROM prep_sesiones_lectivas_trabajo WHERE id = ?;", (sesion_origen_id,)).fetchone()
            r2 = conn.execute("SELECT * FROM prep_sesiones_lectivas_trabajo WHERE id = ?;", (sesion_destino_id,)).fetchone()
            if not r1 or not r2:
                raise ValueError("Sesión no encontrada para vincular como simultánea.")
            s1 = _parse_sesion_lectiva_row(r1)
            s2 = _parse_sesion_lectiva_row(r2)
            x1 = str(s1["xghc_id"])
            x2 = str(s2["xghc_id"])
            if x1 == x2:
                raise ValueError("No se puede vincular una sesión consigo misma.")

            bid1 = str(s1.get("bloque_simultaneo") or "")
            bid2 = str(s2.get("bloque_simultaneo") or "")

            if bid1 and bid2 and bid1 == bid2:
                return bid1

            if bid1:
                bloque_id = bid1
                b_row = conn.execute("SELECT * FROM prep_simultaneas_trabajo WHERE id = ?;", (bloque_id,)).fetchone()
                sids = _safe_json(b_row["sesiones_json"], []) if b_row else [x1]
                if bid2:
                    b2_row = conn.execute("SELECT * FROM prep_simultaneas_trabajo WHERE id = ?;", (bid2,)).fetchone()
                    sids2 = _safe_json(b2_row["sesiones_json"], []) if b2_row else [x2]
                    for sid_i in sids2:
                        if sid_i not in sids:
                            sids.append(sid_i)
                    conn.execute("DELETE FROM prep_simultaneas_trabajo WHERE id = ?;", (bid2,))
                    conn.execute("UPDATE prep_sesiones_lectivas_trabajo SET bloque_simultaneo = ? WHERE bloque_simultaneo = ?;", (bloque_id, bid2))
                elif x2 not in sids:
                    sids.append(x2)
            elif bid2:
                bloque_id = bid2
                b_row = conn.execute("SELECT * FROM prep_simultaneas_trabajo WHERE id = ?;", (bloque_id,)).fetchone()
                sids = _safe_json(b_row["sesiones_json"], []) if b_row else [x2]
                if x1 not in sids:
                    sids.append(x1)
            else:
                bloque_id = x1
                sids = [x1, x2]

            conn.execute("""
                INSERT INTO prep_simultaneas_trabajo (id, submarco, sesiones_json, plantilla_json, fecha_actualizacion)
                VALUES (?, 'A', ?, '{}', CURRENT_TIMESTAMP)
                ON CONFLICT(id) DO UPDATE SET
                    sesiones_json = excluded.sesiones_json,
                    fecha_actualizacion = CURRENT_TIMESTAMP;
            """, (bloque_id, json.dumps(sids, ensure_ascii=False)))

            for sid_i in sids:
                conn.execute("""
                    UPDATE prep_sesiones_lectivas_trabajo
                    SET bloque_simultaneo = ?, fecha_actualizacion = CURRENT_TIMESTAMP
                    WHERE xghc_id = ?;
                """, (bloque_id, str(sid_i)))

            return bloque_id
    finally:
        conn.close()


def desvincular_sesion_simultanea_db(sesion_id: int) -> bool:
    """Desvincula una sesión de su bloque simultáneo."""
    init_db_preparacion()
    conn = get_db()
    try:
        with conn:
            row = conn.execute("SELECT xghc_id, bloque_simultaneo FROM prep_sesiones_lectivas_trabajo WHERE id = ?;", (sesion_id,)).fetchone()
            if not row:
                return False
            xid = str(row["xghc_id"] or "")
            bid = str(row["bloque_simultaneo"] or "")
            conn.execute("""
                UPDATE prep_sesiones_lectivas_trabajo
                SET bloque_simultaneo = '', fecha_actualizacion = CURRENT_TIMESTAMP
                WHERE id = ?;
            """, (sesion_id,))
            if bid:
                _limpiar_sesion_de_bloque_conn(conn, bid, xid)
            return True
    finally:
        conn.close()







