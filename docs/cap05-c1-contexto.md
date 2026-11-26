# Capítulo 5 — C1: diagrama de contexto del sistema

Vista: `C1_Contexto` en [`architecture/workspace.dsl`](../architecture/workspace.dsl).

## E1. `workspace.dsl` actualizado con `C1_Contexto`

Añade tres actores y las relaciones de negocio con la Plataforma Comercial. No se incluyen contenedores todavía.

## E2. Diagrama exportado o registro reproducible

Herramienta: Structurizr Lite/CLI (no ejecutada en esta sesión). Reproducir: abrir el DSL y seleccionar la vista `C1_Contexto`. Exportación opcional: `structurizr.sh export -workspace architecture/workspace.dsl -format mermaid`.

## E3. Ficha del límite del sistema y catálogo de actores y externos

**Sistema de interés:** Plataforma Comercial — permite consultar catálogo, registrar pedidos con verificación de stock y pago, y consultar pedidos propios con control de acceso.

| Dentro del límite | Fuera del límite |
|---|---|
| Interfaz web, gateway, identidad, inventario, pedidos, pagos (simulado), datos y secretos | Navegador del usuario, pasarela de pago real (EX03), proveedores de identidad externos (no decididos) |

| Actor | Tipo | Responsabilidad | Relación con el sistema | VS |
|---|---|---|---|---|
| Visitante | Persona | Consulta información pública sin sesión | Consulta productos publicados | VS01 |
| Cliente | Persona | Compra y consulta sus pedidos con sesión | Consulta productos, registra y consulta pedidos | VS01–VS04 |
| Operador | Persona | Administra catálogo y operaciones | Administra (excluido del MVP: EX01, EX04) | — |

**Dependencias externas:** ninguna aceptada para el MVP. La pasarela de pago es una dependencia **simulada** (DP01); si se confirma un proveedor real, se añade como `SistemaExterno` y se revisa ADR03/EX03.

## E4. Matriz de trazabilidad

| Relación C1 | CAP | F | VS | ADR / SP |
|---|---|---|---|---|
| Visitante → Sistema | CAP01 | F01 | VS01 | ADR01 / SP01 |
| Cliente → Sistema | CAP01–CAP04 | F01–F04 | VS01–VS04 | ADR01–ADR06 |
| Operador → Sistema | — | — | — | EX01, EX04 |

## E5. Registro de validación y revisión

| Verificación | Resultado |
|---|---|
| Sintaxis y semántica propia (`lint_dsl.py`) | Verificación final del repo |
| Structurizr | No ejecutado |
| Revisión por pares | Pendiente |
| Duda abierta | ¿El Operador debe aparecer en C1 aunque no tenga flujo en el MVP? Se conserva para no perder el límite del producto completo |

## E6. Cuestiones que pasan al capítulo 6 (C2)

1. ¿`clients` es un contenedor del MVP o se omite (EX02)?
2. ¿Qué contenedores soportan VS01 y VS02 con el menor número posible?
3. ¿Dónde se aplica el control de identidad: gateway o cada servicio (ADR01, ADR03)?
4. ¿GraphQL es un contenedor separado o un módulo del gateway (ADR05)?

## Verificación formativa

| N. | Condición | Estado |
|---|---|---|
| 1 | Límite del sistema explícito | cumple |
| 2 | Actores con responsabilidad | cumple |
| 3 | Externos decididos o declarados | cumple (ninguno; pago simulado) |
| 4 | Relaciones de negocio, no técnicas | cumple |
| 5 | Trazabilidad a VS/ADR | cumple |
