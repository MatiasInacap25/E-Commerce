# Capítulo 9 — Derivación de bloques constructivos (BC) desde C4 y los vertical slices

Un **BC** es una unidad de construcción verificable derivada de los escenarios C4. No equivale a un componente C3 ni a un microservicio.

## 9.1 Línea base congelada

| Elemento | Referencia |
|---|---|
| Modelo C4 | `architecture/workspace.dsl` (38 elementos, 77 relaciones, 19 vistas) en el commit de este capítulo |
| Slices | VS01–VS04 ([capítulo 3](cap03-vertical-slices.md)) |
| Escenarios | `D_F01_*` … `D_F04_*` ([capítulo 8](cap08-vistas-dinamicas.md)) |
| ADR / SP | ADR01–ADR06 provisionales; SP01–SP04 sin registro |
| Exclusiones | EX01–EX04; no se añaden notificaciones, perfiles, pasarela real ni cambios de estado por Operador |

## 9.2 Criterios de granularidad

Un BC es aceptable si: tiene responsabilidad cohesionada en una frase; límite verificable por pruebas propias; interfaz identificable; tamaño revisable; respeta C2/C3 y ADR; aporta a un VS cercano. Se agruparon componentes C3 cuando se revisan y prueban juntos y se separaron cuando tienen riesgos distintos (p. ej. `payments` y persistencia de pedidos).

## E1. Catálogo de BC con fichas preliminares

| BC | Nombre | Responsabilidad (una frase) | Correspondencia C4 | VS | Estado |
|---|---|---|---|---|---|
| BC01 | Interfaz mínima | Mostrar catálogo, confirmar pedido, ver pedido y vista agregada, con errores comprensibles | `frontend` | VS01–VS04 (incremental) | propuesto |
| BC02 | Entrada y control de acceso | Recibir HTTP, distinguir rutas públicas/protegidas, enrutar y traducir errores sin filtrar detalles | `apiGateway`: httpEntry, identityFilter, routeDispatcher, errorMapper | VS01–VS03 | propuesto |
| BC03 | Identidad | Validar sesión y entregar identidad confiable al gateway; secretos solo por el gestor | `authService` + `secretManager` + `dbIdentity` | VS02–VS04 (EN02) | propuesto |
| BC04 | Catálogo e inventario | Listar productos publicados y reservar/consultar stock | `inventory` + `dbInventory` | VS01, VS02 (EN01) | propuesto |
| BC05 | Registro de pedidos | Registrar un pedido válido con idempotencia, verificando stock y pago, y confirmar solo con escritura verificada | `orders`: ordersApi, accessPolicy (base), idempotency, orderWorkflow, inventoryAdapter, paymentAdapter | VS02 | propuesto |
| BC06 | Consulta protegida de pedidos | Devolver solo pedidos del titular; no revelar ajenos | `orders`: accessPolicy (pertenencia), lectura de orderWorkflow | VS03 | propuesto |
| BC07 | Pago simulado | Resolver una solicitud de pago de forma determinista y declarada como doble | `payments` + `dbPayments` | VS02 (EN03, DP01) | propuesto |
| BC08 | Persistencia de pedidos | Insertar, consultar filtrado y restaurar datos ficticios de pedidos y claves | `ordersRepo` + `dbOrders` + migración/semillas | VS02, VS03 (EN01) | propuesto |
| BC09 | Agregación GraphQL | Validar consultas, autorizar campos, agregar inventario y pedidos y declarar parciales | `graphqlGateway` (6 componentes) | VS04 | propuesto |

### Ficha ejemplo: BC05 — Registro de pedidos

| Campo | Contenido |
|---|---|
| Propósito | Crear un pedido persistido y recuperable a partir de una solicitud autorizada, sin duplicar ante reintentos |
| Fuera de alcance | Cambios de estado por Operador (EX04), pasarela real (EX03), notificaciones |
| Trazabilidad | CAP02 / F02 / VS02; `D_F02_Exito`, `D_F02_Reintento`, `D_F02_Idempotencia_C3`; ADR01–ADR04 |
| Responsable | Por asignar |
| Depende de | BC04 (stock), BC07 (pago), BC08 (persistencia), BC02 (contexto de identidad) |
| Interfaz preliminar | OP02 `registrarPedido` (se precisa en el capítulo 10) |
| Comprobación prevista | Unidad (reglas), contrato (OP02), integración con persistencia (P03–P05); sin marcar ejecución |
| Riesgo | Éxito comunicado con escritura incierta; stock reservado sin pago (RI02) |
| Criterio de cierre | CA02 y CA03 verificados con fuente independiente; negativos P04 ejecutados; regresión de VS01 |
| Estado | propuesto, no implementado, no validado |

Las fichas de BC01–BC04 y BC06–BC09 siguen la misma plantilla y se completan al asignar responsables (ver [`bc_dependencias.csv`](bc_dependencias.csv) para dependencias).

## E2. Matriz de trazabilidad VS–C4–BC–ADR/spike–criterio

| VS | Vista dinámica | Elementos C4 | BC | ADR / SP | CA |
|---|---|---|---|---|---|
| VS01 | D_F01_Exito, D_F01_Recuperacion | frontend, apiGateway, inventory, dbInventory | BC01, BC02, BC04 | ADR01, ADR02 / SP01 | CA01 |
| VS02 | D_F02_Exito, D_F02_Reintento, D_F02_Idempotencia_C3 | + authService, orders, payments, dbOrders, dbPayments | + BC03, BC05, BC07, BC08 | ADR01–ADR04 / SP01, SP02 | CA02, CA03 |
| VS03 | D_F03_Propio, D_F03_Ajeno, D_F03_Expirada | apiGateway, authService, orders, dbOrders | BC02, BC03, BC06, BC08 | ADR03, ADR06 / SP04 | CA04 |
| VS04 | D_F04_GraphQL_* | graphqlGateway, inventory, orders | BC09 (+ BC04, BC06) | ADR05 / SP03 | CA05 |

La matriz editable completa (`VS–CA–P–BC–OP`) está en [`trazabilidad.csv`](trazabilidad.csv) y se verifica con `tools/check_traceability.py`.

## E3. Dependencias y orden de integración

| BC | Depende de | Tipo | Puede empezar con doble |
|---|---|---|---|
| BC02 | BC03 | contrato de identidad | Sí (identidad de prueba etiquetada) |
| BC05 | BC02, BC04, BC07, BC08 | ejecución | BC07 ya es doble declarado; BC04 real o doble |
| BC06 | BC02, BC05, BC08 | ejecución | Sí, con pedidos de semilla |
| BC01 | BC02 | ejecución | Sí, con respuestas simuladas |
| BC09 | BC02, BC04, BC06 | ejecución | Sí, con conectores falsos |

**Orden topológico preliminar:** BC03 → BC07 → BC08 → BC04 → BC02 → BC05 → BC06 → BC01 (por incrementos) → BC09. El grafo se valida sin ciclos con `tools/check_traceability.py`.

**Integración del primer slice (VS01 / INC01):** BC08-semillas de inventario (EN01) + BC04 + BC02 + BC01 (listado). La sustitución del doble por la implementación real de BC04 es obligatoria para demostrar VS01.

## E4. Riesgos, preguntas abiertas y revisión por pares

| ID | Riesgo / pregunta | BC | Acción |
|---|---|---|---|
| R9-01 | `accessPolicy` aparece en BC05 (base) y BC06 (pertenencia): riesgo de reglas duplicadas | BC05, BC06 | Un solo módulo con dos conjuntos de pruebas |
| R9-02 | Stock reservado sin pago confirmado (RI02) | BC05, BC04, BC07 | Definir compensación en cap. 10/11 |
| R9-03 | Identidad de prueba podría confundirse con mecanismo definitivo (RI03) | BC03 | Etiquetar como doble de prueba |
| R9-04 | BC09 añade superficie nueva sin bloquear el valor central | BC09 | Mantener como *Should* |
| P9-01 | ¿`payments` justifica ser un BC separado si es un doble? | BC07 | Sí, porque `orders` lo consume por contrato (DP01) |
| Revisión por pares | | | Pendiente |

## E5. Paquete inicial de transferencia a los capítulos 10 y 11

1. Catálogo BC01–BC09 y su mapa a C4.
2. Orden de construcción por INC01–INC04.
3. Lista de interfaces por precisar: OP01–OP04, contratos internos (identidad, stock, pago, persistencia) y errores.
4. Decisiones abiertas: RI02, RI03, RI06, PD04–PD06.

## Preguntas de defensa (respuesta breve)

1. **¿Por qué un componente C3 no tiene que ser un BC separado?** Porque el BC se define por verificabilidad y revisión, no por el diagrama: `httpEntry`, `identityFilter`, `routeDispatcher` y `errorMapper` se prueban juntos como entrada y control de acceso (BC02).
2. **¿Qué demuestra que BC03 contribuye a VS02?** `D_F02_Exito` pasos 3–4 y la prueba P08/P03 que rechaza sin identidad válida.
3. **¿Qué pasa si se construye BC06 antes de definir la lectura propia?** Se corre el riesgo de exponer pedidos ajenos; por eso P07 es condición de cierre de VS03.
