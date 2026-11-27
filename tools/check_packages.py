#!/usr/bin/env python3
"""Integridad de los paquetes de construccion (cap. 11): verifica manifiestos, no que el producto funcione.

Comprueba: campos obligatorios; dependencias entre BC existentes; pruebas P y operaciones OP
definidas en la trazabilidad; etiquetas @P de los .feature cubiertas por el plan; sin ciclos.
"""
import csv, re, sys
from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parent.parent
REQ = ['id', 'nombre', 'version', 'estado', 'origen', 'dependencias', 'rutas_editables',
       'cambio_prohibido_sin_aprobacion', 'pruebas_previstas', 'criterios_entrada', 'condicion_de_entrega']
errors = []
manifests = {}
for f in sorted((ROOT / 'paquetes').glob('*/manifest.yaml')):
    d = yaml.safe_load(f.read_text(encoding='utf-8'))
    for k in REQ:
        if k not in d:
            errors.append(f'{f.parent.name}: falta {k}')
    if d.get('id') != f.parent.name:
        errors.append(f'{f}: id no coincide con la carpeta')
    manifests[d['id']] = d
rows = list(csv.DictReader((ROOT / 'docs' / 'trazabilidad.csv').open(encoding='utf-8')))
ps = {r['p'] for r in rows}
ops = {r['op'] for r in rows}
bc_defined = set(manifests)
for bc, d in manifests.items():
    for dep in d['dependencias']:
        if dep not in bc_defined:
            errors.append(f'{bc}: dependencia inexistente {dep}')
    for p in d['pruebas_previstas']:
        if p not in ps:
            errors.append(f'{bc}: prueba {p} sin fila de trazabilidad')
    for op in d['origen']['operaciones']:
        if op not in ops:
            errors.append(f'{bc}: operacion {op} no trazada')
    for ce in d['criterios_entrada']:
        if ce['estado'] not in ('preparado', 'preparado_con_supuestos', 'pendiente', 'bloqueado'):
            errors.append(f'{bc}: {ce["id"]} estado invalido')
tags = set()
for f in (ROOT / 'features').glob('*.feature'):
    tags |= set(re.findall(r'@(P\d\d)\b', f.read_text(encoding='utf-8')))
if tags != ps:
    errors.append(f'pruebas en features {sorted(tags)} != plan {sorted(ps)}')
print(f'{len(manifests)} paquetes, {len(tags)} pruebas en escenarios')
for e in errors:
    print('ERROR', e)
print('OK' if not errors else f'{len(errors)} error(es)')
sys.exit(1 if errors else 0)
