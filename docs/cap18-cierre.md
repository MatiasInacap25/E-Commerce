# Capítulo 18 — Cierre y defensa

Estado global: **Parcial**. No se declara un MVP demostrado (ver `docs/cierre/estado_cierre_documental.json`).

## Inventario de entregables
| Capítulo | Producto | Ubicación |
|---|---|---|
| 1–10 | decisiones, MVP, VS, C4, contratos | `docs/cap01…cap10`, `architecture/`, `contracts/` |
| 11–12 | paquetes, escenarios, entorno | `paquetes/`, `features/`, `entorno/`, `.env.example` |
| 13–15 | código y pruebas | `src/ecommerce/`, `tests/` |
| 16–17 | ensamblaje y validación | `docs/cap16…17`, `tools/smoke.py`, `docs/evidencia/` |
| 18 | cierre | `docs/cierre/` |

## Guion de demostración (5 pasos)
1. `python tools/smoke.py` → F01–F04 por HTTP real.
2. `python -m pytest -q` → 57 pruebas (contratos + P01–P10).
3. Mostrar `docs/evidencia/registro_ejecuciones.csv` (RUN con commit y salida).
4. Mostrar `docs/cierre/acta_cierre.csv` (qué es Parcial / No demostrado).
5. Mostrar `docs/decisiones-provisionales.md` (lo que Matias debe aprobar).

## Ruta de evidencia
Criterio (CA) → prueba (P) → archivo de test → RUN → commit. `docs/trazabilidad.csv` + `matriz_pruebas.csv` + `registro_ejecuciones.csv`.

## Registro de cambios sobre ADR/contratos
| Cambio | Origen | Estado |
|---|---|---|
| ADR07 monolito modular | DP-06 | propuesto |
| CH-01 respuesta 403 | DP-02 | propuesto |
| CH-02 listas GraphQL nulables | RI05 | propuesto |

## Declaración de uso de IAG
Todo el código, pruebas y documentos de los capítulos 1–18 fueron generados por Claude. No hubo revisión humana de código. Los ADR/SP provienen del DSL, no de decisiones ni spikes reales.

## Límites declarados
Sin interfaz; sin login; pago/identidad simulados; proceso único; sin mediciones NFR; sin CI; Structurizr CLI oficial no ejecutado; una sola máquina (nube).

## Plan de evolución
`docs/cierre/plan_evolucion.csv` (EV01–EV08). Lo primero: EV01, aprobación humana de las decisiones provisionales.
