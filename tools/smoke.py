#!/usr/bin/env python3
"""Humo (cap. 16): levanta el servidor real en un puerto efimero y verifica el flujo F01-F04 por HTTP/TCP
en localhost con datos temporales. Sale con codigo != 0 si algo falla."""
import json, sys, tempfile, threading, urllib.request, urllib.error
from pathlib import Path
from wsgiref.simple_server import make_server
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'src'))
from ecommerce.server import crear, wsgi, Silencioso

app = crear(tempfile.mkdtemp())
srv = make_server('127.0.0.1', 0, wsgi(app), handler_class=Silencioso)
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f'http://127.0.0.1:{srv.server_port}'
tok = app.auth.emitir_sesion('cliente_a', 'cliente')
fallos = []


def llamar(m, p, h=None, b=None):
    req = urllib.request.Request(base + p, data=b.encode() if b else None, headers=h or {}, method=m)
    try:
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read())


def chk(nombre, cond):
    print(('OK   ' if cond else 'FALLO'), nombre)
    if not cond: fallos.append(nombre)


A = {'Authorization': 'Bearer ' + tok}
s, b = llamar('GET', '/productos'); chk('F01 GET /productos 200', s == 200 and len(b['productos']) == 3)
s, p = llamar('POST', '/pedidos', {**A, 'Idempotency-Key': 'smoke-0001'}, json.dumps({'items': [{'productoId': 'prod_001', 'cantidad': 1}], 'metodoPago': 'simulado'}))
chk('F02 POST /pedidos 201', s == 201 and p['estado'] == 'confirmado')
s, g = llamar('GET', '/pedidos/' + p['id'], A); chk('F03 GET /pedidos/{id} 200', s == 200 and g == p)
s, _ = llamar('GET', '/pedidos/' + p['id']); chk('F03 sin sesion 401', s == 401)
s, q = llamar('POST', '/graphql', {**A, 'Content-Type': 'application/json'}, json.dumps({'query': '{ misPedidos { id } }'}))
chk('F04 POST /graphql 200', s == 200 and q['data']['misPedidos'][0]['id'] == p['id'])
srv.shutdown()
print('SMOKE', 'OK' if not fallos else f'{len(fallos)} FALLO(S)')
sys.exit(1 if fallos else 0)
