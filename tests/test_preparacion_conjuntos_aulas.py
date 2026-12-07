"""
Pruebas automatizadas para el módulo de Conjuntos de Aulas en Antigravity Horarios:
- Parseo de <conjuntoDeAulas> en .xghc (general y AulasInformática)
- Población automática al inicializar fuentes
- CRUD de conjuntos (crear, renombrar, añadir/quitar aulas, eliminar; protección de general)
- Sincronización de <conjuntoDeAulas> en exportación .xghc
"""

import os
import unittest
from fastapi import HTTPException

from backend.main import (
    api_actualizar_conjunto_aulas_trabajo,
    api_agregar_aula_a_conjunto,
    api_crear_conjunto_aulas_trabajo,
    api_eliminar_aula_de_conjunto,
    api_eliminar_conjunto_aulas_trabajo,
    api_listar_conjuntos_aulas_trabajo,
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


class TestPreparacionConjuntosAulas(unittest.TestCase):

    def setUp(self):
        reiniciar_preparacion()

    def tearDown(self):
        reiniciar_preparacion()

    def test_01_inicializar_puebla_conjuntos_aulas(self):
        """Verifica que inicializar_fuentes_si_no_existen() puebla general y AulasInformática."""
        inicializar_fuentes_si_no_existen()
        conjuntos = api_listar_conjuntos_aulas_trabajo()
        self.assertEqual(len(conjuntos), 2)

        por_nombre = {c["nombre"]: c for c in conjuntos}
        self.assertIn("general", por_nombre)
        self.assertTrue(por_nombre["general"]["es_general"])
        self.assertGreater(por_nombre["general"]["num_aulas"], 50)

        self.assertIn("AulasInformática", por_nombre)
        inf = por_nombre["AulasInformática"]
        self.assertFalse(inf["es_general"])
        self.assertEqual(inf["aulas"], ["A209", "A211"])

    def test_02_crud_conjuntos_aulas_y_exportacion(self):
        """Verifica crear, renombrar, añadir/quitar aulas, proteger general y exportar .xghc."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            res_carga = cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")
        self.assertEqual(res_carga["conjuntos_aulas"], 2)

        # Proteger general frente a borrado
        with self.assertRaises(HTTPException) as ctx_del_gen:
            api_eliminar_conjunto_aulas_trabajo("general")
        self.assertEqual(ctx_del_gen.exception.status_code, 400)

        # Crear conjunto
        res_crear = api_crear_conjunto_aulas_trabajo({"nombre": "TalleresFP"})
        self.assertEqual(res_crear["status"], "ok")
        self.assertEqual(len(api_listar_conjuntos_aulas_trabajo()), 3)

        # Añadir aula y renombrar
        res_add = api_agregar_aula_a_conjunto("TalleresFP", {"aula": "E001"})
        self.assertEqual(res_add["conjunto"]["aulas"], ["E001"])

        res_ren = api_actualizar_conjunto_aulas_trabajo("TalleresFP", {"nombre": "TalleresElectricidad"})
        self.assertEqual(res_ren["conjunto"]["nombre"], "TalleresElectricidad")

        # Exportar a .xghc y comprobar
        bytes_xghc = exportar_xghc_desde_base_datos()
        datos_exp = parse_xghc(bytes_xghc)
        ca_xml = {c["nombre"]: c for c in datos_exp["conjuntos_aulas"]}
        self.assertIn("TalleresElectricidad", ca_xml)
        self.assertEqual(ca_xml["TalleresElectricidad"]["aulas"], ["E001"])
        self.assertEqual(ca_xml["AulasInformática"]["aulas"], ["A209", "A211"])

        # Quitar aula y eliminar conjunto
        res_rm = api_eliminar_aula_de_conjunto("TalleresElectricidad", "E001")
        self.assertEqual(res_rm["conjunto"]["num_aulas"], 0)

        res_del = api_eliminar_conjunto_aulas_trabajo("TalleresElectricidad")
        self.assertEqual(res_del["status"], "ok")
        self.assertEqual(len(api_listar_conjuntos_aulas_trabajo()), 2)


if __name__ == "__main__":
    unittest.main()
