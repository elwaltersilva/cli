# Contributing Guide

Gracias por querer contribuir. Sugerencia de flujo:

1. Crea un fork y una rama: `feat/<tu-feature>`
2. Ejecuta y prueba local: `python cli.py`
3. Si agregas herramientas nuevas, documenta en `README.md` y `config.yml`
4. Abre el PR con un resumen claro y screenshots si aplica

### Estilo
- Python 3.8+.
- Mantén los wrappers en `core/tools.py` siguiendo la convención `tools_<name>`.
- Respeta la salida a `reports/run_<id>/` y agrega tus resultados al `summary` cuando corresponda.

### Seguridad
- No incluyas API keys ni credenciales en el repo.
- No subas `reports/` ni `logs/` (están en `.gitignore`).

¡Gracias!
