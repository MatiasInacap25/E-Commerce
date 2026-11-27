import json, sys
from pathlib import Path
import pytest
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src'))
from ecommerce.gateway import App  # noqa: E402

SEMILLA = json.loads((ROOT / 'fixtures' / 'semilla.json').read_text(encoding='utf-8'))


class Reloj:
    def __init__(self): self.t = 1000.0
    def __call__(self): return self.t


@pytest.fixture
def reloj(): return Reloj()


@pytest.fixture
def app(tmp_path, reloj):
    a = App(str(tmp_path), clock=reloj)
    a.inventory.sembrar(SEMILLA['productos'])
    return a


@pytest.fixture
def tok(app):
    return {u['id']: app.auth.emitir_sesion(u['id'], u['rol']) for u in SEMILLA['usuarios']}


def hdr(token, key=None):
    h = {'Authorization': f'Bearer {token}'}
    if key: h['Idempotency-Key'] = key
    return h


def cuerpo(pid='prod_001', n=2):
    return json.dumps({'items': [{'productoId': pid, 'cantidad': n}], 'metodoPago': 'simulado'})
