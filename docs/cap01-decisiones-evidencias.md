# Capítulo 1 — Consolidación de decisiones arquitectónicas y evidencias

Versión 0.1 · línea base **provisional** (ver [supuestos](00-supuestos-y-pendientes.md)). Todas las ADR están derivadas del DSL de ejemplo; ninguna cuenta con evidencia experimental aportada.

## E1. Inventario de fuentes y versiones

| ID | Fuente | Versión | Estado |
|---|---|---|---|
| FU01 | Guía metodológica (PDF) | edición recibida | disponible |
| FU02 | `PlataformaComercial_Despliegue.dsl` | ejemplo recibido | disponible, derivado |
| FU03 | Registros DecidArch del equipo | — | **no aportado (PD01)** |
| FU04 | Fichas de spikes y prototipos | — | **no aportado (PD02)** |

## E2. Registro de decisiones (ADR)

Estado: `provisional-derivada` = inferida de la estructura del DSL; requiere confirmar con DecidArch.

| ID | Problema / concern | Alternativas | Decisión provisional | Trade-off | Condición de reapertura |
|---|---|---|---|---|---|
| ADR01 | Punto de entrada del backend | Acceso directo a servicios / gateway único | **API Gateway único** que enruta HTTPS/JSON a servicios privados | Control central de acceso y errores; un componente más y punto único de fallo | Si el gateway no puede aplicar el control de identidad requerido |
| ADR02 | Persistencia | BD compartida / **BD por subsistema** | Un almacén por subsistema (inventario, pedidos, clientes, pagos, identidad) | Aislamiento de datos; mayor coste operativo y consistencia entre servicios | Si las operaciones entre subsistemas exigen transacciones conjuntas |
| ADR03 | Identidad y secretos | Identidad en cada servicio / **servicio de identidad + gestor de secretos** | Auth Service valida identidad/sesión; secretos solo vía Administrador de secretos | Credenciales centralizadas; dependencia crítica de Auth en rutas protegidas | Cuando se decida el mecanismo definitivo (PD06) |
| ADR04 | Reintentos de escritura de pedidos | Sin control / **clave de idempotencia en `orders`** | Un reintento con la misma clave devuelve el resultado existente | Evita pedidos duplicados; exige persistir claves y huella de operación | Si el cliente no puede enviar una clave estable |
| ADR05 | Consulta combinada de pedidos y productos | Varias llamadas del frontend / **GraphQL Gateway agregador** | GraphQL Gateway con validación y límite de complejidad; no presentar respuestas parciales como completas | Menos llamadas del cliente; superficie nueva (complejidad de consultas, autorización por campo) | Si el límite de complejidad no es verificable |
| ADR06 | Acceso a recursos de pedidos | Solo autenticación / **autenticación + pertenencia del recurso** | `orders` restringe por rol y titular | Previene acceso a recursos ajenos (BOLA); más lógica por consulta | Cambio de política de roles (PD04) |

## E3. Fichas de spikes

Ningún spike fue aportado. Se registran **hipótesis a explorar**; no se afirma resultado alguno.

| ID | ADR | Hipótesis | Estado | Observación | Evidencia |
|---|---|---|---|---|---|
| SP01 | ADR01/ADR03 | El gateway puede distinguir rutas públicas de protegidas consultando a Auth | sin-registro | — | — |
| SP02 | ADR04/ADR02 | La clave de idempotencia evita duplicados al reintentar `POST /pedidos` con persistencia real | sin-registro | — | — |
| SP03 | ADR05 | El validador GraphQL rechaza consultas sobre el límite antes de llamar a resolvers | sin-registro | — | — |
| SP04 | ADR06 | Una consulta de pedido ajeno no revela su existencia | sin-registro | — | — |

## E4. Matriz maestra de consolidación

| ADR / AC | Alternativa elegida | SP / EV | Fuerza de respaldo | Alcance válido | Trade-off | RI | Consecuencia para el MVP |
|---|---|---|---|---|---|---|---|
| ADR01 / AC-entrada | Gateway único | SP01 / — | ausente/no verificable | solo diseño (DSL) | control vs. punto único | RI01 | Toda petición del frontend pasa por el gateway |
| ADR02 / AC-integridad | BD por subsistema | — | ausente/no verificable | solo diseño | aislamiento vs. consistencia | RI02 | Cada servicio escribe solo en su almacén |
| ADR03 / AC-seguridad | Auth + secretos | SP01 / — | ausente/no verificable | solo diseño | centralización vs. dependencia | RI03 | Identidad confiable viene de Auth, no del cuerpo HTTP |
| ADR04 / AC-integridad | Idempotencia en orders | SP02 / — | ausente/no verificable | solo diseño | duplicados vs. almacenamiento | RI04 | `POST /pedidos` exige clave de operación |
| ADR05 / AC-rendimiento | GraphQL agregador | SP03 / — | ausente/no verificable | solo diseño | menos llamadas vs. complejidad | RI05 | Vista agregada es prioridad secundaria |
| ADR06 / AC-seguridad | Pertenencia del recurso | SP04 / — | ausente/no verificable | solo diseño | seguridad vs. lógica | RI06 | Prueba negativa de recurso ajeno obligatoria |

## E5. Registro de incertidumbres residuales

| ID | Incertidumbre | Acción | Responsable | Disparador de revisión |
|---|---|---|---|---|
| RI01 | No hay evidencia de que el gateway aplique el filtro de identidad | Ejecutar SP01 | equipo | antes de implementar VS02 |
| RI02 | Consistencia entre `orders`, `inventory` y `payments` sin transacción común | Definir compensación o aceptar riesgo | equipo | antes de VS02 |
| RI03 | Mecanismo de autenticación indefinido (PD06) | Decidir y registrar ADR | equipo | antes del cap. 10 final |
| RI04 | Idempotencia no probada con persistencia real | Ejecutar SP02 | equipo | antes de VS02 |
| RI05 | Límite de complejidad GraphQL sin valor justificado | Ejecutar SP03 | equipo | antes de VS04 |
| RI06 | Política para recurso ajeno (404 vs 403) no decidida | Decidir con negocio | equipo | antes de VS03 |

## E6. Síntesis de transferencia al capítulo 2

1. **Decisiones vigentes (provisionales):** ADR01–ADR06.
2. **Restricciones de diseño:** entrada única por gateway; identidad desde Auth; datos por subsistema; escrituras de pedido idempotentes; pertenencia del recurso verificada.
3. **Calidad priorizada y respaldada:** ninguna respaldada todavía; seguridad e integridad son prioritarias por diseño.
4. **Incertidumbres abiertas:** RI01–RI06.
5. **Fuentes verificables:** FU01, FU02; pendientes FU03 y FU04.

## Criterio para avanzar (lista de control del capítulo)

| N. | Condición | Estado |
|---|---|---|
| 1 | Decisiones con id, fuente, alternativas y estado | cumple (provisional) |
| 2 | Concerns vinculados a decisiones | cumple |
| 3 | Trade-offs sin afirmaciones universales | cumple |
| 4 | Spikes con método y limitaciones | **no cumple: no aportados** |
| 5 | Afirmaciones críticas con evidencia o declaradas pendientes | cumple (todas pendientes) |
| 6 | Observaciones negativas conservadas | n/a |
| 7 | Incertidumbres con acciones | cumple |
| 8 | Consecuencias explícitas | cumple |
| 9 | Documentación versionada sin secretos | cumple |
| 10 | Defendible con fuentes | parcial: faltan FU03/FU04 |

Conforme a la guía, una decisión sin evidencia puede avanzar como provisional si su riesgo está declarado; no se presenta como validada.
