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
            }
            authService = container "Auth Service" "Autentica usuarios y valida identidad o sesion segun el contrato implementado." "Servicio de identidad" {
                tags "Seguridad"
                properties {
                    "trazabilidad" "ADR03; VS02-VS04"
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
            relationship "Relationship" {
                color #60758A
                thickness 2
            }
        }
    }
}
