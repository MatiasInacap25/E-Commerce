"""Ensamblaje (cap. 16): servidor HTTP local (wsgiref) sobre App.handle. Solo para desarrollo y validacion local."""
import json, os, sys
from pathlib import Path
from wsgiref.simple_server import WSGIRequestHandler, make_server
from .gateway import App

REASON = {200: 'OK', 201: 'Created', 400: 'Bad Request', 401: 'Unauthorized', 403: 'Forbidden',
          404: 'Not Found', 409: 'Conflict', 422: 'Unprocessable Entity', 503: 'Service Unavailable'}


def wsgi(app):
    def _app(environ, start):
        n = int(environ.get('CONTENT_LENGTH') or 0)
        body = environ['wsgi.input'].read(n) if n else b''
        h = {}
        if environ.get('HTTP_AUTHORIZATION'): h['Authorization'] = environ['HTTP_AUTHORIZATION']
        if environ.get('HTTP_IDEMPOTENCY_KEY'): h['Idempotency-Key'] = environ['HTTP_IDEMPOTENCY_KEY']
        st, hd, data = app.handle(environ['REQUEST_METHOD'], environ['PATH_INFO'], h, body)
        out = json.dumps(data).encode()
        start(f'{st} {REASON.get(st, "")}', [('Content-Type', hd['Content-Type']), ('Content-Length', str(len(out)))])
        return [out]
    return _app


class Silencioso(WSGIRequestHandler):
    def log_message(self, *a): pass


def crear(data_dir=None, sembrar=True):
    app = App(data_dir)
    if sembrar and not app.inventory.listar():
        sem = json.loads((Path(__file__).resolve().parents[2] / 'fixtures' / 'semilla.json').read_text(encoding='utf-8'))
        app.inventory.sembrar(sem['productos'])
    return app


if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8000))
    app = crear()
    print(f'Escuchando en http://127.0.0.1:{port} (desarrollo; sin login: ver tools/emitir_sesion.py)', file=sys.stderr)
    make_server('127.0.0.1', port, wsgi(app), handler_class=Silencioso).serve_forever()
