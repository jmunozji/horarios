"""
Pruebas automatizadas para el ciclo de gestión de ficheros .xghc de Peñalara GHC:
- Nuevo (reinicio de base de datos)
- Cargar (ingesta de .xghc y poblado de base de datos)
- Exportar (generación binaria fidedigna gzip + cabecera M\x06\xc0 + XML ISO-8859-1 + sufijo)
"""

import unittest
import os
import gzip
import struct
from backend.preparacion.servicio_preparacion import (
    reiniciar_preparacion,
    cargar_xghc_a_base_datos,
    exportar_xghc_desde_base_datos,
    obtener_comparativa_grupos
)
from backend.preparacion.database_preparacion import (
    listar_grupos_trabajo,
    actualizar_grupo_trabajo,
    actualizar_plantilla_grupo,
    obtener_fuente_datos,
    guardar_fuente_datos,
    guardar_grupos_trabajo
)
from backend.preparacion.parser_xghc import parse_xghc

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FUENTES_DIR = os.path.join(BASE_DIR, "Fuentes")


class TestCicloXGHC(unittest.TestCase):

    def setUp(self):
        # Asegurar estado limpio inicial
        reiniciar_preparacion()

    def tearDown(self):
        # Limpiar al finalizar para no afectar otras suites
        reiniciar_preparacion()

    def test_01_nuevo_borra_tablas(self):
        """Verifica que 'Nuevo' deja la base de datos limpia."""
        # Poblar primero con algo
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "test.xghc")

        self.assertGreater(len(listar_grupos_trabajo()), 0)

        # Ejecutar reinicio
        res = reiniciar_preparacion()
        self.assertEqual(res["status"], "ok")
        self.assertEqual(len(listar_grupos_trabajo()), 0)
        self.assertIsNone(obtener_fuente_datos("xghc"))

    def test_02_cargar_xghc_puebla_base_datos(self):
        """Verifica que 'Cargar' importa los grupos, tutores, aulas y plantillas."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            res = cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["grupos"], 82)
        self.assertGreater(res["aulas"], 50)
        self.assertGreater(res["profesores"], 100)
        # Claves esperadas por la UI en los diálogos de notificación
        self.assertEqual(res["grupos_cargados"], 82)
        self.assertGreater(res["aulas_cargadas"], 50)
        self.assertGreater(res["docentes_cargados"], 100)

        grupos = listar_grupos_trabajo()
        self.assertEqual(len(grupos), 82)

        # Verificar que 1CFMR tiene su plantilla y clave de exportación
        g_1cfmr = next((g for g in grupos if g["codigo"] == "1CFMR"), None)
        self.assertIsNotNone(g_1cfmr)
        self.assertTrue(len(g_1cfmr["plantilla"]) > 0)
        self.assertTrue(g_1cfmr["clave_xghc"].startswith("#1CFMR#"))

    def test_03_exportar_xghc_genera_binario_valido(self):
        """Verifica que 'Exportar' genera un binario .xghc válido que Peñalara puede leer."""
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "Hor26_27_20260727_v3.xghc")

        # Modificar un grupo en la base de datos
        actualizar_grupo_trabajo(
            codigo="1CFMR",
            aula_codigo="A999",
            tutor_id="TUTOR_TEST",
            tutor_nombre="Profesor Tutor Test"
        )
        # Modificar plantilla de 1CFMR (por ejemplo, prohibir lunes a primera hora 0_0)
        actualizar_plantilla_grupo("1CFMR", {"0_0": "prohibido", "0_1": "preferentementeNo2"})

        # Exportar a binario .xghc
        xghc_bytes = exportar_xghc_desde_base_datos()
        self.assertIsInstance(xghc_bytes, bytes)
        self.assertGreater(len(xghc_bytes), 1000)

        # Descomprimir gzip
        raw_decompressed = gzip.decompress(xghc_bytes)

        # Verificar cabecera Peñalara de 7 bytes: b'M\x06\xc0' + longitud
        magic = raw_decompressed[:3]
        self.assertEqual(magic, b"M\x06\xc0")
        xml_len_declared = struct.unpack("<I", raw_decompressed[3:7])[0]

        # Verificar sección XML
        xml_start = raw_decompressed.find(b"<?xml")
        xml_end = raw_decompressed.rfind(b"</datosGHC>") + len(b"</datosGHC>")
        actual_xml_bytes = raw_decompressed[xml_start:xml_end]
        self.assertEqual(xml_len_declared, len(actual_xml_bytes) + 1)

        # Parsear con parse_xghc (simulando lectura por Peñalara GHC)
        parsed = parse_xghc(xghc_bytes)
        self.assertGreater(len(parsed["grupos"]), 0)

        # Comprobar que los cambios de 1CFMR están reflejados en el fichero generado
        g_exp = next((g for g in parsed["grupos"] if g["nombre"] == "1CFMR"), None)
        self.assertIsNotNone(g_exp)
        self.assertEqual(g_exp["aula"], "A999")
        self.assertEqual(g_exp["profesorTutor"], "TUTOR_TEST")
        self.assertEqual(g_exp["plantilla"].get("0_0"), "prohibido")
        self.assertEqual(g_exp["plantilla"].get("0_1"), "preferentementeNo2")

    def test_04_endpoints_fastapi(self):
        """Verifica los endpoints de la API: nuevo, cargar-xghc y exportar-xghc."""
        import asyncio
        import io
        from starlette.datastructures import UploadFile
        from backend.main import (
            api_preparacion_nuevo,
            api_preparacion_cargar_xghc,
            api_preparacion_exportar_xghc
        )

        # 1. Reiniciar con endpoint
        res_nuevo = api_preparacion_nuevo()
        self.assertEqual(res_nuevo["status"], "ok")

        # 2. Cargar con endpoint
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            content = f.read()

        uf = UploadFile(filename="Hor26_27_20260727_v3.xghc", file=io.BytesIO(content))
        res_cargar = asyncio.run(api_preparacion_cargar_xghc(uf))
        self.assertEqual(res_cargar["status"], "ok")
        self.assertEqual(res_cargar["grupos"], 82)

        # 3. Exportar con endpoint
        resp_exportar = api_preparacion_exportar_xghc()
        self.assertEqual(resp_exportar.media_type, "application/octet-stream")
        self.assertIn("Horario_Preparacion_2026.xghc", resp_exportar.headers["Content-Disposition"])
        self.assertGreater(len(resp_exportar.body), 1000)

        # 4. Subir fichero ITACA con endpoint
        from backend.main import api_subir_fichero_preparacion
        ruta_itaca = os.path.join(FUENTES_DIR, "EntidadesHorario202606271.xml")
        with open(ruta_itaca, "rb") as f:
            content_itaca = f.read()
        uf_itaca = UploadFile(filename="EntidadesHorario202606271.xml", file=io.BytesIO(content_itaca))
        res_itaca = asyncio.run(api_subir_fichero_preparacion(file=uf_itaca, tipo="itaca"))
        self.assertEqual(res_itaca["status"], "ok")
        self.assertEqual(res_itaca["grupos"], 82)
        self.assertEqual(res_itaca["docentes"], 217)
        self.assertEqual(res_itaca["aulas"], 84)

    def test_05_procedimiento_actualizar_grupos(self):
        """
        Verifica el procedimiento de actualización:
        - Cargar ITACA NO altera datos internos.
        - Comparativa contrasta ITACA vs datos internos (En ambos, ITACA, .xghc).
        - 'Actualizar grupos' añade nuevos de ITACA, actualiza claves en ambos
          (preservando aula/tutor/plantilla) y NO borra grupos que solo están en .xghc.
        """
        from backend.preparacion.servicio_preparacion import (
            actualizar_grupos_desde_seleccion,
            obtener_comparativa_grupos
        )
        from backend.preparacion.database_preparacion import (
            guardar_fuente_datos,
            guardar_grupos_trabajo,
            listar_grupos_trabajo,
            actualizar_grupo_trabajo,
            actualizar_plantilla_grupo
        )

        reiniciar_preparacion()

        # 1. Cargar .xghc base
        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            cargar_xghc_a_base_datos(f.read(), "test.xghc")

        # Modificar aula, tutor y plantilla de 1CFMR en datos internos
        actualizar_grupo_trabajo("1CFMR", aula_codigo="AULA_PRESERVADA", tutor_id="TUTOR_PRESERVADO", tutor_nombre="Tutor Preservado")
        actualizar_plantilla_grupo("1CFMR", {"0_0": "prohibido", "1_1": "preferentementeNo"})

        # Añadir un grupo exclusivo en .xghc (extinguido)
        guardar_grupos_trabajo([{
            "codigo": "GRUPO_VIEJO_XGHC",
            "nombre": "Grupo Antiguo Extinguido",
            "clave_xghc": "#VIEJO#",
            "aula_codigo": "A99",
            "tutor_id": "T99"
        }])

        # 2. Cargar fuente ITACA con un grupo nuevo adicional
        from backend.preparacion.parser_itaca import parse_itaca_xml
        ruta_itaca = os.path.join(FUENTES_DIR, "EntidadesHorario202606271.xml")
        datos_itaca = parse_itaca_xml(ruta_itaca)
        # Añadimos un grupo ficticio nuevo en ITACA
        datos_itaca["grupos"].append({
            "codigo": "GRUPO_NUEVO_ITACA",
            "nombre": "Grupo Nuevo 2026",
            "grupo_id": "999999",
            "ensenanza": "9",
            "curso_codigo": "C99",
            "curso_nombre": "Curso Nuevo ITACA"
        })
        guardar_fuente_datos("itaca", "itaca_test.xml", datos_itaca)

        # 3. Comprobar la comparativa
        comp = obtener_comparativa_grupos()
        grupos_comp = {g["codigo"]: g for g in comp["grupos"]}

        # 1CFMR debe estar 'ambos' y mostrar su aula y tutor de datos internos
        g_1cfmr = grupos_comp.get("1CFMR")
        self.assertIsNotNone(g_1cfmr)
        self.assertEqual(g_1cfmr["origen"], "ambos")
        self.assertEqual(g_1cfmr["aula_actual"], "AULA_PRESERVADA")
        self.assertEqual(g_1cfmr["tutor_nombre"], "Tutor Preservado")

        # GRUPO_NUEVO_ITACA debe ser 'solo_itaca'
        g_nuevo = grupos_comp.get("GRUPO_NUEVO_ITACA")
        self.assertIsNotNone(g_nuevo)
        self.assertEqual(g_nuevo["origen"], "solo_itaca")
        self.assertEqual(g_nuevo["clave_itaca"], "#GRUPO_NUEVO_ITACA#9#999999#")

        # GRUPO_VIEJO_XGHC debe ser 'solo_xghc'
        g_viejo = grupos_comp.get("GRUPO_VIEJO_XGHC")
        self.assertIsNotNone(g_viejo)
        self.assertEqual(g_viejo["origen"], "solo_xghc")

        # 4. Ejecutar "Actualizar grupos" seleccionando los 3
        res = actualizar_grupos_desde_seleccion(["1CFMR", "GRUPO_NUEVO_ITACA", "GRUPO_VIEJO_XGHC"])
        self.assertIn("GRUPO_NUEVO_ITACA", res["anadidos"])
        self.assertIn("1CFMR", res["actualizados"])
        self.assertIn("GRUPO_VIEJO_XGHC", res["no_borrados_xghc"])

        # 5. Verificar estado final de los datos internos
        internos_post = {g["codigo"]: g for g in listar_grupos_trabajo()}

        # 1CFMR debe mantener su aula, tutor y plantilla intactos
        cfmr_post = internos_post["1CFMR"]
        self.assertEqual(cfmr_post["aula_codigo"], "AULA_PRESERVADA")
        self.assertEqual(cfmr_post["tutor_id"], "TUTOR_PRESERVADO")
        self.assertEqual(cfmr_post["plantilla"].get("0_0"), "prohibido")
        self.assertTrue(cfmr_post["clave_itaca"].startswith("#1CFMR#"))

        # GRUPO_NUEVO_ITACA debe haberse añadido a datos internos
        self.assertIn("GRUPO_NUEVO_ITACA", internos_post)
        self.assertEqual(internos_post["GRUPO_NUEVO_ITACA"]["clave_itaca"], "#GRUPO_NUEVO_ITACA#9#999999#")

        # GRUPO_VIEJO_XGHC NO debe haberse borrado
        self.assertIn("GRUPO_VIEJO_XGHC", internos_post)

    def test_06_recargar_xghc_reemplaza_datos_internos(self):
        """
        Verifica que al cargar un nuevo .xghc:
        - Si se eliminó un grupo del fichero, ya NO aparece en la base de datos interna.
        - Si se eliminó la clave externa de un grupo en el .xghc, queda vacía en datos internos
          y se muestra como '—' en la comparativa (incluso si ITACA está cargado).
        """
        import xml.etree.ElementTree as ET

        ruta_xghc = os.path.join(FUENTES_DIR, "Hor26_27_20260727_v3.xghc")
        with open(ruta_xghc, "rb") as f:
            contenido_original = f.read()

        # 1. Cargar .xghc original
        cargar_xghc_a_base_datos(contenido_original, "original.xghc")
        grupos_orig = {g["codigo"]: g for g in listar_grupos_trabajo()}
        self.assertIn("1CFMR", grupos_orig)
        self.assertIn("1ESOA", grupos_orig)
        self.assertTrue(grupos_orig["1ESOA"]["clave_xghc"].startswith("#1ESOA#"))

        # 2. Descomprimir el original, modificar XML (borrar grupo 1CFMR y quitar clave a 1ESOA)
        # y volver a comprimir como un .xghc nuevo
        raw = gzip.decompress(contenido_original)
        xml_start = raw.find(b"<?xml")
        if xml_start == -1:
            xml_start = raw.find(b"<datosGHC")
        xml_end = raw.rfind(b"</datosGHC>") + len(b"</datosGHC>")
        suffix = raw[xml_end:]
        xml_bytes = raw[xml_start:xml_end]

        root = ET.fromstring(xml_bytes)
        grupos_elem = root.find("grupos")
        for g_elem in list(grupos_elem.findall("grupo")):
            nombre = g_elem.findtext("nombre")
            if nombre == "1CFMR":
                grupos_elem.remove(g_elem)
            elif nombre == "1ESOA":
                clave_elem = g_elem.find("claveDeExportacion")
                if clave_elem is not None:
                    g_elem.remove(clave_elem)

        new_xml = ET.tostring(root, encoding="ISO-8859-1")
        if not new_xml.startswith(b"<?xml"):
            new_xml = b'<?xml version="1.0" encoding="ISO-8859-1"?>\r\n' + new_xml
        new_prefix = b"M\x06\xc0" + struct.pack("<I", len(new_xml) + 1)
        nuevo_xghc = gzip.compress(new_prefix + new_xml + suffix)

        # 3. Cargar el fichero modificado
        res = cargar_xghc_a_base_datos(nuevo_xghc, "modificado.xghc")
        self.assertEqual(res["status"], "ok")

        # 4. Verificar datos internos: 1CFMR no debe existir, y 1ESOA no debe tener clave
        grupos_nuevos = {g["codigo"]: g for g in listar_grupos_trabajo()}
        self.assertNotIn("1CFMR", grupos_nuevos, "El grupo 1CFMR fue borrado del .xghc y no debe seguir existiendo")
        self.assertIn("1ESOA", grupos_nuevos)
        self.assertEqual(grupos_nuevos["1ESOA"]["clave_xghc"], "", "La clave de 1ESOA fue borrada del .xghc y debe estar vacía")
        self.assertEqual(grupos_nuevos["1ESOA"]["clave_itaca"], "", "La clave_itaca no debe auto-rellenarse al cargar .xghc")

        # 5. Verificar comparativa: 1ESOA debe mostrar clave_xghc como '—'
        comp = obtener_comparativa_grupos()
        comp_map = {g["codigo"]: g for g in comp["grupos"]}
        self.assertIn("1ESOA", comp_map)
        self.assertEqual(comp_map["1ESOA"]["clave_xghc"], "—")

    def test_07_renombrar_grupo_actualiza_comparativa(self):
        """
        Verifica que al renombrar un grupo en prep_grupos_trabajo:
        - Si su código cambia para coincidir con el de ITACA, la comparativa lo reconoce como 'ambos'.
        - Lanza error si se intenta renombrar a un código ya existente.
        """
        from backend.preparacion.parser_itaca import parse_itaca_xml

        # 1. Cargar ITACA base
        ruta_itaca = os.path.join(FUENTES_DIR, "EntidadesHorario202606271.xml")
        datos_itaca = parse_itaca_xml(ruta_itaca)
        guardar_fuente_datos("itaca", "itaca.xml", datos_itaca)

        # 2. Guardar un grupo interno con nombre discrepante (ej. '1ESO-DISCREPANTE')
        guardar_grupos_trabajo([{
            "codigo": "1ESO-DISCREPANTE",
            "nombre": "1ESO-DISCREPANTE",
            "clave_xghc": "#OLD#",
            "aula_codigo": "A101"
        }])

        # En la comparativa, 1ESO-DISCREPANTE es 'solo_xghc' y 1ESOA es 'solo_itaca'
        comp = obtener_comparativa_grupos()
        comp_map = {g["codigo"]: g for g in comp["grupos"]}
        self.assertEqual(comp_map["1ESO-DISCREPANTE"]["origen"], "solo_xghc")
        self.assertEqual(comp_map["1ESOA"]["origen"], "solo_itaca")

        # 3. Renombrar '1ESO-DISCREPANTE' a '1ESOA'
        ok = actualizar_grupo_trabajo("1ESO-DISCREPANTE", nuevo_codigo="1ESOA")
        self.assertTrue(ok)

        # 4. Ahora 1ESO-DISCREPANTE ya no existe y 1ESOA es 'ambos' en la comparativa
        comp_post = obtener_comparativa_grupos()
        comp_post_map = {g["codigo"]: g for g in comp_post["grupos"]}
        self.assertNotIn("1ESO-DISCREPANTE", comp_post_map)
        self.assertIn("1ESOA", comp_post_map)
        self.assertEqual(comp_post_map["1ESOA"]["origen"], "ambos")
        self.assertEqual(comp_post_map["1ESOA"]["aula_actual"], "A101")

        # 5. Intentar renombrar a un código duplicado debe fallar con ValueError
        guardar_grupos_trabajo([{
            "codigo": "OTRO_GRUPO",
            "nombre": "OTRO_GRUPO"
        }])
        with self.assertRaises(ValueError):
            actualizar_grupo_trabajo("OTRO_GRUPO", nuevo_codigo="1ESOA")

    def test_08_comparativa_misma_clave(self):
        """
        Verifica el cálculo del campo 'misma_clave':
        - True: grupo en 'ambos' cuyas claves externas coinciden.
        - False: grupo en 'ambos' cuyas claves externas difieren.
        - None: grupo exclusivo de ITACA ('solo_itaca') o de .xghc ('solo_xghc').
        """
        from backend.preparacion.parser_itaca import parse_itaca_xml
        reiniciar_preparacion()

        # 1. Cargar ITACA base
        ruta_itaca = os.path.join(FUENTES_DIR, "EntidadesHorario202606271.xml")
        datos_itaca = parse_itaca_xml(ruta_itaca)
        guardar_fuente_datos("itaca", "itaca.xml", datos_itaca)

        # Buscar clave real de 1ESOA en ITACA
        g_itaca_1esoa = next(g for g in datos_itaca["grupos"] if g["codigo"] == "1ESOA")
        clave_itaca_real = f"#{g_itaca_1esoa['codigo']}#{g_itaca_1esoa['ensenanza']}#{g_itaca_1esoa['grupo_id']}#"

        # 2. Configurar grupos en trabajo:
        # - 1ESOA: en 'ambos' con MISMA clave
        # - 1CFMR: en 'ambos' con DISTINTA clave
        # - GRUPO_SOLO_XGHC: en 'solo_xghc'
        guardar_grupos_trabajo([
            {
                "codigo": "1ESOA",
                "nombre": "1º ESO A",
                "clave_xghc": clave_itaca_real
            },
            {
                "codigo": "1CFMR",
                "nombre": "1º Ciclo",
                "clave_xghc": "#CLAVE_OBSOLETA_DISTINTA#"
            },
            {
                "codigo": "GRUPO_SOLO_XGHC",
                "nombre": "Grupo Solo Interno",
                "clave_xghc": "#CLAVE_INTERNA#"
            }
        ])

        comp = obtener_comparativa_grupos()
        grupos_map = {g["codigo"]: g for g in comp["grupos"]}

        # 1ESOA: en ambos, misma clave -> True
        self.assertEqual(grupos_map["1ESOA"]["origen"], "ambos")
        self.assertIs(grupos_map["1ESOA"]["misma_clave"], True)

        # 1CFMR: en ambos, clave distinta -> False
        self.assertEqual(grupos_map["1CFMR"]["origen"], "ambos")
        self.assertIs(grupos_map["1CFMR"]["misma_clave"], False)

        # GRUPO_SOLO_XGHC: solo en xghc -> None
        self.assertEqual(grupos_map["GRUPO_SOLO_XGHC"]["origen"], "solo_xghc")
        self.assertIsNone(grupos_map["GRUPO_SOLO_XGHC"]["misma_clave"])

        # 1ESOB: en ITACA pero no en trabajo -> solo_itaca -> None
        self.assertEqual(grupos_map["1ESOB"]["origen"], "solo_itaca")
        self.assertIsNone(grupos_map["1ESOB"]["misma_clave"])


if __name__ == "__main__":
    unittest.main()


