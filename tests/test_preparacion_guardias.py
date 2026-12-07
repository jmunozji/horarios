"""
Pruebas automatizadas para el módulo de Servicios de Guardias en Antigravity Horarios:
- Parseo de <guardias> en .xghc
- Población automática al inicializar fuentes
- Cálculo de los 3 indicadores clave (num_profesores, guardias_asignadas, huecos_cubrir)
- Añadir, modificar sesiones y eliminar profesores en una guardia
- Sincronización de <guardias><integrantes> en exportación .xghc
"""

import os
import unittest
from fastapi import HTTPException

from backend.main import (
    api_actualizar_integrante_guardia,
    api_agregar_integrante_guardia,
    api_eliminar_integrante_guardia,
    api_listar_guardias_trabajo,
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


class TestPreparacionGuardias(unittest.TestCase):

    def setUp(self):
        reiniciar_preparacion()

    def tearDown(self):
        reiniciar_preparacion()

    def test_01_inicializar_y_metricas_guardias(self):
        """Verifica la población automática y los 3 indicadores (profesores, asignadas, huecos)."""
        inicializar_fuentes_si_no_existen()
        guardias = api_listar_guardias_trabajo()
        self.assertEqual(len(guardias), 9)

        por_nombre = {g["nombre"]: g for g in guardias}

        aula_conv = por_nombre["AulaConvivència"]
        self.assertEqual(aula_conv["num_profesores"], 11)
        self.assertEqual(aula_conv["guardias_asignadas"], 25)
        self.assertEqual(aula_conv["huecos_cubrir"], 25)
        self.assertEqual(aula_conv["diferencia"], 0)

        pati = por_nombre["Pati"]
        self.assertEqual(pati["num_profesores"], 0)
        self.assertEqual(pati["guardias_asignadas"], 0)
        self.assertEqual(pati["huecos_cubrir"], 45)
        self.assertEqual(pati["diferencia"], -45)

        mati = por_nombre["Matí"]
        self.assertEqual(mati["num_profesores"], 111)
        self.assertEqual(mati["guardias_asignadas"], 249)
        self.assertEqual(mati["huecos_cubrir"], 249)

        vesprada = por_nombre["Vesprada"]
        self.assertEqual(vesprada["num_profesores"], 58)
        self.assertEqual(vesprada["guardias_asignadas"], 113)
        self.assertEqual(vesprada["huecos_cubrir"], 113)

        ed = por_nombre["EquipoDirectivo"]
        self.assertEqual(ed["num_profesores"], 7)
        self.assertEqual(ed["guardias_asignadas"], 61)
        self.assertEqual(ed["huecos_cubrir"], 61)

    def test_02_crud_integrantes_y_exportacion_xghc(self):
        """Verifica añadir, editar sesiones y eliminar profesores, y su reflejo en .xghc."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            res_carga = cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")
        self.assertEqual(res_carga["guardias"], 9)

        # 1. Añadir profesor a Pati (que empieza con 0 integrantes)
        res_add = api_agregar_integrante_guardia("Pati", {"profesor": "MRG", "numeroDeGuardias": 2})
        self.assertEqual(res_add["status"], "ok")
        self.assertEqual(res_add["guardia"]["num_profesores"], 1)
        self.assertEqual(res_add["guardia"]["guardias_asignadas"], 2)
        self.assertEqual(res_add["guardia"]["huecos_cubrir"], 45)

        # Duplicado debe fallar con 400
        with self.assertRaises(HTTPException) as ctx_dup:
            api_agregar_integrante_guardia("Pati", {"profesor": "MRG", "numeroDeGuardias": 1})
        self.assertEqual(ctx_dup.exception.status_code, 400)

        # 2. Actualizar número de sesiones de MRG en Pati
        res_upd = api_actualizar_integrante_guardia("Pati", "MRG", {"numeroDeGuardias": 4})
        self.assertEqual(res_upd["status"], "ok")
        self.assertEqual(res_upd["guardia"]["guardias_asignadas"], 4)

        # 3. Exportar a .xghc y comprobar que Pati tiene a MRG con 4 guardias
        bytes_xghc = exportar_xghc_desde_base_datos()
        datos_exp = parse_xghc(bytes_xghc)
        pati_xml = next(g for g in datos_exp["guardias"] if g["nombre"] == "Pati")
        self.assertEqual(len(pati_xml["integrantes"]), 1)
        self.assertEqual(pati_xml["integrantes"][0]["profesor"], "MRG")
        self.assertEqual(pati_xml["integrantes"][0]["numeroDeGuardias"], 4)

        # 4. Eliminar profesor de Pati
        res_del = api_eliminar_integrante_guardia("Pati", "MRG")
        self.assertEqual(res_del["status"], "ok")
        self.assertEqual(res_del["guardia"]["num_profesores"], 0)
        self.assertEqual(res_del["guardia"]["guardias_asignadas"], 0)


if __name__ == "__main__":
    unittest.main()
