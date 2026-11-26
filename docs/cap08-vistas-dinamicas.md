# Capítulo 8 — Vistas dinámicas de los vertical slices

Regla central: una vista dinámica **describe una interacción diseñada**; no demuestra que exista ni que funcione. Todas las vistas están en [`architecture/workspace.dsl`](../architecture/workspace.dsl) (11 vistas dinámicas, 19 vistas en total).

## E1. DSL acumulado con C1, C2, C3 selectivo y vistas dinámicas

Cada vista tiene clave estable `D_F<nn>_<escenario>`. El linter comprueba que **cada paso corresponde a una relación declarada** y respeta el ámbito (vista de sistema: sin componentes; vista de contenedor: solo sus componentes).

## E2. Catálogo de escenarios y su fundamento

| Vista | VS | Escenario | Riesgo / fundamento |
|---|---|---|---|
| D_F01_Exito | VS01 | Consulta de catálogo correcta | ADR01, ADR02 |
| D_F01_Recuperacion | VS01 | Inventario no responde → error controlado → reintento | NFR03, SP01 (hipótesis) |
| D_F02_Exito | VS02 | Pedido: identidad, stock, pago simulado, persistencia | ADR01–ADR04 / RI02, RI03 |
| D_F02_Reintento | VS02 | Misma clave → mismo pedido | ADR04 / RI04, SP02 |
| D_F02_Idempotencia_C3 | VS02 | Detalle interno de `orders` | ADR04, ADR06 |
| D_F03_Propio | VS03 | Pedido propio | ADR06 |
| D_F03_Ajeno | VS03 | Recurso ajeno no divulgado | ADR06 / RI06, SP04 |
| D_F03_Expirada | VS03 | Sesión expirada: rechazo antes de `orders` | ADR03 / RI03 |
| D_F04_GraphQL_Exito | VS04 | Agregación de inventario y pedidos | ADR05 |
| D_F04_GraphQL_Parcial | VS04 | Fallo de una dependencia no se oculta | ADR05 / SP03 |
| D_F04_GraphQL_Limite_C3 | VS04 | Rechazo por complejidad sin llamar a resolvers | ADR05 / RI05, SP03 |

## E3. Tabla de pasos y mensajes con contratos pendientes

Los contratos se confirman en el [capítulo 10](cap10-contratos.md).

| Escenario | Paso | Mensaje | Contrato pendiente |
|---|---|---|---|
| F01 | 2 | `GET /productos` | OP01 (parámetros de paginación, filtros) |
| F01 | 4 | `inventory → dbInventory` | Contrato de persistencia de catálogo |
| F02 | 2 | `POST /pedidos` + clave | OP02: cabecera de idempotencia, cuerpo, respuestas |
| F02 | 6 | `orders → inventory` | Contrato interno de reserva de stock |
| F02 | 8 | `orders → payments` | Contrato interno de pago (doble) |
| F02 | 10 | `orders → dbOrders` | Persistencia de pedido y clave |
| F03 | 2 | `GET /pedidos/{id}` | OP03: respuesta propia, rechazo ajeno/expirada |
| F03 | 3–4 | `apiGateway ↔ authService` | Contrato de validación de identidad |
| F04 | 2 | `POST /graphql` | OP04: esquema, límite de complejidad, errores parciales |

## E4. Trazabilidad VS–CA–P–RUN–E

`RUN` = ejecución y `E` = evidencia. **No hay ejecuciones ni evidencia aún**; la columna está identificada expresamente como pendiente.

| VS | CA | Vista | P | RUN | E |
|---|---|---|---|---|---|
| VS01 | CA01 | D_F01_Exito | P01 | no ejecutada | — |
| VS01 | CA01 | D_F01_Recuperacion | P02 | no ejecutada | — |
| VS02 | CA02 | D_F02_Exito | P03, P04 | no ejecutada | — |
| VS02 | CA03 | D_F02_Reintento, D_F02_Idempotencia_C3 | P05 | no ejecutada | — |
| VS03 | CA04 | D_F03_Propio | P06 | no ejecutada | — |
| VS03 | CA04 | D_F03_Ajeno | P07 | no ejecutada | — |
| VS03 | CA04 | D_F03_Expirada | P08 | no ejecutada | — |
| VS04 | CA05 | D_F04_GraphQL_Exito | P09 | no ejecutada | — |
| VS04 | CA05 | D_F04_GraphQL_Parcial, D_F04_GraphQL_Limite_C3 | P10 | no ejecutada | — |

## E5. Revisión, supuestos y actualizaciones requeridas

| Observación | Acción |
|---|---|
| En F02 la reserva de stock y el pago son pasos separados; si el pago falla tras reservar, el stock queda reservado | Definir compensación (RI02) en capítulo 10 |
| F02 "pago simulado" no permite concluir nada sobre cobros reales (DP01) | Mantener la salvedad en pruebas |
| F03: "no revela recurso ajeno" admite 404 o 403 | Decisión abierta RI06; el contrato propone 404 |
| Los pasos 4 y 5 de F04 son paralelos (misma numeración) | Intencional |
| Revisión por pares | Pendiente |

## E6. Transferencia a contratos y bloques constructivos

Responsabilidades que pasan al capítulo 9: frontend mínimo, entrada y control de acceso, identidad, inventario, registro de pedidos con idempotencia, consulta protegida, pago simulado, persistencia de pedidos y agregación GraphQL. Contratos que se derivan en el capítulo 10: OP01–OP04 y errores.

## Criterios de avance

| N. | Condición | Estado |
|---|---|---|
| 1 | Cada vista tiene disparador y resultado observable | cumple |
| 2 | Elementos existen en el modelo | cumple (linter) |
| 3 | Pasos con relación declarada | cumple (linter) |
| 4 | Negativos modelados (ajeno, expirada, parcial, límite, recuperación) | cumple |
| 5 | Parte no ejecutada identificada | cumple |
