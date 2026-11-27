#!/usr/bin/env python3
"""Ejecuta las verificaciones y registra RUNs reales (cap. 14-17). No inventa resultados:
guarda comando, commit, fecha, version de Python y el codigo de salida/resumen de cada ejecucion.
Uso: python tools/registrar_ejecucion.py <etiqueta>   (ej. cap14)"""
import csv, platform, re, subprocess, sys, xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EV = ROOT / 'docs' / 'evidencia'
EV.mkdir(parents=True, exist_ok=True)
REG, MAT = EV / 'registro_ejecuciones.csv', EV / 'matriz_pruebas.csv'
CHECKS = [('lint_dsl', 'python tools/lint_dsl.py architecture/workspace.dsl'),
          ('trazabilidad', 'python tools/check_traceability.py'),
          ('paquetes', 'python tools/check_packages.py'),
          ('smoke_http', 'python tools/smoke.py'),
          ('pytest', 'python -m pytest -q --junitxml=/tmp/junit.xml')]
P_MAP = {f'P{n:02d}': f'test_P{n:02d}' for n in range(1, 11)}


def sh(cmd):
    r = subprocess.run(cmd, shell=True, cwd=ROOT, capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip().splitlines()


def main():
    etiqueta = sys.argv[1] if len(sys.argv) > 1 else 'manual'
    commit = sh('git rev-parse --short HEAD')[1][0]
    sucio = 'si' if sh('git status --porcelain')[1] else 'no'
    nuevo = not REG.exists()
    n = 1 if nuevo else sum(1 for _ in open(REG, encoding='utf-8'))
    with open(REG, 'a', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        if nuevo:
            w.writerow(['run', 'etiqueta', 'fecha_utc', 'commit', 'arbol_con_cambios', 'python', 'verificacion', 'comando', 'codigo_salida', 'resumen'])
        for nombre, cmd in CHECKS:
            rc, out = sh(cmd)
            w.writerow([f'RUN{n:03d}', etiqueta, datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), commit, sucio,
                        platform.python_version(), nombre, cmd, rc, out[-1] if out else ''])
            n += 1
            print(nombre, 'rc=', rc, '|', out[-1] if out else '')
    # matriz P -> prueba -> resultado (de junit real)
    res = {}
    for tc in ET.parse('/tmp/junit.xml').getroot().iter('testcase'):
        m = re.match(r'test_(P\d\d)', tc.get('name'))
        if m:
            ok = tc.find('failure') is None and tc.find('error') is None
            res[m.group(1)] = res.get(m.group(1), True) and ok
    with open(MAT, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['p', 'estado', 'ultimo_commit', 'alcance'])
        for p in sorted(P_MAP):
            w.writerow([p, {True: 'aprobada', False: 'fallida'}.get(res.get(p), 'sin_resultado'), commit,
                        'proceso unico, SQLite temporal, pago e identidad = dobles/semilla'])


main()
