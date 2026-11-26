#!/usr/bin/env python3
"""Verifica la trazabilidad del repositorio.

1. Las vistas dinamicas citadas en docs/trazabilidad.csv existen en el DSL.
2. Los IDs ADR/SP/CAP/F/CA/P/BC/OP citados en trazabilidad.csv estan definidos
   en los documentos de capitulo.
3. El grafo de dependencias de docs/bc_dependencias.csv no tiene ciclos y
   reporta un orden topologico.
4. Toda prueba definida en el plan de aceptacion (cap. 3) esta trazada.

Uso: python tools/check_traceability.py
"""
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / 'docs'
errors = []


def read(name):
    return (DOCS / name).read_text(encoding='utf-8')


def defined_ids(prefix, text, width=2):
    return set(re.findall(rf'\b{prefix}\d{{{width}}}\b', text))


all_docs = '\n'.join(p.read_text(encoding='utf-8') for p in sorted(DOCS.glob('cap*.md')))
dsl = (ROOT / 'architecture' / 'workspace.dsl').read_text(encoding='utf-8')
views = set(re.findall(r'^\s*(?:dynamic|systemContext|container|component)\s+[\w.]+\s+"([^"]+)"', dsl, re.M))

with (DOCS / 'trazabilidad.csv').open(encoding='utf-8') as fh:
    rows = list(csv.DictReader(fh))

catalogo = {
    'adr': defined_ids('ADR', read('cap01-decisiones-evidencias.md')),
    'sp': defined_ids('SP', read('cap01-decisiones-evidencias.md')),
    'cap': defined_ids('CAP', read('cap02-mvp.md')),
    'ca': defined_ids('CA', read('cap02-mvp.md')),
    'p': defined_ids('P', read('cap03-vertical-slices.md')),
    'vs': defined_ids('VS', read('cap03-vertical-slices.md')),
    'bc': defined_ids('BC', read('cap09-bloques-constructivos.md')),
    'op': defined_ids('OP', read('cap10-contratos.md')) if (DOCS / 'cap10-contratos.md').exists() else None,
}

for r in rows:
    key = f"{r['vs']}/{r['ca']}/{r['p']}"
    for col in ('vs', 'cap', 'ca', 'p'):
        if r[col] not in catalogo[col]:
            errors.append(f'{key}: {col.upper()} {r[col]} no definido en los documentos')
    for col in ('adr', 'sp', 'bc', 'op'):
        for v in filter(None, r[col].split(';')):
            if catalogo[col] is not None and v not in catalogo[col]:
                errors.append(f'{key}: {col.upper()} {v} no definido')
    for v in filter(None, r['vista_dinamica'].split(';')):
        if v not in views:
            errors.append(f'{key}: vista {v} no existe en el DSL')

traced_p = {r['p'] for r in rows}
for p in sorted(catalogo['p']):
    if p not in traced_p:
        errors.append(f'{p}: prueba del plan de aceptacion sin fila en trazabilidad.csv')

# Grafo de dependencias entre BC
deps = {}
with (DOCS / 'bc_dependencias.csv').open(encoding='utf-8') as fh:
    for r in csv.DictReader(fh):
        deps[r['bc']] = [d for d in r['depende_de'].split(';') if d]
for bc, ds in deps.items():
    for d in ds:
        if d not in deps:
            errors.append(f'{bc} depende de {d}, que no existe')
order, temp, perm = [], set(), set()


def visit(n, path):
    if n in perm:
        return
    if n in temp:
        errors.append('ciclo de dependencias: ' + ' -> '.join(path + [n]))
        return
    temp.add(n)
    for d in deps.get(n, []):
        visit(d, path + [n])
    temp.discard(n)
    perm.add(n)
    order.append(n)


for bc in sorted(deps):
    visit(bc, [])

print(f'{len(rows)} filas de trazabilidad, {len(views)} vistas en el DSL, {len(deps)} BC')
print('Orden topologico:', ' -> '.join(order))
for e in errors:
    print('ERROR', e)
print('OK' if not errors else f'{len(errors)} error(es)')
sys.exit(1 if errors else 0)
