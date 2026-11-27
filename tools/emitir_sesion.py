#!/usr/bin/env python3
"""Emite una sesion de prueba (DP-01). Uso: python tools/emitir_sesion.py cliente_a cliente"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'src'))
from ecommerce.server import crear
print(crear().auth.emitir_sesion(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'cliente'))
