# Capítulo 11 — Paquetes de construcción para IAG

Estado: **preparado con supuestos**. Ningún paquete está "listo para construir" sin aprobar `docs/decisiones-provisionales.md`.

## Productos
| Producto | Ubicación | Estado |
|---|---|---|
| Manifiesto por BC (9) | `paquetes/BCxx/manifest.yaml` | preparado_con_supuestos |
| Escenarios Gherkin CA11-01..10 (P01..P10) | `features/*.feature` | definidos, ejecución vía pytest |
| Fixtures sintéticas | `fixtures/semilla.json` | datos ficticios |
| Verificador de integridad | `tools/check_packages.py` | OK (9 paquetes, 10 pruebas) |
| Decisiones provisionales | `docs/decisiones-provisionales.md` | pendiente de aprobación humana |

## Criterios de entrada (por paquete)
CE01 contrato · CE02 identidad confiable · CE03 estados/persistencia · CE04 escenarios · CE05 rutas/permisos del agente · CE06 ADR/spikes pertinentes.
CE06 queda **pendiente** en todos: no hay registros reales de DecidArch/spikes (PD01/PD02).

## Orden de construcción (de `bc_dependencias.csv`)
BC03 → BC02 → BC04, BC07, BC08 → BC05 → BC06 → BC09 → BC01.

## Límites
Esta verificación comprueba coherencia documental, no que el producto funcione.
