# Capítulo 2 — Definición del MVP y capacidades mínimas

Versión 0.1 · parte de la línea base del [capítulo 1](cap01-decisiones-evidencias.md).

## E1. Ficha de alcance del MVP

| Campo | Contenido |
|---|---|
| Actor principal | **Cliente** autenticado; secundario: **Visitante** (catálogo público) |
| Problema | Un comprador necesita ver qué hay disponible, comprar sin duplicar pedidos y revisar el estado de sus pedidos con seguridad |
| Propuesta de valor | Comprar un producto disponible y poder recuperar el pedido propio, sin ver datos ajenos |
| Señal de éxito observable | Tras confirmar un pedido, existe un registro persistido recuperable por su titular; un reintento no crea un segundo pedido; otro cliente no puede leerlo |
| Alcance | CAP01–CAP03 (Must), CAP04 (Should) |
| Versión | MVP-0.1 |

## E2. Inventario y backlog priorizado CAP–R–F

| CAP | Actor y objetivo | Resultado observable | Flujo | Prioridad | Dependencias | ADR / RI | Estado |
|---|---|---|---|---|---|---|---|
| CAP01 | Visitante/Cliente consulta productos y disponibilidad | Listado de productos o estado sin resultados; error controlado si inventario falla | F01 | **Must** — entrada al embudo y recorrido de menor riesgo | EN01 | ADR01, ADR02 / RI01 | propuesto |
| CAP02 | Cliente registra un pedido | Pedido persistido con id y estado; stock y pago verificados; reintento no duplica | F02 | **Must** — es el valor central del producto | CAP01, EN01, EN02, EN03 | ADR01–ADR04 / RI02, RI03, RI04 | propuesto |
| CAP03 | Cliente consulta su pedido | Pedido propio visible; ajeno o con sesión expirada, rechazado sin divulgar | F03 | **Must** — sin control de acceso el MVP no es seguro | CAP02, EN02 | ADR03, ADR06 / RI06 | propuesto |
| CAP04 | Cliente ve pedidos y productos combinados | Vista agregada autorizada; fallo parcial declarado, no ocultado | F04 | **Should** — mejora de experiencia; el MVP funciona sin ella | CAP01–CAP03 | ADR05 / RI05 | propuesto |

Requisitos de apoyo: R01 identidad confiable (de Auth, no del cuerpo); R02 clave de operación en escrituras; R03 errores sin datos sensibles.

## E3. Criterios de aceptación (Must)

| CA | CAP / F | Precondición | Disparador | Resultado esperado | Escenario negativo | Verificación independiente |
|---|---|---|---|---|---|---|
| CA01 | CAP01 / F01 | Datos de prueba en inventario | `GET /productos` | Lista con productos publicados | Inventario no responde → error controlado, sin datos falsos | Consulta directa al almacén de inventario |
| CA02 | CAP02 / F02 | Cliente con sesión válida; stock suficiente; pago simulado aprobado | `POST /pedidos` con clave | `201` con id y estado; pedido persistido | Sin stock / pago rechazado → no se crea pedido confirmado; entrada inválida → no se escribe | Lectura directa del almacén de pedidos |
| CA03 | CAP02 / F02 | Mismo pedido ya registrado | Reintento con la misma clave | Mismo id, sin segundo registro | — | Conteo de pedidos por clave |
| CA04 | CAP03 / F03 | Pedido del titular | `GET /pedidos/{id}` | Datos del pedido | Id de otro cliente → rechazo sin revelar existencia; sesión expirada → rechazo de autenticación | Comparación con registro persistido |
| CA05 | CAP04 / F04 | Datos en inventario y pedidos | `POST /graphql` válido | Datos de ambos servicios | Un servicio falla → error o parcial identificado; consulta sobre el límite → rechazo | — |

## E4. Registro de calidad mínima (NFR)

| NFR | Escenario | Respuesta esperada | Métrica/criterio | Verificación | Limitaciones |
|---|---|---|---|---|---|
| NFR01 Seguridad de acceso | Cliente A solicita el pedido de B | Rechazo sin divulgar datos | Cero datos de B en la respuesta | Prueba negativa CA04 | Depende del mecanismo de identidad (RI03) |
| NFR02 Integridad | Reintento tras respuesta incierta | Un solo pedido | 1 registro por clave | CA03 | Idempotencia no probada (RI04) |
| NFR03 Resiliencia | Inventario no responde | Error controlado y recuperación al reintentar | Mensaje comprensible; sin datos falsos | `D_F01_Recuperacion` + prueba | Sin umbral de tiempo definido |
| NFR04 No divulgación en errores | Falla interna | Error sin trazas ni SQL | Revisión de respuestas | Pruebas de contrato | — |
| NFR05 Rendimiento | — | **Umbral pendiente (PD05)** | No se afirma | — | No se inventan valores |

## E5. Exclusiones, dependencias y riesgos

| ID | Descripción | Tipo / estado | Consecuencia | Condición de revisión |
|---|---|---|---|---|
| EX01 | Gestión de catálogo por el Operador | Excluida | El catálogo se carga con datos semilla | Nuevo requisito de operación |
| EX02 | Gestión de perfiles de clientes (`clients`) | Excluida del primer MVP | Identidad mínima en Auth; sin edición de perfil | Aparece una capacidad que lo requiera |
| EX03 | Pasarela de pago real | Excluida | Pago **simulado**: no se concluye nada sobre pagos reales | Contratación del proveedor |
| EX04 | Cambios de estado de pedido por Operador | Excluida | Estados fijados por el flujo de creación | Definición de roles (PD04) |
| DP01 | Pago simulado (doble de prueba) | Doble declarado | Limita conclusiones sobre cobros | EX03 resuelta |
| DP02 | Datos semilla ficticios | Propia | Pruebas repetibles | — |
| RI02/RI03/RI04/RI06 | Ver capítulo 1 | Abiertas | Condicionan CAP02 y CAP03 | Ver capítulo 1 |

## E6. Síntesis de transferencia al capítulo 3

- **Recorridos candidatos:** F01 (menor riesgo), F02 (mayor valor y riesgo), F03 (depende de F02), F04 (opcional).
- **Riesgos que condicionan la construcción:** RI02 (consistencia entre servicios), RI04 (idempotencia), RI03 (identidad), RI06 (recurso ajeno).
- **Backlog Must:** CAP01–CAP03. **Should:** CAP04.

## Criterio para avanzar

| N. | Condición | Estado |
|---|---|---|
| 1 | Valor mínimo con actor, problema y resultado | cumple |
| 2 | Capacidades como acciones de negocio | cumple |
| 3 | Must con razones y dependencias | cumple |
| 4 | Restricciones ADR respetadas | cumple (provisional) |
| 5 | Flujos con resultado integrado observable | cumple |
| 6 | CA ejecutables | cumple (a ejecutar en caps. 14+) |
| 7 | Controles de calidad declarados | cumple; NFR05 pendiente (PD05) |
| 8 | Exclusiones y simulaciones limitan conclusiones | cumple |
| 9 | Línea base versionada | cumple (git) |
| 10 | Defendible por pares | pendiente de revisión |
