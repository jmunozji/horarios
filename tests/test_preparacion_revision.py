"""
Pruebas automatizadas para el módulo de Revisión de Preparación (.xghc):
- Consultas de cantidad de Horarios de Grupos y Horarios de Profesores sobre el .xghc
- Detección de nivel UECO (EESOA), modalidades Presencial/Semipresencial y roles (Tutor FP, Equipo Directivo)
- Desglose por grupo y profesor y reactividad ante cambios en sesiones lectivas
- Ruta HTML /revision y correspondencia con endpoints REST
"""

import unittest
from fastapi import HTTPException

from backend.main import (
    api_actualizar_sesion_lectiva,
    api_preparacion_revision_cantidad,
    api_preparacion_revision_cantidad_detalle,
    serve_revision,
)
from backend.preparacion.database_preparacion import listar_sesiones_lectivas_trabajo
from backend.preparacion.servicio_preparacion import (
    inicializar_fuentes_si_no_existen,
    reiniciar_preparacion,
)


class TestPreparacionRevision(unittest.TestCase):
    def setUp(self):
        reiniciar_preparacion()
        inicializar_fuentes_si_no_existen()

    def tearDown(self):
        reiniciar_preparacion()

    def test_01_revision_cantidad_grupos_y_profesores(self):
        from backend.config_parametros import cargar_parametros

        params = cargar_parametros()
        ueco_cfg = next((n for n in params.get("horas_por_nivel", []) if n.get("nivel") == "UECO"), {})
        ueco_esp = ueco_cfg.get("horas_presencial", 30)

        data = api_preparacion_revision_cantidad()
        resumen = data["resumen"]

        self.assertEqual(resumen["totalGrupos"], 82)
        self.assertEqual(resumen["totalProfesores"], 178)

        grp_map = {g["grupo"]: g for g in data["grupos"]}
        self.assertEqual(grp_map["1ESOA"]["horasAsignadas"], 30)
        self.assertEqual(grp_map["1ESOA"]["horasEsperadas"], 30)
        self.assertEqual(grp_map["1ESOA"]["estado"], "OK")

        self.assertEqual(grp_map["1BACA"]["horasAsignadas"], 32)
        self.assertEqual(grp_map["1BACA"]["horasEsperadas"], 32)
        self.assertEqual(grp_map["1BACA"]["estado"], "OK")

        self.assertEqual(grp_map["EESOA"]["nivel"], "UECO")
        self.assertEqual(grp_map["EESOA"]["horasAsignadas"], 25)
        self.assertEqual(grp_map["EESOA"]["horasEsperadas"], ueco_esp)
        self.assertEqual(
            grp_map["EESOA"]["estado"],
            "OK" if ueco_esp == 25 else "DEFICIT",
        )

        prof_map = {p["id"]: p for p in data["profesores"]}
        self.assertEqual(prof_map["26ADMPS1"]["lectivas"], 18)
        self.assertEqual(prof_map["26ADMPS1"]["guardias"], 3)
        self.assertEqual(prof_map["26ADMPS1"]["atencionFamilias"], 1)
        self.assertEqual(prof_map["26ADMPS1"]["autorizadas"], 2)
        self.assertEqual(prof_map["26ADMPS1"]["totalPresencia"], 24)
        self.assertEqual(prof_map["26ADMPS1"]["permanenciaEsperada"], 25)
        self.assertEqual(prof_map["26ADMPS1"]["estado"], "DEFICIT")

        self.assertEqual(prof_map["26MAT2"]["totalPresencia"], 25)
        self.assertEqual(prof_map["26MAT2"]["estado"], "OK")

        self.assertTrue(prof_map["26COMPT1"]["tutorFP"])
        self.assertEqual(prof_map["26COMPT1"]["guardiasEsperadas"], 2)

    def test_02_detalle_grupo_y_profesor_y_ruta_html(self):
        resp_html = serve_revision()
        self.assertTrue(resp_html.path.endswith("revision.html"))
        self.assertIn("no-store", resp_html.headers.get("cache-control", ""))

        det_g = api_preparacion_revision_cantidad_detalle("grupo", "1ESOA")
        self.assertEqual(det_g["tipo"], "grupo")
        self.assertEqual(det_g["horasCalculadas"], 30)
        self.assertGreater(len(det_g["sesiones"]), 0)

        det_p = api_preparacion_revision_cantidad_detalle("profesor", "26COMPT1")
        self.assertEqual(det_p["tipo"], "profesor")
        self.assertGreater(len(det_p["sesiones"]), 0)
        self.assertGreater(len(det_p["guardias"]), 0)

        with self.assertRaises(HTTPException):
            api_preparacion_revision_cantidad_detalle("grupo", "NO_EXISTE_XYZ")

    def test_03_reactividad_tras_modificar_sesion_lectiva(self):
        ses_1esoa = [
            s for s in listar_sesiones_lectivas_trabajo(solo_seleccionados=True)
            if s.get("grupo") == "1ESOA" and not s.get("bloque_simultaneo")
        ]
        self.assertGreater(len(ses_1esoa), 0)
        objetivo = ses_1esoa[0]
        dur_orig = float(objetivo["duracion_semanal"])

        # Añadir +1h de duración semanal modificando distribución
        api_actualizar_sesion_lectiva(objetivo["id"], {"tmp": "1" * int(dur_orig + 1)})

        data = api_preparacion_revision_cantidad()
        grp_1esoa = next(g for g in data["grupos"] if g["grupo"] == "1ESOA")
        self.assertEqual(grp_1esoa["horasAsignadas"], 31)
        self.assertEqual(grp_1esoa["diferencia"], 1)
        self.assertEqual(grp_1esoa["estado"], "EXCESO")

    def test_04_evaluacion_horas_permanencia_segun_parametros(self):
        from backend.config_parametros import cargar_parametros
        from backend.preparacion.revision_xghc import revisar_cantidad_xghc

        params = cargar_parametros()
        self.assertIn("horas_permanencia", params)
        lecs_def = {f["lectivas"] for f in params["horas_permanencia"]}
        self.assertTrue({4, 8, 9, 12, 15, 16, 17, 18, 19}.issubset(lecs_def))

        data_def = revisar_cantidad_xghc(params)
        pmap_def = {p["abreviatura"]: p for p in data_def["profesores"]}

        # JILA (4h, 1 guardia, 1 fam, 0 rdd, 0 aut) coincide con la fila 4h por defecto
        self.assertEqual(pmap_def["JILA"]["estado"], "OK")
        self.assertEqual(pmap_def["JILA"]["guardiasEsperadas"], 1)
        # MBS (17h, 4 guardias, 1 fam, 1 rdd, 2 aut) coincide con la fila 17h
        self.assertEqual(pmap_def["MBS"]["estado"], "OK")
        self.assertEqual(pmap_def["MBS"]["guardiasEsperadas"], 4)

        # Personalizar tabla: cambiar regla de 9h a (1g, 1fam, 0rdd, 1aut), 18h a 4 guardias, y quitar 4h
        params_custom = dict(params)
        params_custom["horas_permanencia"] = [
            {"lectivas": 9, "guardias": 1, "atencion_familias": 1, "reunion_dpto": 0, "autorizadas": 1},
            {"lectivas": 18, "guardias": 4, "atencion_familias": 1, "reunion_dpto": 1, "autorizadas": 1},
        ]
        data_custom = revisar_cantidad_xghc(params_custom)
        pmap_custom = {p["id"]: p for p in data_custom["profesores"]}

        # 26ADMPT3-9 (9h, 1g, 1fam, 0rdd, 1aut) pasa a OK y JILA (4h sin definir) pasa a NO_DEFINIDO
        self.assertEqual(pmap_custom["26ADMPT3-9"]["estado"], "OK")
        self.assertEqual(pmap_custom["26ADMPT3-9"]["permanenciaEsperada"], 12)
        self.assertEqual(pmap_custom["JILA"]["estado"], "NO_DEFINIDO")
        # 26MAT2 (18h, 3 guardias, 2 aut) pasa a DESCUADRE frente a la fila personalizada (4 guardias, 1 aut)
        self.assertEqual(pmap_custom["26MAT2"]["guardiasEsperadas"], 4)
        self.assertEqual(pmap_custom["26MAT2"]["estado"], "DESCUADRE")
        self.assertEqual(pmap_custom["26MAT2"]["esperadas"], {
            "guardias": 4,
            "atencion_familias": 1,
            "reunion_dpto": 1,
            "autorizadas": 1,
            "total_complementarias": 7,
            "permanencia": 25,
        })

        # Caso de EXCESO puro (solo exceso en apartados)
        from backend.config_parametros import evaluar_permanencia_profesor
        ev_exc = evaluar_permanencia_profesor(18, 4, 1, 1, 2, 0, 26, False, False, params)
        self.assertEqual(ev_exc["estado"], "EXCESO")
        ev_def = evaluar_permanencia_profesor(18, 2, 1, 1, 2, 0, 24, False, False, params)
        self.assertEqual(ev_def["estado"], "DEFICIT")
        ev_desc = evaluar_permanencia_profesor(18, 4, 1, 1, 1, 0, 25, False, False, params)
        self.assertEqual(ev_desc["estado"], "DESCUADRE")

        # Reducción guardias tutor FP (valor 1): 18h -> 3-1=2 guardias; 19h -> 2-1=1 guardia
        params_red1 = dict(params, reduccion_guardias_tutor_fp=1)
        ev_tfp_18 = evaluar_permanencia_profesor(18, 2, 1, 1, 3, 0, 25, True, False, params_red1)
        self.assertEqual(ev_tfp_18["guardias_esperadas"], 2)
        self.assertEqual(ev_tfp_18["estado"], "OK")
        ev_tfp_19 = evaluar_permanencia_profesor(19, 1, 1, 1, 3, 0, 25, True, False, params_red1)
        self.assertEqual(ev_tfp_19["guardias_esperadas"], 1)
        self.assertEqual(ev_tfp_19["estado"], "OK")

        # Con reducción 2: 19h Tutor FP espera 2-2=0 guardias
        params_red2 = dict(params, reduccion_guardias_tutor_fp=2)
        ev_tfp_19_r2 = evaluar_permanencia_profesor(19, 0, 1, 1, 4, 0, 25, True, False, params_red2)
        self.assertEqual(ev_tfp_19_r2["guardias_esperadas"], 0)
        self.assertEqual(ev_tfp_19_r2["estado"], "OK")


if __name__ == "__main__":
    unittest.main()
