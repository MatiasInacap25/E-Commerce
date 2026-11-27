# language: es
Característica: Registro de pedidos (VS02 / CAP02 / F02)

  @CA11-03 @P03 @positivo
  Escenario: Pedido confirmado y persistido
    Dado un cliente con sesión válida y stock suficiente
    Cuando registra un pedido con clave de idempotencia
    Entonces recibe 201 con id y estado confirmado
    Y el almacén de pedidos contiene exactamente ese pedido para el titular
    Y el stock del inventario disminuyó en la cantidad pedida

  @CA11-04 @P04 @negativo
  Escenario: Entradas inválidas, sin stock o pago rechazado no confirman pedido
    Dado un cliente con sesión válida
    Cuando envía un cuerpo inválido, pide más que el stock o supera el límite del pago simulado
    Entonces recibe 400, 409 o 422 respectivamente
    Y no existe un pedido nuevo y el stock queda como al inicio

  @CA11-05 @P05 @idempotencia
  Escenario: Reintento con la misma clave
    Dado un pedido ya registrado con una clave
    Cuando se repite la misma solicitud con la misma clave
    Entonces recibe 200 con el mismo id
    Y existe un solo pedido y el stock se descontó una vez
    Y la misma clave con distinto contenido recibe 422
