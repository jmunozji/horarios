"""
Pruebas automatizadas para el módulo de Ocupaciones en Antigravity Horarios:
- Carga de ocupaciones/tareas desde .xghc y almacenamiento en prep_ocupaciones_trabajo
- Preservación de restricciones semanales (plantilla_json)
- Comparativa de ocupaciones entre ITACA y .xghc (claves externas, misma_clave, métricas)
- Procedimiento estándar de actualización de ocupaciones (Reglas A, B, C)
- Edición inline de ocupaciones de trabajo (renombrar)
- Sincronización en la exportación binaria .xghc de los nodos <tareas>
- Funciones endpoint de la API REST
"""

import gzip
import os
import unittest
import xml.etree.ElementTree as ET

from backend.main import (
    api_actualizar_ocupacion_trabajo,
    api_actualizar_ocupaciones,
    api_comparativa_ocupaciones,
    api_listar_ocupaciones_trabajo,
)
from backend.preparacion.database_preparacion import (
    actualizar_ocupacion_trabajo,
    guardar_ocupaciones_trabajo,
    listar_ocupaciones_trabajo,
    obtener_ocupacion_trabajo,
)
from backend.preparacion.servicio_preparacion import (
    actualizar_ocupaciones_desde_seleccion,
    cargar_xghc_a_base_datos,
    exportar_xghc_desde_base_datos,
    inicializar_fuentes_si_no_existen,
    obtener_comparativa_ocupaciones,
    reiniciar_preparacion,
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FUENTES_DIR = os.path.join(BASE_DIR, "Fuentes")


class TestPreparacionOcupaciones(unittest.TestCase):

    def setUp(self):
        reiniciar_preparacion()

    def tearDown(self):
        reiniciar_preparacion()

    def test_01_cargar_xghc_puebla_ocupaciones_trabajo(self):
        """Verifica que al cargar un fichero .xghc se pueblan las 50 tareas y se guardan las plantillas."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            resultado = cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        self.assertEqual(resultado["status"], "ok")
        self.assertEqual(resultado["ocupaciones_cargadas"], 50)

        ocupaciones = listar_ocupaciones_trabajo()
        self.assertEqual(len(ocupaciones), 50)

        # Verificar tarea estándar "3249454" (Guardia)
        t_3249454 = next((o for o in ocupaciones if o["codigo"] == "3249454"), None)
        self.assertIsNotNone(t_3249454)
        self.assertEqual(t_3249454["nombre"], "GUARDIA")
        self.assertTrue(t_3249454["clave_xghc"].startswith("#3249454#"))

        # Verificar tarea personalizada de centro "G" (Guardias)
        t_g = next((o for o in ocupaciones if o["codigo"] == "G"), None)
        self.assertIsNotNone(t_g)
        self.assertTrue(t_g["clave_xghc"].startswith("#3249454#"))

        # Verificar que se preserva la plantilla de restricciones
        self.assertTrue(bool(t_3249454["plantilla_json"]))

    def test_02_obtener_comparativa_ocupaciones(self):
        """Verifica la comparativa de ocupaciones entre ITACA y .xghc."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        inicializar_fuentes_si_no_existen()

        comp = obtener_comparativa_ocupaciones()
        self.assertEqual(comp["status"], "ok")
        conteo = comp["conteo"]

        self.assertEqual(conteo["en_ambos"], 50)
        self.assertEqual(conteo["solo_xghc"], 0)
        self.assertEqual(conteo["solo_itaca"], 60)
        self.assertEqual(conteo["total"], 110)

        # Los 50 coincidentes deben tener misma_clave == True
        ambos = [o for o in comp["ocupaciones"] if o["origen"] == "ambos"]
        self.assertEqual(len(ambos), 50)
        for o in ambos:
            self.assertTrue(o["misma_clave"], f"Ocupación {o['codigo']} no tiene misma clave")
            self.assertEqual(o["clave_itaca"].strip(), o["clave_xghc"].strip())

        # Verificar detección inteligente de alias en tareas de centro
        xarxa = next((o for o in ambos if o["codigo"] == "XARXA"), None)
        self.assertIsNotNone(xarxa)
        self.assertTrue(xarxa["es_alias"])
        self.assertIn("LECTIVAS AUTORIZADAS", xarxa["alias_de"])

        g_ocup = next((o for o in ambos if o["codigo"] == "G"), None)
        self.assertIsNotNone(g_ocup)
        self.assertTrue(g_ocup["es_alias"])
        self.assertIn("GUARDIA", g_ocup["alias_de"])

    def test_03_actualizar_ocupaciones_desde_seleccion(self):
        """Verifica el procedimiento estándar de actualización (Reglas A, B, C)."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        inicializar_fuentes_si_no_existen()

        # Insertar una ocupación ficticia exclusiva de .xghc para verificar la Regla C
        guardar_ocupaciones_trabajo([{
            "codigo": "OCUP_SOLO_XGHC",
            "nombre": "Ocupación Solo XGHC",
            "origen": "xghc",
            "seleccionado": 1
        }])

        comp = obtener_comparativa_ocupaciones()
        ocup_itaca = next(o for o in comp["ocupaciones"] if o["origen"] == "solo_itaca")
        ocup_xghc = next(o for o in comp["ocupaciones"] if o["codigo"] == "OCUP_SOLO_XGHC")

        codigos = ["3249454", ocup_itaca["codigo"], ocup_xghc["codigo"]]
        res = actualizar_ocupaciones_desde_seleccion(codigos)

        self.assertEqual(res["status"], "ok")
        self.assertIn("3249454", res["actualizados"])
        self.assertIn(ocup_itaca["codigo"], res["anadidos"])
        self.assertIn("OCUP_SOLO_XGHC", res["no_borrados_xghc"])

        # Verificar que la ocupación nueva de ITACA ahora está en la BD interna
        anadida = obtener_ocupacion_trabajo(ocup_itaca["codigo"])
        self.assertIsNotNone(anadida)
        self.assertEqual(anadida["clave_itaca"], ocup_itaca["clave_itaca"])

    def test_04_edicion_inline_ocupacion_trabajo(self):
        """Verifica la edición inline (renombrado) de una ocupación de trabajo."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        o_antes = obtener_ocupacion_trabajo("G")
        self.assertIsNotNone(o_antes)

        ok = actualizar_ocupacion_trabajo("G", nombre="Guardias de Recreo y Pasillos")
        self.assertTrue(ok)

        o_despues = obtener_ocupacion_trabajo("G")
        self.assertEqual(o_despues["nombre"], "Guardias de Recreo y Pasillos")

    def test_05_exportar_xghc_sincroniza_tareas(self):
        """Verifica que al exportar a .xghc se sincronizan las etiquetas <nombre> y <claveDeExportacion> en <tareas>."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        # Modificar el nombre de la tarea "G"
        actualizar_ocupacion_trabajo("G", nombre="GUARDIA RECREO EDITADA")

        contenido_exportado = exportar_xghc_desde_base_datos()
        from backend.preparacion.parser_xghc import parse_xghc
        parsed = parse_xghc(contenido_exportado)
        tareas = parsed.get("tareas", [])
        self.assertTrue(len(tareas) >= 50)

        t_editada = next((t for t in tareas if t["nombre"] == "G"), None)
        self.assertIsNotNone(t_editada, "No se encontró la tarea editada en el XGHC exportado")
        self.assertEqual(t_editada["nombreCompleto"], "GUARDIA RECREO EDITADA")

    def test_06_endpoints_api_ocupaciones(self):
        """Verifica que las funciones de endpoint FastAPI funcionan correctamente."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        inicializar_fuentes_si_no_existen()

        # 1. GET comparativa
        resp_comp = api_comparativa_ocupaciones()
        self.assertEqual(resp_comp["status"], "ok")
        self.assertIn("ocupaciones", resp_comp)
        self.assertEqual(resp_comp["conteo"]["total"], 110)

        # 2. GET ocupaciones trabajo (con enriquecimiento de vinculación ITACA)
        resp_list = api_listar_ocupaciones_trabajo()
        self.assertEqual(len(resp_list), 50)
        t_xarxa = next(t for t in resp_list if t["codigo"] == "XARXA")
        self.assertIn("vinculacion_itaca", t_xarxa)
        self.assertEqual(t_xarxa["vinculacion_itaca"]["estado"], "sincronizada")
        self.assertEqual(t_xarxa["vinculacion_itaca"]["nombre_oficial"], "LECTIVAS AUTORIZADAS")

        # 3. PUT ocupacion trabajo
        resp_put = api_actualizar_ocupacion_trabajo("G", {"nombre": "Guardia General"})
        self.assertEqual(resp_put["status"], "ok")
        self.assertEqual(resp_put["codigo"], "G")
        o_actualizada = obtener_ocupacion_trabajo("G")
        self.assertEqual(o_actualizada["nombre"], "Guardia General")

        # 4. POST actualizar ocupaciones
        resp_act = api_actualizar_ocupaciones({"codigos": ["3249454", "G"]})
        self.assertEqual(resp_act["status"], "ok")
        self.assertEqual(resp_act["total_actualizados"], 2)

    def test_07_propagacion_en_cascada_ocupaciones(self):
        """
        Verifica que al actualizar una ocupación oficial (ej. LECTIVAS AUTORIZADAS),
        todas las tareas de centro que compartían la clave anterior (ej. XARXA, CONVIVENCIA)
        se actualizan automáticamente en cascada a la nueva clave oficial.
        """
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        inicializar_fuentes_si_no_existen()

        # Comprobar claves iniciales de XARXA y CONVIVENCIA (#3249479#LECTIVAS AUTORIZADAS#5#)
        xarxa_ini = obtener_ocupacion_trabajo("XARXA")
        self.assertIsNotNone(xarxa_ini)
        clave_antigua = xarxa_ini["clave_xghc"]
        self.assertEqual(clave_antigua, "#3249479#LECTIVAS AUTORIZADAS#5#")

        # Simular que en ITACA la ocupación oficial de LECTIVAS AUTORIZADAS cambia de ID (de 3249479 a 4249479)
        from backend.preparacion.servicio_preparacion import obtener_fuente_datos, guardar_fuente_datos
        itaca = obtener_fuente_datos("itaca")
        itaca_ocup = itaca.get("ocupaciones", [])
        for o in itaca_ocup:
            if o.get("ocupacion_id") == "3249479":
                o["ocupacion_id"] = "4249479"
        guardar_fuente_datos("itaca", "EntidadesHorario202606271.xml", itaca)

        # 1. En la comparativa, XARXA debe detectarse inteligentemente como alias con clave desactualizada
        comp = obtener_comparativa_ocupaciones()
        xarxa_comp = next(o for o in comp["ocupaciones"] if o["codigo"] == "XARXA")
        self.assertEqual(xarxa_comp["origen"], "ambos")
        self.assertFalse(xarxa_comp["misma_clave"])
        self.assertTrue(xarxa_comp["es_alias"])
        self.assertEqual(xarxa_comp["clave_itaca"], "#4249479#LECTIVAS AUTORIZADAS#5#")

        # 2. Actualizar solo la ocupación oficial "3249479" (SIN incluir "XARXA" ni "CONVIVENCIA" en la selección)
        res = actualizar_ocupaciones_desde_seleccion(["3249479"])
        self.assertEqual(res["status"], "ok")
        self.assertIn("3249479", res["actualizados"])

        # Verificar que se reportó la propagación en cascada
        self.assertGreater(res["total_actualizados_cascada"], 0)
        self.assertTrue(any("XARXA" in item for item in res["actualizados_cascada"]))
        self.assertTrue(any("CONVIVENCIA" in item for item in res["actualizados_cascada"]))

        # 3. Comprobar que en la base de datos interna, XARXA ahora tiene la nueva clave y conserva su plantilla
        xarxa_fin = obtener_ocupacion_trabajo("XARXA")
        self.assertEqual(xarxa_fin["clave_xghc"], "#4249479#LECTIVAS AUTORIZADAS#5#")
        self.assertEqual(xarxa_fin["clave_itaca"], "#4249479#LECTIVAS AUTORIZADAS#5#")
        self.assertEqual(xarxa_fin["plantilla_json"], xarxa_ini["plantilla_json"])


if __name__ == "__main__":
    unittest.main()

