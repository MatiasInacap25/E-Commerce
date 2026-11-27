# Capítulo 13 — Construcción asistida por IAG

Construcción realizada por Claude (IAG) siguiendo los paquetes del cap. 11. **Ninguna revisión humana ha ocurrido aún** (ver estado en cada fila).

## Ficha de uso de IAG (G0)
| Campo | Valor |
|---|---|
| Herramienta | Claude (Sonnet 5.5) en sesión Claude Code |
| Insumos entregados | manifiestos, contratos, esquemas, feature files, política del agente |
| Artefactos generados | `src/ecommerce/*.py`, `tests/e2e/*` |
| Rutas modificadas | `src/`, `tests/`, `tools/`, `docs/`, y `contracts/` por CH-01/CH-02 (**declarado, pendiente de aprobación**) |
| Prompts | instrucción del usuario: "capítulos 11 a 18"; no se guardó un prompt por BC (limitación) |

## Matriz de revisión por BC
| BC | Módulo | Prueba | Ejecutada | Revisión humana | Hallazgos IAG |
|---|---|---|---|---|---|
| BC03 | auth.py | P08 | sí | pendiente | token guardado como hash; sin login HTTP (DP-01) |
| BC02 | gateway.py | P08, P01 | sí | pendiente | 401 antes de invocar pedidos (contador) |
| BC04 | inventory.py | P01, P02, P04 | sí | pendiente | reserva atómica; `liberar` como compensación |
| BC07 | payments.py | P04 | sí | pendiente | doble por umbral |
| BC08 | orders.py (OrderStore) | P03, P05 | sí | pendiente | pedido + clave en una transacción |
| BC05 | orders.py (OrderService) | P03–P05 | sí | pendiente | orden idempotencia → reservar → pagar → persistir |
| BC06 | orders.py (consultar) | P06, P07 | sí | pendiente | 404 idéntico (DP-02) |
| BC09 | graphql_api.py | P09, P10 | sí | pendiente | profundidad 4; lista nulable |
| BC01 | static/ | P01–P03 | **no construido** | — | interfaz mínima no implementada |

## Hallazgos y límites
- BC01 (interfaz) **no se construyó**: VS01–VS04 se demuestran a nivel API, no de usuario final.
- La concurrencia de reserva solo se respalda con `BEGIN IMMEDIATE` de SQLite; no hay prueba de carga.
- Tres mutaciones manuales confirmaron que P04, P05b, P07 y P08 detectan defectos introducidos a propósito.
