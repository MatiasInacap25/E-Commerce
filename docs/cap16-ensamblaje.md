# Capítulo 16 — Ensamblaje reproducible

## Runbook (RUN de ensamblaje)
```bash
git clone https://github.com/MatiasInacap25/E-Commerce && cd E-Commerce
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python tools/smoke.py                 # humo HTTP real en localhost
.venv/bin/python -m pytest -q                   # regresión completa
PORT=8000 .venv/bin/python -m ecommerce.server  # (con PYTHONPATH=src) servidor de desarrollo
.venv/bin/python tools/emitir_sesion.py cliente_a cliente   # sesión de prueba (DP-01)
```

## Evidencia de reproducción
Se clonó el repo en un directorio temporal, se creó un virtualenv nuevo y se instalaron las dependencias desde `requirements.txt`: `smoke` → OK y `pytest` → 57 aprobadas (misma sesión cloud; **no** en otra máquina ni SO).

## Alcance y límites
- Ensamblaje = proceso único + 3 SQLite (ADR07). Sin contenedores Docker, sin CI, sin despliegue.
- Smoke usa TCP real en localhost, pero pago e identidad son dobles.
- `PYTHONPATH=src` es necesario para el servidor; no hay paquete instalable (pendiente).
- EX16-01 (laboratorio) no cuenta como evidencia de producto.
