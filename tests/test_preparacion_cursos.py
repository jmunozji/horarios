"""
Pruebas automatizadas para el módulo de Cursos en Antigravity Horarios:
- Carga de cursos desde .xghc y almacenamiento en prep_cursos_trabajo
- Preservación de curso_id en prep_grupos_trabajo
- Comparativa de cursos entre ITACA y .xghc (claves externas, misma_clave, métricas)
- Procedimiento estándar de actualización de cursos (Reglas A, B, C)
- Edición inline de cursos de trabajo (renombrar)
- Sincronización en la exportación binaria .xghc preservando <cursoPerteneciente>
- Funciones endpoint de la API
"""

import gzip
import os
import unittest
import xml.etree.ElementTree as ET

from backend.main import (
    api_actualizar_curso_trabajo,
    api_actualizar_cursos,
    api_comparativa_cursos,
    api_listar_cursos_trabajo,
)
from backend.preparacion.database_preparacion import (
    actualizar_curso_trabajo,
    listar_cursos_trabajo,
    listar_grupos_trabajo,
    obtener_curso_trabajo,
)
from backend.preparacion.servicio_preparacion import (
    actualizar_cursos_desde_seleccion,
    cargar_xghc_a_base_datos,
    exportar_xghc_desde_base_datos,
    inicializar_fuentes_si_no_existen,
    obtener_comparativa_cursos,
    reiniciar_preparacion,
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FUENTES_DIR = os.path.join(BASE_DIR, "Fuentes")


class TestPreparacionCursos(unittest.TestCase):

    def setUp(self):
        reiniciar_preparacion()

    def tearDown(self):
        reiniciar_preparacion()

    def test_01_cargar_xghc_puebla_cursos_trabajo(self):
        """Verifica que al cargar un fichero .xghc se pueblan los cursos y se guarda curso_id en grupos."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            resultado = cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        self.assertEqual(resultado["status"], "ok")
        self.assertEqual(resultado["cursos_cargados"], 46)

        cursos = listar_cursos_trabajo()
        self.assertEqual(len(cursos), 46)
        # Verificar que la cabecera espuria 'Se imparte en cursos' fue descartada
        self.assertIsNone(next((c for c in cursos if "imparte" in c["codigo"].lower()), None))

        # Verificar curso 3476688718 (1BAH Humanidades)
        c_1bah = next((c for c in cursos if c["codigo"] == "3476688718"), None)
        self.assertIsNotNone(c_1bah)
        self.assertTrue(c_1bah["clave_xghc"].startswith("#1BAH#"))
        self.assertIn("1BAHA", c_1bah.get("grupos_asociados", []))

        # Verificar que el grupo 1BAHA tiene curso_id = 3476688718
        grupos = listar_grupos_trabajo()
        g_1baha = next((g for g in grupos if g["codigo"] == "1BAHA"), None)
        self.assertIsNotNone(g_1baha)
        self.assertEqual(g_1baha["curso_id"], "3476688718")

    def test_02_obtener_comparativa_cursos(self):
        """Verifica la comparativa de cursos entre ITACA y .xghc."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        inicializar_fuentes_si_no_existen()

        comp = obtener_comparativa_cursos()
        self.assertEqual(comp["status"], "ok")
        conteo = comp["conteo"]

        self.assertEqual(conteo["en_ambos"], 46)
        self.assertEqual(conteo["solo_xghc"], 0)  # Filtro inteligente descarta "Se imparte en cursos"
        self.assertEqual(conteo["solo_itaca"], 36)
        self.assertEqual(conteo["total"], 82)

        # Todos los 46 coincidentes deben tener misma_clave == True
        ambos = [c for c in comp["cursos"] if c["origen"] == "ambos"]
        self.assertEqual(len(ambos), 46)
        for c in ambos:
            self.assertTrue(c["misma_clave"], f"Curso {c['codigo']} no tiene misma clave")
            self.assertEqual(c["clave_itaca"].strip(), c["clave_xghc"].strip())

    def test_03_actualizar_cursos_desde_seleccion(self):
        """Verifica el procedimiento estándar de actualización (Reglas A, B, C)."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        inicializar_fuentes_si_no_existen()

        # Insertar un curso exclusivo de xghc para verificar la Regla C
        from backend.preparacion.database_preparacion import guardar_cursos_trabajo
        guardar_cursos_trabajo([{
            "codigo": "CURSO_SOLO_XGHC",
            "nombre": "Curso Solo XGHC",
            "origen": "xghc",
            "seleccionado": 1
        }])

        # Seleccionar 3476688718 (en ambos), un curso solo de ITACA y el solo de xghc
        comp = obtener_comparativa_cursos()
        curso_itaca = next(c for c in comp["cursos"] if c["origen"] == "solo_itaca")
        curso_xghc = next(c for c in comp["cursos"] if c["codigo"] == "CURSO_SOLO_XGHC")

        codigos = ["3476688718", curso_itaca["codigo"], curso_xghc["codigo"]]
        res = actualizar_cursos_desde_seleccion(codigos)

        self.assertEqual(res["status"], "ok")
        self.assertIn("3476688718", res["actualizados"])
        self.assertIn(curso_itaca["codigo"], res["anadidos"])
        self.assertIn("CURSO_SOLO_XGHC", res["no_borrados_xghc"])

    def test_04_edicion_inline_curso_trabajo(self):
        """Verifica la modificación y renombrado inline de un curso."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        c_antes = obtener_curso_trabajo("3476688718")
        self.assertIsNotNone(c_antes)

        ok = actualizar_curso_trabajo("3476688718", nombre="1º Bachillerato Humanidades y Ciencias Sociales (Modificado)")
        self.assertTrue(ok)

        c_despues = obtener_curso_trabajo("3476688718")
        self.assertEqual(c_despues["nombre"], "1º Bachillerato Humanidades y Ciencias Sociales (Modificado)")

    def test_05_exportar_xghc_preserva_curso_perteneciente(self):
        """Verifica que al exportar a .xghc, <cursoPerteneciente> en <grupo> coincide con <nombre> de <curso>."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        # Modificar el nombre del curso en BD
        actualizar_curso_trabajo("3476688718", nombre="1º Bachillerato Humanidades Test")

        # Exportar binario .xghc
        xghc_bytes = exportar_xghc_desde_base_datos()
        self.assertGreater(len(xghc_bytes), 1000)

        # Parsear con parse_xghc (simulando lectura por Peñalara GHC)
        from backend.preparacion.parser_xghc import parse_xghc
        parsed = parse_xghc(xghc_bytes)
        self.assertGreater(len(parsed["grupos"]), 0)
        self.assertGreater(len(parsed["cursos"]), 0)

        # Comprobar que en <cursos> existe el curso 3476688718 con el nombre actualizado
        c_exp = next((c for c in parsed["cursos"] if c["nombre"] == "3476688718"), None)
        self.assertIsNotNone(c_exp, "No se encontró el curso 3476688718 en <cursos> del XGHC exportado")
        self.assertEqual(c_exp["nombreCompleto"], "1º Bachillerato Humanidades Test")

        # Comprobar que en <grupos>, el grupo 1BAHA tiene cursoPerteneciente == '3476688718'
        g_exp = next((g for g in parsed["grupos"] if g["nombre"] == "1BAHA"), None)
        self.assertIsNotNone(g_exp, "No se encontró el grupo 1BAHA en <grupos> del XGHC exportado")
        self.assertEqual(g_exp.get("cursoPerteneciente"), "3476688718")

    def test_06_endpoints_api_cursos(self):
        """Verifica los endpoints FastAPI para cursos."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        inicializar_fuentes_si_no_existen()

        # GET comparativa
        comp = api_comparativa_cursos()
        self.assertEqual(comp["status"], "ok")

        # GET listar cursos trabajo
        cursos = api_listar_cursos_trabajo()
        self.assertEqual(len(cursos), 46)

        # PUT actualizar curso
        res_put = api_actualizar_curso_trabajo("3476688718", {"nombre": "Bachillerato Endpoint Test"})
        self.assertEqual(res_put["status"], "ok")

        c_mod = obtener_curso_trabajo("3476688718")
        self.assertEqual(c_mod["nombre"], "Bachillerato Endpoint Test")

        # POST actualizar cursos
        res_act = api_actualizar_cursos({"codigos": ["3476688718"]})
        self.assertEqual(res_act["status"], "ok")

    def test_07_modificar_clave_curso_actualiza_grupo(self):
        """
        Verifica que al hacer una Importación Cursos, si se modifica la clave externa
        de un Curso (y por tanto su curso_id interanual), cualquier Grupo que tenía la clave/id
        antigua se actualiza automáticamente con la nueva en base de datos y en la exportación .xghc.
        """
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        inicializar_fuentes_si_no_existen()

        # Comprobar estado inicial del grupo 1BAHA vinculado al curso 3476688718
        grupos_antes = listar_grupos_trabajo()
        g_1baha_antes = next((g for g in grupos_antes if g["codigo"] == "1BAHA"), None)
        self.assertIsNotNone(g_1baha_antes)
        self.assertEqual(g_1baha_antes["curso_id"], "3476688718")
        self.assertIn("BACH", g_1baha_antes["curso_nombre"].upper())

        # Simular una nueva fuente ITACA donde el curso 1BAH cambia su curso_id a 3489999999
        # y su clave oficial a #1BAH#4#3489999999#1BAH,BAC#
        from backend.preparacion.database_preparacion import guardar_fuente_datos, obtener_fuente_datos
        fuente_it = obtener_fuente_datos("itaca")
        self.assertIsNotNone(fuente_it)
        it_cursos = fuente_it["cursos"]

        # Localizar el curso original 3476688718 y clonarlo con el nuevo id y clave
        c_orig = it_cursos.pop("3476688718")
        nuevo_id = "3489999999"
        nueva_clave = f"#{c_orig['codigo']}#{c_orig['ensenanza']}#{nuevo_id}#{c_orig.get('jerarquia', '')}#"
        c_nuevo = dict(c_orig)
        c_nuevo["curso_id"] = nuevo_id
        c_nuevo["clave_itaca"] = nueva_clave
        it_cursos[nuevo_id] = c_nuevo

        # Guardar la fuente ITACA modificada
        guardar_fuente_datos(
            tipo="itaca",
            nombre_fichero=fuente_it.get("nombre_fichero", "itaca.xml"),
            datos=fuente_it,
            xml_crudo=fuente_it.get("xml_crudo"),
            sufijo_bytes=fuente_it.get("suffix_bytes")
        )

        # 1. Obtener comparativa de cursos: debe detectar 'ambos' y misma_clave == False
        comp = obtener_comparativa_cursos()
        c_comp = next((c for c in comp["cursos"] if c["codigo"] == "3476688718"), None)
        self.assertIsNotNone(c_comp)
        self.assertEqual(c_comp["origen"], "ambos")
        self.assertFalse(c_comp["misma_clave"])
        self.assertEqual(c_comp["clave_itaca"], nueva_clave)
        self.assertEqual(c_comp["curso_id_itaca"], nuevo_id)

        # 2. Ejecutar Importación Cursos actualizando el curso 3476688718
        res_act = actualizar_cursos_desde_seleccion(["3476688718"])
        self.assertEqual(res_act["status"], "ok")
        self.assertIn("3476688718", res_act["actualizados"])

        # 3. Comprobar que en la base de datos el curso se ha actualizado
        c_db = obtener_curso_trabajo("3476688718")
        self.assertEqual(c_db["clave_xghc"], nueva_clave)
        self.assertEqual(c_db["curso_id_itaca"], nuevo_id)

        # 4. COMPROBACIÓN CLAVE: El Grupo 1BAHA debe tener ahora el nuevo curso_id 3489999999
        grupos_despues = listar_grupos_trabajo()
        g_1baha_despues = next((g for g in grupos_despues if g["codigo"] == "1BAHA"), None)
        self.assertIsNotNone(g_1baha_despues)
        self.assertEqual(g_1baha_despues["curso_id"], nuevo_id)
        self.assertEqual(g_1baha_despues["curso_codigo"], nuevo_id)
        self.assertIn("BACH", g_1baha_despues["curso_nombre"].upper())

        # 5. COMPROBACIÓN EXPORTACIÓN .xghc:
        # En el XML exportado, <grupo> 1BAHA debe tener <cursoPerteneciente>3489999999</cursoPerteneciente>
        # y <curso> debe tener <nombre>3489999999</nombre> con la nueva <claveDeExportacion>
        xghc_bytes = exportar_xghc_desde_base_datos()
        from backend.preparacion.parser_xghc import parse_xghc
        parsed = parse_xghc(xghc_bytes)

        g_exp = next((g for g in parsed["grupos"] if g["nombre"] == "1BAHA"), None)
        self.assertIsNotNone(g_exp)
        self.assertEqual(g_exp.get("cursoPerteneciente"), nuevo_id)

        c_exp = next((c for c in parsed["cursos"] if c["nombre"] == nuevo_id), None)
        self.assertIsNotNone(c_exp)
        self.assertEqual(c_exp.get("claveDeExportacion"), nueva_clave)


if __name__ == "__main__":
    unittest.main()
