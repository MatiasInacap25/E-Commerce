# Capítulo 7 — C3: diagramas de componentes selectivos

Vistas: `C3_API_Gateway`, `C3_GraphQL`, `C3_Auth_Service`, `C3_Orders` en [`architecture/workspace.dsl`](../architecture/workspace.dsl). El DSL acumula C1 + C2 + C3 (38 elementos, 59 relaciones, 8 vistas).

## E1. DSL acumulado

Regla de selección C3: hacer zoom solo donde hay **complejidad, riesgo o incertidumbre** que afecte a un VS. No se hace C3 de `inventory`, `payments`, bases de datos ni frontend.

## E2. Selección C3: contenedores incluidos y omitidos

| Contenedor | VS afectados | Complejidad / riesgo | Fuente | Selección |
|---|---|---|---|---|
| orders | VS02, VS03 | Idempotencia, acceso por titular, coordinación stock/pago | ADR04, ADR06 / RI02, RI04, RI06 | **Sí** |
| API Gateway | VS01–VS03 | Filtro de rutas públicas vs. protegidas | ADR01 / RI01 | **Sí** |
| GraphQL Gateway | VS04 | Límite de complejidad, autorización por campo, parciales | ADR05 / RI05 | **Sí** |
| Auth Service | VS02–VS04 | Sesión, credenciales y secretos | ADR03 / RI03 | **Sí** (mecanismo concreto pendiente) |
| inventory | VS01, VS02 | Lectura/reserva simple | — | No: sin riesgo que justifique el zoom |
| payments | VS02 | Doble de prueba | DP01 | No |
| Frontend | VS01–VS04 | Variante opcional C3 | — | No: se tratará si aparece complejidad de interfaz |

## E3. Catálogo de componentes

| ID | Componente | Contenedor | Responsabilidad | Interfaz principal | Depende de |
|---|---|---|---|---|---|
| C3-01 | httpEntry | API Gateway | Recibir y responder HTTP | Solicitud HTTP del frontend | identityFilter |
| C3-02 | identityFilter | API Gateway | Rutas públicas vs. protegidas; invoca Auth | Decisión permitir/rechazar | Auth Service, routeDispatcher |
| C3-03 | routeDispatcher | API Gateway | Enrutar por contrato | Ruta → servicio | inventory, orders, GraphQL, errorMapper |
| C3-04 | errorMapper | API Gateway | Errores uniformes sin detalles sensibles | Fallo → respuesta controlada | — |
| C3-05 | identityApi | Auth Service | Validación de identidad/sesión | Validar sesión | sessionManager |
| C3-06 | sessionManager | Auth Service | Vigencia de sesión/token | Estado de sesión | credentialsVerifier, secretsClient |
| C3-07 | credentialsVerifier | Auth Service | Verificar credenciales | Credenciales → identidad | identityRepo |
| C3-08 | identityRepo | Auth Service | Acceso a identidades | Lectura de identidad | dbIdentity |
| C3-09 | secretsClient | Auth Service | Obtener secretos | Solicitud de secreto | Administrador de secretos |
| C3-10 | ordersApi | orders | Entrada de pedidos | Operaciones OP02/OP03 | accessPolicy |
| C3-11 | accessPolicy | orders | Rol y pertenencia del recurso | Autorizar/rechazar | orderWorkflow, idempotency |
| C3-12 | idempotency | orders | Reintentos con la misma clave | Clave → resultado previo | ordersRepo, orderWorkflow |
| C3-13 | orderWorkflow | orders | Reglas y coordinación del pedido | Registrar/leer pedido | adaptadores, ordersRepo |
| C3-14 | inventoryAdapter | orders | Consultar/reservar stock | Contrato de inventario | inventory |
| C3-15 | paymentAdapter | orders | Solicitar pago | Contrato de pagos | payments |
| C3-16 | ordersRepo | orders | Persistir pedidos y claves | Insertar/consultar | dbOrders |
| C3-17 | graphqlEndpoint | GraphQL Gateway | Recibir operaciones | `POST /graphql` | queryValidator |
| C3-18 | queryValidator | GraphQL Gateway | Esquema y límites | Consulta → válida/rechazada | fieldAccess |
| C3-19 | fieldAccess | GraphQL Gateway | Permisos por campo | Campo → permitido/denegado | Auth, resolvers |
| C3-20 | resolvers | GraphQL Gateway | Resolver campos | Campo → datos | serviceConnectors, responseComposer |
| C3-21 | serviceConnectors | GraphQL Gateway | Consultar inventory y orders | Contratos internos | inventory, orders |
| C3-22 | responseComposer | GraphQL Gateway | Componer datos y errores | Resultado o error identificado | — |

**Invariantes clave.** `accessPolicy` se ejecuta antes que `idempotency` en toda escritura; `idempotency` consulta antes de ejecutar el workflow; `responseComposer` no presenta como completo un resultado con errores parciales; `errorMapper` nunca expone trazas, SQL ni secretos.

## E4. Trazabilidad VS–CAP/F–componente–ADR/SP–prueba

| VS | CAP / F | Componentes | ADR / SP | Prueba prevista |
|---|---|---|---|---|
| VS01 | CAP01 / F01 | C3-01…04 | ADR01 / SP01 | P01, P02 |
| VS02 | CAP02 / F02 | C3-01…04, C3-05…06, C3-10…16 | ADR01, ADR03, ADR04 / SP01, SP02 | P03, P04, P05 |
| VS03 | CAP03 / F03 | C3-02, C3-10, C3-11, C3-13, C3-16 | ADR03, ADR06 / SP04 | P06, P07, P08 |
| VS04 | CAP04 / F04 | C3-17…22, C3-19 | ADR05 / SP03 | P09, P10 |

## E5. Revisión y decisiones pendientes

| Observación | Estado |
|---|---|
| `fieldAccess` y `accessPolicy` podrían duplicar reglas de autorización | Abierta: decidir cuál es la fuente de verdad (RI06) |
| Mecanismo de sesión de `sessionManager` indefinido | Abierta (PD06) |
| Revisión por pares | Pendiente |
| Linter propio | Verificación final del repo |

## E6. Traspaso al capítulo 8: flujos que requieren vista dinámica

F01 (éxito y recuperación), F02 (éxito, reintento y detalle de idempotencia en C3), F03 (propio, ajeno, expirada), F04 (éxito, parcial y límite en C3).

## Criterios de avance

| N. | Condición | Estado |
|---|---|---|
| 1 | Cada C3 tiene justificación | cumple |
| 2 | Componentes con responsabilidad e interfaz | cumple |
| 3 | No se hace C3 sin riesgo que lo justifique | cumple |
| 4 | DSL acumulado ejecutable | cumple en linter; Structurizr pendiente |
