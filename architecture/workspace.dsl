workspace "ECOM" "Plataforma Comercial - MVP" {

    !identifiers hierarchical

    model {
        // Cap. 4: estructura minima. Los actores y relaciones llegan en el cap. 5.
        sistema = softwareSystem "Plataforma Comercial" "Sistema que integra consulta de inventario, pedidos, pagos e identidad." {
            tags "SistemaEvaluado"
            properties {
                "trazabilidad" "VS01-VS04; ADR01-ADR06"
            }
        }
    }

    views {
        systemContext sistema "C1_Contexto" "Vista preliminar: solo el sistema de interes." {
            title "C1 - Contexto (preliminar)"
            include *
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
        }
    }
}
