# language: es
Característica: Consulta protegida de pedidos (VS03 / CAP03 / F03)

  @CA11-06 @P06 @positivo
  Escenario: Pedido propio
    Dado un pedido del cliente A
    Cuando A consulta GET /pedidos/{id}
    Entonces recibe 200 con los mismos datos que el almacén

  @CA11-07 @P07 @seguridad
  Escenario: Pedido ajeno no se revela
    Dado un pedido del cliente A
    Cuando el cliente B consulta ese id
    Entonces recibe 404 idéntico al de un id inexistente y sin datos de A

  @CA11-08 @P08 @seguridad
  Escenario: Sesión expirada, ausente o rol insuficiente
    Dado una sesión expirada, ausente o de rol distinto de cliente
    Cuando se consulta un pedido
    Entonces recibe 401 (o 403 por rol) y el servicio de pedidos no es invocado
