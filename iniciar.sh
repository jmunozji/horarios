#!/usr/bin/env bash
# Script para iniciar la Plataforma de Auditoría de Horarios GHC
cd "$(dirname "$0")"

if [ -f ".venv/bin/python" ]; then
    PYTHON_BIN=".venv/bin/python"
else
    PYTHON_BIN="python3"
fi

echo "================================================================"
echo " Iniciando servidor de Auditoría de Horarios GHC..."
echo " Acceso en el navegador: http://localhost:8001"
echo " (Pulsa Ctrl + C en cualquier momento para detenerlo)"
echo "================================================================"
"$PYTHON_BIN" run_server.py
