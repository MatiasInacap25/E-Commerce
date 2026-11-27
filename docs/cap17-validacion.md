# Capítulo 17 — Validación basada en evidencia

## Plan
Cada criterio de aceptación (CA) se valida con pruebas P (e2e en proceso) y, para el flujo base, con el humo HTTP. El registro de ejecuciones es `docs/evidencia/registro_ejecuciones.csv` (RUN reales: comando, commit, fecha, resultado). Los resultados por prueba están en `docs/evidencia/matriz_pruebas.csv`.

## Estado por criterio
| CA | Pruebas | Resultado de ejecución | Estado de validación |
|---|---|---|---|
| CA01 catálogo | P01, P02 | aprobadas | **Parcial** — sin interfaz (BC01), sin red entre servicios |
| CA02 pedido confirmado | P03, P04 | aprobadas | **Parcial** — pago simulado; reglas de negocio provisionales (DP-05/07) |
| CA03 idempotencia | P05 | aprobada | **Parcial** — sin concurrencia real probada |
| CA04 consulta propia | P06 | aprobada | **Parcial** — depende de DP-01/DP-02 sin aprobar |
| CA05 control de acceso | P07, P08 | aprobadas | **Parcial** — token hash verificado; sin login ni pruebas de seguridad externas |
| GraphQL (CAP04, Should) | P09, P10 | aprobadas | **Parcial** — límite de profundidad sin spike (RI05) |

## Requisitos no funcionales
| NFR | Estado |
|---|---|
| NFR01–NFR04 | cubiertos solo por pruebas funcionales; **no medidos** (sin rendimiento ni carga) → **No demostrado** |
| NFR05 | **No demostrado** (PD05 sin definición) |

## Indicadores (calculados de los registros)
- Pruebas P definidas: 10; aprobadas en la última ejecución: ver matriz (10/10).
- Ejecuciones registradas: ver CSV (`RUN` por verificación).
- Cobertura de código: **no medida**.
- Revisión humana de código: **0 de 9 BC**.

## Conclusión
Ningún criterio se declara **Demostrado**: faltan aprobación humana de DP-01..DP-07, interfaz, entornos separados y mediciones. El estado honesto del MVP es **Parcial** (nivel API, en proceso único, con dobles).
