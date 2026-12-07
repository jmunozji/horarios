"""
Suite de Pruebas Automatizadas para el Motor de Auditoría y Análisis Diferencial.
"""

import os
import unittest
import copy
from backend.parser_xrho import parse_xrho_file
from backend.config_parametros import cargar_parametros
from backend.auditoria.cantidad import auditar_cantidad
from backend.auditoria.calidad import auditar_calidad
from backend.auditoria.diferencial import (
    comparar_auditorias_calidad,
    comparar_auditorias_cantidad,
    comparar_rejilla_horario
)

SAMPLE_XRHO = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Fuentes", "Hor26_27_20261105_v1.xrho")


class TestAuditoria(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.datos = parse_xrho_file(SAMPLE_XRHO)
        cls.params = cargar_parametros()

    def test_01_parser_integridad(self):
        """Verifica que el archivo .xrho se parsea completamente con todas sus entidades."""
        self.assertEqual(len(self.datos["profesores"]), 178)
        self.assertEqual(len(self.datos["departamentos"]), 22)
        self.assertEqual(len(self.datos["grupos"]), 83)
        self.assertEqual(len(self.datos["aulas"]), 84)
        self.assertEqual(len(self.datos["sesiones"]), 1009)
        self.assertEqual(len(self.datos["horario"]), 70)
        self.assertGreater(len(self.datos.get("materias", {})), 4000)

    def test_02_auditoria_cantidad(self):
        """Verifica que la auditoría de cantidad calcula horas lectivas, guardias y reuniones."""
        resultado = auditar_cantidad(self.datos, self.params)
        resumen = resultado["resumen"]
        
        self.assertEqual(resumen["totalGrupos"], 83)
        self.assertEqual(resumen["totalProfesores"], 178)
        self.assertGreater(resumen["totalGuardiasPlanificadas"], 400)
        self.assertGreater(resumen["totalReunionesDpto"], 100)

        # Verificar compensación 19h -> 1 guardia menos (leyendo de horas_permanencia y reduccion_guardias_tutor_fp):
        # Equipo Directivo: 0 guardias esperadas
        # Tutores de FP: 2 (fila 19h) - 1 (reducción Tutor FP) = 1 guardia esperada
        # Profesores estándar: 2 guardias esperadas (fila 19h)
        profes_19h = [p for p in resultado["profesores"] if p["lectivas"] == 19]
        self.assertTrue(len(profes_19h) > 0)
        for p in profes_19h:
            self.assertIn("esperadas", p)
            self.assertIsNotNone(p["esperadas"])
            if p.get("equipoDirectivo"):
                self.assertEqual(p["guardiasEsperadas"], 0)
            elif p.get("tutorFP"):
                self.assertEqual(p["guardiasEsperadas"], 1)
            else:
                self.assertEqual(p["guardiasEsperadas"], 2)

        # Verificar estados unificados (OK, DEFICIT, EXCESO, DESCUADRE)
        pmap_abrev = {p["abreviatura"]: p for p in resultado["profesores"]}
        self.assertEqual(pmap_abrev["JGS"]["estado"], "OK")
        self.assertEqual(pmap_abrev["ABS"]["estado"], "OK")
        self.assertEqual(pmap_abrev["AHB"]["estado"], "EXCESO")
        self.assertEqual(pmap_abrev["AMMA"]["estado"], "DEFICIT")
        self.assertEqual(pmap_abrev["ELG"]["estado"], "DESCUADRE")

    def test_03_auditoria_calidad(self):
        """Verifica que el motor de calidad evalúa las consultas y detecta incidencias."""
        resultado = auditar_calidad(self.datos, self.params)
        resumen = resultado["resumen"]
        
        self.assertGreater(resumen["totalIncidencias"], 0)
        self.assertIn("criticos", resumen)
        self.assertIn("advertencias", resumen)
        self.assertIn("informativos", resumen)

        # Consultas de Calidad estructuradas
        self.assertIn("consultas", resultado)
        self.assertGreaterEqual(len(resultado["consultas"]), 2)

        c_distrib = next((c for c in resultado["consultas"] if c["id"] == "grupos_distribucion"), None)
        self.assertIsNotNone(c_distrib)
        self.assertEqual(c_distrib["nombre"], "Grupos - Distribución")
        self.assertEqual(c_distrib["totalEvaluados"], 83)
        # Con la tutoría de FP de 14:05 a 15:00 considerada normal, todos los grupos cumplen (0 descuadres)
        self.assertEqual(c_distrib["totalAfectados"], 0)
        self.assertEqual(c_distrib["estado"], "OK")

        # Consulta 2: Tutorías - Franja 14:05 a 15:00
        c_tuts = next((c for c in resultado["consultas"] if c["id"] == "tutorias_horario"), None)
        self.assertIsNotNone(c_tuts)
        self.assertEqual(c_tuts["nombre"], "Tutorías - Franja 14:05 a 15:00")
        self.assertEqual(c_tuts["totalEvaluados"], 42)
        # En v1, todos los ciclos formativos y bachillerato presenciales cumplen (0 incidencias)
        self.assertEqual(c_tuts["totalAfectados"], 0)
        self.assertEqual(c_tuts["estado"], "OK")

        # Consulta 3: Grupos - Aula de Referencia
        c_aula_ref = next((c for c in resultado["consultas"] if c["id"] == "grupos_aula_referencia"), None)
        self.assertIsNotNone(c_aula_ref)
        self.assertEqual(c_aula_ref["nombre"], "Grupos - Aula de Referencia")
        self.assertEqual(c_aula_ref["totalEvaluados"], 82)
        self.assertEqual(c_aula_ref["totalAfectados"], 36)
        self.assertEqual(c_aula_ref["estado"], "DESCUADRE")

        # Verificar nombres humanamente legibles, siglas y formato simplificado 'Día Horah: Materia - Profesor - Aula'
        fallos_texto = " ".join([f for elem in c_aula_ref["elementos"] for f in elem["fallos"]])
        self.assertIn("Dibujo Técnico I", fallos_texto)
        self.assertIn("Educación Física", fallos_texto)
        self.assertIn("IPE I", fallos_texto)
        self.assertIn("Técnica Contable", fallos_texto)
        self.assertNotIn("DT1LOMLOE-4-1BAC,BAC", fallos_texto)
        self.assertNotIn("1709-5-1CFM,472143,GM,001", fallos_texto)
        self.assertNotIn("(Aula ref:", fallos_texto)
        # Comprobar que contiene el separador de formato simplificado " - "
        self.assertIn(" - ", fallos_texto)

        # Consulta 4: Grupos - Alternancia
        c_alt = next((c for c in resultado["consultas"] if c["id"] == "grupos_alternancia"), None)
        self.assertIsNotNone(c_alt)
        self.assertEqual(c_alt["nombre"], "Grupos - Alternancia")
        self.assertEqual(c_alt["totalEvaluados"], 82)
        self.assertEqual(c_alt["totalAfectados"], 51)
        self.assertEqual(c_alt["estado"], "DESCUADRE")
        fallos_alt = " ".join([f for elem in c_alt["elementos"] for f in elem["fallos"]])
        self.assertIn("2 días sin día intermedio", fallos_alt)
        self.assertIn("3 días con descanso consecutivo", fallos_alt)
        self.assertIn("Lunes y Viernes (consecutivos fin de semana)", fallos_alt)

        # Consulta 5: Materias - Aulas
        c_mat_aulas = next((c for c in resultado["consultas"] if c["id"] == "materias_aulas"), None)
        self.assertIsNotNone(c_mat_aulas)
        self.assertEqual(c_mat_aulas["nombre"], "Materias - Aulas")
        self.assertEqual(c_mat_aulas["totalEvaluados"], 82)
        self.assertEqual(c_mat_aulas["totalAfectados"], 25)
        self.assertEqual(c_mat_aulas["estado"], "DESCUADRE")
        fallos_mat_aulas = " ".join([f for elem in c_mat_aulas["elementos"] for f in elem["fallos"]])
        self.assertIn("Técnica Contable", fallos_mat_aulas)
        self.assertIn("B106: Martes", fallos_mat_aulas)
        self.assertIn("B108: Viernes", fallos_mat_aulas)

        # En 1ESOA: Talleres de Refuerzo (desdoble estable donde cada profe mantiene su aula) no debe salir
        elem_1esoa = next((el for el in c_mat_aulas["elementos"] if "1ESOA" in el["abreviatura"]), None)
        self.assertIsNotNone(elem_1esoa)
        fallos_1esoa = " ".join(elem_1esoa["fallos"])
        self.assertNotIn("Talleres de Refuerzo", fallos_1esoa)
        # Tecnología y Digitalización en 1ESOA sí sale porque JEMM y OBR se intercambian las aulas el viernes
        self.assertIn("Tecnología y Digitalización", fallos_1esoa)
        self.assertIn("JEMM:", fallos_1esoa)
        self.assertIn("OBR:", fallos_1esoa)

        # Consulta 6: Grupos - Distribución semi
        c_semi = next((c for c in resultado["consultas"] if c["id"] == "grupos_distribucion_semi"), None)
        self.assertIsNotNone(c_semi)
        self.assertEqual(c_semi["nombre"], "Grupos - Distribución semi")
        self.assertEqual(c_semi["totalEvaluados"], 15)
        self.assertEqual(c_semi["totalAfectados"], 15)
        self.assertEqual(c_semi["peorScore"], 52.3)
        self.assertEqual(c_semi["mejorScore"], 76.0)
        self.assertEqual(c_semi["elementos"][0]["abreviatura"], "2CFSD")
        self.assertEqual(c_semi["elementos"][-1]["abreviatura"], "1CFSH")
        scores = [el["score"] for el in c_semi["elementos"]]
        self.assertEqual(scores, sorted(scores))

        # Consulta 7: Profesores - Permanencia máxima
        self.assertIn("consultasGrupos", resultado)
        self.assertIn("consultasProfesores", resultado)
        self.assertEqual(len(resultado["consultasGrupos"]), 6)
        self.assertEqual(len(resultado["consultasProfesores"]), 7)

        c_perm = next((c for c in resultado["consultasProfesores"] if c["id"] == "profesores_permanencia_maxima"), None)
        self.assertIsNotNone(c_perm)
        self.assertEqual(c_perm["nombre"], "Permanencia máxima")
        self.assertEqual(c_perm["totalEvaluados"], 178)
        self.assertEqual(c_perm["totalAfectados"], 25)
        self.assertEqual(c_perm["estado"], "DESCUADRE")
        self.assertEqual(c_perm["elementos"][0]["abreviatura"], "JVAG")
        self.assertEqual(c_perm["elementos"][0]["exceso"], 6)
        self.assertEqual(c_perm["elementos"][0]["permanencia"], 30)

        # Consulta 8: Profesores - H. Salida - H. Entrada incompatibles
        c_incomp = next((c for c in resultado["consultasProfesores"] if c["id"] == "profesores_horario_incompatible"), None)
        self.assertIsNotNone(c_incomp)
        self.assertEqual(c_incomp["nombre"], "H. Salida - H. Entrada incompatibles")
        self.assertEqual(c_incomp["totalEvaluados"], 178)
        self.assertEqual(c_incomp["totalAfectados"], 0)
        self.assertEqual(c_incomp["estado"], "OK")

        # Consulta 9: Profesores - Guardias mismo día
        c_guard = next((c for c in resultado["consultasProfesores"] if c["id"] == "profesores_guardias_mismo_dia"), None)
        self.assertIsNotNone(c_guard)
        self.assertEqual(c_guard["nombre"], "Guardias mismo día")
        self.assertEqual(c_guard["totalEvaluados"], 178)
        self.assertEqual(c_guard["totalAfectados"], 20)
        self.assertEqual(c_guard["estado"], "DESCUADRE")
        self.assertEqual(c_guard["elementos"][0]["abreviatura"], "JTR")
        self.assertEqual(c_guard["elementos"][0]["totalDiasMultiplesGuardias"], 4)

        # Consulta 10: Profesores - Guardias Patio
        c_patio = next((c for c in resultado["consultasProfesores"] if c["id"] == "profesores_guardias_patio"), None)
        self.assertIsNotNone(c_patio)
        self.assertEqual(c_patio["nombre"], "Guardias Patio")
        self.assertEqual(c_patio["totalEvaluados"], 53)
        self.assertEqual(c_patio["totalAfectados"], 5)
        self.assertEqual(c_patio["estado"], "DESCUADRE")
        self.assertEqual(c_patio["elementos"][0]["abreviatura"], "SBG")
        self.assertEqual(c_patio["elementos"][0]["totalInfracciones"], 3)
        self.assertIn("PatiUECO", c_patio["elementos"][0]["tiposGuardiaPatio"])

        # Consulta 11: Profesores - Compensación de guardias
        c_comp = next((c for c in resultado["consultasProfesores"] if c["id"] == "profesores_compensacion_guardias"), None)
        self.assertIsNotNone(c_comp)
        self.assertEqual(c_comp["nombre"], "Compensación de guardias")
        self.assertEqual(c_comp["totalEvaluados"], 3)
        self.assertEqual(c_comp["totalAfectados"], 0)
        self.assertEqual(c_comp["estado"], "OK")
        abrevs_comp = {el["abreviatura"] for el in c_comp["elementos"]}
        self.assertEqual(abrevs_comp, {"MDS", "SGT", "STB"})
        for el in c_comp["elementos"]:
            self.assertEqual(el["horasLectivas"], 19)
            self.assertTrue(el["cumple"])

        # Consulta 12: Profesores - Max y min lectivas
        c_max_min = next((c for c in resultado["consultasProfesores"] if c["id"] == "profesores_max_min_lectivas"), None)
        self.assertIsNotNone(c_max_min)
        self.assertEqual(c_max_min["nombre"], "Max y min lectivas")
        self.assertEqual(c_max_min["totalEvaluados"], 178)
        self.assertEqual(c_max_min["totalAfectados"], 11)
        self.assertEqual(c_max_min["estado"], "DESCUADRE")
        self.assertEqual(len(c_max_min["elementos"]), 11)

        # Consulta 13: Profesores - Doble turno
        c_dt = next((c for c in resultado["consultasProfesores"] if c["id"] == "profesores_doble_turno"), None)
        self.assertIsNotNone(c_dt)
        self.assertEqual(c_dt["nombre"], "Doble turno")
        self.assertEqual(c_dt["totalEvaluados"], 178)
        self.assertEqual(c_dt["totalAfectados"], 83)
        self.assertEqual(c_dt["totalConClasesAmbosTurnos"], 43)
        self.assertEqual(c_dt["estado"], "DESCUADRE")
        self.assertEqual(len(c_dt["elementos"]), 83)

        # Reglas evaluadas
        reglas_detectadas = set(i["reglaId"] for i in resultado["incidencias"])
        self.assertIn("GRP_ALTERNANCIA", reglas_detectadas)
        self.assertIn("MAT_AULAS", reglas_detectadas)
        self.assertIn("GRP_DISTRIB_SEMI", reglas_detectadas)
        self.assertIn("PRF_PERM_MAX", reglas_detectadas)
        self.assertIn("PRF_GUARD_PATIO", reglas_detectadas)
        self.assertIn("PRF_DOBLE_TURNO", reglas_detectadas)
        self.assertTrue(len(reglas_detectadas) >= 9)

    def test_03b_auditoria_tutorias_con_incidencias(self):
        """Verifica que la consulta de tutorías detecta incidencias cuando se programa fuera de 14:05-15:00."""
        datos_mutados = copy.deepcopy(self.datos)
        
        # Mover la tutoría de 1BACA al primer tramo de la mañana (08:00)
        # Buscar la clase de tutoría de 1BACA y moverla
        for tr in datos_mutados["horario"]:
            for cl in tr.get("clases", []):
                if "1BACA" in str(cl.get("grupos", [])) and "TUT" in cl.get("materia", "").upper():
                    # Cambiar el marco o simular tramo matinal fuera de franja
                    tr["tramos_hora"] = "08:00:00"
        
        # O forzar un grupo ficticio con tutoría fuera de franja en los tramos
        # Modificamos directamente un tramo que contenga tutoría de 1BACA para que su hora sea 11:10:00
        for m in datos_mutados["marcos"]:
            for t in m["tramos"]:
                if t.get("horaEntrada") == "14:05:00":
                    t["horaEntrada"] = "11:10:00"
                    t["horaSalida"] = "12:05:00"

        res = auditar_calidad(datos_mutados, self.params)
        c_tuts = next((c for c in res["consultas"] if c["id"] == "tutorias_horario"), None)
        self.assertIsNotNone(c_tuts)
        self.assertGreater(c_tuts["totalAfectados"], 0)
        self.assertEqual(c_tuts["estado"], "DESCUADRE")
        self.assertTrue(any("fuera de franja" in f.lower() for elem in c_tuts["elementos"] for f in elem["fallos"]))

    def test_03c_auditoria_alternancia_topologia(self):
        """Verifica la lógica cíclica de la consulta de alternancia (2 días y 3 días con Lunes y Viernes consecutivos)."""
        from backend.auditoria.calidad import auditar_consulta_grupos_alternancia

        # 1. Grupo sintético que cumple (2 días: L-X; 3 días: L-X-V)
        datos_cumple = {
            "grupos": [{"nombre": "G_OK", "abreviatura": "G_OK", "nivel": "1ESO", "turno": "mañana"}],
            "profesores": [],
            "materias": {},
            "horario": [
                {"dia": 0, "indice": 0, "clases": [{"materia": "MAT2", "grupos": ["G_OK"]}, {"materia": "MAT3", "grupos": ["G_OK"]}]},
                {"dia": 2, "indice": 0, "clases": [{"materia": "MAT2", "grupos": ["G_OK"]}, {"materia": "MAT3", "grupos": ["G_OK"]}]},
                {"dia": 4, "indice": 0, "clases": [{"materia": "MAT3", "grupos": ["G_OK"]}]},
            ]
        }
        res_ok = auditar_consulta_grupos_alternancia(datos_cumple, {})
        self.assertEqual(res_ok["totalAfectados"], 0)
        self.assertEqual(res_ok["estado"], "OK")

        # 2. Grupo sintético con fallo en 2 días por Lunes y Viernes (consecutivos)
        datos_viernes_lunes = {
            "grupos": [{"nombre": "G_FAIL", "abreviatura": "G_FAIL", "nivel": "1ESO", "turno": "mañana"}],
            "profesores": [],
            "materias": {},
            "horario": [
                {"dia": 0, "indice": 0, "clases": [{"materia": "MAT2", "grupos": ["G_FAIL"]}]},
                {"dia": 4, "indice": 0, "clases": [{"materia": "MAT2", "grupos": ["G_FAIL"]}]},
            ]
        }
        res_vl = auditar_consulta_grupos_alternancia(datos_viernes_lunes, {})
        self.assertEqual(res_vl["totalAfectados"], 1)
        self.assertEqual(res_vl["estado"], "DESCUADRE")
        self.assertIn("Lunes y Viernes (consecutivos fin de semana)", res_vl["elementos"][0]["fallos"][0])

        # 3. Grupo sintético con fallo en 3 días (Martes, Miércoles, Jueves -> descanso Lunes y Viernes consecutivo)
        datos_descanso_vl = {
            "grupos": [{"nombre": "G_FAIL3", "abreviatura": "G_FAIL3", "nivel": "1ESO", "turno": "mañana"}],
            "profesores": [],
            "materias": {},
            "horario": [
                {"dia": 1, "indice": 0, "clases": [{"materia": "MAT3", "grupos": ["G_FAIL3"]}]},
                {"dia": 2, "indice": 0, "clases": [{"materia": "MAT3", "grupos": ["G_FAIL3"]}]},
                {"dia": 3, "indice": 0, "clases": [{"materia": "MAT3", "grupos": ["G_FAIL3"]}]},
            ]
        }
        res_desc = auditar_consulta_grupos_alternancia(datos_descanso_vl, {})
        self.assertEqual(res_desc["totalAfectados"], 1)
        self.assertIn("descanso consecutivo", res_desc["elementos"][0]["fallos"][0])
        self.assertIn("Lunes y Viernes (consecutivos fin de semana)", res_desc["elementos"][0]["fallos"][0])

    def test_03d_auditoria_materias_aulas_aislada(self):
        """Verifica la detección de materias que cambian de aula entre días."""
        from backend.auditoria.calidad import auditar_consulta_materias_aulas

        # 1. Grupo sintético que imparte en la misma aula todos los días
        datos_misma_aula = {
            "grupos": [{"nombre": "G_MISMA", "abreviatura": "G_MISMA", "nivel": "1ESO", "turno": "mañana"}],
            "profesores": [],
            "materias": {},
            "horario": [
                {"dia": 0, "indice": 0, "clases": [{"materia": "MAT1", "aula": "A101", "grupos": ["G_MISMA"]}]},
                {"dia": 2, "indice": 0, "clases": [{"materia": "MAT1", "aula": "A101", "grupos": ["G_MISMA"]}]},
                {"dia": 4, "indice": 0, "clases": [{"materia": "MAT1", "aula": "A101", "grupos": ["G_MISMA"]}]},
            ]
        }
        res_ok = auditar_consulta_materias_aulas(datos_misma_aula, {})
        self.assertEqual(res_ok["totalAfectados"], 0)
        self.assertEqual(res_ok["estado"], "OK")

        # 2. Grupo sintético con materia en aulas distintas según el día
        datos_distintas_aulas = {
            "grupos": [{"nombre": "G_DIST", "abreviatura": "G_DIST", "nivel": "1ESO", "turno": "mañana"}],
            "profesores": [],
            "materias": {},
            "horario": [
                {"dia": 0, "indice": 0, "clases": [{"materia": "MAT1", "aula": "A101", "grupos": ["G_DIST"]}]},
                {"dia": 2, "indice": 0, "clases": [{"materia": "MAT1", "aula": "B202", "grupos": ["G_DIST"]}]},
            ]
        }
        res_fail = auditar_consulta_materias_aulas(datos_distintas_aulas, {})
        self.assertEqual(res_fail["totalAfectados"], 1)
        self.assertEqual(res_fail["estado"], "DESCUADRE")
        self.assertIn("A101: Lunes", res_fail["elementos"][0]["fallos"][0])
        self.assertIn("B202: Miércoles", res_fail["elementos"][0]["fallos"][0])

        # 3. Desdoble estable: 2 profesores dan clase a la vez, cada uno en su aula fija los 2 días -> OK
        datos_desdoble_ok = {
            "grupos": [{"nombre": "G_DESD_OK", "abreviatura": "G_DESD_OK", "nivel": "1ESO", "turno": "mañana"}],
            "profesores": [{"id": "P1", "nombre": "P1"}, {"id": "P2", "nombre": "P2"}],
            "materias": {},
            "horario": [
                {"dia": 0, "indice": 0, "clases": [
                    {"materia": "TECN", "profesor": "P1", "aula": "A101", "grupos": ["G_DESD_OK"]},
                    {"materia": "TECN", "profesor": "P2", "aula": "B202", "grupos": ["G_DESD_OK"]}
                ]},
                {"dia": 2, "indice": 0, "clases": [
                    {"materia": "TECN", "profesor": "P1", "aula": "A101", "grupos": ["G_DESD_OK"]},
                    {"materia": "TECN", "profesor": "P2", "aula": "B202", "grupos": ["G_DESD_OK"]}
                ]}
            ]
        }
        res_desd_ok = auditar_consulta_materias_aulas(datos_desdoble_ok, {})
        self.assertEqual(res_desd_ok["totalAfectados"], 0)
        self.assertEqual(res_desd_ok["estado"], "OK")

        # 4. Desdoble con intercambio de aulas: P1 y P2 se intercambian las aulas el segundo día -> DESCUADRE
        datos_desdoble_swap = {
            "grupos": [{"nombre": "G_DESD_SWAP", "abreviatura": "G_DESD_SWAP", "nivel": "1ESO", "turno": "mañana"}],
            "profesores": [{"id": "P1", "nombre": "P1"}, {"id": "P2", "nombre": "P2"}],
            "materias": {},
            "horario": [
                {"dia": 0, "indice": 0, "clases": [
                    {"materia": "TECN", "profesor": "P1", "aula": "A101", "grupos": ["G_DESD_SWAP"]},
                    {"materia": "TECN", "profesor": "P2", "aula": "B202", "grupos": ["G_DESD_SWAP"]}
                ]},
                {"dia": 2, "indice": 0, "clases": [
                    {"materia": "TECN", "profesor": "P1", "aula": "B202", "grupos": ["G_DESD_SWAP"]},
                    {"materia": "TECN", "profesor": "P2", "aula": "A101", "grupos": ["G_DESD_SWAP"]}
                ]}
            ]
        }
        res_desd_swap = auditar_consulta_materias_aulas(datos_desdoble_swap, {})
        self.assertEqual(res_desd_swap["totalAfectados"], 1)
        self.assertEqual(res_desd_swap["estado"], "DESCUADRE")
        fallo_swap = res_desd_swap["elementos"][0]["fallos"][0]
        self.assertIn("P1:", fallo_swap)
        self.assertIn("P2:", fallo_swap)

    def test_03e_auditoria_distribucion_semi_calibracion(self):
        """Verifica la formulación matemática y calibración exacta de Grupos - Distribución semi."""
        from backend.auditoria.calidad import auditar_consulta_grupos_distribucion_semi

        # Marco con tramos de mañana (< 15:00) y tarde (>= 15:00)
        tramos_marco = []
        # Mañana: índices 0..4 (08:00..13:00)
        # Tarde: índices 5..9 (15:00..20:00)
        for d in range(5):
            for i in range(5):
                tramos_marco.append({"dia": d, "indice": i, "horaEntrada": f"0{8+i}:00:00"})
            for i in range(5):
                tramos_marco.append({"dia": d, "indice": 5+i, "horaEntrada": f"{15+i}:00:00"})
        marcos = [{"id": "A", "tramos": tramos_marco}]

        # 1. Caso Ideal 30h: 15h mañana (3/día) y 15h tarde (3/día) -> 100%
        horario_ideal = []
        for d in range(5):
            for i in range(3):
                horario_ideal.append({"dia": d, "indice": i, "marco": "A", "clases": [{"materia": "M1", "grupos": ["G_IDEAL"]}]})
                horario_ideal.append({"dia": d, "indice": 5+i, "marco": "A", "clases": [{"materia": "M2", "grupos": ["G_IDEAL"]}]})

        datos_ideal = {
            "grupos": [{"nombre": "G_IDEAL", "abreviatura": "G_IDEAL", "modalidad": "Semipresencial"}],
            "marcos": marcos,
            "horario": horario_ideal
        }
        res_ideal = auditar_consulta_grupos_distribucion_semi(datos_ideal, {})
        self.assertEqual(res_ideal["elementos"][0]["score"], 100.0)
        self.assertEqual(res_ideal["elementos"][0]["balance"], 100.0)
        self.assertEqual(res_ideal["elementos"][0]["uniformidadManana"], 100.0)
        self.assertEqual(res_ideal["elementos"][0]["uniformidadTarde"], 100.0)

        # 2. Caso Monoturno 30h: todas de mañana -> 0%
        horario_mono = []
        for d in range(5):
            for i in range(5):
                horario_mono.append({"dia": d, "indice": i, "marco": "A", "clases": [{"materia": "M1", "grupos": ["G_MONO"]}]})
        datos_mono = {
            "grupos": [{"nombre": "G_MONO", "abreviatura": "G_MONO", "modalidad": "Semipresencial"}],
            "marcos": marcos,
            "horario": horario_mono
        }
        res_mono = auditar_consulta_grupos_distribucion_semi(datos_mono, {})
        self.assertEqual(res_mono["elementos"][0]["score"], 0.0)
        self.assertEqual(res_mono["elementos"][0]["balance"], 0.0)

        # 3. Caso Concentrado en 3 días (15h mañana en 3 días, 15h tarde en 3 días) -> 50%
        horario_conc = []
        for d in range(3): # solo días 0, 1, 2 (5h mañana y 5h tarde cada día)
            for i in range(5):
                horario_conc.append({"dia": d, "indice": i, "marco": "A", "clases": [{"materia": "M1", "grupos": ["G_CONC"]}]})
                horario_conc.append({"dia": d, "indice": 5+i, "marco": "A", "clases": [{"materia": "M2", "grupos": ["G_CONC"]}]})
        datos_conc = {
            "grupos": [{"nombre": "G_CONC", "abreviatura": "G_CONC", "modalidad": "Semipresencial"}],
            "marcos": marcos,
            "horario": horario_conc
        }
        res_conc = auditar_consulta_grupos_distribucion_semi(datos_conc, {})
        self.assertEqual(res_conc["elementos"][0]["score"], 50.0)
        self.assertEqual(res_conc["elementos"][0]["balance"], 100.0)
        self.assertEqual(res_conc["elementos"][0]["uniformidadManana"], 50.0)
        self.assertEqual(res_conc["elementos"][0]["uniformidadTarde"], 50.0)

    def test_03g_auditoria_profesores_permanencia_maxima(self):
        """
        Verifica la auditoría de Permanencia Máxima de Profesores:
        1. Comprobación sobre datos reales (v1): 25 docentes con exceso de permanencia debido a huecos.
        2. Detección adaptativa de RDD Interna (evaluado a 25h) vs RDD en Extremo (evaluado a 24h).
        3. Caso sintético controlado con RDD extrema vs RDD interna.
        """
        from backend.auditoria.calidad import auditar_consulta_profesores_permanencia_maxima

        res = auditar_consulta_profesores_permanencia_maxima(self.datos, self.params)
        self.assertEqual(res["id"], "profesores_permanencia_maxima")
        self.assertEqual(res["totalEvaluados"], 178)
        self.assertEqual(res["totalAfectados"], 25)

        # Profesor con mayor exceso: JVAG (30h / 24h, 6 huecos)
        p_jvag = next((p for p in res["elementos"] if p["abreviatura"] == "JVAG"), None)
        self.assertIsNotNone(p_jvag)
        self.assertEqual(p_jvag["permanencia"], 30)
        self.assertEqual(p_jvag["umbral"], 24)
        self.assertEqual(p_jvag["exceso"], 6)
        self.assertEqual(p_jvag["huecos"], 6)
        self.assertEqual(p_jvag["tipoRDD"], "extremo")

        # Docente con RDD interna: MOD (Informática) evaluado a 25h con 26h permanencia
        p_mod = next((p for p in res["elementos"] if p["abreviatura"] == "MOD"), None)
        self.assertIsNotNone(p_mod)
        self.assertEqual(p_mod["permanencia"], 26)
        self.assertEqual(p_mod["umbral"], 25)
        self.assertEqual(p_mod["exceso"], 1)
        self.assertEqual(p_mod["tipoRDD"], "interna")

        # Docente con Guardia de Patio: DLE (Informática)
        # La sesión de las 11:10 (s4) del martes no debe considerarse hueco
        p_dle = next((p for p in res["elementos"] if p["abreviatura"] == "DLE"), None)
        self.assertIsNotNone(p_dle)
        self.assertEqual(p_dle["permanencia"], 26)
        self.assertEqual(p_dle["umbral"], 24)
        self.assertEqual(p_dle["exceso"], 2)
        self.assertEqual(p_dle["huecos"], 2)  # 2 huecos reales (Martes 13:00 y Jueves 15:00), no 3
        dia_martes_dle = next(d for d in p_dle["diasDetalle"] if d["dia"] == 1)
        self.assertEqual(dia_martes_dle["huecos"], 1)  # 1 hueco en lugar de 2
        self.assertEqual(dia_martes_dle["horaLibrePati"], "11:10")

        # Caso sintético: Profesor con 5 días x 5 horas lectivas compactas (25h) sin huecos
        marcos_sint = copy.deepcopy(self.datos.get("marcos", {}))
        datos_compacto = {
            "profesores": [{"id": "P_COMPACTO", "nombre": "Docente Compacto", "abreviatura": "DCOM", "departamento": "Matemáticas"}],
            "marcos": marcos_sint,
            "horario": [
                {"dia": d, "indice": i, "marco": "A", "clases": [{"profesor": "P_COMPACTO", "materia": "MAT"}]}
                for d in range(5) for i in [0, 1, 2, 4, 5]
            ]
        }
        res_compacto = auditar_consulta_profesores_permanencia_maxima(datos_compacto, self.params)
        self.assertEqual(res_compacto["totalAfectados"], 0)

        # Caso sintético: Docente con 6h de presencia diaria por hueco intermedio (30h permanencia)
        datos_huecos = {
            "profesores": [{"id": "P_HUECOS", "nombre": "Docente Con Huecos", "abreviatura": "DHUE", "departamento": "Física"}],
            "marcos": marcos_sint,
            "horario": [
                {"dia": d, "indice": i, "marco": "A", "clases": [{"profesor": "P_HUECOS", "materia": "FIS"}]}
                for d in range(5) for i in [0, 1, 5, 6]  # slots 0, 1 y 5, 6 -> 4h activas pero span 6h (2 huecos al día)
            ]
        }
        res_huecos = auditar_consulta_profesores_permanencia_maxima(datos_huecos, self.params)
        self.assertEqual(res_huecos["totalAfectados"], 1)
        self.assertEqual(res_huecos["elementos"][0]["permanencia"], 30)
        self.assertEqual(res_huecos["elementos"][0]["umbral"], 25)
        self.assertEqual(res_huecos["elementos"][0]["exceso"], 5)
        self.assertEqual(res_huecos["elementos"][0]["huecos"], 10)

        # Caso sintético: Docente con guardia de patio (slot 3) y sesión libre en slot 4
        # Debe marcar 0 huecos en lugar de considerar slot 4 como hueco
        horario_pati = []
        for d in range(5):
            horario_pati.append({"dia": d, "indice": 0, "marco": "A", "clases": [{"profesor": "P_PATI", "materia": "MAT"}]})
            horario_pati.append({"dia": d, "indice": 1, "marco": "A", "clases": [{"profesor": "P_PATI", "materia": "MAT"}]})
            horario_pati.append({"dia": d, "indice": 2, "marco": "A", "clases": [{"profesor": "P_PATI", "materia": "MAT"}]})
            horario_pati.append({"dia": d, "indice": 3, "marco": "A", "guardias": [{"profesor": "P_PATI", "nombre": "Pati", "enRecreos": True}]})
            # slot 4 libre por descanso de patio
            horario_pati.append({"dia": d, "indice": 5, "marco": "A", "clases": [{"profesor": "P_PATI", "materia": "MAT"}]})
            # slot 6 clase (haciendo 6h de span diario = 30h de permanencia si tuviera hueco, pero con s4 libre de pati es span 5h = 25h permanencia)
        datos_pati = {
            "profesores": [{"id": "P_PATI", "nombre": "Docente Con Pati", "abreviatura": "DPAT", "departamento": "Matemáticas"}],
            "marcos": marcos_sint,
            "horario": horario_pati
        }
        res_pati = auditar_consulta_profesores_permanencia_maxima(datos_pati, self.params)
        self.assertEqual(res_pati["totalAfectados"], 0)  # Cumple a 25h con 0 huecos libres

    def test_03h_auditoria_profesores_horario_incompatible(self):
        """
        Verifica la auditoría de 'H. Salida - H. Entrada incompatibles':
        1. Comprobación sobre datos reales (v1): 0 docentes con clases lectivas incompatibles (100% legal).
        2. Caso sintético con clase a última hora de Lunes (20:00-20:55) y primera hora de Martes (08:00-08:55):
           Detecta 11h 05m de descanso (< 12h legal) y 55 min de déficit.
        3. Caso sintético de fin de semana (Viernes slot 16 -> Lunes slot 0): No genera infracción (>59h descanso).
        4. Comprobación con solo_clases_descanso_nocturno=False: detecta las 2 presencias no lectivas (JGL y RGG).
        """
        from backend.auditoria.calidad import auditar_consulta_profesores_horario_incompatible

        # 1. Datos reales v1
        res = auditar_consulta_profesores_horario_incompatible(self.datos, self.params)
        self.assertEqual(res["id"], "profesores_horario_incompatible")
        self.assertEqual(res["totalEvaluados"], 178)
        self.assertEqual(res["totalAfectados"], 0)
        self.assertEqual(res["estado"], "OK")

        # 2. Caso sintético infractor (Lunes slot 16 -> Martes slot 0)
        marcos_sint = copy.deepcopy(self.datos.get("marcos", {}))
        datos_incomp = {
            "profesores": [{"id": "P_INCOMP", "nombre": "Docente Incompatible", "abreviatura": "DINC", "departamento": "Informática"}],
            "marcos": marcos_sint,
            "horario": [
                {"dia": 0, "indice": 16, "clases": [{"profesor": "P_INCOMP", "materia": "0441", "grupo": "1CFMA", "aula": "A101"}]},
                {"dia": 1, "indice": 0, "clases": [{"profesor": "P_INCOMP", "materia": "0442", "grupo": "1CFMA", "aula": "A102"}]}
            ]
        }
        res_incomp = auditar_consulta_profesores_horario_incompatible(datos_incomp, self.params)
        self.assertEqual(res_incomp["totalAfectados"], 1)
        self.assertEqual(res_incomp["estado"], "DESCUADRE")
        elem = res_incomp["elementos"][0]
        self.assertEqual(elem["abreviatura"], "DINC")
        self.assertEqual(elem["totalTransicionesIncompatibles"], 1)
        trans = elem["transiciones"][0]
        self.assertEqual(trans["diaSalidaNombre"], "Lunes")
        self.assertEqual(trans["diaEntradaNombre"], "Martes")
        self.assertEqual(trans["descansoTexto"], "11h 05m")
        self.assertEqual(trans["deficitMinutos"], 55)
        self.assertIn("descanso de 11h 05m", elem["fallos"][0])
        self.assertIn("mínimo legal 12h", elem["fallos"][0])

        # 3. Caso sintético de fin de semana (Viernes slot 16 -> Lunes slot 0): debe cumplir
        datos_finde = {
            "profesores": [{"id": "P_FINDE", "nombre": "Docente Fin de Semana", "abreviatura": "DFIN", "departamento": "Informática"}],
            "marcos": marcos_sint,
            "horario": [
                {"dia": 4, "indice": 16, "clases": [{"profesor": "P_FINDE", "materia": "0441", "grupo": "1CFMA", "aula": "A101"}]},
                {"dia": 0, "indice": 0, "clases": [{"profesor": "P_FINDE", "materia": "0442", "grupo": "1CFMA", "aula": "A102"}]}
            ]
        }
        res_finde = auditar_consulta_profesores_horario_incompatible(datos_finde, self.params)
        self.assertEqual(res_finde["totalAfectados"], 0)
        self.assertEqual(res_finde["estado"], "OK")

        # 4. Modo todas las actividades en datos reales: JGL (ED) y RGG (Junta)
        res_all = auditar_consulta_profesores_horario_incompatible(self.datos, {"solo_clases_descanso_nocturno": False})
        self.assertEqual(res_all["totalAfectados"], 2)
        abrevs = {el["abreviatura"] for el in res_all["elementos"]}
        self.assertEqual(abrevs, {"JGL", "RGG"})

    def test_03i_auditoria_profesores_guardias_mismo_dia(self):
        """
        Verifica la auditoría de 'Guardias mismo día':
        1. Comprobación sobre datos reales (v1): 20 docentes con múltiples guardias en un mismo día.
           - Top 1: JTR (Equipo Directivo) con 4 días afectados.
           - Caso docente ordinario: ESH (Anglés) con 1 día afectado (Lunes: slot 0 Matí y slot 4 Matí).
        2. Caso sintético que cumple: 1 guardia al día (Lunes slot 0, Martes slot 1) -> 0 afectados, OK.
        3. Caso sintético que incumple: 2 guardias el Lunes (slot 0 Matí, slot 4 Pati) -> 1 afectado, DESCUADRE.
        """
        from backend.auditoria.calidad import auditar_consulta_profesores_guardias_mismo_dia

        # 1. Datos reales v1
        res = auditar_consulta_profesores_guardias_mismo_dia(self.datos, self.params)
        self.assertEqual(res["id"], "profesores_guardias_mismo_dia")
        self.assertEqual(res["totalEvaluados"], 178)
        self.assertEqual(res["totalAfectados"], 20)
        self.assertEqual(res["estado"], "DESCUADRE")

        # Top 1: JTR
        p_jtr = res["elementos"][0]
        self.assertEqual(p_jtr["abreviatura"], "JTR")
        self.assertEqual(p_jtr["totalDiasMultiplesGuardias"], 4)
        self.assertTrue(p_jtr["esEquipoDirectivo"])

        # Docente ordinario: ESH
        p_esh = next((p for p in res["elementos"] if p["abreviatura"] == "ESH"), None)
        self.assertIsNotNone(p_esh)
        self.assertFalse(p_esh["esEquipoDirectivo"])
        self.assertEqual(p_esh["totalDiasMultiplesGuardias"], 1)
        dia_esh = p_esh["diasAfectados"][0]
        self.assertEqual(dia_esh["diaNombre"], "Lunes")
        self.assertEqual(dia_esh["totalGuardias"], 2)
        self.assertIn("Lunes: 2 guardias", dia_esh["texto"])

        # 2. Caso sintético que cumple: 1 guardia por día
        marcos_sint = copy.deepcopy(self.datos.get("marcos", {}))
        datos_cumple = {
            "profesores": [{"id": "P_OK", "nombre": "Docente 1 Guardia", "abreviatura": "DOK", "departamento": "Matemáticas"}],
            "marcos": marcos_sint,
            "horario": [
                {"dia": 0, "indice": 0, "guardias": [{"profesor": "P_OK", "nombre": "Matí"}]},
                {"dia": 1, "indice": 1, "guardias": [{"profesor": "P_OK", "nombre": "Matí"}]}
            ]
        }
        res_cumple = auditar_consulta_profesores_guardias_mismo_dia(datos_cumple, self.params)
        self.assertEqual(res_cumple["totalAfectados"], 0)
        self.assertEqual(res_cumple["estado"], "OK")

        # 3. Caso sintético que incumple: 2 guardias el mismo día
        datos_falla = {
            "profesores": [{"id": "P_FAIL", "nombre": "Docente Doble Guardia", "abreviatura": "DFAIL", "departamento": "Física"}],
            "marcos": marcos_sint,
            "horario": [
                {"dia": 0, "indice": 0, "guardias": [{"profesor": "P_FAIL", "nombre": "Matí"}]},
                {"dia": 0, "indice": 4, "guardias": [{"profesor": "P_FAIL", "nombre": "Pati"}]}
            ]
        }
        res_falla = auditar_consulta_profesores_guardias_mismo_dia(datos_falla, self.params)
        self.assertEqual(res_falla["totalAfectados"], 1)
        self.assertEqual(res_falla["estado"], "DESCUADRE")
        p_fail = res_falla["elementos"][0]
        self.assertEqual(p_fail["abreviatura"], "DFAIL")
        self.assertEqual(p_fail["totalDiasMultiplesGuardias"], 1)
        self.assertEqual(p_fail["diasAfectados"][0]["totalGuardias"], 2)
        self.assertIn("Lunes: 2 guardias", p_fail["fallos"][0])

    def test_03j_auditoria_profesores_guardias_patio(self):
        """
        Verifica la auditoría de 'Guardias Patio':
        1. Comprobación sobre datos reales (v1):
           - 53 docentes evaluados con guardia de recreo asignada.
           - 5 docentes con infracción (ambas sesiones contiguas ocupadas, sin compensación):
             * SBG (3 infracciones, PatiUECO)
             * PCN (2 infracciones, PatiUECO)
             * MGV (2 infracciones, PatiOrientació)
             * MSM (1 infracción, PatiOrientació)
             * EFC (1 infracción, PatiOrientació)
           - Todos los afectados pertenecen al departamento de 'Orientació Educativa'.
        2. Caso sintético que cumple: docente con clase en slot 2, guardia de recreo en slot 3, y slot 4 libre -> 0 afectados, OK.
        3. Caso sintético que cumple: docente con slot 2 libre, guardia de recreo en slot 3, y clase en slot 4 -> 0 afectados, OK.
        4. Caso sintético que incumple: docente con clase en slot 2, guardia en slot 3, y clase en slot 4 -> 1 afectado, DESCUADRE.
        """
        from backend.auditoria.calidad import auditar_consulta_profesores_guardias_patio

        # 1. Comprobación sobre datos reales v1
        res = auditar_consulta_profesores_guardias_patio(self.datos, self.params)
        self.assertEqual(res["id"], "profesores_guardias_patio")
        self.assertEqual(res["totalEvaluados"], 53)
        self.assertEqual(res["totalAfectados"], 5)
        self.assertEqual(res["estado"], "DESCUADRE")

        # Top 1: SBG
        p_sbg = res["elementos"][0]
        self.assertEqual(p_sbg["abreviatura"], "SBG")
        self.assertEqual(p_sbg["totalInfracciones"], 3)
        self.assertEqual(p_sbg["totalGuardiasPatio"], 3)
        self.assertEqual(p_sbg["tiposGuardiaPatio"], ["PatiUECO"])
        self.assertEqual(p_sbg["diasNombres"], ["Lunes", "Martes", "Viernes"])

        # Verificar conjunto de profesores afectados
        abrevs_afectados = {el["abreviatura"] for el in res["elementos"]}
        self.assertEqual(abrevs_afectados, {"SBG", "PCN", "MGV", "MSM", "EFC"})
        for el in res["elementos"]:
            self.assertEqual(el["departamento"], "Orientació Educativa")

        # 2. Caso sintético que cumple (sesión posterior libre)
        marcos_sint = copy.deepcopy(self.datos.get("marcos", {}))
        datos_cumple_post = {
            "profesores": [{"id": "P_OK1", "nombre": "Docente Cumple Post", "abreviatura": "DOK1", "departamento": "Matemáticas"}],
            "materias": [{"id": "MAT1", "nombre": "Matemáticas 1"}],
            "marcos": marcos_sint,
            "horario": [
                {"dia": 0, "indice": 2, "clases": [{"profesor": "P_OK1", "materia": "MAT1"}]},
                {"dia": 0, "indice": 3, "guardias": [{"profesor": "P_OK1", "nombre": "Pati", "enRecreos": True}]}
                # slot 4 libre
            ]
        }
        res_cumple_post = auditar_consulta_profesores_guardias_patio(datos_cumple_post, self.params)
        self.assertEqual(res_cumple_post["totalEvaluados"], 1)
        self.assertEqual(res_cumple_post["totalAfectados"], 0)
        self.assertEqual(res_cumple_post["estado"], "OK")

        # 3. Caso sintético que cumple (sesión anterior libre)
        datos_cumple_ant = {
            "profesores": [{"id": "P_OK2", "nombre": "Docente Cumple Ant", "abreviatura": "DOK2", "departamento": "Lengua"}],
            "materias": [{"id": "LEN1", "nombre": "Lengua 1"}],
            "marcos": marcos_sint,
            "horario": [
                # slot 2 libre
                {"dia": 0, "indice": 3, "guardias": [{"profesor": "P_OK2", "nombre": "Pati", "enRecreos": True}]},
                {"dia": 0, "indice": 4, "clases": [{"profesor": "P_OK2", "materia": "LEN1"}]}
            ]
        }
        res_cumple_ant = auditar_consulta_profesores_guardias_patio(datos_cumple_ant, self.params)
        self.assertEqual(res_cumple_ant["totalEvaluados"], 1)
        self.assertEqual(res_cumple_ant["totalAfectados"], 0)
        self.assertEqual(res_cumple_ant["estado"], "OK")

        # 4. Caso sintético que incumple (ambas sesiones anterior y posterior ocupadas)
        datos_falla = {
            "profesores": [{"id": "P_FAIL", "nombre": "Docente Sin Compensación", "abreviatura": "DFAIL", "departamento": "Física"}],
            "materias": [{"id": "FIS1", "nombre": "Física 1"}, {"id": "QUI1", "nombre": "Química 1"}],
            "marcos": marcos_sint,
            "horario": [
                {"dia": 0, "indice": 2, "clases": [{"profesor": "P_FAIL", "materia": "FIS1"}]},
                {"dia": 0, "indice": 3, "guardias": [{"profesor": "P_FAIL", "nombre": "PatiUECO", "enRecreos": True}]},
                {"dia": 0, "indice": 4, "clases": [{"profesor": "P_FAIL", "materia": "QUI1"}]}
            ]
        }
        res_falla = auditar_consulta_profesores_guardias_patio(datos_falla, self.params)
        self.assertEqual(res_falla["totalEvaluados"], 1)
        self.assertEqual(res_falla["totalAfectados"], 1)
        self.assertEqual(res_falla["estado"], "DESCUADRE")
        p_fail = res_falla["elementos"][0]
        self.assertEqual(p_fail["abreviatura"], "DFAIL")
        self.assertEqual(p_fail["totalInfracciones"], 1)
        self.assertEqual(p_fail["tiposGuardiaPatio"], ["PatiUECO"])
        self.assertIn("Anterior ocupada", p_fail["fallos"][0])
        self.assertIn("Posterior ocupada", p_fail["fallos"][0])

    def test_03k_auditoria_profesores_compensacion_guardias(self):
        """
        Verifica la consulta de 'Compensación de guardias':
        1. Comprobación sobre datos reales (v1):
           - Exactamente 3 profesores con sobrecarga lectiva (>=19h): STB (19h), MDS (19h), SGT (19h).
           - Todos cumplen con la compensación de guardias respecto al estándar de 3 guardias:
             * MDS: 19h lectivas, 2 guardias (-1 guardia vs 3 estándar) -> Compensado.
             * SGT: 19h lectivas, 2 guardias (-1 guardia vs 3 estándar) -> Compensado.
             * STB: 19h lectivas, 1 guardia (-2 guardias vs 3 estándar) -> Compensación favorable/extra.
           - Total evaluados: 3, total afectados (descuadres): 0, estado: 'OK'.
        2. Caso sintético con 19h lectivas y descuadre:
           - Docente con 19h lectivas y 3 guardias (0 reducción en vez de 1 exigida) -> 1 afectado, DESCUADRE.
        3. Caso sintético con 20h lectivas que cumple:
           - Docente con 20h lectivas y 1 guardia (reducción de 2 respecto a estándar 3) -> 0 afectados, OK.
        4. Caso sintético con 20h lectivas y descuadre:
           - Docente con 20h lectivas y 2 guardias (reducción de solo 1 en vez de 2 exigidas) -> 1 afectado, DESCUADRE.
        """
        from backend.auditoria.calidad import auditar_consulta_profesores_compensacion_guardias

        # 1. Comprobación sobre datos reales v1
        res = auditar_consulta_profesores_compensacion_guardias(self.datos, self.params)
        self.assertEqual(res["id"], "profesores_compensacion_guardias")
        self.assertEqual(res["totalEvaluados"], 3)
        self.assertEqual(res["totalAfectados"], 0)
        self.assertEqual(res["estado"], "OK")

        docentes_map = {el["abreviatura"]: el for el in res["elementos"]}
        self.assertIn("MDS", docentes_map)
        self.assertIn("SGT", docentes_map)
        self.assertIn("STB", docentes_map)

        # MDS: 19h, 2 guardias -> reduccion 1
        el_mds = docentes_map["MDS"]
        self.assertEqual(el_mds["horasLectivas"], 19)
        self.assertEqual(el_mds["guardiasAsignadas"], 2)
        self.assertEqual(el_mds["reduccionExigida"], 1)
        self.assertEqual(el_mds["reduccionAplicada"], 1)
        self.assertTrue(el_mds["cumple"])
        self.assertEqual(el_mds["tipoCompensacion"], "EXACTA")

        # SGT: 19h, 2 guardias -> reduccion 1
        el_sgt = docentes_map["SGT"]
        self.assertEqual(el_sgt["horasLectivas"], 19)
        self.assertEqual(el_sgt["guardiasAsignadas"], 2)
        self.assertEqual(el_sgt["reduccionExigida"], 1)
        self.assertEqual(el_sgt["reduccionAplicada"], 1)
        self.assertTrue(el_sgt["cumple"])
        self.assertEqual(el_sgt["tipoCompensacion"], "EXACTA")

        # STB: 19h, 1 guardia -> reduccion 2
        el_stb = docentes_map["STB"]
        self.assertEqual(el_stb["horasLectivas"], 19)
        self.assertEqual(el_stb["guardiasAsignadas"], 1)
        self.assertEqual(el_stb["reduccionExigida"], 1)
        self.assertEqual(el_stb["reduccionAplicada"], 2)
        self.assertTrue(el_stb["cumple"])
        self.assertEqual(el_stb["tipoCompensacion"], "FAVORABLE")

        # 2. Caso sintético con 19h y descuadre (3 guardias asignadas con estándar 3)
        datos_19h_fail = {
            "profesores": [{"id": "P_19_FAIL", "nombre": "Docente 19h Sin Reducción", "abreviatura": "D19F", "departamento": "Matemáticas"}],
            "horario": [
                # 19 clases
                *[{"dia": d, "indice": i, "clases": [{"profesor": "P_19_FAIL"}]} for d in range(4) for i in range(4)],  # 16
                {"dia": 4, "indice": 0, "clases": [{"profesor": "P_19_FAIL"}]},
                {"dia": 4, "indice": 1, "clases": [{"profesor": "P_19_FAIL"}]},
                {"dia": 4, "indice": 2, "clases": [{"profesor": "P_19_FAIL"}]},  # total 19
                # 3 guardias (sin reducción respecto a 3)
                {"dia": 0, "indice": 5, "guardias": [{"profesor": "P_19_FAIL", "nombre": "Matí"}]},
                {"dia": 1, "indice": 5, "guardias": [{"profesor": "P_19_FAIL", "nombre": "Matí"}]},
                {"dia": 2, "indice": 5, "guardias": [{"profesor": "P_19_FAIL", "nombre": "Matí"}]}
            ]
        }
        res_19h_fail = auditar_consulta_profesores_compensacion_guardias(datos_19h_fail, self.params)
        self.assertEqual(res_19h_fail["totalEvaluados"], 1)
        self.assertEqual(res_19h_fail["totalAfectados"], 1)
        self.assertEqual(res_19h_fail["estado"], "DESCUADRE")
        p_fail = res_19h_fail["elementos"][0]
        self.assertFalse(p_fail["cumple"])
        self.assertEqual(p_fail["reduccionAplicada"], 0)
        self.assertEqual(p_fail["guardiasMaximasPermitidas"], 2)
        self.assertIn("Tiene 3 guardias asignadas", p_fail["fallos"][0])

        # 3. Caso sintético con 20h cumpliendo (1 guardia asignada, reducción de 2)
        datos_20h_ok = {
            "profesores": [{"id": "P_20_OK", "nombre": "Docente 20h Compensado", "abreviatura": "D20OK", "departamento": "Física"}],
            "horario": [
                # 20 clases
                *[{"dia": d, "indice": i, "clases": [{"profesor": "P_20_OK"}]} for d in range(5) for i in range(4)],  # 20
                # 1 guardia (reducción de 2 respecto a estándar 3)
                {"dia": 0, "indice": 5, "guardias": [{"profesor": "P_20_OK", "nombre": "Matí"}]}
            ]
        }
        res_20h_ok = auditar_consulta_profesores_compensacion_guardias(datos_20h_ok, self.params)
        self.assertEqual(res_20h_ok["totalEvaluados"], 1)
        self.assertEqual(res_20h_ok["totalAfectados"], 0)
        self.assertEqual(res_20h_ok["estado"], "OK")
        p_20_ok = res_20h_ok["elementos"][0]
        self.assertTrue(p_20_ok["cumple"])
        self.assertEqual(p_20_ok["reduccionAplicada"], 2)
        self.assertEqual(p_20_ok["reduccionExigida"], 2)
        self.assertEqual(p_20_ok["tipoCompensacion"], "EXACTA")

        # 4. Caso sintético con 20h con descuadre (2 guardias asignadas en vez de máximo 1)
        datos_20h_fail = {
            "profesores": [{"id": "P_20_FAIL", "nombre": "Docente 20h Descuadre", "abreviatura": "D20F", "departamento": "Lengua"}],
            "horario": [
                # 20 clases
                *[{"dia": d, "indice": i, "clases": [{"profesor": "P_20_FAIL"}]} for d in range(5) for i in range(4)],  # 20
                # 2 guardias (reducción de 1 en vez de 2 exigidas)
                {"dia": 0, "indice": 5, "guardias": [{"profesor": "P_20_FAIL", "nombre": "Matí"}]},
                {"dia": 1, "indice": 5, "guardias": [{"profesor": "P_20_FAIL", "nombre": "Matí"}]}
            ]
        }
        res_20h_fail = auditar_consulta_profesores_compensacion_guardias(datos_20h_fail, self.params)
        self.assertEqual(res_20h_fail["totalEvaluados"], 1)
        self.assertEqual(res_20h_fail["totalAfectados"], 1)
        self.assertEqual(res_20h_fail["estado"], "DESCUADRE")
        p_20_fail = res_20h_fail["elementos"][0]
        self.assertFalse(p_20_fail["cumple"])
        self.assertEqual(p_20_fail["reduccionAplicada"], 1)
        self.assertEqual(p_20_fail["reduccionExigida"], 2)
        self.assertEqual(p_20_fail["guardiasMaximasPermitidas"], 1)

    def test_03l_auditoria_profesores_max_min_lectivas(self):
        """
        Verifica la consulta de calidad 'Max y min lectivas':
        1. Con datos reales v1: 11 afectados (10 con exceso >5h, 4 con defecto <2h, 3 con ambos en distintos días), estado DESCUADRE.
           Incluye profesores ordinarios (BAG, DLE, FDC, FSG, IAM, PSA, SILA) y miembros de Equipo Directivo (JGL, JTR, MJCG, SGC).
        2. Caso sintético con exceso (>5h en un día): detecta 1 afectado con exceso y estado DESCUADRE.
        3. Caso sintético con defecto (<2h en un día de docencia para jornada completa >=18h): detecta 1 afectado con defecto y estado DESCUADRE.
        4. Caso sintético a tiempo parcial (9h lectivas con 1h un día): no genera infracción de mínimo (<2h).
        5. Docentes de Equipo Directivo: computan todas sus sesiones con flag lectiva (guardias y reuniones directivas)
           hacia las 18h lectivas y se evalúan bajo las mismas reglas generales sin excepciones.
        """
        from backend.auditoria.calidad import auditar_consulta_profesores_max_min_lectivas

        # 1. Datos reales v1
        res = auditar_consulta_profesores_max_min_lectivas(self.datos, self.params)
        self.assertEqual(res["id"], "profesores_max_min_lectivas")
        self.assertEqual(res["totalEvaluados"], 178)
        self.assertEqual(res["totalAfectados"], 11)
        self.assertEqual(res["estado"], "DESCUADRE")
        self.assertEqual(len(res["elementos"]), 11)

        abrevs_afectados = {el["abreviatura"] for el in res["elementos"]}
        self.assertEqual(abrevs_afectados, {"BAG", "DLE", "FDC", "FSG", "IAM", "JGL", "JTR", "MJCG", "PSA", "SGC", "SILA"})

        # Comprobar desglose de infracciones
        infracciones_por_tipo = {el["abreviatura"]: el["tipoInfraccion"] for el in res["elementos"]}
        self.assertEqual(infracciones_por_tipo["JGL"], "EXCESO")   # Martes 7h (>5)
        self.assertEqual(infracciones_por_tipo["JTR"], "EXCESO")   # Martes 6h (>5)
        self.assertEqual(infracciones_por_tipo["MJCG"], "DEFECTO") # Miércoles 1h (<2)
        self.assertEqual(infracciones_por_tipo["SGC"], "AMBOS")    # Jueves 6h (>5), Viernes 1h (<2)
        self.assertEqual(infracciones_por_tipo["IAM"], "AMBOS")    # Miércoles 6h (>5), Martes 1h (<2)
        self.assertEqual(infracciones_por_tipo["PSA"], "AMBOS")    # Jueves 6h (>5), Martes 1h (<2)
        self.assertEqual(infracciones_por_tipo["BAG"], "EXCESO")   # Martes 6h (>5)
        self.assertEqual(infracciones_por_tipo["DLE"], "EXCESO")   # Jueves 6h (>5)
        self.assertEqual(infracciones_por_tipo["FDC"], "EXCESO")   # Martes 6h (>5)
        self.assertEqual(infracciones_por_tipo["FSG"], "EXCESO")   # Miércoles 6h (>5)
        self.assertEqual(infracciones_por_tipo["SILA"], "EXCESO")  # Martes 6h (>5)

        # 2. Caso sintético con exceso (>5h lectivas en un día)
        datos_exceso = {
            "profesores": [{"id": "P_EXC", "nombre": "Docente Exceso", "abreviatura": "DEXC", "departamento": "Informática", "esEquipoDirectivo": False}],
            "horario": [
                # 6 clases el lunes (dia 0)
                *[{"dia": 0, "indice": i, "clases": [{"profesor": "P_EXC", "materia": "M1"}]} for i in range(6)],
                # 3 clases el martes, 3 el miércoles, 3 el jueves, 3 el viernes = total 18h
                *[{"dia": d, "indice": i, "clases": [{"profesor": "P_EXC", "materia": "M1"}]} for d in range(1, 5) for i in range(3)]
            ]
        }
        res_exc = auditar_consulta_profesores_max_min_lectivas(datos_exceso, self.params)
        self.assertEqual(res_exc["totalAfectados"], 1)
        self.assertEqual(res_exc["estado"], "DESCUADRE")
        p_exc = res_exc["elementos"][0]
        self.assertEqual(p_exc["abreviatura"], "DEXC")
        self.assertEqual(p_exc["tipoInfraccion"], "EXCESO")
        self.assertEqual(p_exc["horasPorDiaArray"][0], 6)
        self.assertIn("6h lectivas (máximo permitido: 5h)", p_exc["fallos"][0])

        # 3. Caso sintético con defecto (<2h en un día para completo >=18h)
        datos_defecto = {
            "profesores": [{"id": "P_DEF", "nombre": "Docente Defecto", "abreviatura": "DDEF", "departamento": "Matemáticas", "esEquipoDirectivo": False}],
            "horario": [
                # 1 clase el lunes (dia 0)
                {"dia": 0, "indice": 0, "clases": [{"profesor": "P_DEF", "materia": "MAT"}]},
                # 4 el martes, 4 el miércoles, 5 el jueves, 4 el viernes = total 18h
                *[{"dia": 1, "indice": i, "clases": [{"profesor": "P_DEF", "materia": "MAT"}]} for i in range(4)],
                *[{"dia": 2, "indice": i, "clases": [{"profesor": "P_DEF", "materia": "MAT"}]} for i in range(4)],
                *[{"dia": 3, "indice": i, "clases": [{"profesor": "P_DEF", "materia": "MAT"}]} for i in range(5)],
                *[{"dia": 4, "indice": i, "clases": [{"profesor": "P_DEF", "materia": "MAT"}]} for i in range(4)]
            ]
        }
        res_def = auditar_consulta_profesores_max_min_lectivas(datos_defecto, self.params)
        self.assertEqual(res_def["totalAfectados"], 1)
        self.assertEqual(res_def["estado"], "DESCUADRE")
        p_def = res_def["elementos"][0]
        self.assertEqual(p_def["abreviatura"], "DDEF")
        self.assertEqual(p_def["tipoInfraccion"], "DEFECTO")
        self.assertEqual(p_def["horasPorDiaArray"][0], 1)
        self.assertIn("1h lectiva (mínimo exigido: 2h)", p_def["fallos"][0])

        # 4. Caso sintético a tiempo parcial (no se le exige mínimo de 2h)
        datos_parcial = {
            "profesores": [{"id": "P_PARC", "nombre": "Docente Parcial", "abreviatura": "DPARC", "departamento": "Religión", "esEquipoDirectivo": False}],
            "horario": [
                # 9h en total: 1h el lunes, 4h el martes, 4h el miércoles
                {"dia": 0, "indice": 0, "clases": [{"profesor": "P_PARC", "materia": "REL"}]},
                *[{"dia": 1, "indice": i, "clases": [{"profesor": "P_PARC", "materia": "REL"}]} for i in range(4)],
                *[{"dia": 2, "indice": i, "clases": [{"profesor": "P_PARC", "materia": "REL"}]} for i in range(4)]
            ]
        }
        res_parc = auditar_consulta_profesores_max_min_lectivas(datos_parcial, self.params)
        self.assertEqual(res_parc["totalAfectados"], 0)
        self.assertEqual(res_parc["estado"], "OK")

        # 5. Caso sintético Equipo Directivo: computa clases + guardias lectivas + reuniones lectivas (18h total)
        # y se evalúa sin excepciones: si tiene 6h un día y 1h otro día, se detecta
        datos_ed = {
            "profesores": [{"id": "P_ED", "nombre": "Docente Directivo", "abreviatura": "DED", "departamento": "Administración", "esEquipoDirectivo": True}],
            "horario": [
                # Lunes (dia 0): 3 clases
                *[{"dia": 0, "indice": i, "clases": [{"profesor": "P_ED", "materia": "ADM"}]} for i in range(3)],
                # Martes (dia 1): 6 guardias lectivas de equipo directivo (>5h exceso)
                *[{"dia": 1, "indice": i, "guardias": [{"profesor": "P_ED", "nombre": "EquipoDirectivo", "lectiva": True}]} for i in range(6)],
                # Miércoles (dia 2): 4 complementarias lectivas directivas
                *[{"dia": 2, "indice": i, "complementarias": [{"profesor": "P_ED", "tarea": "FUNCIONES DIRECTIVAS (L)", "lectiva": True}]} for i in range(4)],
                # Jueves (dia 3): 4 reuniones lectivas de equipo directivo
                *[{"dia": 3, "indice": i, "reuniones": [{"nombre": "Equip directiu", "lectiva": True, "profesores": ["P_ED"]}]} for i in range(4)],
                # Viernes (dia 4): 1 clase (<2h defecto)
                {"dia": 4, "indice": 0, "clases": [{"profesor": "P_ED", "materia": "ADM"}]}
            ]
        }
        res_ed = auditar_consulta_profesores_max_min_lectivas(datos_ed, self.params)
        self.assertEqual(res_ed["totalAfectados"], 1)
        self.assertEqual(res_ed["estado"], "DESCUADRE")
        p_ed = res_ed["elementos"][0]
        self.assertEqual(p_ed["horasLectivas"], 18)
        self.assertEqual(p_ed["tipoInfraccion"], "AMBOS")
        self.assertEqual(p_ed["horasPorDiaArray"], [3, 6, 4, 4, 1])

    def test_03m_auditoria_profesores_doble_turno(self):
        """
        Verifica la consulta de calidad 'Doble turno' (profesores_doble_turno):
        1. Datos reales v1: 83 profesores con sesiones de mañana y tarde, 43 de ellos con clases en ambos turnos.
           Comprueba docentes con mayor número de días de doble turno (FSC con 3 días, CDC con 3 días).
        2. Caso sintético con doble turno de clases: 2 clases por la mañana y 2 por la tarde el martes.
        3. Caso sintético con solo mañana: no genera incidencia de doble turno.
        """
        from backend.auditoria.calidad import auditar_consulta_profesores_doble_turno

        # 1. Datos reales v1
        res = auditar_consulta_profesores_doble_turno(self.datos, self.params)
        self.assertEqual(res["id"], "profesores_doble_turno")
        self.assertEqual(res["totalEvaluados"], 178)
        self.assertEqual(res["totalAfectados"], 83)
        self.assertEqual(res["totalConClasesAmbosTurnos"], 43)
        self.assertEqual(res["totalConClasesOrdinariasAmbosTurnos"], 31)
        self.assertEqual(res["totalSinContarRDD"], 51)
        self.assertEqual(res["totalSinContarRDDoTutoriaFP"], 38)
        self.assertEqual(res["totalSoloRDD"], 32)
        self.assertEqual(res["totalSoloRDDoTutoriaFP"], 45)
        self.assertEqual(res["estado"], "DESCUADRE")

        # Comprobar docentes con 3 días de doble turno
        tres_dias = [e for e in res["elementos"] if e["totalDiasDobleTurno"] == 3]
        abrevs_3d = {e["abreviatura"] for e in tres_dias}
        self.assertIn("FSC", abrevs_3d)
        self.assertIn("CDC", abrevs_3d)

        # 2. Caso sintético con doble turno (clases en mañana y tarde)
        datos_dt = {
            "profesores": [{"id": "P_DT", "nombre": "Docente Doble", "abreviatura": "DDT", "departamento": "Informática"}],
            "marcos": [
                {
                    "id": "A",
                    "tramos": [
                        {"dia": 1, "indice": 0, "horaEntrada": "08:00:00", "horaSalida": "08:55:00"},
                        {"dia": 1, "indice": 1, "horaEntrada": "08:55:00", "horaSalida": "09:50:00"},
                        {"dia": 1, "indice": 10, "horaEntrada": "15:00:00", "horaSalida": "15:55:00"},
                        {"dia": 1, "indice": 11, "horaEntrada": "15:55:00", "horaSalida": "16:50:00"}
                    ]
                }
            ],
            "horario": [
                {"dia": 1, "indice": 0, "marco": "A", "clases": [{"profesor": "P_DT", "materia": "M1"}]},
                {"dia": 1, "indice": 1, "marco": "A", "clases": [{"profesor": "P_DT", "materia": "M1"}]},
                {"dia": 1, "indice": 10, "marco": "A", "clases": [{"profesor": "P_DT", "materia": "M2"}]},
                {"dia": 1, "indice": 11, "marco": "A", "clases": [{"profesor": "P_DT", "materia": "M2"}]}
            ]
        }
        res_dt = auditar_consulta_profesores_doble_turno(datos_dt, self.params)
        self.assertEqual(res_dt["totalAfectados"], 1)
        self.assertEqual(res_dt["estado"], "DESCUADRE")
        p_dt = res_dt["elementos"][0]
        self.assertEqual(p_dt["totalDiasDobleTurno"], 1)
        self.assertEqual(p_dt["totalSesionesManana"], 2)
        self.assertEqual(p_dt["totalSesionesTarde"], 2)
        self.assertEqual(p_dt["tieneClasesAmbosTurnos"], True)
        self.assertEqual(p_dt["tipoDobleTurno"], "CLASES_AMBOS_TURNOS")

        # 3. Caso sintético con solo mañana (sin doble turno)
        datos_solo_m = {
            "profesores": [{"id": "P_M", "nombre": "Docente Mañana", "abreviatura": "DM", "departamento": "Matemáticas"}],
            "marcos": [
                {
                    "id": "A",
                    "tramos": [
                        {"dia": 0, "indice": 0, "horaEntrada": "08:00:00", "horaSalida": "08:55:00"},
                        {"dia": 0, "indice": 1, "horaEntrada": "08:55:00", "horaSalida": "09:50:00"}
                    ]
                }
            ],
            "horario": [
                {"dia": 0, "indice": 0, "marco": "A", "clases": [{"profesor": "P_M", "materia": "MAT"}]},
                {"dia": 0, "indice": 1, "marco": "A", "clases": [{"profesor": "P_M", "materia": "MAT"}]}
            ]
        }
        res_sm = auditar_consulta_profesores_doble_turno(datos_solo_m, self.params)
        self.assertEqual(res_sm["totalAfectados"], 0)
        self.assertEqual(res_sm["estado"], "OK")
        self.assertEqual(len(res_sm["elementos"]), 0)

    def test_04_motor_diferencial(self):
        """
        Simula una versión v2 modificada (resolviendo una incidencia y creando otra)
        para verificar que el motor diferencial clasifica con precisión:
        - Resueltas
        - Nuevas (regresiones)
        - Persistentes
        """
        datos_v1 = self.datos
        aud_v1 = auditar_calidad(datos_v1, self.params)

        # Crear copia de datos para simular v2
        datos_v2 = copy.deepcopy(datos_v1)
        
        # Eliminar una clase conflictiva en v2 (para resolver una incidencia)
        for tramo in datos_v2["horario"]:
            if tramo["clases"]:
                tramo["clases"].pop(0)
                break

        aud_v2 = auditar_calidad(datos_v2, self.params)
        diff = comparar_auditorias_calidad(aud_v1, aud_v2)

        resumen_diff = diff["resumenDiferencial"]
        self.assertIn("totalResueltas", resumen_diff)
        self.assertIn("totalNuevas", resumen_diff)
        self.assertIn("totalPersistentes", resumen_diff)

        # Debe haber al menos persistentes
        self.assertGreater(resumen_diff["totalPersistentes"], 0)

    def test_05_diferencial_rejilla(self):
        """Verifica la detección de cambios tramo a tramo en el horario de un profesor."""
        datos_v1 = self.datos
        datos_v2 = copy.deepcopy(datos_v1)

        # Mover una sesión del profesor 0 en v2
        p0_id = datos_v1["profesores"][0]["id"]
        # Intercambiar clase del tramo 0 al tramo 1
        clases_p0 = [c for c in datos_v2["horario"][0]["clases"] if c["profesor"] == p0_id]
        if clases_p0:
            c = clases_p0[0]
            datos_v2["horario"][0]["clases"].remove(c)
            datos_v2["horario"][1]["clases"].append(c)

            diff_grid = comparar_rejilla_horario(datos_v1["horario"], datos_v2["horario"], "profesor", p0_id)
            self.assertGreater(diff_grid["totalCambios"], 0)


    def test_06_optativas_y_modalidad(self):
        """
        Verifica que las asignaturas optativas y sesiones compartidas se computan
        a todos los grupos participantes (1BAHA, 2BAHA, 1ESO-4ESO), y que las horas
        esperadas discriminan correctamente entre Presencial y Semipresencial.
        """
        res = auditar_cantidad(self.datos, self.params)
        mapa_grupos = {g["abreviatura"]: g for g in res["grupos"]}

        # 1. Bachillerato (32h esperadas y asignadas)
        self.assertEqual(mapa_grupos["1BAHA"]["horasAsignadas"], 32)
        self.assertEqual(mapa_grupos["1BAHA"]["horasEsperadas"], 32)
        self.assertEqual(mapa_grupos["1BAHA"]["diferencia"], 0)
        self.assertEqual(mapa_grupos["2BAHA"]["horasAsignadas"], 32)
        self.assertEqual(mapa_grupos["2BAHA"]["horasEsperadas"], 32)

        # 2. 1º y 2º ESO (30h esperadas y asignadas para todos los grupos)
        for g_cod in ["1ESOA", "1ESOB", "1ESOC", "1ESOD", "2ESOA", "2ESOB", "2ESOC", "2ESOD"]:
            self.assertEqual(mapa_grupos[g_cod]["horasAsignadas"], 30, f"Fallo en {g_cod}")
            self.assertEqual(mapa_grupos[g_cod]["horasEsperadas"], 30, f"Fallo en {g_cod}")

        # 3. 3º y 4º ESO (32h esperadas y asignadas)
        for g_cod in ["3ESOA", "3ESOB", "3ESOC", "3ESOPCD", "4ESOA", "4ESOB", "4ESOC", "4ESOPDC"]:
            self.assertEqual(mapa_grupos[g_cod]["horasAsignadas"], 32, f"Fallo en {g_cod}")
            self.assertEqual(mapa_grupos[g_cod]["horasEsperadas"], 32, f"Fallo en {g_cod}")

        # 4. FP Semipresencial (26h esperadas y asignadas)
        for g_semi in ["1CFMD", "1CFSD", "2CFMD", "2CFSD"]:
            self.assertEqual(mapa_grupos[g_semi]["modalidad"], "Semipresencial")
            self.assertEqual(mapa_grupos[g_semi]["horasAsignadas"], 26)
            self.assertEqual(mapa_grupos[g_semi]["horasEsperadas"], 26)

        # 5. Cursos de Especialización
        self.assertEqual(mapa_grupos["1CESCI"]["modalidad"], "Presencial")
        self.assertEqual(mapa_grupos["1CESCI"]["horasAsignadas"], 24)
        self.assertEqual(mapa_grupos["1CESCI"]["horasEsperadas"], 24)


if __name__ == "__main__":
    unittest.main()

