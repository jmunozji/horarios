"""
Script de arranque para el servidor web de Gestión y Auditoría de Horarios.
Permite el acceso concurrente a los 3 jefes de estudios desde la red local o navegador.
"""

import os
import uvicorn

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8001))
    host = os.environ.get("HOST", "0.0.0.0")
    print(f"================================================================")
    print(f" Plataforma de Auditoría de Horarios GHC Peñalara")
    print(f" Servicio activo para Jefatura de Estudios")
    print(f" Acceso local: http://localhost:{port}")
    print(f" Acceso red:   http://<IP-DE-ESTE-EQUIPO>:{port}")
    print(f"================================================================")
    uvicorn.run("backend.main:app", host=host, port=port, reload=True)
