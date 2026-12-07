"""
Pruebas automatizadas para el módulo de Sesiones (Tramos Horarios) en Antigravity Horarios:
- Carga de tramos horarios desde .xghc y almacenamiento en prep_sesiones_trabajo
- Comparativa de sesiones entre ITACA y .xghc (claves externas, misma_clave, métricas)
- Procedimiento estándar de actualización de sesiones (Reglas A, B, C)
- Edición inline de sesiones de trabajo (horas, tipo)
- Sincronización en la exportación binaria .xghc
- Funciones endpoint de la API
"""

import unittest
import os

from backend.main import (
    api_comparativa_sesiones,
    api_actualizar_sesiones,
    api_listar_sesiones_trabajo,
    api_actualizar_sesion_trabajo
)
from backend.preparacion.servicio_preparacion import (
    reiniciar_preparacion,
    cargar_xghc_a_base_datos,
    exportar_xghc_desde_base_datos,
    obtener_comparativa_sesiones,
    actualizar_sesiones_desde_seleccion,
    inicializar_fuentes_si_no_existen
)
from backend.preparacion.database_preparacion import (
    listar_sesiones_trabajo,
    actualizar_sesion_trabajo,
    guardar_fuente_datos,
    obtener_fuente_datos
)
from backend.preparacion.parser_xghc import parse_xghc

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FUENTES_DIR = os.path.join(BASE_DIR, "Fuentes")


class TestPreparacionSesiones(unittest.TestCase):

    def setUp(self):
        reiniciar_preparacion()

    def tearDown(self):
        reiniciar_preparacion()

    def test_01_cargar_xghc_puebla_sesiones_trabajo(self):
        """Verifica que al cargar un fichero .xghc se pueblan las 85 sesiones en prep_sesiones_trabajo."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            resultado = cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        self.assertEqual(resultado["status"], "ok")
        self.assertEqual(resultado["tramos_cargados"], 85)

        sesiones = listar_sesiones_trabajo()
        self.assertEqual(len(sesiones), 85)

        # Verificar sesión 1 del lunes (L_1)
        s_l1 = next((s for s in sesiones if s["codigo"] == "L_1"), None)
        self.assertIsNotNone(s_l1)
        self.assertEqual(s_l1["dia"], "L")
        self.assertEqual(int(s_l1["sesion_orden"]), 1)
        self.assertEqual(s_l1["hora_desde"], "08:00")
        self.assertEqual(s_l1["hora_hasta"], "08:55")
        self.assertIn(s_l1["tipo"], ["lectivo", "lectiva"])
        self.assertTrue(s_l1["clave_xghc"].startswith("#1713598234#L#1#08:00#08:55#"))

        # Verificar tramo mediodía del lunes (L_MEDIODIA)
        s_mediodia = next((s for s in sesiones if s["codigo"] == "L_MEDIODIA"), None)
        self.assertIsNotNone(s_mediodia)
        self.assertEqual(s_mediodia["tipo"], "mediodia")
        self.assertEqual(int(s_mediodia["sesion_orden"]), 0)

    def test_02_obtener_comparativa_sesiones(self):
        """Verifica la comparativa de sesiones entre ITACA y .xghc."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        # Cargar también fuente ITACA inicial si no existe
        inicializar_fuentes_si_no_existen()

        comp = obtener_comparativa_sesiones()
        self.assertIn("conteo", comp)
        self.assertIn("sesiones", comp)

        conteo = comp["conteo"]
        self.assertEqual(conteo["en_ambos"], 80)
        self.assertEqual(conteo["solo_itaca"], 0)
        self.assertEqual(conteo["solo_xghc"], 5)  # Los 5 mediodías
        self.assertEqual(conteo["total"], 85)

        # Comprobar que todas las 85 sesiones tienen 'dia' y 'dia_nombre' rellenos correctamente
        for s in comp["sesiones"]:
            self.assertIn(s.get("dia"), ["L", "M", "X", "J", "V"], f"Sesión {s['codigo']} sin 'dia' válido")
            self.assertIn(s.get("dia_nombre"), ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes"])

        # Comprobar que todas las 80 coincidentes tienen misma_clave == True
        ambos = [s for s in comp["sesiones"] if s["origen"] == "ambos"]
        self.assertEqual(len(ambos), 80)
        for s in ambos:
            self.assertTrue(s["misma_clave"], f"La sesión {s['codigo']} debería tener la misma clave")
            self.assertEqual(s["clave_itaca"], s["clave_xghc"])

        # Comprobar que los 5 de .xghc son mediodía
        soloxghc = [s for s in comp["sesiones"] if s["origen"] == "solo_xghc"]
        self.assertEqual(len(soloxghc), 5)
        for s in soloxghc:
            self.assertEqual(s["tipo"], "mediodia")
            self.assertIsNone(s["misma_clave"])

    def test_03_actualizar_sesiones_desde_seleccion(self):
        """Verifica la actualización estándar de sesiones respetando Reglas A, B y C."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")
        inicializar_fuentes_si_no_existen()

        # Simular que L_1 tenía una clave externa .xghc diferente
        actualizar_sesion_trabajo("L_1", clave_xghc="#CLAVE_DIFERENTE#")
        comp_antes = obtener_comparativa_sesiones()
        s_l1_antes = next(s for s in comp_antes["sesiones"] if s["codigo"] == "L_1")
        self.assertFalse(s_l1_antes["misma_clave"])
        self.assertEqual(s_l1_antes["clave_xghc"], "#CLAVE_DIFERENTE#")

        # Seleccionar L_1 (en ambos) y L_MEDIODIA (solo en xghc)
        res = actualizar_sesiones_desde_seleccion(["L_1", "L_MEDIODIA"])
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["total_actualizados"], 1)
        self.assertIn("L_1", res["actualizados"])
        # Regla C: L_MEDIODIA no se borra, se reporta en no_borrados_xghc
        self.assertEqual(res["total_no_borrados_xghc"], 1)
        self.assertIn("L_MEDIODIA", res["no_borrados_xghc"])

        # Verificar que tras actualizar, clave_xghc se ha actualizado con la clave oficial de ITACA y misma_clave es True
        comp_despues = obtener_comparativa_sesiones()
        s_l1_despues = next(s for s in comp_despues["sesiones"] if s["codigo"] == "L_1")
        self.assertTrue(s_l1_despues["misma_clave"])
        self.assertEqual(s_l1_despues["clave_xghc"], s_l1_despues["clave_itaca"])

        # Comprobar también en la base de datos de trabajo
        sesiones = listar_sesiones_trabajo()
        s_db = next(s for s in sesiones if s["codigo"] == "L_1")
        self.assertEqual(s_db["clave_xghc"], s_l1_despues["clave_itaca"])

    def test_04_edicion_inline_sesiones_trabajo(self):
        """Verifica que se pueden editar hora_desde, hora_hasta y tipo de una sesión."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        # Modificar hora y tipo de L_1
        ok = actualizar_sesion_trabajo(
            codigo="L_1",
            hora_desde="08:15",
            hora_hasta="09:10",
            tipo="recreo"
        )
        self.assertTrue(ok)

        sesiones = listar_sesiones_trabajo()
        s_l1 = next(s for s in sesiones if s["codigo"] == "L_1")
        self.assertEqual(s_l1["hora_desde"], "08:15")
        self.assertEqual(s_l1["hora_hasta"], "09:10")
        self.assertEqual(s_l1["tipo"], "recreo")

    def test_05_api_endpoints_sesiones(self):
        """Verifica las funciones directas de los endpoints REST de sesiones en FastAPI."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")
        inicializar_fuentes_si_no_existen()

        # api_comparativa_sesiones
        data_comp = api_comparativa_sesiones()
        self.assertEqual(data_comp["conteo"]["total"], 85)

        # api_listar_sesiones_trabajo
        ses_list = api_listar_sesiones_trabajo()
        self.assertEqual(len(ses_list), 85)

        # api_actualizar_sesion_trabajo
        res_put = api_actualizar_sesion_trabajo("L_2", {
            "hora_desde": "09:00",
            "hora_hasta": "09:55",
            "tipo": "lectiva"
        })
        self.assertEqual(res_put["status"], "ok")

        # api_actualizar_sesiones
        res_act = api_actualizar_sesiones({"codigos": ["L_1", "L_2"]})
        self.assertEqual(res_act["total_actualizados"], 2)

    def test_06_exportar_xghc_sincroniza_sesiones(self):
        """Verifica que las modificaciones a sesiones se sincronizan en el XML de exportación .xghc."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        # Modificar horario de L_1 a 08:05 - 09:00
        actualizar_sesion_trabajo("L_1", hora_desde="08:05", hora_hasta="09:00")

        # Exportar binario .xghc
        bin_export = exportar_xghc_desde_base_datos()
        self.assertGreater(len(bin_export), 1000)

        # Parsear el binario generado y comprobar el tramo L_1
        datos_parseados = parse_xghc(bin_export)
        tramos = datos_parseados.get("tramos", [])
        self.assertEqual(len(tramos), 85)

        tramo_l1 = next((t for t in tramos if t["dia"] == 0 and t["indice"] == 0), None)
        self.assertIsNotNone(tramo_l1)
        self.assertEqual(tramo_l1["horaEntrada"][:5], "08:05")
        self.assertEqual(tramo_l1["horaSalida"][:5], "09:00")


if __name__ == "__main__":
    unittest.main()
