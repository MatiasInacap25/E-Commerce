# Política de trabajo del agente IAG (cap. 12)

- Rutas editables: `src/`, `tests/`, y el `manifest.yaml` del paquete en curso (solo campos de estado).
- Prohibido sin aprobación humana: `contracts/`, `architecture/`, ADR en `docs/`, `politica_acceso.yaml`.
- Sin secretos: no hay credenciales reales; `.env` está ignorado; solo `.env.example`.
- Sin red de producción: pago e identidad son dobles locales declarados.
- Toda ejecución relevante se registra en `docs/evidencia/registro_ejecuciones.csv` con comando, fecha y resultado reales.
- El agente no aprueba sus propios cambios: la aprobación es de Matias.
