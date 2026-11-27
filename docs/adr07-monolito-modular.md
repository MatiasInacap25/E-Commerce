# ADR07 — MVP como monolito modular (provisional, DP-06)

- Estado: **propuesto por IAG; pendiente de aprobación humana**. No proviene de DecidArch.
- Contexto: el C4 (cap. 6) define contenedores separados. Construir 12 servicios de red excede el alcance de una validación del MVP.
- Decisión: un proceso Python; un módulo por BC (`src/ecommerce/`); una base SQLite por subsistema (`auth.db`, `inventario.db`, `pedidos.db`), preservando ADR02 a nivel lógico.
- Consecuencias: las fronteras se prueban por interfaz de módulo, **no** por red. No se evidencian latencia, fallas de red ni aislamiento de procesos. Un contenedor C2 ≠ un proceso en el MVP.
- Conciliación C4 ↔ código: ver tabla en `docs/cap15-incrementos-regresion.md`.
