"""
Pruebas automatizadas para el módulo de Aulas en Antigravity Horarios:
- Carga de aulas desde .xghc y almacenamiento en prep_aulas_trabajo
- Comparativa de aulas entre ITACA y .xghc (claves externas, misma_clave, métricas)
- Procedimiento estándar de actualización de aulas (Reglas A, B, C)
- Edición inline de aulas de trabajo (renombrar y validación de duplicados)
- Sincronización en la exportación binaria .xghc de los nodos <aulas>
- Endpoints REST de la API FastAPI
"""

import gzip
import os
import unittest
import xml.etree.ElementTree as ET

from backend.main import (
    api_actualizar_aula_trabajo,
    api_actualizar_aulas,
    api_comparativa_aulas,
    api_listar_aulas_trabajo,
)
from backend.preparacion.database_preparacion import (
    actualizar_aula_trabajo,
    guardar_aulas_trabajo,
    listar_aulas_trabajo,
    obtener_aula_trabajo,
)
from backend.preparacion.servicio_preparacion import (
    actualizar_aulas_desde_seleccion,
    cargar_xghc_a_base_datos,
    exportar_xghc_desde_base_datos,
    inicializar_fuentes_si_no_existen,
    obtener_comparativa_aulas,
    reiniciar_preparacion,
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FUENTES_DIR = os.path.join(BASE_DIR, "Fuentes")


class TestPreparacionAulas(unittest.TestCase):

    def setUp(self):
        reiniciar_preparacion()

    def tearDown(self):
        reiniciar_preparacion()

    def test_01_cargar_xghc_puebla_aulas_trabajo(self):
        """Verifica que al cargar un fichero .xghc se pueblan las 84 aulas en prep_aulas_trabajo."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            resultado = cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        self.assertEqual(resultado["status"], "ok")
        self.assertEqual(resultado["aulas_cargadas"], 84)

        aulas = listar_aulas_trabajo()
        self.assertEqual(len(aulas), 84)

        # Verificar aula estándar A001
        a_001 = next((a for a in aulas if a["codigo"] == "A001"), None)
        self.assertIsNotNone(a_001)
        self.assertEqual(a_001["nombre"], "A001")
        self.assertTrue(a_001["clave_xghc"].startswith("#A001#"))
        self.assertEqual(a_001["clave_itaca"], "", "La clave_itaca debe iniciar vacía al cargar .xghc")

        # Verificar aula con denominación extendida
        dpto_adm = next((a for a in aulas if a["codigo"] == "DPTO ADM"), None)
        self.assertIsNotNone(dpto_adm)
        self.assertEqual(dpto_adm["abreviatura"], "DEPARTAMENTO ADMINISTRATIVO")

    def test_02_obtener_comparativa_aulas(self):
        """Verifica la comparativa de aulas entre ITACA y .xghc."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        inicializar_fuentes_si_no_existen()

        comp = obtener_comparativa_aulas()
        self.assertEqual(comp["status"], "ok")
        conteo = comp["conteo"]

        self.assertEqual(conteo["en_ambos"], 84)
        self.assertEqual(conteo["solo_xghc"], 0)
        self.assertEqual(conteo["solo_itaca"], 0)
        self.assertEqual(conteo["total"], 84)

        # Las 84 aulas coincidentes deben tener misma_clave == True
        ambos = [a for a in comp["aulas"] if a["origen"] == "ambos"]
        self.assertEqual(len(ambos), 84)
        for a in ambos:
            self.assertTrue(a["misma_clave"], f"Aula {a['codigo']} no tiene misma clave")
            self.assertEqual(a["clave_itaca"].strip(), a["clave_xghc"].strip())

    def test_03_actualizar_aulas_desde_seleccion(self):
        """Verifica el procedimiento estándar de actualización (Reglas A, B, C)."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        inicializar_fuentes_si_no_existen()

        # Insertar un aula exclusiva de .xghc para verificar la Regla C
        guardar_aulas_trabajo([{
            "codigo": "AULA_SOLO_XGHC",
            "nombre": "Aula Solo XGHC",
            "origen": "xghc",
            "seleccionado": 1
        }])

        # Modificar artificialmente la clave externa de A001 en los datos internos para simular desfase
        actualizar_aula_trabajo("A001", clave_xghc="#A001#CLAVE_ANTIGUA#")

        comp = obtener_comparativa_aulas()
        a_001 = next(a for a in comp["aulas"] if a["codigo"] == "A001")
        self.assertFalse(a_001["misma_clave"], "A001 debería tener discrepancia de clave")

        codigos = ["A001", "AULA_SOLO_XGHC"]
        res = actualizar_aulas_desde_seleccion(codigos)

        self.assertEqual(res["status"], "ok")
        self.assertIn("A001", res["actualizados"])
        self.assertIn("AULA_SOLO_XGHC", res["no_borrados_xghc"])

        # Verificar que A001 ahora tiene la clave oficial de ITACA
        a_actualizada = obtener_aula_trabajo("A001")
        self.assertEqual(a_actualizada["clave_xghc"], a_001["clave_itaca"])
        self.assertEqual(a_actualizada["clave_itaca"], a_001["clave_itaca"])

    def test_04_edicion_inline_y_renombrado_aula(self):
        """Verifica la edición inline (modificar denominación y renombrar código con validación)."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        a_antes = obtener_aula_trabajo("A001")
        self.assertIsNotNone(a_antes)

        # 1. Modificar nombre y capacidad
        ok = actualizar_aula_trabajo("A001", nombre="Aula 001 Principal", capacidad=35)
        self.assertTrue(ok)

        a_mod = obtener_aula_trabajo("A001")
        self.assertEqual(a_mod["nombre"], "Aula 001 Principal")
        self.assertEqual(a_mod["capacidad"], 35)

        # 2. Renombrar código
        ok = actualizar_aula_trabajo("A001", nuevo_codigo="A001_RENOMBRADA")
        self.assertTrue(ok)
        self.assertIsNone(obtener_aula_trabajo("A001"))
        self.assertIsNotNone(obtener_aula_trabajo("A001_RENOMBRADA"))

        # 3. Intentar renombrar a un código ya existente debe lanzar ValueError
        with self.assertRaises(ValueError):
            actualizar_aula_trabajo("A001_RENOMBRADA", nuevo_codigo="A002")

    def test_05_sincronizacion_exportar_xghc(self):
        """Verifica que los cambios en aulas de trabajo se reflejan en el XML del .xghc exportado."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        # Modificar un aula existente
        nueva_clave = "#A001#9999999999#"
        actualizar_aula_trabajo("A001", abreviatura="A001 Modificada", clave_xghc=nueva_clave)

        # Añadir un aula nueva en los datos de trabajo
        guardar_aulas_trabajo([{
            "codigo": "AULA_NUEVA_TEST",
            "nombre": "Aula Nueva Test",
            "abreviatura": "A_NUEVA",
            "clave_xghc": "#A_NUEVA#111222333#",
            "dedicada": True,
            "seleccionado": 1
        }])

        # Exportar .xghc
        xghc_bytes = exportar_xghc_desde_base_datos()
        self.assertGreater(len(xghc_bytes), 0)

        # Descomprimir y comprobar XML
        raw_decompressed = gzip.decompress(xghc_bytes)
        xml_start = raw_decompressed.find(b"<?xml")
        xml_end = raw_decompressed.rfind(b"</datosGHC>") + len(b"</datosGHC>")
        root = ET.fromstring(raw_decompressed[xml_start:xml_end].decode("latin1"))

        aulas_elem = root.find("aulas")
        self.assertIsNotNone(aulas_elem)

        # Verificar A001 actualizada
        a001_node = next((a for a in aulas_elem.findall("aula") if a.findtext("nombre") == "A001"), None)
        self.assertIsNotNone(a001_node)
        self.assertEqual(a001_node.findtext("abreviatura"), "A001 Modificada")
        self.assertEqual(a001_node.findtext("claveDeExportacion"), nueva_clave)

        # Verificar AULA_NUEVA_TEST creada en XML
        nueva_node = next((a for a in aulas_elem.findall("aula") if a.findtext("nombre") == "AULA_NUEVA_TEST"), None)
        self.assertIsNotNone(nueva_node)
        self.assertEqual(nueva_node.findtext("abreviatura"), "A_NUEVA")
        self.assertEqual(nueva_node.findtext("claveDeExportacion"), "#A_NUEVA#111222333#")

    def test_06_endpoints_fastapi(self):
        """Verifica que los endpoints REST devuelven status ok y datos correctos."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        inicializar_fuentes_si_no_existen()

        # 1. Comparativa
        comp = api_comparativa_aulas()
        self.assertEqual(comp["status"], "ok")
        self.assertIn("aulas", comp)
        self.assertEqual(comp["conteo"]["total"], 84)

        # 2. Listar trabajo
        lista = api_listar_aulas_trabajo()
        self.assertEqual(len(lista), 84)

        # 3. Actualizar una aula inline vía endpoint
        res_put = api_actualizar_aula_trabajo("A001", {"nombre": "Aula 001 Renombrada"})
        self.assertEqual(res_put["status"], "ok")
        a_mod = obtener_aula_trabajo("A001")
        self.assertEqual(a_mod["nombre"], "Aula 001 Renombrada")

        # 4. Actualizar aulas masivo
        res_act = api_actualizar_aulas({"codigos": ["A001"]})
        self.assertEqual(res_act["status"], "ok")
        self.assertIn("A001", res_act["actualizados"])


if __name__ == "__main__":
    unittest.main()
