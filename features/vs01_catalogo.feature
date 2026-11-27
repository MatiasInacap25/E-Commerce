# language: es
Característica: Consulta de catálogo (VS01 / CAP01 / F01)
  Los escenarios describen comportamiento esperado. Se ejecutan como pruebas pytest equivalentes
  (tests/e2e); no se usa una herramienta BDD. Estado de ejecución: ver docs/evidencia/registro_ejecuciones.csv

  @CA11-01 @P01 @positivo
  Escenario: Listado de productos desde datos persistidos
    Dado productos publicados en el almacén de inventario
    Cuando un visitante consulta GET /productos
    Entonces recibe 200 con la lista que coincide con el almacén

  @CA11-02 @P02 @fallo_controlado
  Escenario: Inventario no disponible y recuperación
    Dado que el servicio de inventario no responde
    Cuando se consulta GET /productos
    Entonces recibe 503 con un problema controlado y sin lista de productos
    Y tras restaurar la dependencia una nueva consulta devuelve 200
