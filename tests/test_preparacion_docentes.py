"""
Pruebas automatizadas para el módulo de Docentes (Profesores) en Antigravity Horarios:
- Carga de profesores desde .xghc y almacenamiento en prep_docentes_trabajo (178 profesores)
- Comparativa de docentes entre ITACA y .xghc (claves externas oficiales, misma_clave, métricas)
- Procedimiento estándar de actualización de docentes (Reglas A, B, C)
- Edición inline de docentes de trabajo (renombrar, validación de duplicados y cascada a tutor en grupos)
- Sincronización en la exportación binaria .xghc de los nodos <profesores>
- Endpoints REST de la API FastAPI
"""

import gzip
import os
import unittest
import xml.etree.ElementTree as ET

from backend.main import (
    api_actualizar_docente_trabajo,
    api_actualizar_docentes,
    api_comparativa_docentes,
    api_listar_docentes_trabajo,
)
from backend.preparacion.database_preparacion import (
    actualizar_docente_trabajo,
    guardar_docentes_trabajo,
    listar_docentes_trabajo,
    obtener_docente_trabajo,
    listar_grupos_trabajo,
    guardar_grupos_trabajo,
)
from backend.preparacion.servicio_preparacion import (
    actualizar_docentes_desde_seleccion,
    cargar_xghc_a_base_datos,
    exportar_xghc_desde_base_datos,
    inicializar_fuentes_si_no_existen,
    obtener_comparativa_docentes,
    reiniciar_preparacion,
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FUENTES_DIR = os.path.join(BASE_DIR, "Fuentes")


class TestPreparacionDocentes(unittest.TestCase):

    def setUp(self):
        reiniciar_preparacion()

    def tearDown(self):
        reiniciar_preparacion()

    def test_01_cargar_xghc_puebla_docentes_trabajo(self):
        """Verifica que al cargar un fichero .xghc se pueblan los 178 profesores en prep_docentes_trabajo."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            resultado = cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        self.assertEqual(resultado["status"], "ok")
        self.assertEqual(resultado["docentes_cargados"], 178)

        docentes = listar_docentes_trabajo()
        self.assertEqual(len(docentes), 178)

        # Verificar un profesor con DNI y clave exportación
        d_arnau = next((d for d in docentes if d["codigo"] == "018979682J"), None)
        self.assertIsNotNone(d_arnau)
        self.assertEqual(d_arnau["nombre_completo"], "VICENTE JOSE ARNAU LOZANO")
        self.assertEqual(d_arnau["departamento"], "Administració")
        self.assertTrue(d_arnau["clave_xghc"].startswith("#018979682J#N#5#3128744865#"))
        self.assertEqual(d_arnau["clave_itaca"], "", "La clave_itaca debe iniciar vacía al cargar .xghc")

        # Verificar un profesor enmascarado
        d_valero = next((d for d in docentes if d["codigo"] == "***2155**"), None)
        self.assertIsNotNone(d_valero)
        self.assertEqual(d_valero["nombre_completo"], "MARIA VALERO SANMARTIN")
        self.assertEqual(d_valero["abreviatura"], "MVS")

    def test_02_comparativa_docentes_claves_y_metricas(self):
        """Verifica la comparativa de docentes entre ITACA y .xghc, matching multinivel y métricas."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        comp = obtener_comparativa_docentes()
        self.assertEqual(comp["status"], "ok")

        conteo = comp["conteo"]
        self.assertEqual(conteo["en_ambos"], 155)
        self.assertEqual(conteo["solo_xghc"], 23)
        self.assertGreater(conteo["solo_itaca"], 50)
        self.assertGreaterEqual(conteo["mismas_claves"], 140)

        # Verificar matching por siglas/nombre: JILA -> JOSE IGNACIO LOPEZ AZNAR
        jila = next((d for d in comp["docentes"] if d["codigo"] == "JILA"), None)
        self.assertIsNotNone(jila)
        self.assertEqual(jila["origen"], "ambos")
        self.assertIn("LOPEZ AZNAR", jila["nombre_itaca"])

    def test_03_actualizar_docentes_reglas_a_b_c(self):
        """Verifica las Reglas A (insertar de ITACA), B (actualizar clave oficial) y C (no borrar de .xghc)."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        comp_inicial = obtener_comparativa_docentes()

        # 1. Regla A: Docente solo en ITACA
        doc_itaca = next(d for d in comp_inicial["docentes"] if d["origen"] == "solo_itaca")
        cod_itaca = doc_itaca["codigo"]

        # 2. Regla B: Docente en ambos con clave discrepante (o idéntica)
        doc_ambos = next(d for d in comp_inicial["docentes"] if d["origen"] == "ambos" and d["clave_itaca"])
        cod_ambos = doc_ambos["codigo"]

        # 3. Regla C: Docente solo en .xghc
        doc_xghc = next(d for d in comp_inicial["docentes"] if d["origen"] == "solo_xghc")
        cod_xghc = doc_xghc["codigo"]

        res = actualizar_docentes_desde_seleccion([cod_itaca, cod_ambos, cod_xghc])
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["total_anadidos"], 1)
        self.assertEqual(res["total_actualizados"], 1)
        self.assertEqual(res["total_no_borrados_xghc"], 1)
        self.assertIn(cod_itaca, res["anadidos"])
        self.assertIn(cod_ambos, res["actualizados"])
        self.assertIn(cod_xghc, res["no_borrados_xghc"])

        # Verificar Regla A: Ahora existe en prep_docentes_trabajo
        d_nuevo = obtener_docente_trabajo(cod_itaca)
        self.assertIsNotNone(d_nuevo)
        self.assertEqual(d_nuevo["clave_itaca"], doc_itaca["clave_itaca"])

        # Verificar Regla B: Clave oficial actualizada preservando departamento
        d_upd = obtener_docente_trabajo(cod_ambos)
        self.assertEqual(d_upd["clave_itaca"], doc_ambos["clave_itaca"])
        self.assertEqual(d_upd["departamento"], doc_ambos["departamento"])

        # Verificar Regla C: El docente de .xghc NO fue eliminado
        d_preservado = obtener_docente_trabajo(cod_xghc)
        self.assertIsNotNone(d_preservado)

    def test_04_edicion_inline_docente_y_validacion_duplicados(self):
        """Verifica edición inline de docente, prevención de colisiones de código y propagación en cascada a tutor de grupos."""
        guardar_docentes_trabajo([{
            "codigo": "PROF_ORIG",
            "nombre": "Profesor Original",
            "abreviatura": "PO",
            "nombre_completo": "Profesor Original Completo",
            "departamento": "Informàtica",
            "clave_xghc": "#PROF_ORIG#N#3#1111#216880#"
        }, {
            "codigo": "PROF_EXISTE",
            "nombre": "Profesor Existente",
            "abreviatura": "PE",
            "nombre_completo": "Profesor Existente",
            "departamento": "Matemàtiques"
        }])

        # Asignar a un grupo de trabajo
        guardar_grupos_trabajo([{
            "codigo": "1ESOA",
            "nombre": "1º ESO A",
            "tutor_id": "PROF_ORIG",
            "tutor_nombre": "Profesor Original Completo"
        }])

        # Modificación de atributos sin renombrar
        ok = actualizar_docente_trabajo("PROF_ORIG", {
            "abreviatura": "PO_MOD",
            "departamento": "Ciències"
        })
        self.assertTrue(ok)
        d_mod = obtener_docente_trabajo("PROF_ORIG")
        self.assertEqual(d_mod["abreviatura"], "PO_MOD")
        self.assertEqual(d_mod["departamento"], "Ciències")

        # Intentar renombrar a un código ya existente -> Debe lanzar ValueError
        with self.assertRaises(ValueError):
            actualizar_docente_trabajo("PROF_ORIG", {"nuevo_codigo": "PROF_EXISTE"})

        # Renombrar código legítimamente -> Debe propagarse a tutor_id en prep_grupos_trabajo
        ok_rename = actualizar_docente_trabajo("PROF_ORIG", {
            "nuevo_codigo": "PROF_RENOMBRADO",
            "nombre_completo": "Profesor Renombrado"
        })
        self.assertTrue(ok_rename)
        self.assertIsNone(obtener_docente_trabajo("PROF_ORIG"))
        d_ren = obtener_docente_trabajo("PROF_RENOMBRADO")
        self.assertIsNotNone(d_ren)
        self.assertEqual(d_ren["nombre_completo"], "Profesor Renombrado")

        # Verificar cascada a tutor en grupo
        grupos = listar_grupos_trabajo()
        g_1esoa = next((g for g in grupos if g["codigo"] == "1ESOA"), None)
        self.assertIsNotNone(g_1esoa)
        self.assertEqual(g_1esoa["tutor_id"], "PROF_RENOMBRADO")
        self.assertEqual(g_1esoa["tutor_nombre"], "Profesor Renombrado")

    def test_05_exportar_xghc_sincroniza_profesores(self):
        """Verifica que al exportar a .xghc el bloque <profesores> se actualiza fielmente."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        # Modificar un docente existente
        actualizar_docente_trabajo("018979682J", {
            "abreviatura": "VJA_MOD",
            "nombre_completo": "ARNAU LOZANO, VICENTE JOSE MODIFICADO",
            "departamento": "Ed. Física Avanzada"
        })

        raw_xghc = exportar_xghc_desde_base_datos()
        self.assertIsInstance(raw_xghc, bytes)

        decomp = gzip.decompress(raw_xghc)
        xml_start = decomp.find(b"<?xml")
        xml_end = decomp.rfind(b"</datosGHC>") + len(b"</datosGHC>")
        root = ET.fromstring(decomp[xml_start:xml_end].decode("latin-1"))

        profesores_elem = root.find("profesores")
        self.assertIsNotNone(profesores_elem)

        # Buscar el profesor modificado
        p_mod = None
        for p in profesores_elem.findall("profesor"):
            if p.findtext("nombre") == "018979682J":
                p_mod = p
                break

        self.assertIsNotNone(p_mod)
        self.assertEqual(p_mod.findtext("abreviatura"), "VJA_MOD")
        self.assertEqual(p_mod.findtext("nombreCompleto"), "ARNAU LOZANO, VICENTE JOSE MODIFICADO")
        self.assertEqual(p_mod.findtext("departamento"), "Ed. Física Avanzada")

    def test_06_endpoints_api_docentes(self):
        """Verifica los 4 endpoints REST de FastAPI para docentes."""
        inicializar_fuentes_si_no_existen()

        # 1. GET comparativa
        comp = api_comparativa_docentes()
        self.assertEqual(comp["status"], "ok")
        self.assertIn("docentes", comp)

        # 2. GET docentes de trabajo
        docentes_list = api_listar_docentes_trabajo()
        self.assertIsInstance(docentes_list, list)

        # 3. POST actualizar docentes
        if comp["docentes"]:
            primer_cod = comp["docentes"][0]["codigo"]
            res_act = api_actualizar_docentes({"codigos": [primer_cod]})
            self.assertEqual(res_act["status"], "ok")

        # 4. PUT modificar docente
        if docentes_list:
            cod_doc = docentes_list[0]["codigo"]
            res_put = api_actualizar_docente_trabajo(cod_doc, {
                "abreviatura": "TEST_API"
            })
            self.assertEqual(res_put["status"], "ok")
            doc_mod = obtener_docente_trabajo(cod_doc)
            self.assertEqual(doc_mod["abreviatura"], "TEST_API")

    def test_07_plantilla_docente_y_exportacion(self):
        """Verifica la rejilla horaria del profesor, patrones, tutorías y su exportación al .xghc."""
        from backend.main import (
            api_obtener_plantilla_docente,
            api_alternar_celda_plantilla_docente,
            api_cambiar_bloque_plantilla_docente,
            api_aplicar_patron_docente,
        )
        from backend.preparacion.parser_xghc import parse_xghc

        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        docentes_list = listar_docentes_trabajo()
        self.assertGreater(len(docentes_list), 0)
        cod_doc = docentes_list[0]["codigo"]

        # 1. Visor inicial
        visor = api_obtener_plantilla_docente(cod_doc)
        self.assertEqual(visor["docente_codigo"], cod_doc)
        self.assertEqual(len(visor["filas"]), 13)

        # 2. Aplicar patrón solo_manana y verificar que la tarde queda prohibida
        res_pat = api_aplicar_patron_docente(cod_doc, {"patron": "solo_manana"})
        self.assertEqual(res_pat["status"], "ok")
        visor2 = api_obtener_plantilla_docente(cod_doc)
        self.assertEqual(visor2["filas"][7]["dias"]["0"], "prohibido")

        # 3. Alternar celda (dia=0, tramo_idx=0) -> prohibido
        res_alt = api_alternar_celda_plantilla_docente(cod_doc, {"dia": 0, "tramo_idx": 0, "nuevo_estado": "preferentementeNo2"})
        self.assertEqual(res_alt["nuevo_estado"], "preferentementeNo2")

        # 4. Bloque columna 1 -> prohibido
        res_blq = api_cambiar_bloque_plantilla_docente(cod_doc, {"tipo": "columna", "valor": 1, "nuevo_estado": "prohibido"})
        self.assertEqual(res_blq["status"], "ok")

        # 5. Exportar a .xghc y verificar que la plantilla del profesor se conserva en el XML
        bytes_exp = exportar_xghc_desde_base_datos()
        datos_exp = parse_xghc(bytes_exp)
        prof_exp = next((p for p in datos_exp["profesores"] if p["nombre"] == cod_doc), None)
        self.assertIsNotNone(prof_exp)
        self.assertEqual(prof_exp["plantilla"].get("0_0"), "preferentementeNo2")
        self.assertEqual(prof_exp["plantilla"].get("1_0"), "prohibido")


if __name__ == "__main__":
    unittest.main()
