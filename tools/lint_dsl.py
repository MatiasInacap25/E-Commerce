#!/usr/bin/env python3
"""Linter estructural para el subconjunto de Structurizr DSL usado en este repo.

Comprueba (no sustituye a Structurizr):
  - identificadores de elementos unicos y jerarquia valida;
  - relaciones entre elementos que existen y sin relacion padre-hijo;
  - claves de vista unicas y ambitos que existen;
  - `include` explicitos que referencian elementos existentes;
  - pasos de vistas dinamicas: cada paso corresponde a una relacion declarada
    src -> dst y respeta el ambito (sistema/contenedor).

Uso: python tools/lint_dsl.py architecture/workspace.dsl
Salida: codigo 0 si no hay errores; advertencias no fallan.
"""
import re
import sys
from collections import Counter
from pathlib import Path

ELEM_RE = re.compile(r'^\s*(\w+)\s*=\s*(person|softwareSystem|container|component)\b')
REL_RE = re.compile(r'^\s*([\w.]+)\s*->\s*([\w.]+)\s+"([^"]*)"')
VIEW_RE = re.compile(r'^\s*(systemContext|container|component|dynamic)\s+([\w.]+)\s+"([^"]+)"')
STEP_RE = re.compile(r'^\s*\d+:\s*([\w.]+)\s*->\s*([\w.]+)\s+"([^"]*)"')
INCLUDE_RE = re.compile(r'^\s*include\s+(.+)$')


def strip_comment(line: str) -> str:
    # El DSL del repo no usa "//" dentro de cadenas.
    idx = line.find('//')
    return line if idx < 0 else line[:idx]


def lint(path: Path):
    errors, warnings = [], []
    kinds = {}          # path -> kind
    rels = set()        # (src, dst)
    rel_list = []
    view_keys = []
    stack = []          # None o identificador de elemento
    section = None      # model | views
    current_view = None  # (kind, scope, key)
    pending_view = []
    steps = []

    for n, raw in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
        line = strip_comment(raw).rstrip()
        if not line.strip():
            continue
        s = line.strip()

        if section is None and s.startswith('model') and s.endswith('{'):
            section = 'model'
            stack.append(None)
            continue
        if section == 'model' and len(stack) == 1 and s.startswith('views') and s.endswith('{'):
            pass  # no ocurre: views esta fuera de model
        if s.startswith('views') and s.endswith('{') and section in ('model', None, 'closed'):
            section = 'views'
            stack = [None]
            continue

        if section == 'model':
            m = ELEM_RE.match(line)
            if m and s.endswith('{'):
                ident, kind = m.group(1), m.group(2)
                full = '.'.join([x for x in stack if x] + [ident])
                if full in kinds:
                    errors.append(f'{n}: identificador duplicado {full}')
                kinds[full] = kind
                stack.append(ident)
                continue
            if m:
                ident, kind = m.group(1), m.group(2)
                full = '.'.join([x for x in stack if x] + [ident])
                if full in kinds:
                    errors.append(f'{n}: identificador duplicado {full}')
                kinds[full] = kind
                continue
            r = REL_RE.match(line)
            if r:
                rel_list.append((n, r.group(1), r.group(2), r.group(3)))
                continue
            if s.endswith('{'):
                stack.append(None)
            elif s == '}':
                if stack:
                    stack.pop()
                if not stack:
                    section = 'closed'

        elif section == 'views':
            v = VIEW_RE.match(line)
            if v and s.endswith('{') and not stack[1:]:
                current_view = (v.group(1), v.group(2), v.group(3), n)
                view_keys.append(v.group(3))
                stack.append('view')
                continue
            if current_view:
                st = STEP_RE.match(line)
                if st and current_view[0] == 'dynamic':
                    steps.append((n, current_view, st.group(1), st.group(2)))
                inc = INCLUDE_RE.match(line)
                if inc:
                    for tok in inc.group(1).split():
                        if tok != '*' and not tok.startswith('"'):
                            pending_view.append((n, tok))
            if s.endswith('{'):
                if not (v and s.endswith('{')):
                    stack.append(None)
            elif s == '}':
                if stack:
                    top = stack.pop()
                    if top == 'view':
                        current_view = None

    # Relaciones
    for n, src, dst, desc in rel_list:
        for ident in (src, dst):
            if ident not in kinds:
                errors.append(f'{n}: relacion referencia elemento inexistente {ident}')
        if src in kinds and dst in kinds:
            if dst.startswith(src + '.') or src.startswith(dst + '.'):
                errors.append(f'{n}: relacion padre-hijo no permitida {src} -> {dst}')
            if (src, dst, desc) in {(a, b, d) for _, a, b, d in rel_list[: rel_list.index((n, src, dst, desc))]}:
                warnings.append(f'{n}: relacion repetida {src} -> {dst} "{desc}"')
        rels.add((src, dst))

    # Vistas
    dup = [k for k, c in Counter(view_keys).items() if c > 1]
    for k in dup:
        errors.append(f'clave de vista duplicada: {k}')
    for n, tok in pending_view:
        if tok not in kinds:
            errors.append(f'{n}: include referencia elemento inexistente {tok}')

    scope_checked = set()
    for n, view, src, dst in steps:
        vkind, scope, key, vline = view
        if scope not in kinds:
            if (key, 'scope') not in scope_checked:
                errors.append(f'{vline}: vista {key} usa ambito inexistente {scope}')
                scope_checked.add((key, 'scope'))
            continue
        for ident in (src, dst):
            if ident not in kinds:
                errors.append(f'{n}: [{key}] elemento inexistente {ident}')
                continue
            kind = kinds[ident]
            if kinds[scope] == 'softwareSystem' and kind == 'component':
                errors.append(f'{n}: [{key}] componente {ident} no permitido en vista con ambito de sistema')
            if kinds[scope] == 'container' and kind == 'component' and not ident.startswith(scope + '.'):
                errors.append(f'{n}: [{key}] componente {ident} ajeno al contenedor {scope}')
        if src in kinds and dst in kinds and (src, dst) not in rels:
            errors.append(f'{n}: [{key}] paso sin relacion declarada {src} -> {dst}')

    return errors, warnings, kinds, view_keys, rel_list


def main(argv):
    if len(argv) != 2:
        print(__doc__)
        return 2
    path = Path(argv[1])
    errors, warnings, kinds, views, rels = lint(path)
    c = Counter(kinds.values())
    print(f'{path}: {len(kinds)} elementos {dict(c)}, {len(rels)} relaciones, {len(views)} vistas')
    for w in warnings:
        print('ADVERTENCIA', w)
    for e in errors:
        print('ERROR', e)
    print('OK' if not errors else f'{len(errors)} error(es)')
    return 1 if errors else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
