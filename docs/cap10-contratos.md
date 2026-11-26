# Capítulo 10 — Diseño contract-first de los bloques constructivos

Artefactos en [`contracts/`](../contracts/). Estado de la línea base de contratos: **BORRADOR, no aprobada** (ver E6). Los contratos describen comportamiento esperado; no existe backend y no se afirma que ninguna operación funcione.

## 10.1 Mapa de interfaces y responsables (Actividad 10.1)

| OP | operationId | VS | Interfaz | Bloques | Vista dinámica | Aprueba | Impacto de cambiarla |
|---|---|---|---|---|---|---|---|
| OP01 | `listarProductos` | VS01 | `GET /productos` | BC01 → BC02 → BC04 | D_F01_* | por asignar | Frontend y VS01 |
| OP02 | `registrarPedido` | VS02 | `POST /pedidos` + `Idempotency-Key` | BC01 → BC02 → BC03 → BC05 → (BC04, BC07, BC08) | D_F02_* | por asignar | Frontend, `orders`, idempotencia |
| OP03 | `obtenerPedido` | VS03 | `GET /pedidos/{id}` | BC01 → BC02 → BC03 → BC06 → BC08 | D_F03_* | por asignar | Frontend, control de acceso |
| OP04 | `consultaAgregada` | VS04 | `POST /graphql` (solo lectura) | BC01 → BC02 → BC09 → (BC04, BC06) | D_F04_* | por asignar | Frontend, GraphQL |

Contratos internos (sin HTTP público): validación de identidad (BC02↔BC03), reserva/consulta de stock (BC05↔BC04), solicitud de pago (BC05↔BC07), persistencia (BC05/BC06↔BC08). Se especifican como obligaciones en 10.7; su forma de transporte queda para el capítulo 11.

## 10.2 Diccionario de dominio e invariantes

| Campo | Origen | Tipo / condición (referencia, PD04) |
|---|---|---|
| `items[].productoId` | Cliente | Texto `^[A-Za-z0-9_-]{1,40}$` |
| `items[].cantidad` | Cliente | Entero 1–99 |
| `items` | Cliente | 1 a 50 elementos |
| `metodoPago` | Cliente | Solo `simulado` en el MVP (DP01); no se aceptan datos de tarjeta |
| `id` | **Servidor** | `ped_` + 8–32 alfanuméricos; el cliente nunca lo elige |
| `estado` | **Servidor** | `confirmado` (único estado del MVP) |
| `creadoEn` | **Servidor** | Fecha-hora RFC 3339 |
| Titular | **Contexto de identidad** | Nunca desde el cuerpo HTTP (invariante de protección BOLA) |

**Fuera del MVP (no ampliar por sugerencia de IAG):** direcciones, descuentos, impuestos, métodos de pago reales, cancelaciones, perfiles de cliente.

**Invariantes.** (I1) El titular proviene de una identidad verificable. (I2) Un pedido solo existe como `confirmado` si stock y pago fueron aprobados y la escritura fue verificada. (I3) Misma clave + mismo contenido → mismo pedido. (I4) Ningún error revela datos de terceros ni detalles internos. (I5) Los esquemas validan forma; **no** demuestran autorización ni persistencia.

## 10.3 Operaciones, entradas y salidas

| OP | Entrada | Identidad | Éxito | Rechazo / fallo | Efecto |
|---|---|---|---|---|---|
| OP01 | — | No | 200 lista (puede ser vacía) | 503 sin datos falsos | Lectura |
| OP02 | `PedidoCreacion` + `Idempotency-Key` | Sí | 201 pedido nuevo; 200 reintento idéntico | 400 entrada inválida (no escribe); 401; 409 sin stock; 422 pago rechazado o clave reutilizada con otro contenido; 503 (no confirma éxito) | Un registro persistido por clave |
| OP03 | `id` en ruta | Sí | 200 pedido propio | 401; 404 ajeno o inexistente (indistinguible); 503 | Lectura filtrada por titular |
| OP04 | `GraphQLRequest` | Sí | 200 completo o parcial con `errors` | 400 consulta inválida o sobre el límite (sin resolvers); 401; 503 | Lectura |

Interfaz interna ilustrativa de BC05 (independiente del lenguaje):

```
registrarPedido(datosValidados, contextoIdentidad, claveOperacion)
  requiere: identidad autorizada y contrato de entrada válido
  devuelve: PedidoConfirmado(id, estado) | PedidoExistente(id, estado)
  puede_fallar: EntradaInvalida, AccesoDenegado, StockInsuficiente,
                PagoRechazado, ClaveConflictiva, PersistenciaIndisponible
```

## 10.4 Esquemas y ejemplos

Esquemas JSON Schema Draft 2020-12 en [`contracts/schemas/`](../contracts/schemas/): `pedido_creacion`, `pedido`, `producto`, `lista_productos`, `problem`, `graphql_request`, `graphql_response`. Ejemplos en [`contracts/examples/`](../contracts/examples/) (24 archivos: válidos e inválidos, indexados en `index.yaml`).

Entradas inválidas rechazadas por el validador: sin ítems, cantidad 0, **titular en el cuerpo**, método de pago con datos de tarjeta. Reglas que el esquema **no** puede expresar: titularidad, stock suficiente, aprobación de pago, unicidad de clave, transiciones (ver 10.6).

## 10.5 Contrato HTTP consolidado

[`contracts/ecommerce.openapi.yaml`](../contracts/ecommerce.openapi.yaml) (OpenAPI 3.1.1): cuatro operaciones, respuestas de éxito y rechazo, errores `application/problem+json` (RFC 9457) y `Idempotency-Key` obligatoria en `POST /pedidos`. El esquema de seguridad `bearerAuth` está declarado como **PROPUESTA no implementada** (ADR03 / PD06). Esquema GraphQL de solo lectura en [`contracts/graphql/schema.graphql`](../contracts/graphql/schema.graphql).

Compatibilidad: son cambios **aditivos** agregar campos opcionales en respuestas, nuevas operaciones o nuevos códigos de problema; **rompen** quitar o renombrar campos, endurecer límites, cambiar el significado de un estado o hacer obligatorio un campo de entrada.

## 10.6 Autorización y transiciones

[`contracts/politica_acceso.yaml`](../contracts/politica_acceso.yaml)

| Operación | Actor | Regla exigible |
|---|---|---|
| OP01 | Visitante, Cliente | Pública |
| OP02 | Cliente | Identidad válida; titular del contexto; clave obligatoria |
| OP03 | Cliente | Solo el titular; ajeno = inexistente |
| OP04 | Cliente | Identidad válida; pedidos filtrados por titular a nivel de campo |

[`contracts/estados_pedido.yaml`](../contracts/estados_pedido.yaml): único estado `confirmado`, sin transiciones (EX04). Pedidos sin stock o con pago rechazado no se persisten como confirmados.

Negativos: (N1) cliente A pide pedido de B → 404 sin datos de B; (N2) sesión expirada → 401 antes de consultar `orders`; (N3) cuerpo con `titular` → rechazo por esquema (400); (N4) misma clave con distinto contenido → 422.

## 10.7 Persistencia, fallos y consistencia (BC08)

| VS | Operación interna | Debe garantizarse | Ante fallo |
|---|---|---|---|
| VS02 | Insertar pedido + clave | Id y estado recuperables tras confirmar; clave única | No confirmar si la escritura es fallida o incierta |
| VS03 | Leer pedido filtrado por titular | Solo el recurso del titular | Respuesta uniforme sin revelar ajenos |
| VS02 | Restaurar datos ficticios | Repetir pruebas con el mismo estado inicial | — |

Escritura confirmada = lectura posterior desde el almacén devuelve el pedido, no solo "éxito" en pantalla. **Pendiente:** compensación de stock reservado si falla el pago (RI02) y control de concurrencia (no se afirma que exista).

## 10.8 Errores sin revelar información

| Condición | HTTP | `type` (ejemplo) | UI puede distinguir |
|---|---|---|---|
| Entrada inválida | 400 | `…/entrada-invalida` | rechazo de entrada |
| Sin sesión / expirada | 401 | `…/no-autenticado` | acceso |
| No encontrado o ajeno | 404 | `…/no-encontrado` | recurso |
| Sin stock | 409 | `…/stock-insuficiente` | conflicto |
| Pago rechazado / clave conflictiva | 422 | `…/pago-rechazado` | negocio |
| Dependencia caída | 503 | `…/servicio-no-disponible` | indisponibilidad |

El esquema `problem` prohíbe propiedades adicionales (`additionalProperties: false`), por lo que un error con `stackTrace` o `sql` es inválido (ejemplo `problem.invalido_con_traza.json`). Los reintentos de escritura solo son seguros mediante la clave de idempotencia (ADR04); HTTP por sí solo no la garantiza.

## E-matriz de pruebas previstas (10.9)

| P | OP | Qué verifica | Verificable antes de implementar | Estado |
|---|---|---|---|---|
| Esquemas válidos | todas | JSON Schema 2020-12 bien formado | Sí | **ejecutada** (`pytest`) |
| Ejemplos | todas | Válidos aceptados, inválidos rechazados | Sí | **ejecutada** (`pytest`) |
| OpenAPI | todas | Operaciones, `$ref`, seguridad, idempotencia, problem+json | Sí | **ejecutada** (`pytest`) |
| GraphQL SDL | OP04 | Esquema parseable, solo lectura | Sí | **ejecutada** (`pytest`) |
| P01, P02 | OP01 | Catálogo y recuperación | No: requiere backend | no ejecutada |
| P03–P05 | OP02 | Pedido, negativos, reintento | No | no ejecutada |
| P06–P08 | OP03 | Propio, ajeno, expirada | No | no ejecutada |
| P09, P10 | OP04 | Agregación, parcial, límite | No | no ejecutada |

## E6. Registro de aprobación o bloqueo

| Contrato | Estado | Bloqueo / condición |
|---|---|---|
| OP01 `listarProductos` | **Listo para revisión** | Confirmar campos de producto con negocio |
| OP02 `registrarPedido` | **Bloqueado para aprobar** | RI02 (compensación), PD04 (límites), PD06 (identidad) |
| OP03 `obtenerPedido` | **Bloqueado para aprobar** | RI06 / PD04 (404 vs 403) |
| OP04 `consultaAgregada` | **Bloqueado para aprobar** | RI05 (límite de complejidad, SP03) |
| Errores `problem` | Listo para revisión | Convención opcional; confirmar con el equipo |

## Preguntas de defensa (respuesta breve)

1. **Entrada válida ≠ operación autorizada:** el esquema valida forma; la autorización exige identidad y pertenencia del recurso (`accessPolicy`).
2. **Cómo se prueba que una escritura persistió:** leyendo el almacén de pedidos de forma independiente, no por la respuesta HTTP.
3. **Recurso ajeno:** 404 indistinguible de inexistente (propuesta, RI06).
4. **Verificable antes de implementar:** esquemas, ejemplos, coherencia OpenAPI/política/estados; no la autorización real ni la persistencia.

## Transferencia al capítulo 11

Contratos suficientemente concretos para preparar instrucciones y pruebas, con los bloqueos de E6 pendientes de decisión (PD04–PD06, RI02, RI05, RI06). **No se debe encargar código a una IAG para OP02, OP03 y OP04 hasta resolverlos o declararlos como supuestos aceptados.**
