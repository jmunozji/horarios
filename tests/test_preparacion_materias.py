"""
Pruebas automatizadas para el módulo de Materias (Contenidos) en Antigravity Horarios:
- Carga de materias desde .xghc y almacenamiento en prep_materias_trabajo
- Comparativa de materias entre ITACA y .xghc (claves externas, misma_clave, métricas)
- Procedimiento estándar de actualización de materias (Reglas A, B, C)
- Edición inline de materias de trabajo (renombrar y validación de duplicados)
- Sincronización en la exportación binaria .xghc de los nodos <materias>
- Endpoints REST de la API FastAPI
"""

import gzip
import os
import unittest
import xml.etree.ElementTree as ET

from backend.main import (
    api_actualizar_materia_trabajo,
    api_actualizar_materias,
    api_comparativa_materias,
    api_listar_materias_trabajo,
)
from backend.preparacion.database_preparacion import (
    actualizar_materia_trabajo,
    guardar_materias_trabajo,
    listar_materias_trabajo,
    obtener_materia_trabajo,
)
from backend.preparacion.servicio_preparacion import (
    actualizar_materias_desde_seleccion,
    cargar_xghc_a_base_datos,
    exportar_xghc_desde_base_datos,
    inicializar_fuentes_si_no_existen,
    obtener_comparativa_materias,
    reiniciar_preparacion,
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FUENTES_DIR = os.path.join(BASE_DIR, "Fuentes")


class TestPreparacionMaterias(unittest.TestCase):

    def setUp(self):
        reiniciar_preparacion()

    def tearDown(self):
        reiniciar_preparacion()

    def test_01_cargar_xghc_puebla_materias_trabajo(self):
        """Verifica que al cargar un fichero .xghc se pueblan las 488 materias en prep_materias_trabajo."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            resultado = cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        self.assertEqual(resultado["status"], "ok")
        self.assertEqual(resultado["materias_cargadas"], 488)

        materias = listar_materias_trabajo()
        self.assertEqual(len(materias), 488)

        # Verificar una materia estándar
        m_0116 = next((m for m in materias if m["codigo"] == "0116-5-3476697623"), None)
        self.assertIsNotNone(m_0116)
        self.assertEqual(m_0116["abreviatura"], "Principios de mantenimiento electromecánico")
        self.assertEqual(m_0116["departamento"], "Procesos y Productos De Vidrio y Cerámica")
        self.assertEqual(m_0116["clave_xghc"], "#0116#5#3476697623#3306235266#1CFM,840143,GM,068#")
        self.assertEqual(m_0116["clave_itaca"], "", "La clave_itaca debe iniciar vacía al cargar .xghc")

    def test_02_comparativa_materias_claves_y_metricas(self):
        """Verifica la comparativa de materias entre ITACA y .xghc y la coincidencia de claves oficiales."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        comp = obtener_comparativa_materias()
        self.assertEqual(comp["status"], "ok")

        conteo = comp["conteo"]
        self.assertEqual(conteo["en_ambos"], 488)
        self.assertGreater(conteo["solo_itaca"], 3000)

        # Verificar coincidencia de clave en m_0116
        mats = comp["materias"]
        m_0116 = next((m for m in mats if m["codigo"] == "0116-5-3476697623"), None)
        self.assertIsNotNone(m_0116)
        self.assertEqual(m_0116["origen"], "ambos")
        self.assertTrue(m_0116["misma_clave"], "La clave de exportación de .xghc coincide con la calculada de ITACA")
        self.assertEqual(m_0116["clave_itaca"], "#0116#5#3476697623#3306235266#1CFM,840143,GM,068#")

    def test_03_actualizar_materias_reglas_a_b_c(self):
        """Verifica las 3 Reglas del procedimiento estándar para actualizar materias."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        # Modificar la clave interna de una materia para simular discrepancia
        cod_ambos = "0116-5-3476697623"
        actualizar_materia_trabajo(cod_ambos, clave_xghc="#0116#OLD_KEY#")

        # Añadir una materia ficticia que solo existe en .xghc
        cod_solo_xghc = "MAT_CUSTOM_CENTRO"
        guardar_materias_trabajo([{
            "codigo": cod_solo_xghc,
            "nombre": "Materia Proyecto Centro",
            "abreviatura": "MPC",
            "nombre_completo": "Materia Proyecto Centro",
            "departamento": "Tecnología",
            "clave_xghc": "#MPC#0#",
            "origen": "xghc"
        }])

        # Obtener un código que solo esté en ITACA
        comp_previa = obtener_comparativa_materias()
        m_solo_itaca = next(m for m in comp_previa["materias"] if m["origen"] == "solo_itaca")
        cod_solo_itaca = m_solo_itaca["codigo"]

        # Ejecutar actualización para los 3 elementos
        res = actualizar_materias_desde_seleccion([cod_ambos, cod_solo_itaca, cod_solo_xghc])

        self.assertEqual(res["status"], "ok")
        self.assertIn(cod_solo_itaca, res["anadidos"], "Regla A: se añade materia solo de ITACA")
        self.assertIn(cod_ambos, res["actualizados"], "Regla B: se actualiza clave en materia coincidente")
        self.assertIn(cod_solo_xghc, res["no_borrados_xghc"], "Regla C: materia solo en .xghc NO se borra")

        # Comprobar que en la base de datos interna se conserva el departamento de la materia en ambos
        m_ambos_db = obtener_materia_trabajo(cod_ambos)
        self.assertEqual(m_ambos_db["clave_itaca"], "#0116#5#3476697623#3306235266#1CFM,840143,GM,068#")
        self.assertEqual(m_ambos_db["departamento"], "Procesos y Productos De Vidrio y Cerámica")

        # Comprobar que la materia nueva de ITACA se insertó correctamente
        m_itaca_db = obtener_materia_trabajo(cod_solo_itaca)
        self.assertIsNotNone(m_itaca_db)

        # Comprobar que la materia solo en .xghc sigue existiendo
        m_xghc_db = obtener_materia_trabajo(cod_solo_xghc)
        self.assertIsNotNone(m_xghc_db)

    def test_04_edicion_inline_y_colision_claves(self):
        """Verifica la edición inline, el renombrado y la validación de colisiones de código."""
        guardar_materias_trabajo([
            {"codigo": "MAT-01", "nombre": "Matemáticas I", "abreviatura": "MAT1", "departamento": "Matemáticas"},
            {"codigo": "MAT-02", "nombre": "Matemáticas II", "abreviatura": "MAT2", "departamento": "Matemáticas"}
        ])

        # Renombrar MAT-01 a MAT-1ESO
        ok = actualizar_materia_trabajo("MAT-01", nuevo_codigo="MAT-1ESO", nombre="Matemáticas 1º ESO")
        self.assertTrue(ok)
        self.assertIsNone(obtener_materia_trabajo("MAT-01"))
        m_renombrada = obtener_materia_trabajo("MAT-1ESO")
        self.assertIsNotNone(m_renombrada)
        self.assertEqual(m_renombrada["nombre"], "Matemáticas 1º ESO")

        # Intento de colisión: renombrar MAT-1ESO a MAT-02 que ya existe
        with self.assertRaises(ValueError):
            actualizar_materia_trabajo("MAT-1ESO", nuevo_codigo="MAT-02")

    def test_05_exportacion_xghc_sincroniza_materias(self):
        """Verifica que al exportar a .xghc se sincronizan los nodos <materias> con sus claves."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        # Modificar nombre y clave de una materia
        cod_test = "0116-5-3476697623"
        actualizar_materia_trabajo(
            cod_test,
            nombre="Principios de Mantenimiento Editado",
            abreviatura="PME Editado",
            clave_itaca="#0116#5#3476697623#3306235266#1CFM,840143,GM,068#"
        )

        payload_gz = exportar_xghc_desde_base_datos()
        self.assertIsInstance(payload_gz, bytes)
        decomp = gzip.decompress(payload_gz)
        xml_start = decomp.find(b"<?xml")
        xml_end = decomp.rfind(b"</datosGHC>") + len(b"</datosGHC>")
        root = ET.fromstring(decomp[xml_start:xml_end].decode("latin1"))

        # Buscar el nodo <materia> exportado
        mat_node = None
        for m in root.findall(".//materia"):
            if m.findtext("nombre", "") == cod_test:
                mat_node = m
                break

        self.assertIsNotNone(mat_node)
        self.assertEqual(mat_node.findtext("abreviatura", ""), "PME Editado")
        self.assertEqual(mat_node.findtext("claveDeExportacion", ""), "#0116#5#3476697623#3306235266#1CFM,840143,GM,068#")

    def test_06_endpoints_api_materias(self):
        """Verifica los endpoints REST de la API de preparación para materias."""
        inicializar_fuentes_si_no_existen()

        # 1. GET comparativa
        comp = api_comparativa_materias()
        self.assertEqual(comp["status"], "ok")
        self.assertIn("materias", comp)

        # 2. GET listar trabajo
        mats = api_listar_materias_trabajo()
        self.assertIsInstance(mats, list)
        self.assertGreater(len(mats), 0)

        # 3. POST actualizar materias
        cod = mats[0]["codigo"]
        res_act = api_actualizar_materias({"codigos": [cod]})
        self.assertEqual(res_act["status"], "ok")

        # 4. PUT actualizar materia
        res_put = api_actualizar_materia_trabajo(cod, {"nombre": "Denominación Test API"})
        self.assertEqual(res_put["status"], "ok")


if __name__ == "__main__":
    unittest.main()
