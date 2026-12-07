# Plataforma de Horarios GHC Peñalara (Jefatura de Estudios)

Aplicación web local con backend en **FastAPI** y base de datos **SQLite** para la preparación de ficheros `.xghc` (comparativa con ITACA, edición de tablas y revisión previa) y auditoría de horarios generados `.xrho`.

## Módulos principales

- **Parámetros del Centro (`/parametros`)**: Configuración compartida de departamentos, grupos esperados, horas lectivas por nivel, guardias y tabla unificada de **Horas de permanencia**.
- **Preparación de horarios — Importación y Edición (`/preparacion`)**: Comparativa ITACA vs `.xghc`, actualización de tablas de trabajo, edición de sesiones lectivas y plantillas semanales, y exportación a `.xghc`.
- **Preparación de horarios — Revisión (`/revision`)**: Comprobación previa de cantidad para Horarios de Grupos y Horarios de Profesores antes de exportar el `.xghc`.
- **Auditoría de horarios `.xrho` (`/app`)**: Cuadro de mando comparativo, consultas de cantidad, reglas de calidad y visor semanal por profesor/grupo/aula.

## Puesta en marcha en un equipo nuevo

1. Crear y activar el entorno virtual e instalar dependencias:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```
2. Iniciar el servidor web:
   ```bash
   ./iniciar.sh
   ```
   Acceso por defecto en `http://localhost:8001`.
3. Cargar desde la pantalla principal (`/`) los ficheros `.xml` de ITACA, `.xghc` o `.xrho` del centro.

> **Privacidad:** Las carpetas `data/` (bases de datos SQLite) y `Fuentes/` (ficheros `.xml`, `.xghc` y `.xrho`) están excluidas en `.gitignore` para no subir nunca datos reales del centro a GitHub.
