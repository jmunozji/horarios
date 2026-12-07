"""
Pruebas automatizadas para el módulo de Reuniones en Antigravity Horarios:
- Parseo de <reuniones> en .xghc
- Población automática al inicializar fuentes (30 reuniones)
- CRUD de reuniones (crear, editar propiedades, eliminar)
- Añadir y quitar profesores en una reunión
- Sincronización de <reuniones> en exportación .xghc
"""

import os
import unittest
from fastapi import HTTPException

from backend.main import (
    api_actualizar_reunion_trabajo,
    api_agregar_integrante_reunion,
    api_crear_reunion_trabajo,
    api_eliminar_integrante_reunion,
    api_eliminar_reunion_trabajo,
    api_listar_reuniones_trabajo,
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


class TestPreparacionReuniones(unittest.TestCase):

    def setUp(self):
        reiniciar_preparacion()

    def tearDown(self):
        reiniciar_preparacion()

    def test_01_inicializar_puebla_reuniones(self):
        """Verifica que inicializar_fuentes_si_no_existen() puebla las 30 reuniones del .xghc."""
        inicializar_fuentes_si_no_existen()
        reuniones = api_listar_reuniones_trabajo()
        self.assertEqual(len(reuniones), 30)

        por_nombre = {r["nombre"]: r for r in reuniones}
        ed = por_nombre["Equip directiu"]
        self.assertEqual(ed["num_profesores"], 7)
        self.assertEqual(ed["numero_reuniones"], 1)
        self.assertTrue(ed["lectiva"])
        self.assertFalse(ed["doble_duracion"])
        self.assertEqual(ed["tramos_fijados"], 1)

        acr = por_nombre["AcreditaInformatica"]
        self.assertEqual(acr["num_profesores"], 3)
        self.assertFalse(acr["lectiva"])

    def test_02_crud_reuniones_integrantes_y_exportacion(self):
        """Verifica crear, editar propiedades, añadir/quitar profesores, exportar .xghc y eliminar."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            res_carga = cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")
        self.assertEqual(res_carga["reuniones"], 30)

        # 1. Crear reunión manual
        res_crear = api_crear_reunion_trabajo({"nombre": "Coord_TIC"})
        self.assertEqual(res_crear["status"], "ok")
        self.assertEqual(len(api_listar_reuniones_trabajo()), 31)

        # 2. Actualizar propiedades
        res_upd = api_actualizar_reunion_trabajo("Coord_TIC", {
            "numero_reuniones": 2,
            "lectiva": True,
            "doble_duracion": True,
            "tipo_tarea": "RDP",
        })
        self.assertEqual(res_upd["status"], "ok")
        self.assertEqual(res_upd["reunion"]["numero_reuniones"], 2)
        self.assertTrue(res_upd["reunion"]["lectiva"])
        self.assertTrue(res_upd["reunion"]["doble_duracion"])

        # 3. Añadir profesor y evitar duplicados
        res_add = api_agregar_integrante_reunion("Coord_TIC", {"profesor": "JMJ"})
        self.assertEqual(res_add["reunion"]["num_profesores"], 1)

        with self.assertRaises(HTTPException) as ctx_dup:
            api_agregar_integrante_reunion("Coord_TIC", {"profesor": "JMJ"})
        self.assertEqual(ctx_dup.exception.status_code, 400)

        # 4. Exportar .xghc y verificar nodo <reunion>
        bytes_xghc = exportar_xghc_desde_base_datos()
        datos_exp = parse_xghc(bytes_xghc)
        reun_xml = next(r for r in datos_exp["reuniones"] if r["nombre"] == "Coord_TIC")
        self.assertEqual(reun_xml["numeroDeReuniones"], 2)
        self.assertTrue(reun_xml["lectiva"])
        self.assertTrue(reun_xml["dobleDuracion"])
        self.assertEqual(reun_xml["tipoDeTarea"], "RDP")
        self.assertEqual(reun_xml["integrantes"], ["JMJ"])

        # 5. Quitar profesor y eliminar reunión
        res_del_int = api_eliminar_integrante_reunion("Coord_TIC", "JMJ")
        self.assertEqual(res_del_int["reunion"]["num_profesores"], 0)

        res_del = api_eliminar_reunion_trabajo("Coord_TIC")
        self.assertEqual(res_del["status"], "ok")
        self.assertEqual(len(api_listar_reuniones_trabajo()), 30)


if __name__ == "__main__":
    unittest.main()
