# Capítulo 3 — Selección de vertical slices y estrategia de construcción

Versión 0.1 · parte del [capítulo 2](cap02-mvp.md).

## E1. Catálogo de vertical slices

Un VS es un recorrido de extremo a extremo con resultado observable, no una tarea de capa.

| VS | CAP | F | CA | Actor | Resultado observable | Exclusiones |
|---|---|---|---|---|---|---|
| VS01 | CAP01 | F01 | CA01 | Visitante/Cliente | Listado de productos desde datos persistidos; error controlado si falla inventario | Gestión de catálogo (EX01) |
| VS02 | CAP02 | F02 | CA02, CA03 | Cliente | Pedido persistido y recuperable; reintento sin duplicado | Pasarela real (EX03) |
| VS03 | CAP03 | F03 | CA04 | Cliente | Pedido propio visible; ajeno y sesión expirada rechazados | Cambios de estado (EX04) |
| VS04 | CAP04 | F04 | CA05 | Cliente | Vista agregada o fallo declarado | Mutaciones GraphQL |

## E2. Dependencias y habilitadores

| ID | Descripción | Obligatoria para | Tipo | Riesgo / alternativa |
|---|---|---|---|---|
| EN01 | Persistencia mínima y datos semilla ficticios (inventario, pedidos) | VS01–VS04 | Habilitador | Sin ella no hay verificación independiente; alternativa: almacén en memoria declarado como doble |
| EN02 | Identidad de prueba (Auth Service mínimo, usuarios ficticios) | VS02, VS03, VS04 | Habilitador | Mecanismo definitivo pendiente (RI03); usar identidad de prueba etiquetada |
| EN03 | Pago simulado (doble de `payments`) | VS02 | Habilitador | Declarado como doble (DP01) |
| Dep. VS03 → VS02 | Se necesita un pedido persistido para consultarlo | VS03 | Obligatoria (técnica) | — |
| Dep. VS02 → VS01 | Verificar stock reutiliza el contrato de inventario | VS02 | Obligatoria (contrato) | Se podría simular, pero reduce valor de integración |
| Dep. VS04 → VS01, VS02 | Agregación necesita ambos servicios | VS04 | Obligatoria | — |

## E3. Priorización defendida (sin falsa precisión numérica)

1. **VS01 primero.** Valida la cadena frontend → gateway → servicio privado → almacén con el menor riesgo y entrega valor visible (catálogo). Reduce RI01 parcialmente (rutas públicas).
2. **VS02 segundo.** Concentra el mayor valor y el mayor riesgo (RI02, RI03, RI04). Se hace temprano para no dejar la integración para el final.
3. **VS03 tercero.** Depende de VS02 y cierra el requisito de seguridad (RI06).
4. **VS04 último y opcional.** *Should*; añade superficie nueva (GraphQL) y no bloquea el valor central.

## E4. Roadmap de incrementos INC–VS–EN

| INC | Contenido | Resultado observable al cerrar |
|---|---|---|
| INC01 | VS01 + EN01 | `GET /productos` devuelve datos del almacén; caída de inventario produce error controlado |
| INC02 | VS02 + EN02 + EN03 | Pedido persistido; reintento devuelve el mismo; regresión de INC01 |
| INC03 | VS03 | Lectura propia correcta; ajena y expirada rechazadas; regresión de INC01–02 |
| INC04 | VS04 (opcional) | Vista agregada; parcial declarado; regresión de INC01–03 |

## E5. Plan de aceptación y verificación prevista VS–CA–P–fuente

| VS | CA | Prueba (P) | Escenario | Fuente independiente |
|---|---|---|---|---|
| VS01 | CA01 | P01 | Éxito `GET /productos` | Consulta al almacén de inventario |
| VS01 | CA01 | P02 | Inventario caído → error controlado; reintento tras restaurar | `D_F01_Recuperacion` y registro de la respuesta |
| VS02 | CA02 | P03 | `POST /pedidos` éxito | Lectura directa del almacén de pedidos |
| VS02 | CA02 | P04 | Entrada inválida / sin stock / pago rechazado → sin escritura confirmada | Almacén de pedidos sin registro nuevo |
| VS02 | CA03 | P05 | Reintento con misma clave | Conteo por clave |
| VS03 | CA04 | P06 | Pedido propio | Comparación con registro persistido |
| VS03 | CA04 | P07 | Pedido ajeno → rechazo sin divulgar | Respuesta sin datos de terceros |
| VS03 | CA04 | P08 | Sesión expirada → rechazo temprano | Gateway no llama a `orders` |
| VS04 | CA05 | P09 | Agregación correcta | Respuesta con datos de ambos servicios |
| VS04 | CA05 | P10 | Fallo parcial y consulta sobre el límite | Error identificado; resolvers no invocados |

Ninguna prueba está ejecutada todavía; son pruebas **previstas**.

## E6. Definición de terminado y transferencia al C4

**Definición de terminado (por VS):** (i) criterios CA del slice cumplidos con la fuente independiente; (ii) pruebas negativas ejecutadas; (iii) regresión de slices previos; (iv) modelo C4 actualizado si cambió la estructura; (v) evidencia guardada sin secretos.

| VS | Transferencia al C4 |
|---|---|
| VS01 | Actores: visitante, cliente. Elementos: frontend, apiGateway, inventory, dbInventory |
| VS02 | + authService, orders, payments, dbOrders, dbPayments, secretManager |
| VS03 | Reutiliza elementos de VS02; foco en control de acceso de `orders` |
| VS04 | + graphqlGateway; conexiones a inventory y orders |

## Criterio para avanzar

| N. | Condición | Estado |
|---|---|---|
| 1 | Cada VS entrega valor observable | cumple |
| 2 | Dependencias obligatorias separadas de preferencias | cumple |
| 3 | Orden reduce riesgo sin aplazar valor | cumple |
| 4 | Plan de aceptación con negativos | cumple |
| 5 | Definición de terminado y transferencia | cumple |
