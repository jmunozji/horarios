"""
Pruebas automatizadas para el módulo de Departamentos en Antigravity Horarios:
- Población automática de departamentos al arrancar desde .xghc
- Carga de departamentos desde .xghc
- CRUD de departamentos (crear, renombrar con propagación en cascada a docentes, eliminar)
- Inclusión de departamentos en obtener_recursos_disponibles()
- Sincronización de <departamentos> en exportación .xghc
"""

import gzip
import os
import unittest
import xml.etree.ElementTree as ET

from backend.main import (
    api_actualizar_departamento_trabajo,
    api_asignar_profesor_departamento,
    api_crear_departamento_trabajo,
    api_eliminar_departamento_trabajo,
    api_listar_departamentos_trabajo,
    api_quitar_profesor_departamento,
)
from backend.preparacion.database_preparacion import (
    guardar_docentes_trabajo,
    listar_departamentos_trabajo,
    listar_docentes_trabajo,
)
from backend.preparacion.parser_xghc import parse_xghc
from backend.preparacion.servicio_preparacion import (
    cargar_xghc_a_base_datos,
    exportar_xghc_desde_base_datos,
    inicializar_fuentes_si_no_existen,
    obtener_recursos_disponibles,
    reiniciar_preparacion,
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FUENTES_DIR = os.path.join(BASE_DIR, "Fuentes")


class TestPreparacionDepartamentos(unittest.TestCase):

    def setUp(self):
        reiniciar_preparacion()

    def tearDown(self):
        reiniciar_preparacion()

    def test_01_inicializar_fuentes_puebla_departamentos(self):
        """Verifica que inicializar_fuentes_si_no_existen() puebla los 22 departamentos del .xghc."""
        inicializar_fuentes_si_no_existen()
        dptos = listar_departamentos_trabajo()
        self.assertEqual(len(dptos), 22)
        nombres = {d["nombre"] for d in dptos}
        self.assertIn("Matemàtiques", nombres)
        self.assertIn("Física i Química", nombres)

    def test_02_recursos_incluye_departamentos(self):
        """Verifica que obtener_recursos_disponibles() devuelve la lista de departamentos."""
        inicializar_fuentes_si_no_existen()
        recursos = obtener_recursos_disponibles()
        self.assertIn("departamentos", recursos)
        self.assertEqual(len(recursos["departamentos"]), 22)

    def test_03_crud_departamentos_y_cascada_docentes(self):
        """Verifica creación, renombrado en cascada a docentes y eliminación de departamentos."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            res_carga = cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")
        self.assertEqual(res_carga["departamentos"], 22)

        # Crear nuevo departamento vía endpoint
        res_crear = api_crear_departamento_trabajo({"nombre": "Robòtica i IA"})
        self.assertEqual(res_crear["status"], "ok")
        self.assertEqual(len(api_listar_departamentos_trabajo()), 23)

        # Asignar departamento a un docente y renombrar el departamento
        guardar_docentes_trabajo([{
            "codigo": "DOC_TEST_DPTO",
            "nombre": "Docente Prueba",
            "departamento": "Robòtica i IA",
            "origen": "xghc",
            "seleccionado": 1,
        }])

        res_upd = api_actualizar_departamento_trabajo(
            "Robòtica i IA",
            {"nuevo_codigo": "Informàtica i Robòtica", "nombre": "Informàtica i Robòtica"},
        )
        self.assertEqual(res_upd["status"], "ok")

        doc = next(d for d in listar_docentes_trabajo() if d["codigo"] == "DOC_TEST_DPTO")
        self.assertEqual(doc["departamento"], "Informàtica i Robòtica")

        # Exportar a .xghc y comprobar que <departamentos> incluye el renombrado
        bytes_xghc = exportar_xghc_desde_base_datos()
        datos_exp = parse_xghc(bytes_xghc)
        deps_xml = [d["nombre"] for d in datos_exp.get("departamentos", [])]
        self.assertIn("Informàtica i Robòtica", deps_xml)
        self.assertNotIn("Robòtica i IA", deps_xml)

        # Eliminar departamento
        res_del = api_eliminar_departamento_trabajo("Informàtica i Robòtica")
        self.assertEqual(res_del["status"], "ok")
        self.assertEqual(len(api_listar_departamentos_trabajo()), 22)

    def test_04_asignar_y_quitar_profesores_departamento(self):
        """Verifica el recuento de profesores y añadir/quitar docentes en un departamento."""
        inicializar_fuentes_si_no_existen()
        dptos = {d["codigo"]: d for d in api_listar_departamentos_trabajo()}
        inf = dptos["Informàtica"]
        num_inicial = inf["num_profesores"]
        self.assertGreater(num_inicial, 0)

        # Crear docente de prueba sin departamento y asignarlo a Informàtica
        guardar_docentes_trabajo([{
            "codigo": "DOC_DPTO_MGR",
            "abreviatura": "DDM",
            "nombre_completo": "Docente Prueba Dpto",
            "departamento": "",
            "origen": "xghc",
            "seleccionado": 1,
        }])
        res_add = api_asignar_profesor_departamento("Informàtica", {"profesor": "DOC_DPTO_MGR"})
        self.assertEqual(res_add["status"], "ok")
        self.assertEqual(res_add["departamento"]["num_profesores"], num_inicial + 1)

        # Quitar docente del departamento
        res_rm = api_quitar_profesor_departamento("Informàtica", "DOC_DPTO_MGR")
        self.assertEqual(res_rm["status"], "ok")
        self.assertEqual(res_rm["departamento"]["num_profesores"], num_inicial)


if __name__ == "__main__":
    unittest.main()
