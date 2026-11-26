# Capítulo 6 — C2: diagrama de contenedores del MVP

Vistas: `C2_Contenedores`, `C2_Catalogo`, `C2_Pedidos` (se conserva `C1_Contexto`) en [`architecture/workspace.dsl`](../architecture/workspace.dsl).

## E1. `workspace.dsl` con C1 + C2

12 contenedores y 21 relaciones. Principio aplicado: **mínimos contenedores que soporten VS01–VS04 sin sobrearquitectura**. Se omite `clients` y su almacén (EX02): ningún CA del MVP lo requiere.

## E2. Catálogo de contenedores y decisiones de distribución

| ID | Contenedor | Responsabilidad | Fuera de su límite | Tecnología | VS | ADR |
|---|---|---|---|---|---|---|
| C2-01 | Frontend responsivo | Interfaz de catálogo, pedido, detalle de pedido y vista agregada | Reglas de negocio y autorización | Por decidir (SPA asumida por el DSL) | VS01–VS04 | ADR01 |
| C2-02 | API Gateway | Punto de entrada, control de acceso, enrutamiento y errores uniformes | Lógica de pedidos | HTTP | VS01–VS03 | ADR01, ADR03 |
| C2-03 | Auth Service | Validar identidad y sesión | Autorización por recurso | Por decidir (PD06) | VS02–VS04 | ADR03 |
| C2-04 | Administrador de secretos | Entregar secretos a consumidores autorizados | Almacenar datos de negocio | Por decidir | — | ADR03 |
| C2-05 | inventory | Catálogo y disponibilidad | Pedidos | HTTP/JSON | VS01, VS02 | ADR02 |
| C2-06 | orders | Ciclo de vida de pedidos, idempotencia, acceso al recurso | Cobro | HTTP/JSON | VS02, VS03 | ADR04, ADR06 |
| C2-07 | payments | Estado de pago (doble de prueba) | Pasarela real (EX03) | HTTP/JSON | VS02 | DP01 |
| C2-08 | GraphQL Gateway | Agregación con validación y límites | Escritura de datos | GraphQL | VS04 | ADR05 |
| C2-09…12 | Datos de inventario / pedidos / pagos / identidad | Persistencia por subsistema | Lógica | Por decidir | según servicio | ADR02 |

**Decisiones de distribución.** Una BD por subsistema (ADR02) es una decisión **lógica**: pueden residir en un mismo motor mientras cada servicio acceda solo al suyo. GraphQL Gateway es un contenedor separado del API Gateway según el modelo recibido; si SP03 mostrara que no se justifica, podría ser un módulo del gateway (RI05).

## E3. Matriz de relaciones/contratos y trazabilidad

| Relación | Dirección | Protocolo | Contrato futuro | VS | ADR |
|---|---|---|---|---|---|
| Frontend → API Gateway | solicitud | HTTPS | OP01–OP03 (cap. 10) | VS01–VS03 | ADR01 |
| API Gateway → Auth Service | consulta de sesión | HTTPS/JSON | Validación de identidad | VS02–VS03 | ADR03 |
| API Gateway → inventory | enrutamiento | HTTPS/JSON | OP01 | VS01 | ADR01 |
| API Gateway → orders | enrutamiento | HTTPS/JSON | OP02, OP03 | VS02, VS03 | ADR01 |
| API Gateway → GraphQL Gateway | enrutamiento | HTTPS/GraphQL | OP04 | VS04 | ADR05 |
| orders → inventory | reserva/consulta de stock | HTTPS/JSON | Contrato interno de stock | VS02 | ADR02 |
| orders → payments | solicitud de pago | HTTPS/JSON | Contrato interno de pago | VS02 | DP01 |
| orders → dbOrders | lectura/escritura | Acceso a datos | Contrato de persistencia | VS02, VS03 | ADR02, ADR04 |
| GraphQL Gateway → inventory/orders/Auth | agregación | HTTPS/JSON | Contratos internos de lectura | VS04 | ADR05 |

## E4. Vista exportada

Apoyo opcional; no sustituye al DSL. Exportar con Structurizr (no ejecutado en esta sesión).

## E5. Supuestos, verificaciones y revisión

| Supuesto | Verificación |
|---|---|
| El frontend es una aplicación en el navegador | No verificado (decisión de tecnología pendiente) |
| `payments` puede ser un doble sin afectar CA02 | Declarado en DP01; limita conclusiones |
| Una BD por servicio no obliga a motores separados | Decisión lógica, sin evidencia (RI02) |
| Coherencia interna del DSL | `tools/lint_dsl.py` |
| Revisión por pares | Pendiente |

## E6. Candidatos C3 y escenarios para el capítulo 8

| Contenedor | Candidato C3 | Motivo |
|---|---|---|
| orders | **Sí** | Concentra idempotencia, acceso por titular y dependencias (RI02, RI04, RI06) |
| GraphQL Gateway | **Sí** | Validación de complejidad y autorización por campo (RI05) |
| API Gateway | **Sí** | Filtro de identidad y traducción de errores (RI01) |
| Auth Service | Sí (menor prioridad) | Sesiones y secretos; mecanismo indefinido (RI03) |
| inventory, payments | No | Responsabilidad simple en el MVP |

Escenarios para vistas dinámicas: F01 éxito y recuperación; F02 éxito, reintento y detalle de idempotencia; F03 propio, ajeno y expirada; F04 éxito, parcial y límite.

## Criterios de avance

| N. | Condición | Estado |
|---|---|---|
| 1 | Cada contenedor con responsabilidad y límite | cumple |
| 2 | Relaciones con dirección y protocolo | cumple |
| 3 | Sin sobrearquitectura injustificada | cumple (`clients` omitido) |
| 4 | Trazabilidad VS–ADR | cumple |
| 5 | C1 conservada | cumple |
