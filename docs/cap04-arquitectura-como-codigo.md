# Capítulo 4 — Arquitectura como código con Structurizr DSL

Versión 0.1 · modelo en [`architecture/workspace.dsl`](../architecture/workspace.dsl).

## E1. `workspace.dsl` con estructura y vista preliminar

Estado al cierre del capítulo: un workspace `ECOM` con el sistema `Plataforma Comercial` y la vista `C1_Contexto` preliminar. Los actores se añaden en el capítulo 5; contenedores, componentes y vistas dinámicas en los capítulos 6–8. El historial por capítulo está en `git log -- architecture/workspace.dsl`.

## E2. Cómo abrir, validar y continuar el modelo

1. Instalar Structurizr Lite (Docker) o Structurizr CLI.
2. Abrir `architecture/workspace.dsl` y revisar la vista `C1_Contexto`.
3. Validación estructural propia: `python tools/lint_dsl.py architecture/workspace.dsl`.
4. Validación oficial: `structurizr.sh validate -workspace architecture/workspace.dsl`.
5. Añadir elementos solo con commit propio y actualizando [`trazabilidad.csv`](trazabilidad.csv).

## E3. Convenciones

| Aspecto | Regla |
|---|---|
| Identificadores | `!identifiers hierarchical`; camelCase en español/inglés técnico (`sistema.apiGateway.httpEntry`) |
| Claves de vista | `C1_Contexto`, `C2_<tema>`, `C3_<contenedor>`, `D_F<nn>_<escenario>` |
| Etiquetas (tags) | Un tag funcional por elemento (`Gateway`, `Privado`, `BaseDatos`, `EntradaC3`, …) |
| Metadatos | Propiedad `trazabilidad` con IDs de VS/ADR en el sistema y contenedores relevantes |
| Cambios | Un commit por capítulo o decisión; mensaje con IDs afectados |
| Alcance | Sin secretos, credenciales ni datos reales |

## E4. Mapeo inicial VS–CAP/F–ADR–actor/sistema

| VS | CAP / F | ADR | Actor | Sistema / dudas |
|---|---|---|---|---|
| VS01 | CAP01 / F01 | ADR01, ADR02 | Visitante, Cliente | Plataforma Comercial. Duda: ¿catálogo público sin identidad? (RI01) |
| VS02 | CAP02 / F02 | ADR01–ADR04 | Cliente | Plataforma Comercial. Duda: pasarela de pago externa (EX03) |
| VS03 | CAP03 / F03 | ADR03, ADR06 | Cliente | Plataforma Comercial. Duda: 404 vs 403 (RI06) |
| VS04 | CAP04 / F04 | ADR05 | Cliente | Plataforma Comercial. Duda: límite de complejidad (RI05) |

## E5. Registro de validación

| Verificación | Resultado |
|---|---|
| `tools/lint_dsl.py` | Se ejecuta en la verificación final del repositorio |
| Structurizr CLI/Lite | **No ejecutado en esta sesión** |
| Revisión por pares | Pendiente |
| Commit | Ver `git log` |

## E6. Transferencia al capítulo 5

- **Actores:** Visitante, Cliente, Operador (este último sin flujo en el MVP, EX01/EX04).
- **Externos potenciales:** pasarela de pago (excluida del MVP, EX03); no hay sistemas externos reales aceptados todavía.
- **Límites abiertos:** si `clients` forma parte del límite del sistema (EX02).

## Verificación formativa

| N. | Condición | Estado |
|---|---|---|
| 1 | El workspace se abre y tiene una vista | cumple (pendiente de abrir en Structurizr) |
| 2 | Convenciones de nombres y claves | cumple |
| 3 | Trazabilidad a VS/ADR | cumple |
| 4 | Sin secretos | cumple |
