"""Pruebas de contrato del capitulo 10 (diseño, sin backend).

Verifican que los artefactos de contrato son coherentes entre si:
esquemas validos, ejemplos aceptados/rechazados segun lo declarado, OpenAPI bien
formado con referencias resolubles, errores sin datos sensibles, politica de
acceso alineada con las operaciones y esquema GraphQL parseable.

NO prueban un backend: no hay implementacion. Las pruebas P01-P10 del plan de
aceptacion siguen "no ejecutadas".
"""
import json
import re
from pathlib import Path

import pytest
import yaml
from jsonschema import Draft202012Validator
from referencing import Registry, Resource
from referencing.jsonschema import DRAFT202012

ROOT = Path(__file__).resolve().parent.parent
CONTRACTS = ROOT / 'contracts'
SCHEMAS = CONTRACTS / 'schemas'
EXAMPLES = CONTRACTS / 'examples'

SCHEMA_DOCS = {p.stem.replace('.schema', ''): json.loads(p.read_text(encoding='utf-8'))
               for p in SCHEMAS.glob('*.schema.json')}
REGISTRY = Registry().with_resources(
    (doc['$id'], Resource.from_contents(doc, default_specification=DRAFT202012))
    for doc in SCHEMA_DOCS.values()
)
OPENAPI = yaml.safe_load((CONTRACTS / 'ecommerce.openapi.yaml').read_text(encoding='utf-8'))
INDEX = yaml.safe_load((EXAMPLES / 'index.yaml').read_text(encoding='utf-8'))['ejemplos']
EXPECTED_OPS = {'listarProductos', 'registrarPedido', 'obtenerPedido', 'consultaAgregada'}
SENSITIVE = re.compile(r'password|passwd|token|secret|sql|stack|trace|tarjeta|card', re.I)


def validator(name):
    return Draft202012Validator(SCHEMA_DOCS[name], registry=REGISTRY)


@pytest.mark.parametrize('name', sorted(SCHEMA_DOCS))
def test_esquemas_son_json_schema_2020_12_validos(name):
    Draft202012Validator.check_schema(SCHEMA_DOCS[name])


@pytest.mark.parametrize('ej', INDEX, ids=lambda e: f"{e['archivo']}::{e['esquema']}::{e['esperado']}")
def test_ejemplos_segun_lo_declarado(ej):
    data = json.loads((EXAMPLES / ej['archivo']).read_text(encoding='utf-8'))
    errors = list(validator(ej['esquema']).iter_errors(data))
    if ej['esperado'] == 'valido':
        assert not errors, [e.message for e in errors]
    else:
        assert errors, f"{ej['archivo']} deberia ser rechazado por {ej['esquema']}"


def test_todos_los_ejemplos_estan_indexados():
    indexados = {e['archivo'] for e in INDEX}
    en_disco = {p.name for p in EXAMPLES.glob('*.json')}
    assert en_disco == indexados


def test_ejemplos_apuntan_a_operaciones_existentes():
    assert {e['op'] for e in INDEX} <= EXPECTED_OPS


def test_openapi_version_y_operaciones():
    assert OPENAPI['openapi'].startswith('3.1')
    ops = {op['operationId'] for item in OPENAPI['paths'].values() for op in item.values()}
    assert ops == EXPECTED_OPS


def _walk_refs(node):
    if isinstance(node, dict):
        for k, v in node.items():
            if k == '$ref':
                yield v
            else:
                yield from _walk_refs(v)
    elif isinstance(node, list):
        for v in node:
            yield from _walk_refs(v)


def test_referencias_openapi_se_resuelven():
    for ref in set(_walk_refs(OPENAPI)):
        if ref.startswith('#/'):
            node = OPENAPI
            for part in ref[2:].split('/'):
                assert part in node, f'$ref local roto: {ref}'
                node = node[part]
        else:
            target = (CONTRACTS / ref).resolve()
            assert target.exists(), f'$ref a archivo inexistente: {ref}'
            assert target.parent == SCHEMAS.resolve()


def test_errores_usan_problem_json_sin_datos_sensibles():
    problem_props = set(SCHEMA_DOCS['problem']['properties'])
    assert not any(SENSITIVE.search(p) for p in problem_props)
    assert SCHEMA_DOCS['problem']['additionalProperties'] is False
    for path, item in OPENAPI['paths'].items():
        for method, op in item.items():
            for status, resp in op['responses'].items():
                if status.startswith('4') or status.startswith('5'):
                    resp = resp
                    if '$ref' in resp:
                        resp = OPENAPI['components']['responses'][resp['$ref'].split('/')[-1]]
                    if path == '/graphql' and status == '400':
                        continue  # GraphQL informa errores en su propio formato
                    assert 'application/problem+json' in resp['content'], f'{method} {path} {status}'


def test_ningun_esquema_expone_campos_sensibles():
    for name, doc in SCHEMA_DOCS.items():
        if name == 'graphql_request':
            continue
        props = set()

        def collect(n):
            if isinstance(n, dict):
                props.update(n.get('properties', {}).keys())
                for v in n.values():
                    collect(v)
            elif isinstance(n, list):
                for v in n:
                    collect(v)
        collect(doc)
        assert not {p for p in props if SENSITIVE.search(p)}, f'{name}: campos sensibles {props}'


def test_titular_no_proviene_del_cuerpo():
    props = SCHEMA_DOCS['pedido_creacion']['properties']
    assert 'titular' not in props and 'clienteId' not in props
    assert SCHEMA_DOCS['pedido_creacion']['additionalProperties'] is False


def test_operaciones_protegidas_y_publicas():
    paths = OPENAPI['paths']
    assert paths['/productos']['get']['security'] == []
    for p, m in (('/pedidos', 'post'), ('/pedidos/{id}', 'get'), ('/graphql', 'post')):
        assert paths[p][m]['security'], f'{m} {p} debe requerir identidad'


def test_registrar_pedido_exige_clave_de_idempotencia():
    op = OPENAPI['paths']['/pedidos']['post']
    keys = [p for p in op['parameters'] if p['name'] == 'Idempotency-Key']
    assert keys and keys[0]['required'] is True and keys[0]['in'] == 'header'
    assert {'200', '201', '400', '401', '409', '422', '503'} <= set(op['responses'])


def test_pedido_ajeno_e_inexistente_indistinguibles():
    responses = OPENAPI['paths']['/pedidos/{id}']['get']['responses']
    assert '404' in responses
    # DP-02: 403 existe solo por rol insuficiente, nunca por pertenencia del recurso.
    assert 'Rol insuficiente' in responses['403']['description']
    assert 'indistinguible' in responses['404']['description']


def test_seguridad_declarada_como_propuesta():
    desc = OPENAPI['components']['securitySchemes']['bearerAuth']['description']
    assert 'PROPUESTA' in desc and 'no implementada' in desc


def test_politica_de_acceso_alineada_con_openapi():
    pol = yaml.safe_load((CONTRACTS / 'politica_acceso.yaml').read_text(encoding='utf-8'))
    assert {o['operationId'] for o in pol['operaciones']} == EXPECTED_OPS


def test_estados_de_pedido_consistentes():
    est = yaml.safe_load((CONTRACTS / 'estados_pedido.yaml').read_text(encoding='utf-8'))
    ids = {e['id'] for e in est['estados']}
    assert ids == set(SCHEMA_DOCS['pedido']['properties']['estado']['enum'])
    for t in est['transiciones']:
        assert t['desde'] in ids and t['hacia'] in ids
    for e in est['estados']:
        if e.get('terminal'):
            assert all(t['desde'] != e['id'] for t in est['transiciones'])


def test_graphql_schema_es_valido_y_solo_lectura():
    graphql = pytest.importorskip('graphql')
    sdl = (CONTRACTS / 'graphql' / 'schema.graphql').read_text(encoding='utf-8')
    schema = graphql.build_schema(sdl)
    assert set(schema.query_type.fields) == {'productos', 'misPedidos'}
    assert schema.mutation_type is None
