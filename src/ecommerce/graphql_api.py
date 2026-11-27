"""BC09 Agregacion GraphQL (solo lectura). Limite de profundidad DP-04. Fallo parcial identificado (CH-02)."""
from pathlib import Path
from graphql import build_schema, execute, parse, validate, GraphQLError
from graphql.language import FieldNode, FragmentSpreadNode, InlineFragmentNode

SDL = (Path(__file__).resolve().parents[2] / 'contracts' / 'graphql' / 'schema.graphql').read_text(encoding='utf-8')
SCHEMA = build_schema(SDL)


def profundidad(node, fragments, depth=0):
    sel = getattr(node, 'selection_set', None)
    if not sel:
        return depth
    best = depth
    for s in sel.selections:
        if isinstance(s, FieldNode):
            best = max(best, profundidad(s, fragments, depth + 1))
        elif isinstance(s, InlineFragmentNode):
            best = max(best, profundidad(s, fragments, depth))
        elif isinstance(s, FragmentSpreadNode):
            best = max(best, profundidad(fragments[s.name.value], fragments, depth))
    return best


def ejecutar(query, inventory, orders, titular, max_depth=4, variables=None):
    """Devuelve (status_http, cuerpo). 400 si la consulta es invalida o excede la profundidad."""
    try:
        doc = parse(query)
    except GraphQLError:
        return 400, {'errors': [{'message': 'Consulta invalida.'}]}
    if validate(SCHEMA, doc):
        return 400, {'errors': [{'message': 'Consulta invalida.'}]}
    frags = {d.name.value: d for d in doc.definitions if d.kind == 'fragment_definition'}
    ops = [d for d in doc.definitions if d.kind == 'operation_definition']
    if any(profundidad(o, frags) > max_depth for o in ops):
        return 400, {'errors': [{'message': 'Consulta excede el limite de profundidad.'}]}
    root = {'productos': lambda info: inventory.listar(),
            'misPedidos': lambda info: [_gql(p) for p in orders.listar_propios(titular)]}
    res = execute(SCHEMA, doc, root_value=root, variable_values=variables)
    out = {}
    if res.data is not None:
        out['data'] = res.data
    if res.errors:  # mensaje controlado: no se filtra el texto interno
        out['errors'] = [{'message': 'Fallo al resolver un campo.', 'path': list(e.path or [])} for e in res.errors]
    return 200, out


def _gql(p):
    return {**p, 'estado': p['estado'].upper()}
