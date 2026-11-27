# language: es
Característica: Consulta agregada GraphQL (VS04 / CAP04 / F04)

  @CA11-09 @P09 @positivo
  Escenario: Agregación de productos y pedidos propios
    Dado un cliente con pedidos propios y ajenos en el sistema
    Cuando consulta productos y misPedidos por POST /graphql
    Entonces recibe 200 con productos y solo sus propios pedidos

  @CA11-10 @P10 @fallo_controlado
  Escenario: Fallo parcial y consulta sobre el límite
    Dado que el almacén de pedidos no responde
    Cuando se consulta productos y misPedidos
    Entonces recibe 200 con productos, misPedidos nulo y un error identificado
    Y una consulta con profundidad mayor al límite recibe 400 sin invocar resolvers
