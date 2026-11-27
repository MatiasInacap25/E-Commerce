"""Pruebas P01..P10 (CA11-01..10). Ejecutan el MVP real en proceso (sin red) con SQLite temporal.
Pago e identidad son dobles/semillas declarados; no prueban integracion con terceros."""
import json
from pathlib import Path
import jsonschema, yaml
from conftest import hdr, cuerpo, ROOT

SCH = {p.stem.replace('.schema', ''): json.loads(p.read_text(encoding='utf-8')) for p in (ROOT / 'contracts/schemas').glob('*.json')}
STORE = jsonschema.RefResolver if False else None


def valida(nombre, data):
    from referencing import Registry, Resource
    reg = Registry().with_resources([(s['$id'].rsplit('/', 1)[-1], Resource.from_contents(s)) for s in SCH.values()])
    jsonschema.Draft202012Validator(SCH[nombre], registry=reg).validate(data)


def problema(r, status):
    st, h, b = r
    assert st == status and h['Content-Type'] == 'application/problem+json'
    valida('problem', b)
    assert 'Traceback' not in json.dumps(b) and 'sqlite' not in json.dumps(b).lower()
    return b


# ---- VS01
def test_P01_catalogo_coincide_con_almacen(app):
    st, _, b = app.handle('GET', '/productos')
    assert st == 200
    valida('lista_productos', b)
    assert b['productos'] == app.inventory.listar() and len(b['productos']) == 3


def test_P02_inventario_caido_y_recuperacion(app):
    app.inventory.available = False
    b = problema(app.handle('GET', '/productos'), 503)
    assert 'productos' not in b
    app.inventory.available = True
    assert app.handle('GET', '/productos')[0] == 200


# ---- VS02
def test_P03_pedido_confirmado_persistido_y_stock(app, tok):
    st, _, b = app.handle('POST', '/pedidos', hdr(tok['cliente_a'], 'clave-0001'), cuerpo('prod_001', 2))
    assert st == 201
    valida('pedido', b)
    assert b['estado'] == 'confirmado'
    guardado, titular = app.store.obtener(b['id'])
    assert titular == 'cliente_a' and guardado == b
    assert app.inventory.stock('prod_001') == 18


def test_P04_invalidos_sin_stock_o_pago_rechazado_no_confirman(app, tok):
    h = hdr(tok['cliente_a'], 'clave-0002')
    problema(app.handle('POST', '/pedidos', h, '{"items": []}'), 400)
    problema(app.handle('POST', '/pedidos', h, json.dumps({'items': [{'productoId': 'prod_001', 'cantidad': 1}], 'metodoPago': 'simulado', 'titular': 'x'})), 400)
    problema(app.handle('POST', '/pedidos', hdr(tok['cliente_a']), cuerpo()), 400)  # sin Idempotency-Key
    problema(app.handle('POST', '/pedidos', h, cuerpo('prod_002', 6)), 409)           # stock 5
    problema(app.handle('POST', '/pedidos', h, cuerpo('prod_caro', 1)), 422)          # 600000 > limite
    assert app.store.contar() == 0
    assert app.inventory.stock('prod_002') == 5 and app.inventory.stock('prod_caro') == 3  # compensacion DP-03


def test_P05_idempotencia(app, tok):
    h = hdr(tok['cliente_a'], 'clave-0003')
    s1, _, b1 = app.handle('POST', '/pedidos', h, cuerpo('prod_001', 3))
    s2, _, b2 = app.handle('POST', '/pedidos', h, cuerpo('prod_001', 3))
    assert (s1, s2) == (201, 200) and b1['id'] == b2['id']
    assert app.store.contar() == 1 and app.inventory.stock('prod_001') == 17
    problema(app.handle('POST', '/pedidos', h, cuerpo('prod_001', 4)), 422)
    assert app.store.contar() == 1 and app.inventory.stock('prod_001') == 17


def test_P05b_fallo_de_persistencia_libera_stock(app, tok):
    orig = app.store.guardar
    def roto(*a, **k): raise RuntimeError('boom')
    app.store.guardar = roto
    st = app.handle('POST', '/pedidos', hdr(tok['cliente_a'], 'clave-0004'), cuerpo('prod_001', 2))[0]
    assert st == 503 and app.inventory.stock('prod_001') == 20
    app.store.guardar = orig


# ---- VS03
def _crear(app, tok, quien='cliente_a', clave='clave-0005'):
    return app.handle('POST', '/pedidos', hdr(tok[quien], clave), cuerpo())[2]


def test_P06_pedido_propio(app, tok):
    p = _crear(app, tok)
    st, _, b = app.handle('GET', f"/pedidos/{p['id']}", hdr(tok['cliente_a']))
    assert st == 200 and b == app.store.obtener(p['id'])[0]
    valida('pedido', b)


def test_P07_pedido_ajeno_indistinguible_de_inexistente(app, tok):
    p = _crear(app, tok)
    ajeno = problema(app.handle('GET', f"/pedidos/{p['id']}", hdr(tok['cliente_b'])), 404)
    inexistente = problema(app.handle('GET', '/pedidos/ped_inexistente01', hdr(tok['cliente_b'])), 404)
    assert ajeno == inexistente and 'cliente_a' not in json.dumps(ajeno)


def test_P08_sesion_ausente_expirada_o_rol_insuficiente(app, tok, reloj):
    p = _crear(app, tok)
    antes = app.llamadas_pedidos
    problema(app.handle('GET', f"/pedidos/{p['id']}", {}), 401)
    problema(app.handle('GET', f"/pedidos/{p['id']}", hdr('token-falso')), 401)
    problema(app.handle('GET', f"/pedidos/{p['id']}", hdr(tok['operador_1'])), 403)
    reloj.t += 10_000
    problema(app.handle('GET', f"/pedidos/{p['id']}", hdr(tok['cliente_a'])), 401)
    assert app.llamadas_pedidos == antes  # el servicio de pedidos no fue invocado
    # el token no se guarda en claro
    import sqlite3
    con = sqlite3.connect(str(Path(app.auth.path)))
    assert tok['cliente_a'] not in json.dumps(con.execute('SELECT * FROM sesiones').fetchall())


# ---- VS04
def gql(app, token, q):
    return app.handle('POST', '/graphql', hdr(token), json.dumps({'query': q}))


def test_P09_agregacion_solo_pedidos_propios(app, tok):
    pa = _crear(app, tok, 'cliente_a', 'clave-0006')
    _crear(app, tok, 'cliente_b', 'clave-0007')
    st, _, b = gql(app, tok['cliente_a'], '{ productos { id nombre precio disponibilidad } misPedidos { id estado items { productoId cantidad } } }')
    assert st == 200
    valida('graphql_response', b)
    assert [x['id'] for x in b['data']['misPedidos']] == [pa['id']]
    assert len(b['data']['productos']) == 3 and 'errors' not in b


def test_P10_fallo_parcial_y_limite_de_profundidad(app, tok):
    app.store.available = False
    st, _, b = gql(app, tok['cliente_a'], '{ productos { id } misPedidos { id } }')
    assert st == 200 and b['data']['misPedidos'] is None and len(b['data']['productos']) == 3
    assert b['errors'][0]['path'] == ['misPedidos'] and 'pedidos' not in b['errors'][0]['message'].lower()
    valida('graphql_response', b)
    app.store.available = True
    profunda = '{ misPedidos { items { productoId } } }'  # profundidad 3: permitida
    assert gql(app, tok['cliente_a'], profunda)[0] == 200
    app.max_depth = 2
    st, _, b = gql(app, tok['cliente_a'], profunda)
    assert st == 400 and 'profundidad' in b['errors'][0]['message']
    assert gql(app, tok['cliente_a'], '{ nada }')[0] == 400
    assert app.handle('POST', '/graphql', {}, '{"query":"{productos{id}}"}')[0] == 401
