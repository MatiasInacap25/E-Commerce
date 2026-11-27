# Capítulo 15 — Incrementos y regresión

## Incrementos (orden aplicado)
INC01 catálogo+gateway+auth → INC02 pedidos (pago, idempotencia) → INC03 consulta protegida → INC04 GraphQL.
La regresión es la suite completa (`pytest`: contratos 46 + e2e 11), reejecutada en cada RUN.

## Impacto sobre C4 (conciliación)
| Elemento C4 | Implementación | Diferencia |
|---|---|---|
| Contenedores separados | módulos de un proceso (ADR07) | **desviación declarada** |
| Secret manager | variables de entorno (`.env.example`) | simplificado |
| Auth Service | `auth.py`, sesiones opacas | login por HTTP excluido (DP-01) |
| Payments | `payments.py` doble | simulado (EX03) |
| Frontend | no construido | BC01 pendiente |
| GraphQL Gateway | `graphql_api.py` en el mismo proceso | sin red |

CH-01 (403) y CH-02 (listas GraphQL nulables) validados por pytest de contratos; **pendiente aprobación**.
