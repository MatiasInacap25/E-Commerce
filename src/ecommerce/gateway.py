"""BC02 Entrada y control de acceso + ruteo HTTP (WSGI-agnostico: App.handle)."""
import json, os, re
from pathlib import Path
import jsonschema
from .auth import AuthService
from .errors import DependencyUnavailable, DomainError, problem
from .graphql_api import ejecutar
from .inventory import Inventory
from .orders import OrderService, OrderStore
from .payments import PagoSimulado

SCHEMAS = Path(__file__).resolve().parents[2] / 'contracts' / 'schemas'
_CREACION = json.loads((SCHEMAS / 'pedido_creacion.schema.json').read_text(encoding='utf-8'))
_GQLREQ = json.loads((SCHEMAS / 'graphql_request.schema.json').read_text(encoding='utf-8'))
KEY_RE = re.compile(r'^[A-Za-z0-9_-]{8,64}$')


class App:
    def __init__(self, data_dir=None, clock=None, limite_pago=None):
        d = Path(data_dir or os.environ.get('ECOMMERCE_DATA_DIR', './data'))
        d.mkdir(parents=True, exist_ok=True)
        kw = {'clock': clock} if clock else {}
        self.auth = AuthService(str(d / 'auth.db'), int(os.environ.get('SESION_TTL_SEGUNDOS', 1800)), **kw)
        self.inventory = Inventory(str(d / 'inventario.db'))
        self.store = OrderStore(str(d / 'pedidos.db'))
        self.orders = OrderService(self.store, self.inventory, PagoSimulado(limite_pago))
        self.max_depth = int(os.environ.get('GRAPHQL_MAX_DEPTH', 4))
        self.llamadas_pedidos = 0  # contador para probar que el acceso se corta antes (P08)

    def _identidad(self, headers):
        h = {k.lower(): v for k, v in headers.items()}
        a = h.get('authorization', '')
        tok = a[7:] if a.lower().startswith('bearer ') else None
        r = self.auth.validar(tok)
        if r is None:
            raise DomainError(401, 'Sesion ausente, invalida o expirada.')
        if r[1] != 'cliente':
            raise DomainError(403, 'Rol insuficiente para esta operacion.')
        return r[0]

    def handle(self, method, path, headers=None, body=None):
        """body: bytes|str|None. Devuelve (status, headers, dict)."""
        headers = headers or {}
        try:
            st, data = self._route(method.upper(), path.split('?')[0], headers, body)
            return st, {'Content-Type': 'application/json'}, data
        except DomainError as e:
            return e.status, {'Content-Type': 'application/problem+json'}, problem(e.status, e.detail, e.slug, e.title)
        except DependencyUnavailable:
            return 503, {'Content-Type': 'application/problem+json'}, problem(503, 'Un servicio del que depende la operacion no responde.')
        except Exception:  # sin trazas al cliente
            return 503, {'Content-Type': 'application/problem+json'}, problem(503, 'Error interno controlado.')

    def _json(self, body):
        try:
            return json.loads(body if isinstance(body, (str, bytes)) and body else 'null')
        except ValueError:
            raise DomainError(400, 'Cuerpo no es JSON valido.')

    def _route(self, m, p, h, body):
        hl = {k.lower(): v for k, v in h.items()}
        if m == 'GET' and p == '/productos':
            return 200, {'productos': self.inventory.listar()}
        if m == 'POST' and p == '/pedidos':
            titular = self._identidad(h)
            clave = hl.get('idempotency-key', '')
            if not KEY_RE.match(clave):
                raise DomainError(400, 'Falta o es invalido el encabezado Idempotency-Key.')
            data = self._json(body)
            try:
                jsonschema.validate(data, _CREACION)
            except jsonschema.ValidationError:
                raise DomainError(400, 'El cuerpo no cumple el contrato de creacion de pedido.')
            self.llamadas_pedidos += 1
            pedido, creado = self.orders.registrar(titular, clave, data)
            return (201 if creado else 200), pedido
        m_ped = re.fullmatch(r'/pedidos/([A-Za-z0-9_]{1,40})', p)
        if m == 'GET' and m_ped:
            titular = self._identidad(h)
            self.llamadas_pedidos += 1
            return 200, self.orders.consultar(titular, m_ped.group(1))
        if m == 'POST' and p == '/graphql':
            titular = self._identidad(h)
            data = self._json(body)
            try:
                jsonschema.validate(data, _GQLREQ)
            except jsonschema.ValidationError:
                raise DomainError(400, 'Solicitud GraphQL invalida.')
            return ejecutar(data['query'], self.inventory, self.orders, titular, self.max_depth, data.get('variables'))
        if p in ('/productos', '/pedidos', '/graphql') or m_ped:
            raise DomainError(400, 'Metodo no permitido.')
        raise DomainError(404, 'Recurso no encontrado.')
