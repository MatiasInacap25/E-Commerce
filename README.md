# E-Commerce — de DecidArch y Spikes a un MVP (capítulos 1–10)

Repositorio con los entregables de los capítulos 1 a 10 de la *Guía metodológica incremental: de DecidArch y Spikes a un MVP funcional* aplicados a la **Plataforma Comercial** (inventario, clientes, pedidos, pagos, identidad y consulta agregada GraphQL).

> **Lee primero:** [`docs/00-supuestos-y-pendientes.md`](docs/00-supuestos-y-pendientes.md). No se aportaron los registros reales de DecidArch ni de los spikes, así que las decisiones se derivan del DSL de ejemplo y están marcadas como **provisionales**. No hay resultados experimentales inventados.

## Mapa de capítulos

| Cap. | Tema | Entregable principal |
|---|---|---|
| 1 | Consolidación de decisiones y evidencias | [`docs/cap01-decisiones-evidencias.md`](docs/cap01-decisiones-evidencias.md) |
| 2 | Definición del MVP | [`docs/cap02-mvp.md`](docs/cap02-mvp.md) |
| 3 | Vertical slices y estrategia | [`docs/cap03-vertical-slices.md`](docs/cap03-vertical-slices.md) |
| 4 | Arquitectura como código | [`docs/cap04-arquitectura-como-codigo.md`](docs/cap04-arquitectura-como-codigo.md), [`architecture/workspace.dsl`](architecture/workspace.dsl) |
| 5 | C1 Contexto | [`docs/cap05-c1-contexto.md`](docs/cap05-c1-contexto.md) |
| 6 | C2 Contenedores | [`docs/cap06-c2-contenedores.md`](docs/cap06-c2-contenedores.md) |
| 7 | C3 Componentes selectivos | [`docs/cap07-c3-componentes.md`](docs/cap07-c3-componentes.md) |
| 8 | Vistas dinámicas | [`docs/cap08-vistas-dinamicas.md`](docs/cap08-vistas-dinamicas.md) |
| 9 | Bloques constructivos (BC) | [`docs/cap09-bloques-constructivos.md`](docs/cap09-bloques-constructivos.md) |
| 10 | Contract-first | [`docs/cap10-contratos.md`](docs/cap10-contratos.md), [`contracts/`](contracts/) |

Trazabilidad editable: [`docs/trazabilidad.csv`](docs/trazabilidad.csv).

## Verificación local

```bash
pip install -r requirements.txt
python tools/lint_dsl.py architecture/workspace.dsl   # coherencia del modelo y vistas
python tools/check_traceability.py                    # IDs citados vs. definidos
pytest -q                                             # contratos: esquemas, ejemplos, OpenAPI
```

El linter del DSL es una verificación propia y **no sustituye** a Structurizr: para renderizar y validar de forma oficial abre `architecture/workspace.dsl` con Structurizr Lite o Structurizr CLI (`structurizr.sh validate -workspace architecture/workspace.dsl`).

## Convención de identificadores

`ADR` decisión · `SP` spike · `EV` evidencia · `RI` incertidumbre residual · `CAP` capacidad · `F` flujo · `CA` criterio de aceptación · `NFR` calidad · `EX` exclusión · `DP` dependencia · `VS` vertical slice · `INC` incremento · `EN` habilitador · `BC` bloque constructivo · `OP` operación · `P` prueba.

## Capítulos 11–18 (construcción, validación y cierre)
| Cap. | Contenido | Ubicación |
|---|---|---|
| 11–12 | Paquetes por BC, escenarios, entorno, política del agente | `paquetes/`, `features/`, `fixtures/`, `entorno/`, `docs/decisiones-provisionales.md` |
| 13–15 | MVP (monolito modular, ADR07), pruebas P01–P10 | `src/ecommerce/`, `tests/e2e/`, `docs/cap13…15` |
| 16 | Ensamblaje, runbook, humo HTTP | `docs/cap16-ensamblaje.md`, `tools/smoke.py` |
| 17 | Validación con RUN reales | `docs/cap17-validacion.md`, `docs/evidencia/` |
| 18 | Cierre | `docs/cap18-cierre.md`, `docs/cierre/` |

**Estado honesto: Parcial.** Nada está "Demostrado": faltan aprobación humana de `docs/decisiones-provisionales.md`, interfaz, login, mediciones NFR y revisión de código.

Verificación completa: `python tools/registrar_ejecucion.py <etiqueta>` (lint, trazabilidad, paquetes, humo HTTP, pytest) y registra RUN.
