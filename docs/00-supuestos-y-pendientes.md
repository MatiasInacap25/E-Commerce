# Supuestos y pendientes de evidencia

Versión: 0.1 · Estado: línea base provisional

## Fuentes realmente disponibles

| ID | Fuente | Uso |
|---|---|---|
| FU01 | *Guía metodológica: de DecidArch y Spikes a un MVP* (PDF, 18 capítulos) | Método, plantillas y criterios de cierre de los capítulos 1–10 |
| FU02 | `PlataformaComercial_Despliegue.dsl` (indicado como **ejemplo**) | Único insumo sobre el sistema: actores, contenedores, componentes, flujos F01–F04 |

## Supuestos de trabajo (decididos para poder avanzar)

1. **S1.** El proyecto es la *Plataforma Comercial* del DSL: la guía usa "Gestión de Solicitudes" como caso didáctico, pero se aplicó a este sistema.
2. **S2.** Los flujos F01–F04 del DSL se toman como los recorridos candidatos del producto.
3. **S3.** Los capítulos 1–3 no se pueden completar con evidencia real sin los registros de DecidArch y de los spikes. Las ADR se **derivaron del DSL** y se marcan `provisional-derivada`.
4. **S4.** Ningún spike figura como ejecutado. Los SP son **hipótesis a explorar** con estado `sin-registro`. No hay tiempos, porcentajes ni resultados.
5. **S5.** Los despliegues (`Pruebas_Integradas`, `Desarrollo_Local`) del DSL de ejemplo corresponden al alcance de capítulos posteriores y no se incluyen.
6. **S6.** Longitudes, estados de pedido y códigos HTTP de los contratos son valores de referencia pendientes de validación de negocio.

## Qué necesito del equipo para cerrar la línea base

| ID | Pendiente | Afecta |
|---|---|---|
| PD01 | Registros reales de DecidArch (alternativas, concerns, decisiones) | Cap. 1, ADR |
| PD02 | Fichas y resultados de los spikes ejecutados (con commit y entorno) | Cap. 1, EV, RI |
| PD03 | Confirmar que el sistema es la Plataforma Comercial y que F01–F04 son los flujos del MVP | Caps. 2–3 |
| PD04 | Roles y estados de pedido reales; política para recurso ajeno (404 vs 403) | Cap. 10 |
| PD05 | Umbrales de calidad (rendimiento, disponibilidad) con su justificación | NFR |
| PD06 | Mecanismo de autenticación definitivo (ADR03) | Cap. 10, OpenAPI |

## Verificación realizada y no realizada

- **Realizada:** coherencia interna del DSL (`tools/lint_dsl.py`), esquemas JSON y ejemplos, validez estructural de OpenAPI y trazabilidad por IDs (`pytest`).
- **No realizada:** validación con Structurizr CLI/Lite (no se ejecutó en esta sesión), pruebas contra un backend (no existe implementación) y revisión por pares.
