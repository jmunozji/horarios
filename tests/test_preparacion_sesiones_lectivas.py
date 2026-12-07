"""
Pruebas automatizadas para el módulo de Edición de Sesiones Lectivas en Antigravity Horarios:
- Parseo completo de <sesionesLectivas> y <listasDeRelacion><simultaneas> en .xghc (1011 sesiones)
- Filtro por Grupo de Alumnos (ej. 1ESOA: 30 horas deduplicadas por bloque simultáneo, 1ESOB vía otrosGrupos, 3ESOPDC vía otrasMateriasGrupos)
- Filtro por Profesor (ej. DGG / 053222668R: horas de clase, otras actividades, guardias y co-docencia)
- CRUD completo de sesiones lectivas (crear, editar Tmp/aula/profesor/opciones, eliminar)
- Las 5 situaciones de grupo:
  1. Simultánea en otra aula
  2. Otro grupo en el aula
  3. Otro profesor en el aula
  4. Otra aula al profesor
  5. Otra materia en el aula
- Plantilla de disponibilidad semanal (visor, alternar, bloque, patrón)
- Exportación y re-parseo roundtrip .xghc
"""

import os
import threading
import unittest
from fastapi import HTTPException

from backend.main import (
    api_resumen_sesiones_lectivas,
    api_listar_sesiones_lectivas,
    api_crear_sesion_lectiva,
    api_actualizar_sesion_lectiva,
    api_eliminar_sesion_lectiva,
    api_agregar_simultanea_sesion,
    api_desvincular_simultanea_sesion,
    api_agregar_otro_grupo_sesion,
    api_eliminar_otro_grupo_sesion,
    api_agregar_otro_profesor_sesion,
    api_actualizar_otro_profesor_sesion,
    api_eliminar_otro_profesor_sesion,
    api_agregar_otra_aula_sesion,
    api_eliminar_otra_aula_sesion,
    api_agregar_otra_materia_sesion,
    api_eliminar_otra_materia_sesion,
    api_obtener_plantilla_sesion_lectiva,
    api_alternar_celda_plantilla_sesion_lectiva,
    api_cambiar_bloque_plantilla_sesion_lectiva,
    api_aplicar_patron_sesion_lectiva,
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


class TestPreparacionSesionesLectivas(unittest.TestCase):

    def setUp(self):
        reiniciar_preparacion()

    def tearDown(self):
        reiniciar_preparacion()

    def test_01_carga_y_filtros_grupo_y_profesor(self):
        """Verifica la carga de 1011 sesiones lectivas y los filtros por Grupo (1ESOA=30h) y Profesor (DGG)."""
        inicializar_fuentes_si_no_existen()
        resumen = api_resumen_sesiones_lectivas()
        self.assertEqual(resumen["total"], 1011)

        por_grupo = {g["codigo"]: g for g in resumen["por_grupo"]}
        self.assertIn("1ESOA", por_grupo)
        self.assertEqual(por_grupo["1ESOA"]["horas_clase"], 30.0)

        # Vista de 1ESOA debe incluir bloques simultáneos completos (ej. Bloque 611)
        vista_1esoa = api_listar_sesiones_lectivas(modo="por_grupo", codigo="1ESOA")
        self.assertEqual(vista_1esoa["resumen"]["horas_clase"], 30.0)
        xids_1esoa = {s["xghc_id"] for s in vista_1esoa["sesiones"]}
        for sid in ("611", "612", "613", "614", "615"):
            self.assertIn(sid, xids_1esoa)

        # Plantilla de Religión (615) debe heredar prohibiciones de JILA (lunes 1ª) y de 1ESOA (tarde)
        s615 = next(s for s in vista_1esoa["sesiones"] if s["xghc_id"] == "615")
        visor_615 = api_obtener_plantilla_sesion_lectiva(s615["id"])
        fila_1 = next(f for f in visor_615["filas"] if f["num"] == 1)
        self.assertTrue(fila_1["contextos"]["0"]["prohibido_origen"])
        self.assertIn("JILA", fila_1["contextos"]["0"]["motivo_prohibido"])
        # Miércoles (dia=2) 1ª hora no está prohibido ni en JILA ni en 1ESOA
        self.assertFalse(fila_1["contextos"]["2"]["prohibido_origen"])

        # 1ESOB participa vía otrosGrupos en 615 (Religión)
        vista_1esob = api_listar_sesiones_lectivas(modo="por_grupo", codigo="1ESOB")
        self.assertIn("615", {s["xghc_id"] for s in vista_1esob["sesiones"]})

        # 3ESOPDC participa vía otrasMateriasGrupos en 607
        vista_3esopdc = api_listar_sesiones_lectivas(modo="por_grupo", codigo="3ESOPDC")
        self.assertIn("607", {s["xghc_id"] for s in vista_3esopdc["sesiones"]})

        # Vista por Profesor DGG (053222668R): Otras actividades = 7, Guardias = 2
        vista_dgg = api_listar_sesiones_lectivas(modo="por_profesor", codigo="053222668R")
        self.assertEqual(vista_dgg["resumen"]["otras_actividades"], 7.0)
        self.assertEqual(vista_dgg["resumen"]["guardias"], 2)
        self.assertGreaterEqual(len(vista_dgg["sesiones"]), 4)

        # Co-docencia en Profesor: BFM (018943595J) aparece en sesión 826 (Matemáticas 1ESOA)
        vista_bfm = api_listar_sesiones_lectivas(modo="por_profesor", codigo="018943595J")
        s826 = next((s for s in vista_bfm["sesiones"] if s["xghc_id"] == "826"), None)
        self.assertIsNotNone(s826)
        self.assertTrue(s826["es_co_docencia_profesor"])

    def test_02_cinco_situaciones_crud_y_exportacion_xghc(self):
        """Verifica las 5 situaciones de grupo, edición inline de Tmp/plantilla y exportación .xghc."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            res_carga = cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")
        self.assertEqual(res_carga["sesiones_lectivas"], 1011)

        # Crear nueva sesión lectiva en 1ESOA con Tmp "21"
        res_crear = api_crear_sesion_lectiva({
            "materia": "MATLOMLOE-3-3476688460",
            "grupo": "1ESOA",
            "profesor": "JILA",
            "tmp": "21",
            "aula": "A112",
        })
        self.assertEqual(res_crear["status"], "ok")
        ses_id = res_crear["sesion"]["id"]
        ses_xid = res_crear["sesion"]["xghc_id"]
        self.assertEqual(res_crear["sesion"]["duracion_semanal"], 3.0)

        # Editar Tmp inline a distribución personalizada "21 / 111"
        res_upd = api_actualizar_sesion_lectiva(ses_id, {"tmp": "21 / 111", "aula": "A108"})
        self.assertEqual(res_upd["sesion"]["distribucion_tipo"], "personalizada")
        self.assertEqual(res_upd["sesion"]["distribucion_patrones"], [[2, 1], [1, 1, 1]])
        self.assertEqual(res_upd["sesion"]["aulas"], ["A108"])

        # Situación 1: Simultánea en otra aula (crear nueva simultánea)
        res_sim = api_agregar_simultanea_sesion(ses_id, {
            "materia": "BGLOMLOE-3-3476688460",
            "grupo": "1ESOA",
            "profesor": "SPN",
            "aula": "B002",
        })
        self.assertEqual(res_sim["status"], "ok")
        sim_id = res_sim["sesion"]["id"]
        sim_xid = res_sim["sesion"]["xghc_id"]

        # Situación 2: Otro grupo en el aula
        api_agregar_otro_grupo_sesion(ses_id, {"grupo": "1ESOB"})
        # Duplicado debe devolver 400
        with self.assertRaises(HTTPException):
            api_agregar_otro_grupo_sesion(ses_id, {"grupo": "1ESOB"})

        # Situación 3: Otro profesor en el aula (añadir y reemplazar inline)
        api_agregar_otro_profesor_sesion(ses_id, {"profesor": "018943595J"})
        res_rep = api_actualizar_otro_profesor_sesion(ses_id, "018943595J", {"nuevo_profesor": "053222668R"})
        self.assertEqual(res_rep["sesion"]["otros_profesores"], ["053222668R"])
        # No puede coincidir con el titular
        with self.assertRaises(HTTPException):
            api_actualizar_otro_profesor_sesion(ses_id, "053222668R", {"nuevo_profesor": "JILA"})
        api_actualizar_otro_profesor_sesion(ses_id, "053222668R", {"nuevo_profesor": "018943595J"})

        # Situación 4: Otra aula al profesor
        api_agregar_otra_aula_sesion(ses_id, {"aula": "A113"})

        # Situación 5: Otra materia en el aula
        api_agregar_otra_materia_sesion(ses_id, {
            "materia": "AELOMLOE-3-3476688460",
            "grupo": "1ESOC",
        })

        # Plantilla de sesión lectiva
        visor = api_obtener_plantilla_sesion_lectiva(ses_id)
        self.assertEqual(len(visor["filas"]), 13)
        api_alternar_celda_plantilla_sesion_lectiva(ses_id, {"dia": 0, "tramo_idx": 0, "nuevo_estado": "prohibido"})
        api_cambiar_bloque_plantilla_sesion_lectiva(ses_id, {"tipo": "columna", "valor": 4, "nuevo_estado": "preferentementeNo"})
        api_aplicar_patron_sesion_lectiva(ses_id, {"patron": "solo_manana"})

        # Exportar a .xghc y re-parsear para comprobar todas las etiquetas XML
        bytes_xghc = exportar_xghc_desde_base_datos()
        datos_exp = parse_xghc(bytes_xghc)
        self.assertEqual(len(datos_exp["sesiones"]), 1013)

        exp_ses = next(s for s in datos_exp["sesiones"] if s["id"] == ses_xid)
        self.assertEqual(exp_ses["distribucionTipo"], "personalizada")
        self.assertEqual(exp_ses["distribucionPatrones"], [[2, 1], [1, 1, 1]])
        self.assertEqual(exp_ses["aulas"], ["A108"])
        self.assertEqual(exp_ses["otrosGrupos"], ["1ESOB"])
        self.assertEqual(exp_ses["otrosProfesores"], ["018943595J"])
        self.assertEqual(exp_ses["otrasAulas"][0]["aula"], "A113")
        self.assertEqual(exp_ses["otrasMateriasGrupos"][0]["grupo"], "1ESOC")
        self.assertEqual(exp_ses["plantilla"].get("0_10"), "prohibido")

        bloque_exp = next((b for b in datos_exp["simultaneas"] if ses_xid in b["sesiones"] and sim_xid in b["sesiones"]), None)
        self.assertIsNotNone(bloque_exp)

        # Quitar relaciones y eliminar sesiones
        api_eliminar_otro_grupo_sesion(ses_id, "1ESOB")
        api_eliminar_otro_profesor_sesion(ses_id, "018943595J")
        api_eliminar_otra_aula_sesion(ses_id, "A113")
        api_eliminar_otra_materia_sesion(ses_id, materia="AELOMLOE-3-3476688460", grupo="1ESOC")
        api_desvincular_simultanea_sesion(sim_id)
        api_eliminar_sesion_lectiva(sim_id)
        api_eliminar_sesion_lectiva(ses_id)

        self.assertEqual(api_resumen_sesiones_lectivas()["total"], 1011)

    def test_03_inicializacion_concurrente_sin_duplicados(self):
        """Verifica que llamadas concurrentes a inicializar_fuentes_si_no_existen no duplican sesiones."""
        errores = []

        def worker():
            try:
                inicializar_fuentes_si_no_existen()
            except Exception as exc:
                errores.append(exc)

        hilos = [threading.Thread(target=worker) for _ in range(4)]
        for h in hilos:
            h.start()
        for h in hilos:
            h.join()

        self.assertEqual(errores, [])
        resumen = api_resumen_sesiones_lectivas()
        self.assertEqual(resumen["total"], 1011)
        por_grupo = {g["codigo"]: g for g in resumen["por_grupo"]}
        self.assertEqual(por_grupo["1ESOA"]["horas_clase"], 30.0)


if __name__ == "__main__":
    unittest.main()
