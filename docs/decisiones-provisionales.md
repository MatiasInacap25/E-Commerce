# Decisiones provisionales para desbloquear la implementación

Estado: **adoptadas por Claude (IAG) el 2026-11-26 para poder continuar; pendientes de aprobación humana por Matias.** Ninguna proviene de DecidArch ni de spikes ejecutados. Si se rechaza una, el código y las pruebas que dependen de ella deben reabrirse (columna "Si se rechaza").

| ID | Bloqueo que resuelve | Decisión provisional | Alcance | Si se rechaza |
|---|---|---|---|---|
| DP-01 | PD06 / RI03 / ADR03 | **Sesiones opacas**: Auth emite un token aleatorio; el gateway lo valida contra Auth por cada solicitud protegida. Solo se guarda su hash SHA-256 y su vigencia. **No hay endpoint de login**: las sesiones de prueba se emiten con una herramienta de semilla, no por HTTP | BC03, BC02 | Rehacer BC03 y `bearerAuth` |
| DP-02 | PD04 / RI06 | Pedido ajeno e inexistente → **404** idéntico. Un rol distinto de `cliente` recibe **403** (cambio de contrato CH-01) | BC05, BC06 | Cambiar `accessPolicy` y OP03 |
| DP-03 | RI02 | **Compensación**: si el pago es rechazado o la persistencia falla tras reservar, el stock se libera. El pago simulado no tiene cobro real que revertir | BC05, BC04 | Rediseñar el orden de pasos |
| DP-04 | RI05 / SP03 | Límite de **profundidad 4** en GraphQL; sin spike que lo justifique (valor de referencia) | BC09 | Ajustar el límite |
| DP-05 | PD04 | Límites de campos de OP02 = los del contrato del capítulo 10; estado único `confirmado` | BC05 | Ajustar esquemas |
| DP-06 | Alcance técnico | **ADR07 — monolito modular** para el MVP: un proceso Python, un módulo por BC y una base SQLite por subsistema (ADR02 se mantiene a nivel lógico). Los contenedores C2 se materializan como módulos, no como servicios de red | Todo el MVP | Separar en servicios (capítulos 16+) |
| DP-07 | Pago simulado (DP01/EX03) | El doble aprueba si el monto ≤ `PAGO_LIMITE_SIMULADO` (500000) y rechaza si lo supera | BC07 | Cambiar la regla del doble |

## Cambios de contrato derivados

| ID | Cambio | Motivo |
|---|---|---|
| CH-01 | Se agrega la respuesta **403** (rol insuficiente) a OP02, OP03 y OP04 | DP-02 |
| CH-02 | Las listas `productos` y `misPedidos` del esquema GraphQL pasan a ser **nulables** | Permite resultado parcial identificado (`data` + `errors`) sin anular todo el resultado |

Ambos cambios son aditivos para los consumidores y se verifican con `pytest` (contratos).
