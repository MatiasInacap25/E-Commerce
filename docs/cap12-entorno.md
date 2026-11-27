# Capítulo 12 — Entorno de construcción

| Elemento | Valor |
|---|---|
| Lenguaje / versión | Python 3 (ver `python3 --version` en RUN) |
| Dependencias | `requirements.txt` |
| Persistencia | SQLite, un archivo por subsistema en `ECOMMERCE_DATA_DIR` |
| Config | `.env.example` (sin secretos); `.env` ignorado |
| Política del agente | `entorno/politica_agente.md` |
| Verificaciones | `lint_dsl`, `check_traceability`, `check_packages`, `pytest` |
| Repo | rama `main`, un commit por capítulo |

Riesgos: el entorno es el de la sesión en la nube; no se probó en otra máquina (ver cap. 16).
