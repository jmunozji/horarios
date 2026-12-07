"""
Pruebas automatizadas para el módulo de Actividades Complementarias en Antigravity Horarios:
- Parseo de <complementarias> en .xghc (548 registros)
- Agrupación doble: por_ocupacion y por_profesor
- CRUD de complementarias (crear, editar parámetros, eliminar)
- Sincronización de <complementarias> en exportación .xghc
"""

import os
import unittest

from backend.main import (
    api_actualizar_complementaria_trabajo,
    api_crear_complementaria_trabajo,
    api_eliminar_complementaria_trabajo,
    api_listar_complementarias_trabajo,
)
from backend.preparacion.parser_xghc import parse_xghc
from backend.preparacion.servicio_preparacion import (
    cargar_xghc_a_base_datos,
    exportar_xghc_desde_base_datos,
    inicializar_fuentes_si_no_existen,
    reiniciar_preparacion,
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FUENTES_DIR = os.path.join(BASE_DIR, "Fuentes")


class TestPreparacionComplementarias(unittest.TestCase):

    def setUp(self):
        reiniciar_preparacion()

    def tearDown(self):
        reiniciar_preparacion()

    def test_01_inicializar_y_agrupaciones(self):
        """Verifica la carga de las 548 complementarias y las agrupaciones por ocupación y profesor."""
        inicializar_fuentes_si_no_existen()
        res = api_listar_complementarias_trabajo()
        self.assertEqual(res["total"], 548)
        self.assertGreater(len(res["por_ocupacion"]), 5)
        self.assertGreater(len(res["por_profesor"]), 50)

        # Verificar que un grupo por ocupación tiene profes y total_sesiones
        por_oc = {g["codigo"]: g for g in res["por_ocupacion"]}
        self.assertIn("3249456", por_oc)
        self.assertGreater(por_oc["3249456"]["num_profesores"], 1)
        self.assertGreater(por_oc["3249456"]["total_sesiones"], 0)

    def test_02_crud_complementarias_y_exportacion_xghc(self):
        """Verifica añadir, editar parámetros, exportar a .xghc y eliminar una complementaria."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            res_carga = cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")
        self.assertEqual(res_carga["complementarias"], 548)

        # 1. Crear nueva asignación
        res_crear = api_crear_complementaria_trabajo({
            "tarea": "3249476",
            "profesor": "JMJ",
            "num_sesiones": 3,
            "max_diario": 2,
            "min_diario": 1,
            "discontinuos": False,
            "lectiva": True,
        })
        self.assertEqual(res_crear["status"], "ok")
        comp_id = res_crear["complementaria"]["id"]
        self.assertEqual(api_listar_complementarias_trabajo()["total"], 549)

        # 2. Actualizar parámetros
        res_upd = api_actualizar_complementaria_trabajo(comp_id, {
            "num_sesiones": 4,
            "max_diario": 4,
            "lectiva": False,
        })
        self.assertEqual(res_upd["status"], "ok")

        # 3. Exportar a .xghc y verificar
        bytes_xghc = exportar_xghc_desde_base_datos()
        datos_exp = parse_xghc(bytes_xghc)
        self.assertEqual(len(datos_exp["complementarias"]), 549)
        nuevas = [c for c in datos_exp["complementarias"] if c["tarea"] == "3249476" and c["profesor"] == "JMJ"]
        self.assertEqual(len(nuevas), 1)
        self.assertEqual(nuevas[0]["numSesiones"], 4.0)
        self.assertEqual(nuevas[0]["numMaximoDeSesiones"], 4)
        self.assertFalse(nuevas[0]["lectiva"])
        self.assertFalse(nuevas[0]["admitirBloquesDiscontinuos"])

        # 4. Eliminar
        res_del = api_eliminar_complementaria_trabajo(comp_id)
        self.assertEqual(res_del["status"], "ok")
        self.assertEqual(api_listar_complementarias_trabajo()["total"], 548)


if __name__ == "__main__":
    unittest.main()
