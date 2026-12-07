"""
Suite de Pruebas Automatizadas para la Fase 1 de Preparación de Horarios (.xghc).
Verifica parsers de ITACA y Peñalara, comparativa de grupos con claves externas,
asignación de aulas/tutores y rejilla de disponibilidad semanal idéntica a Peñalara.
"""

import os
import unittest
from backend.preparacion.parser_itaca import parse_itaca_xml
from backend.preparacion.parser_xghc import parse_xghc
from backend.preparacion.servicio_preparacion import (
    inicializar_fuentes_si_no_existen,
    reiniciar_preparacion,
    obtener_comparativa_grupos,
    generar_tabla_grupos_desde_seleccion,
    obtener_recursos_disponibles,
    obtener_plantilla_grupo_para_visor,
    alternar_estado_tramo,
    cambiar_bloque_plantilla,
    aplicar_patron_horario
)
from backend.preparacion.database_preparacion import (
    listar_grupos_trabajo,
    actualizar_grupo_trabajo
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SAMPLE_ITACA = os.path.join(BASE_DIR, "Fuentes", "EntidadesHorario202606271.xml")
SAMPLE_XGHC = os.path.join(BASE_DIR, "Fuentes", "Hor26_27_20260727_v3.xghc")


class TestPreparacionFase1(unittest.TestCase):

    def setUp(self):
        reiniciar_preparacion()
        inicializar_fuentes_si_no_existen()
        from backend.preparacion.servicio_preparacion import cargar_xghc_a_base_datos
        with open(SAMPLE_XGHC, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

    def test_01_parser_itaca(self):
        """Verifica que el parser de ITACA extrae correctamente las entidades con sus IDs."""
        datos = parse_itaca_xml(SAMPLE_ITACA)
        self.assertEqual(len(datos["grupos"]), 82)
        self.assertEqual(len(datos["docentes"]), 217)
        self.assertEqual(len(datos["aulas"]), 84)
        self.assertEqual(len(datos["sesiones_horario"]), 80)
        self.assertEqual(len(datos["contenidos"]), 4155)

        # Verificar grupo 1CFMR
        g_1cfmr = next((g for g in datos["grupos"] if g["codigo"] == "1CFMR"), None)
        self.assertIsNotNone(g_1cfmr)
        self.assertEqual(g_1cfmr["grupo_id"], "3561065419")
        self.assertEqual(g_1cfmr["ensenanza"], "5")

    def test_02_parser_xghc(self):
        """Verifica que el parser de .xghc de Peñalara extrae entidades, tramos y claves."""
        datos = parse_xghc(SAMPLE_XGHC)
        self.assertEqual(len(datos["grupos"]), 82)
        self.assertEqual(len(datos["profesores"]), 178)
        self.assertEqual(len(datos["aulas"]), 84)

        # Verificar que 1CFMR tiene la clave de exportación y plantilla
        g_1cfmr = next((g for g in datos["grupos"] if g["nombre"] == "1CFMR"), None)
        self.assertIsNotNone(g_1cfmr)
        self.assertEqual(g_1cfmr["claveDeExportacion"], "#1CFMR#5#3561065419#")
        self.assertEqual(g_1cfmr["aula"], "LABORA6")
        self.assertGreater(len(g_1cfmr["plantilla"]), 20)

    def test_03_comparativa_grupos(self):
        """Verifica el cruce de grupos entre ITACA y .xghc con claves externas."""
        comp = obtener_comparativa_grupos()
        conteo = comp["conteo"]
        grupos = comp["grupos"]

        self.assertEqual(conteo["total"], 82)
        self.assertEqual(conteo["ambos"], 82)
        self.assertEqual(conteo["solo_itaca"], 0)
        self.assertEqual(conteo["solo_xghc"], 0)

        # Verificar clave de 1CFMR en ambos
        g_1cfmr = next((g for g in grupos if g["codigo"] == "1CFMR"), None)
        self.assertIsNotNone(g_1cfmr)
        self.assertEqual(g_1cfmr["clave_itaca"], "#1CFMR#5#3561065419#")
        self.assertEqual(g_1cfmr["clave_xghc"], "#1CFMR#5#3561065419#")

    def test_04_generar_tabla_grupos_y_recursos(self):
        """Verifica la generación de la tabla de grupos de trabajo con aula y tutor."""
        codigos = ["1CFMR", "1CFMA", "1ESOA"]
        res = generar_tabla_grupos_desde_seleccion(codigos)
        self.assertEqual(res["status"], "ok")

        trabajo = listar_grupos_trabajo(solo_seleccionados=True)
        codigos_trabajo = [g["codigo"] for g in trabajo]
        for c in codigos:
            self.assertIn(c, codigos_trabajo)

        # Verificar recursos disponibles para desplegables
        recursos = obtener_recursos_disponibles()
        self.assertGreaterEqual(len(recursos["aulas"]), 84)
        self.assertGreaterEqual(len(recursos["docentes"]), 217)

    def test_05_visor_plantilla_penalara_1cfmr(self):
        """Verifica que la cuadrícula de 1CFMR reproduce con exactitud las 13 sesiones y caritas de Peñalara."""
        # Asegurar que 1CFMR está en trabajo con plantilla limpia de XGHC
        generar_tabla_grupos_desde_seleccion(["1CFMR"], sobrescribir_plantilla=True)
        visor = obtener_plantilla_grupo_para_visor("1CFMR")

        self.assertEqual(len(visor["filas"]), 13)
        self.assertEqual(visor["grupo_codigo"], "1CFMR")
        self.assertEqual(visor["aula"], "LABORA6")

        # Filas 1 a 6 (mañana) deben estar disponibles (carita verde)
        for i in range(6):
            for dia in range(5):
                self.assertEqual(visor["filas"][i]["dias"][str(dia)], "disponible")

        # Fila 7 (sesion 7, indice 8, 14:05):
        # Lunes, Martes, Jueves: preferentementeNo2 (amarilla)
        # Miércoles, Viernes: prohibido
        fila_7 = visor["filas"][6]["dias"]
        self.assertEqual(fila_7["0"], "preferentementeNo2")
        self.assertEqual(fila_7["1"], "preferentementeNo2")
        self.assertEqual(fila_7["2"], "prohibido")
        self.assertEqual(fila_7["3"], "preferentementeNo2")
        self.assertEqual(fila_7["4"], "prohibido")

        # Filas 8 a 13 (tardes, 15:00 a 20:55) deben estar prohibidas
        for i in range(7, 13):
            for dia in range(5):
                self.assertEqual(visor["filas"][i]["dias"][str(dia)], "prohibido")

    def test_06_edicion_interactiva_y_patrones(self):
        """Verifica la alternancia interactiva de celdas y la aplicación de patrones."""
        generar_tabla_grupos_desde_seleccion(["1ESOA"], sobrescribir_plantilla=True)
        
        # Alternar celda (Lunes primera hora: dia 0, tramo 0): pasa de disponible a prohibido
        res_alt = alternar_estado_tramo("1ESOA", dia=0, tramo_idx=0)
        self.assertEqual(res_alt["nuevo_estado"], "prohibido")

        # Aplicar patrón solo tarde
        res_pat = aplicar_patron_horario("1ESOA", "solo_tarde")
        self.assertEqual(res_pat["status"], "ok")

        visor = obtener_plantilla_grupo_para_visor("1ESOA")
        # Mañanas deben estar prohibidas
        self.assertEqual(visor["filas"][0]["dias"]["0"], "prohibido")
        self.assertEqual(visor["filas"][1]["dias"]["1"], "prohibido")

    def test_07_cambio_en_bloque_y_recreos(self):
        """Verifica el cambio de estados en bloque (fila, columna y todo) y la información de recreos."""
        generar_tabla_grupos_desde_seleccion(["1BAHA"])
        
        # 1. Verificar recreos y horas en visor
        visor = obtener_plantilla_grupo_para_visor("1BAHA")
        self.assertEqual(len(visor["recreos"]), 4)
        self.assertEqual(visor["filas"][0]["hora_inicio"], "08:00")
        self.assertEqual(visor["filas"][1]["hora_inicio"], "08:55")

        # 2. Cambiar toda la fila 1 (sesion 1) a prohibido
        res_fila = cambiar_bloque_plantilla("1BAHA", tipo="fila", valor=1, nuevo_estado="prohibido")
        self.assertEqual(res_fila["status"], "ok")
        self.assertEqual(res_fila["total_afectadas"], 5)
        visor2 = obtener_plantilla_grupo_para_visor("1BAHA")
        for dia in range(5):
            self.assertEqual(visor2["filas"][0]["dias"][str(dia)], "prohibido")

        # 3. Cambiar toda la columna del Lunes (dia 0) a preferentementeNo2
        res_col = cambiar_bloque_plantilla("1BAHA", tipo="columna", valor=0, nuevo_estado="preferentementeNo2")
        self.assertEqual(res_col["status"], "ok")
        self.assertEqual(res_col["total_afectadas"], 13)
        visor3 = obtener_plantilla_grupo_para_visor("1BAHA")
        for f in visor3["filas"]:
            self.assertEqual(f["dias"]["0"], "preferentementeNo2")

        # 4. Cambiar toda la tabla a disponible
        res_todo = cambiar_bloque_plantilla("1BAHA", tipo="todo", nuevo_estado="disponible")
        self.assertEqual(res_todo["status"], "ok")
        self.assertEqual(res_todo["total_afectadas"], 65)
        visor4 = obtener_plantilla_grupo_para_visor("1BAHA")
        for f in visor4["filas"]:
            for dia in range(5):
                self.assertEqual(f["dias"][str(dia)], "disponible")

    def test_08_inicializar_fuentes_puebla_todas_las_entidades(self):
        """Verifica que inicializar_fuentes_si_no_existen puebla todas las tablas de trabajo al arrancar."""
        from backend.preparacion.database_preparacion import (
            listar_cursos_trabajo,
            listar_sesiones_trabajo,
            listar_ocupaciones_trabajo,
            listar_aulas_trabajo,
            listar_materias_trabajo,
            listar_docentes_trabajo,
        )
        reiniciar_preparacion()
        inicializar_fuentes_si_no_existen()

        self.assertGreater(len(listar_grupos_trabajo()), 0)
        self.assertGreater(len(listar_cursos_trabajo()), 0)
        self.assertGreater(len(listar_sesiones_trabajo()), 0)
        self.assertGreater(len(listar_ocupaciones_trabajo()), 0)
        self.assertGreater(len(listar_aulas_trabajo()), 0)
        self.assertGreater(len(listar_materias_trabajo()), 0)
        self.assertGreater(len(listar_docentes_trabajo()), 0)


if __name__ == "__main__":
    unittest.main()
