workspace "ECOM" "Plataforma Comercial - MVP" {

    !identifiers hierarchical

    model {
        // Cap. 5 (C1): actores y limite del sistema.
        visitante = person "Visitante" "Persona que consulta informacion publica sin iniciar sesion."
        cliente = person "Cliente" "Persona autenticada que consulta productos y gestiona sus pedidos."
        operador = person "Operador" "Personal autorizado para administrar catalogo y operaciones (sin flujo en el MVP: EX01, EX04)."

        sistema = softwareSystem "Plataforma Comercial" "Sistema que integra consulta de inventario, pedidos, pagos e identidad." {
            tags "SistemaEvaluado"
            properties {
                "trazabilidad" "VS01-VS04; ADR01-ADR06"
            }

            // Cap. 6 (C2): contenedores minimos del MVP. `clients` queda fuera (EX02).
            frontend = container "Frontend responsivo" "Interfaz web para visitantes y clientes." "Aplicacion web" {
                tags "Frontend"
                properties {
                    "trazabilidad" "BC01; VS01-VS04"
                }
            }
            apiGateway = container "API Gateway" "Punto de entrada al backend: aplica control de acceso, enruta y traduce errores." "Servicio HTTP" {
                tags "Gateway"
                properties {
                    "trazabilidad" "ADR01; VS01-VS03"
                }

                // Cap. 7 (C3): componentes internos del API Gateway.
                httpEntry = component "Adaptador HTTP" "Recibe solicitudes y genera respuestas HTTP." "Modulo de entrada" {
                    tags "EntradaC3"
                }
                identityFilter = component "Filtro de acceso" "Distingue rutas publicas y aplica controles de identidad." "Modulo de seguridad" {
                    tags "ControlC3"
                }
                routeDispatcher = component "Despachador de rutas" "Dirige cada solicitud al servicio definido por el contrato." "Modulo de enrutamiento" {
                    tags "AplicacionC3"
                }
                errorMapper = component "Traductor de errores" "Convierte fallos controlados en respuestas consistentes sin detalles sensibles." "Modulo de errores" {
                    tags "ErrorC3"
                }
            }
            authService = container "Auth Service" "Autentica usuarios y valida identidad o sesion segun el contrato implementado." "Servicio de identidad" {
                tags "Seguridad"
                properties {
                    "trazabilidad" "ADR03; VS02-VS04"
                }

                // Cap. 7 (C3): componentes internos del Auth Service.
                identityApi = component "API de identidad" "Atiende autenticacion y validacion de sesion." "API interna" {
                    tags "EntradaC3"
                }
                sessionManager = component "Gestor de sesiones" "Controla vigencia y estado de sesiones o tokens." "Servicio de identidad" {
                    tags "AplicacionC3"
                }
                credentialsVerifier = component "Verificador de credenciales" "Comprueba credenciales sin exponer valores sensibles." "Servicio de validacion" {
                    tags "ControlC3"
                }
                identityRepo = component "Repositorio de identidades" "Accede a los registros de identidad autorizados." "Acceso a datos" {
                    tags "PersistenciaC3"
                }
                secretsClient = component "Cliente de secretos" "Obtiene material secreto autorizado." "Adaptador de integracion" {
                    tags "IntegracionC3"
                }
            }
            secretManager = container "Administrador de secretos" "Entrega secretos solo a consumidores autorizados." "Servicio de secretos" {
                tags "Seguridad"
                properties {
                    "trazabilidad" "ADR03"
                }
            }
            inventory = container "inventory" "Gestiona disponibilidad y catalogo de productos." "Servicio privado" {
                tags "Privado"
                properties {
                    "trazabilidad" "VS01; VS02"
                }
            }
            orders = container "orders" "Gestiona el ciclo de vida de los pedidos, idempotencia y control de acceso al recurso." "Servicio privado" {
                tags "Privado"
                properties {
                    "trazabilidad" "ADR04; ADR06; VS02; VS03"
                }

                // Cap. 7 (C3): componentes internos de orders.
                ordersApi = component "API de pedidos" "Recibe solicitudes del gateway y consultas privadas de pedidos." "API interna" {
                    tags "EntradaC3"
                }
                accessPolicy = component "Politica de acceso a pedidos" "Restringe operaciones por rol y pertenencia del recurso." "Reglas de autorizacion" {
                    tags "ControlC3"
                }
                idempotency = component "Control de idempotencia" "Detecta reintentos duplicados de operaciones criticas." "Regla de negocio" {
                    tags "ControlC3"
                }
                orderWorkflow = component "Servicio de pedidos" "Coordina reglas, cambios de estado y dependencias del pedido." "Servicio de aplicacion" {
                    tags "AplicacionC3"
                }
                inventoryAdapter = component "Adaptador de inventario" "Consulta disponibilidad o solicita reserva de stock." "Adaptador privado" {
                    tags "IntegracionC3"
                }
                paymentAdapter = component "Adaptador de pagos" "Solicita o consulta operaciones de pago." "Adaptador privado" {
                    tags "IntegracionC3"
                }
                ordersRepo = component "Repositorio de pedidos" "Persiste pedidos y claves de operacion." "Acceso a datos" {
                    tags "PersistenciaC3"
                }
            }
            payments = container "payments" "Gestiona estados de pago; en el MVP es un doble de prueba (DP01)." "Servicio privado" {
                tags "Privado"
                properties {
                    "trazabilidad" "EX03; DP01; VS02"
                }
            }
            graphqlGateway = container "GraphQL Gateway" "Agrega informacion de subsistemas autorizados con validacion y limites." "Servicio GraphQL" {
                tags "Gateway"
                properties {
                    "trazabilidad" "ADR05; VS04"
                }

                // Cap. 7 (C3): componentes internos del GraphQL Gateway.
                graphqlEndpoint = component "Endpoint GraphQL" "Recibe operaciones GraphQL por la ruta publicada." "Adaptador GraphQL" {
                    tags "EntradaC3"
                }
                queryValidator = component "Validador de consultas" "Valida esquema y limites de complejidad configurados." "Validacion GraphQL" {
                    tags "ControlC3"
                }
                fieldAccess = component "Politica de acceso a campos" "Comprueba permisos para campos y recursos solicitados." "Modulo de autorizacion" {
                    tags "ControlC3"
                }
                resolvers = component "Resolvers de negocio" "Resuelve campos y coordina obtencion de datos autorizados." "Resolvers GraphQL" {
                    tags "AplicacionC3"
                }
                serviceConnectors = component "Conectores de subsistemas" "Consulta inventory y orders por sus contratos internos." "Adaptadores de integracion" {
                    tags "IntegracionC3"
                }
                responseComposer = component "Compositor de respuestas" "Conserva errores y evita presentar fallos parciales como datos completos." "Modulo de resultados" {
                    tags "ErrorC3"
                }
            }
            dbInventory = container "Datos de inventario" "Persistencia del subsistema inventory." "Almacen de datos" {
                tags "BaseDatos"
            }
            dbOrders = container "Datos de pedidos" "Persistencia de pedidos y claves de operacion." "Almacen de datos" {
                tags "BaseDatos"
            }
            dbPayments = container "Datos de pagos" "Persistencia de estados de pago." "Almacen de datos" {
                tags "BaseDatos"
            }
            dbIdentity = container "Datos de identidad" "Persistencia de identidades y sesiones." "Almacen de datos" {
                tags "BaseDatos"
            }
        }

        // Relaciones de contexto. El pago es simulado (EX03/DP01): no hay sistema externo en el MVP.
        visitante -> sistema "Consulta productos publicados"
        cliente -> sistema "Consulta productos, registra pedidos y consulta los propios"
        operador -> sistema "Administra catalogo y operaciones autorizadas"

        // Cap. 6: relaciones entre actores y contenedores, y entre contenedores (con direccion y protocolo).
        visitante -> sistema.frontend "Consulta el catalogo" "Navegador web"
        cliente -> sistema.frontend "Consulta productos y gestiona sus pedidos" "Navegador web"
        sistema.frontend -> sistema.apiGateway "Envia solicitudes de la interfaz" "HTTPS"
        sistema.apiGateway -> sistema.authService "Solicita validacion de identidad o sesion" "HTTPS/JSON"
        sistema.authService -> sistema.secretManager "Obtiene secretos autorizados" "Canal autenticado"
        sistema.authService -> sistema.dbIdentity "Consulta y actualiza identidades" "Acceso a datos"
        sistema.apiGateway -> sistema.inventory "Enruta consultas de inventario" "HTTPS/JSON"
        sistema.apiGateway -> sistema.orders "Enruta operaciones de pedidos" "HTTPS/JSON"
        sistema.apiGateway -> sistema.graphqlGateway "Enruta consultas GraphQL" "HTTPS/GraphQL"
        sistema.orders -> sistema.inventory "Consulta y reserva stock" "HTTPS/JSON"
        sistema.orders -> sistema.payments "Solicita procesamiento de pago (simulado en el MVP)" "HTTPS/JSON"
        sistema.payments -> sistema.secretManager "Obtiene credenciales autorizadas para integraciones" "Canal autenticado"
        sistema.inventory -> sistema.dbInventory "Lee y escribe datos de inventario" "Acceso a datos"
        sistema.orders -> sistema.dbOrders "Lee y escribe pedidos y claves de operacion" "Acceso a datos"
        sistema.payments -> sistema.dbPayments "Lee y escribe estados de pagos" "Acceso a datos"
        sistema.graphqlGateway -> sistema.inventory "Agrega informacion de productos y stock" "HTTPS/JSON"
        sistema.graphqlGateway -> sistema.orders "Agrega informacion autorizada de pedidos" "HTTPS/JSON"
        sistema.graphqlGateway -> sistema.authService "Comprueba contexto de identidad" "HTTPS/JSON"

        // Cap. 7: relaciones C3 del API Gateway.
        sistema.frontend -> sistema.apiGateway.httpEntry "Invoca funciones del backend" "HTTPS"
        sistema.apiGateway.httpEntry -> sistema.apiGateway.identityFilter "Solicita comprobacion de acceso"
        sistema.apiGateway.identityFilter -> sistema.authService "Valida la identidad cuando corresponde" "HTTPS/JSON"
        sistema.apiGateway.identityFilter -> sistema.apiGateway.routeDispatcher "Permite una ruta publica o una solicitud autorizada"
        sistema.apiGateway.routeDispatcher -> sistema.inventory "Enruta operaciones de inventario" "HTTPS/JSON"
        sistema.apiGateway.routeDispatcher -> sistema.orders "Enruta operaciones de pedidos" "HTTPS/JSON"
        sistema.apiGateway.routeDispatcher -> sistema.graphqlGateway "Enruta consultas GraphQL" "HTTPS/GraphQL"
        sistema.apiGateway.routeDispatcher -> sistema.apiGateway.errorMapper "Reporta fallos de comunicacion y enrutamiento"

        // Cap. 7: relaciones C3 del GraphQL Gateway.
        sistema.apiGateway -> sistema.graphqlGateway.graphqlEndpoint "Remite operaciones GraphQL" "HTTPS/GraphQL"
        sistema.graphqlGateway.graphqlEndpoint -> sistema.graphqlGateway.queryValidator "Verifica sintaxis, esquema y limites"
        sistema.graphqlGateway.queryValidator -> sistema.graphqlGateway.fieldAccess "Entrega consulta valida"
        sistema.graphqlGateway.fieldAccess -> sistema.authService "Comprueba permisos cuando procede" "HTTPS/JSON"
        sistema.graphqlGateway.fieldAccess -> sistema.graphqlGateway.resolvers "Autoriza campos y recursos"
        sistema.graphqlGateway.resolvers -> sistema.graphqlGateway.serviceConnectors "Solicita informacion agregada"
        sistema.graphqlGateway.serviceConnectors -> sistema.inventory "Consulta productos y disponibilidad" "HTTPS/JSON"
        sistema.graphqlGateway.serviceConnectors -> sistema.orders "Consulta pedidos autorizados" "HTTPS/JSON"
        sistema.graphqlGateway.resolvers -> sistema.graphqlGateway.responseComposer "Envia datos y errores para componer respuesta"

        // Cap. 7: relaciones C3 de identidad.
        sistema.apiGateway -> sistema.authService.identityApi "Valida identidad y sesiones" "HTTPS/JSON"
        sistema.graphqlGateway -> sistema.authService.identityApi "Consulta contexto autorizado cuando procede" "HTTPS/JSON"
        sistema.authService.identityApi -> sistema.authService.sessionManager "Gestiona sesion o token"
        sistema.authService.sessionManager -> sistema.authService.credentialsVerifier "Verifica identidad en autenticacion"
        sistema.authService.credentialsVerifier -> sistema.authService.identityRepo "Consulta registros permitidos"
        sistema.authService.identityRepo -> sistema.dbIdentity "Lee datos de identidad" "Acceso a datos"
        sistema.authService.sessionManager -> sistema.authService.secretsClient "Solicita material secreto autorizado"
        sistema.authService.secretsClient -> sistema.secretManager "Obtiene secretos de forma controlada" "Canal autenticado"

        // Cap. 7: relaciones C3 de pedidos y persistencia.
        sistema.apiGateway -> sistema.orders.ordersApi "Enruta operaciones de pedidos" "HTTPS/JSON"
        sistema.graphqlGateway -> sistema.orders.ordersApi "Consulta pedidos permitidos" "HTTPS/JSON"
        sistema.orders.ordersApi -> sistema.orders.accessPolicy "Comprueba rol y propiedad del recurso"
        sistema.orders.accessPolicy -> sistema.orders.orderWorkflow "Encamina consultas de lectura autorizadas"
        sistema.orders.accessPolicy -> sistema.orders.idempotency "Autoriza la operacion de escritura"
        sistema.orders.idempotency -> sistema.orders.ordersRepo "Busca operacion previa por clave"
        sistema.orders.idempotency -> sistema.orders.orderWorkflow "Ejecuta solo la operacion admisible"
        sistema.orders.orderWorkflow -> sistema.orders.inventoryAdapter "Consulta o reserva disponibilidad"
        sistema.orders.orderWorkflow -> sistema.orders.paymentAdapter "Procesa o consulta pago cuando corresponde"
        sistema.orders.orderWorkflow -> sistema.orders.ordersRepo "Persiste cambio de estado"
        sistema.orders.inventoryAdapter -> sistema.inventory "Invoca contrato de inventario" "HTTPS/JSON"
        sistema.orders.paymentAdapter -> sistema.payments "Invoca contrato de pagos" "HTTPS/JSON"
        sistema.orders.ordersRepo -> sistema.dbOrders "Lee y escribe pedidos y claves" "Acceso a datos"

        // Cap. 8: respuestas explicitas que se desean seguir en escenarios dinamicos.
        // Son relaciones de comunicacion: no representan aprobacion de pruebas.
        sistema.dbInventory -> sistema.inventory "Devuelve resultados de consulta" "Acceso a datos"
        sistema.inventory -> sistema.apiGateway "Responde consultas de inventario" "HTTPS/JSON"
        sistema.apiGateway -> sistema.frontend "Devuelve respuestas y errores controlados" "HTTPS"
        sistema.frontend -> visitante "Presenta resultados de consulta" "Interfaz web"
        sistema.frontend -> cliente "Presenta resultados y errores de las operaciones" "Interfaz web"
        sistema.dbOrders -> sistema.orders "Devuelve estado de pedidos y operaciones" "Acceso a datos"
        sistema.orders -> sistema.apiGateway "Responde operaciones y consultas de pedidos" "HTTPS/JSON"
        sistema.authService -> sistema.apiGateway "Responde comprobaciones de identidad" "HTTPS/JSON"
        sistema.inventory -> sistema.orders "Responde consultas de disponibilidad" "HTTPS/JSON"
        sistema.payments -> sistema.orders "Responde resultado de operaciones de pago" "HTTPS/JSON"
        sistema.graphqlGateway -> sistema.apiGateway "Devuelve resultado agregado o error" "HTTPS/GraphQL"
        sistema.inventory -> sistema.graphqlGateway "Devuelve productos y disponibilidad" "HTTPS/JSON"
        sistema.orders -> sistema.graphqlGateway "Devuelve datos autorizados de pedidos" "HTTPS/JSON"
        sistema.graphqlGateway.queryValidator -> sistema.graphqlGateway.graphqlEndpoint "Reporta rechazo de consulta invalida"
        sistema.graphqlGateway.graphqlEndpoint -> sistema.apiGateway "Responde error GraphQL de validacion" "HTTPS/GraphQL"
        sistema.orders.ordersRepo -> sistema.orders.idempotency "Devuelve resultado de operacion previamente registrada"
        sistema.orders.idempotency -> sistema.orders.ordersApi "Devuelve resultado existente sin procesar de nuevo"
        sistema.orders.ordersApi -> sistema.apiGateway "Devuelve respuesta controlada de pedidos" "HTTPS/JSON"
    }

    views {
        systemContext sistema "C1_Contexto" "Contexto de negocio: actores y dependencias externas." {
            title "C1 - Contexto de la Plataforma Comercial"
            include *
            autoLayout lr
        }

        container sistema "C2_Contenedores" "Aplicaciones y almacenes de datos de la Plataforma Comercial." {
            title "C2 - Contenedores de la Plataforma Comercial"
            include *
            autoLayout lr
        }

        // Recortes del mismo modelo (no son otros sistemas).
        container sistema "C2_Catalogo" "Recorrido estructural de VS01: consulta de catalogo." {
            title "C2 - Recorrido VS01 (catalogo)"
            include visitante cliente sistema.frontend sistema.apiGateway sistema.inventory sistema.dbInventory
            autoLayout lr
        }

        container sistema "C2_Pedidos" "Recorrido estructural de VS02 y VS03: registro y consulta de pedidos." {
            title "C2 - Recorrido VS02/VS03 (pedidos)"
            include cliente sistema.frontend sistema.apiGateway sistema.authService sistema.orders sistema.inventory sistema.payments sistema.dbOrders sistema.dbInventory sistema.dbPayments
            autoLayout lr
        }

        // Cap. 7: vistas C3 selectivas (RI01, RI03, RI04, RI05, RI06).
        component sistema.apiGateway "C3_API_Gateway" "Componentes internos del punto de entrada HTTP." {
            title "C3 - API Gateway"
            include *
            autoLayout lr
        }

        component sistema.graphqlGateway "C3_GraphQL" "Validacion, autorizacion y agregacion de datos." {
            title "C3 - GraphQL Gateway"
            include *
            autoLayout lr
        }

        component sistema.authService "C3_Auth_Service" "Identidad, sesiones, credenciales y secretos." {
            title "C3 - Auth Service"
            include *
            autoLayout lr
        }

        component sistema.orders "C3_Orders" "Autorizacion, idempotencia, logica y persistencia de pedidos." {
            title "C3 - orders"
            include *
            autoLayout lr
        }

        // ================================================
        // Cap. 8: vistas dinamicas de los vertical slices
        // ================================================

        dynamic sistema "D_F01_Exito" "VS01: lectura E2E desde el navegador hasta inventario y regreso." {
            title "F01 - Consulta de catalogo: exito"
            1: visitante -> sistema.frontend "Abre el catalogo"
            2: sistema.frontend -> sistema.apiGateway "GET /productos con traceId ficticio" "HTTPS"
            3: sistema.apiGateway -> sistema.inventory "Consulta el catalogo" "HTTPS/JSON"
            4: sistema.inventory -> sistema.dbInventory "Busca productos publicados" "Acceso a datos"
            5: sistema.dbInventory -> sistema.inventory "Devuelve registros de prueba" "Acceso a datos"
            6: sistema.inventory -> sistema.apiGateway "Responde productos disponibles" "HTTPS/JSON"
            7: sistema.apiGateway -> sistema.frontend "Devuelve listado y estado" "HTTPS"
            8: sistema.frontend -> visitante "Presenta productos o estado sin resultados" "Interfaz web"
            autoLayout lr
        }

        dynamic sistema "D_F01_Recuperacion" "VS01: indisponibilidad de inventario, mensaje comprensible y nuevo intento tras restauracion." {
            title "F01 - Fallo controlado y recuperacion"
            1: visitante -> sistema.frontend "Abre catalogo"
            2: sistema.frontend -> sistema.apiGateway "GET /productos" "HTTPS"
            3: sistema.apiGateway -> sistema.inventory "Consulta catalogo; dependencia no responde" "HTTPS/JSON"
            4: sistema.apiGateway -> sistema.frontend "Timeout detectado: error controlado" "HTTPS"
            5: sistema.frontend -> visitante "Muestra error sin presentar datos falsos" "Interfaz web"
            6: visitante -> sistema.frontend "Reintenta tras restaurar la dependencia"
            7: sistema.frontend -> sistema.apiGateway "Reintenta GET /productos" "HTTPS"
            8: sistema.apiGateway -> sistema.inventory "Consulta catalogo recuperado" "HTTPS/JSON"
            9: sistema.inventory -> sistema.dbInventory "Busca productos publicados" "Acceso a datos"
            10: sistema.dbInventory -> sistema.inventory "Devuelve productos" "Acceso a datos"
            11: sistema.inventory -> sistema.apiGateway "Responde listado" "HTTPS/JSON"
            12: sistema.apiGateway -> sistema.frontend "Devuelve listado" "HTTPS"
            13: sistema.frontend -> visitante "Muestra productos recuperados" "Interfaz web"
            autoLayout lr
        }

        dynamic sistema "D_F02_Exito" "VS02: cambio de estado con validacion de identidad, dependencias, persistencia y respuesta." {
            title "F02 - Registro de pedido: exito"
            1: cliente -> sistema.frontend "Confirma pedido ficticio"
            2: sistema.frontend -> sistema.apiGateway "POST /pedidos; clave de idempotencia" "HTTPS"
            3: sistema.apiGateway -> sistema.authService "Verifica identidad de sesion" "HTTPS/JSON"
            4: sistema.authService -> sistema.apiGateway "Confirma identidad valida" "HTTPS/JSON"
            5: sistema.apiGateway -> sistema.orders "Solicita registrar pedido" "HTTPS/JSON"
            6: sistema.orders -> sistema.inventory "Verifica o reserva stock segun contrato" "HTTPS/JSON"
            7: sistema.inventory -> sistema.orders "Comunica resultado de stock" "HTTPS/JSON"
            8: sistema.orders -> sistema.payments "Procesa pago (simulado en el MVP)" "HTTPS/JSON"
            9: sistema.payments -> sistema.orders "Comunica resultado de pago" "HTTPS/JSON"
            10: sistema.orders -> sistema.dbOrders "Persiste pedido, estado y clave" "Acceso a datos"
            11: sistema.dbOrders -> sistema.orders "Confirma escritura verificada" "Acceso a datos"
            12: sistema.orders -> sistema.apiGateway "Devuelve identificador y estado" "HTTPS/JSON"
            13: sistema.apiGateway -> sistema.frontend "Responde operacion" "HTTPS"
            14: sistema.frontend -> cliente "Muestra resultado verificable" "Interfaz web"
            autoLayout lr
        }

        dynamic sistema "D_F02_Reintento" "VS02: segunda ejecucion con la misma clave; devuelve el resultado existente." {
            title "F02 - Reintento de pedido: sin duplicacion"
            1: cliente -> sistema.frontend "Reintenta el mismo pedido tras respuesta incierta"
            2: sistema.frontend -> sistema.apiGateway "POST /pedidos con la misma clave" "HTTPS"
            3: sistema.apiGateway -> sistema.orders "Remite solicitud repetida" "HTTPS/JSON"
            4: sistema.orders -> sistema.dbOrders "Consulta clave y resultado previo" "Acceso a datos"
            5: sistema.dbOrders -> sistema.orders "Devuelve pedido ya registrado" "Acceso a datos"
            6: sistema.orders -> sistema.apiGateway "Reutiliza resultado: no crea segundo pedido" "HTTPS/JSON"
            7: sistema.apiGateway -> sistema.frontend "Devuelve identificador previo" "HTTPS"
            8: sistema.frontend -> cliente "Muestra pedido existente" "Interfaz web"
            autoLayout lr
        }

        dynamic sistema.orders "D_F02_Idempotencia_C3" "VS02: detalle de una solicitud repetida al interior del servicio orders." {
            title "F02 - Idempotencia: componentes internos"
            1: sistema.apiGateway -> sistema.orders.ordersApi "Entrega POST repetido y clave" "HTTPS/JSON"
            2: sistema.orders.ordersApi -> sistema.orders.accessPolicy "Verifica rol y permisos"
            3: sistema.orders.accessPolicy -> sistema.orders.idempotency "Permite escritura autorizada"
            4: sistema.orders.idempotency -> sistema.orders.ordersRepo "Busca clave y huella de operacion"
            5: sistema.orders.ordersRepo -> sistema.dbOrders "Consulta operacion ya persistida" "Acceso a datos"
            6: sistema.orders.ordersRepo -> sistema.orders.idempotency "Entrega resultado existente"
            7: sistema.orders.idempotency -> sistema.orders.ordersApi "Retorna resultado sin ejecutar el workflow"
            8: sistema.orders.ordersApi -> sistema.apiGateway "Devuelve mismo pedido, sin duplicar" "HTTPS/JSON"
            autoLayout lr
        }

        dynamic sistema "D_F03_Propio" "VS03: lectura autorizada con identidad vigente y comprobacion de datos." {
            title "F03 - Consulta protegida: pedido propio"
            1: cliente -> sistema.frontend "Abre un pedido propio"
            2: sistema.frontend -> sistema.apiGateway "GET /pedidos/id" "HTTPS"
            3: sistema.apiGateway -> sistema.authService "Comprueba sesion" "HTTPS/JSON"
            4: sistema.authService -> sistema.apiGateway "Sesion valida" "HTTPS/JSON"
            5: sistema.apiGateway -> sistema.orders "Solicita pedido con contexto de usuario" "HTTPS/JSON"
            6: sistema.orders -> sistema.dbOrders "Consulta pedido filtrado por titular" "Acceso a datos"
            7: sistema.dbOrders -> sistema.orders "Devuelve pedido del titular" "Acceso a datos"
            8: sistema.orders -> sistema.apiGateway "Responde datos autorizados" "HTTPS/JSON"
            9: sistema.apiGateway -> sistema.frontend "Devuelve pedido" "HTTPS"
            10: sistema.frontend -> cliente "Muestra identificador y estado" "Interfaz web"
            autoLayout lr
        }

        dynamic sistema "D_F03_Ajeno" "VS03: prueba negativa de autorizacion por pertenencia del recurso." {
            title "F03 - Consulta protegida: recurso ajeno"
            1: cliente -> sistema.frontend "Intenta abrir pedido de otro cliente"
            2: sistema.frontend -> sistema.apiGateway "GET /pedidos/idAjeno" "HTTPS"
            3: sistema.apiGateway -> sistema.authService "Comprueba sesion" "HTTPS/JSON"
            4: sistema.authService -> sistema.apiGateway "Sesion valida (no implica acceso al pedido)" "HTTPS/JSON"
            5: sistema.apiGateway -> sistema.orders "Consulta recurso usando identidad" "HTTPS/JSON"
            6: sistema.orders -> sistema.dbOrders "Consulta con filtro por titular" "Acceso a datos"
            7: sistema.dbOrders -> sistema.orders "No encuentra recurso autorizado" "Acceso a datos"
            8: sistema.orders -> sistema.apiGateway "Rechaza o no revela recurso ajeno" "HTTPS/JSON"
            9: sistema.apiGateway -> sistema.frontend "Entrega error conforme al contrato" "HTTPS"
            10: sistema.frontend -> cliente "Muestra rechazo sin datos ajenos" "Interfaz web"
            autoLayout lr
        }

        dynamic sistema "D_F03_Expirada" "VS03: el gateway rechaza la solicitud antes de acceder al servicio protegido." {
            title "F03 - Sesion expirada: rechazo temprano"
            1: cliente -> sistema.frontend "Intenta consultar pedido con sesion expirada"
            2: sistema.frontend -> sistema.apiGateway "GET /pedidos/id con sesion expirada" "HTTPS"
            3: sistema.apiGateway -> sistema.authService "Verifica sesion" "HTTPS/JSON"
            4: sistema.authService -> sistema.apiGateway "Identidad no valida: sesion expirada" "HTTPS/JSON"
            5: sistema.apiGateway -> sistema.frontend "Responde rechazo de autenticacion" "HTTPS"
            6: sistema.frontend -> cliente "Solicita nueva autenticacion sin mostrar pedido" "Interfaz web"
            autoLayout lr
        }

        dynamic sistema "D_F04_GraphQL_Exito" "VS04: la pantalla presenta informacion combinada de pedidos y productos." {
            title "F04 - GraphQL: agregacion exitosa"
            1: cliente -> sistema.frontend "Abre vista combinada de pedidos y productos"
            2: sistema.frontend -> sistema.apiGateway "POST /graphql con consulta permitida" "HTTPS"
            3: sistema.apiGateway -> sistema.graphqlGateway "Entrega consulta y contexto de acceso" "HTTPS/GraphQL"
            4: sistema.graphqlGateway -> sistema.inventory "Consulta productos y disponibilidad" "HTTPS/JSON"
            4: sistema.graphqlGateway -> sistema.orders "Consulta pedidos autorizados" "HTTPS/JSON"
            5: sistema.inventory -> sistema.graphqlGateway "Devuelve datos de catalogo" "HTTPS/JSON"
            5: sistema.orders -> sistema.graphqlGateway "Devuelve pedidos permitidos" "HTTPS/JSON"
            6: sistema.graphqlGateway -> sistema.apiGateway "Compone respuesta agregada" "HTTPS/GraphQL"
            7: sistema.apiGateway -> sistema.frontend "Entrega resultado autorizado" "HTTPS"
            8: sistema.frontend -> cliente "Muestra datos agregados desde dos servicios" "Interfaz web"
            autoLayout lr
        }

        dynamic sistema "D_F04_GraphQL_Parcial" "VS04: no se presenta una respuesta parcial como informacion completa." {
            title "F04 - GraphQL: dependencia fallida"
            1: cliente -> sistema.frontend "Consulta vista agregada"
            2: sistema.frontend -> sistema.apiGateway "POST /graphql" "HTTPS"
            3: sistema.apiGateway -> sistema.graphqlGateway "Remite consulta permitida" "HTTPS/GraphQL"
            4: sistema.graphqlGateway -> sistema.inventory "Consulta catalogo" "HTTPS/JSON"
            4: sistema.graphqlGateway -> sistema.orders "Consulta pedidos (se induce fallo)" "HTTPS/JSON"
            5: sistema.inventory -> sistema.graphqlGateway "Devuelve catalogo" "HTTPS/JSON"
            5: sistema.orders -> sistema.graphqlGateway "Devuelve error controlado" "HTTPS/JSON"
            6: sistema.graphqlGateway -> sistema.apiGateway "Entrega error o respuesta parcial identificada" "HTTPS/GraphQL"
            7: sistema.apiGateway -> sistema.frontend "Transmite estado de error" "HTTPS"
            8: sistema.frontend -> cliente "Informa resultado incompleto o falla" "Interfaz web"
            autoLayout lr
        }

        dynamic sistema.graphqlGateway "D_F04_GraphQL_Limite_C3" "VS04: rechazo antes de ejecutar resolvers o consultar servicios privados." {
            title "F04 - GraphQL: consulta excede limite"
            1: sistema.apiGateway -> sistema.graphqlGateway.graphqlEndpoint "Envia consulta que supera el limite" "HTTPS/GraphQL"
            2: sistema.graphqlGateway.graphqlEndpoint -> sistema.graphqlGateway.queryValidator "Calcula limite configurado"
            3: sistema.graphqlGateway.queryValidator -> sistema.graphqlGateway.graphqlEndpoint "Rechaza consulta excesiva"
            4: sistema.graphqlGateway.graphqlEndpoint -> sistema.apiGateway "Devuelve error sin llamar a resolvers" "HTTPS/GraphQL"
            autoLayout lr
        }

        styles {
            element "Software System" {
                shape roundedbox
                background #0C527A
                color #FFFFFF
            }
            element "SistemaEvaluado" {
                background #173B5D
            }
            element "Person" {
                shape person
                background #56718A
                color #FFFFFF
            }
            element "Container" {
                shape roundedbox
                background #E3ECF5
                color #173B5D
            }
            element "Frontend" {
                shape webbrowser
                background #CDE5F7
                color #153E5B
            }
            element "Gateway" {
                background #2B6289
                color #FFFFFF
            }
            element "Seguridad" {
                background #3F6171
                color #FFFFFF
            }
            element "Privado" {
                background #D5E8EF
                color #173B5D
            }
            element "BaseDatos" {
                shape cylinder
                background #E5EAF0
                color #243F56
            }
            element "Component" {
                shape roundedbox
                background #EDF3F7
                color #173B5D
            }
            element "EntradaC3" {
                background #D3E9F7
                color #153F62
            }
            element "ControlC3" {
                background #DBE4EC
                color #213F56
            }
            element "AplicacionC3" {
                background #D7E9DE
                color #20533E
            }
            element "IntegracionC3" {
                background #E9E2F2
                color #4A3666
            }
            element "PersistenciaC3" {
                background #E9EBEE
                color #334454
            }
            element "ErrorC3" {
                background #F2E6DB
                color #70462C
            }
            relationship "Relationship" {
                color #60758A
                thickness 2
            }
        }
    }
}
