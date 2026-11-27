"""BC05 Registro, BC06 Consulta y BC08 Persistencia de pedidos."""
import hashlib, json, secrets, sqlite3
from datetime import datetime, timezone
from .errors import DependencyUnavailable, DomainError


class OrderStore:  # BC08
    def __init__(self, path):
        self.path, self.available = path, True
        with self._c() as c:
            c.execute('CREATE TABLE IF NOT EXISTS pedidos(id TEXT PRIMARY KEY, titular TEXT, estado TEXT, items TEXT, creado TEXT)')
            c.execute('CREATE TABLE IF NOT EXISTS idempotencia(titular TEXT, clave TEXT, huella TEXT, pedido_id TEXT, PRIMARY KEY(titular, clave))')

    def _c(self):
        if not self.available:
            raise DependencyUnavailable('pedidos')
        return sqlite3.connect(self.path)

    def buscar_clave(self, titular, clave):
        with self._c() as c:
            return c.execute('SELECT huella, pedido_id FROM idempotencia WHERE titular=? AND clave=?', (titular, clave)).fetchone()

    def guardar(self, titular, clave, huella, pedido):
        with self._c() as c:  # una transaccion: pedido + clave
            c.execute('INSERT INTO pedidos VALUES(?,?,?,?,?)', (pedido['id'], titular, pedido['estado'], json.dumps(pedido['items']), pedido['creadoEn']))
            c.execute('INSERT INTO idempotencia VALUES(?,?,?,?)', (titular, clave, huella, pedido['id']))

    @staticmethod
    def _p(r):
        return {'id': r[0], 'estado': r[1], 'items': json.loads(r[2]), 'creadoEn': r[3]}

    def obtener(self, pid):
        with self._c() as c:
            r = c.execute('SELECT id,estado,items,creado,titular FROM pedidos WHERE id=?', (pid,)).fetchone()
        return (self._p(r), r[4]) if r else None

    def listar_de(self, titular):
        with self._c() as c:
            rows = c.execute('SELECT id,estado,items,creado FROM pedidos WHERE titular=? ORDER BY creado, id', (titular,)).fetchall()
        return [self._p(r) for r in rows]

    def contar(self):
        with self._c() as c:
            return c.execute('SELECT COUNT(*) FROM pedidos').fetchone()[0]


class OrderService:  # BC05 + BC06
    def __init__(self, store, inventory, payments):
        self.store, self.inventory, self.payments = store, inventory, payments

    def registrar(self, titular, clave, body):
        """Devuelve (pedido, creado: bool). Orden: idempotencia -> reservar -> pagar -> persistir (compensa si falla)."""
        huella = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
        previo = self.store.buscar_clave(titular, clave)
        if previo:
            if previo[0] != huella:
                raise DomainError(422, 'La clave de idempotencia ya se uso con otro contenido.', slug='idempotencia-conflicto')
            return self.store.obtener(previo[1])[0], False
        total = self.inventory.reservar(body['items'])
        try:
            if not self.payments.autorizar(total):
                raise DomainError(422, 'Pago rechazado.')
            pedido = {'id': 'ped_' + secrets.token_hex(8), 'estado': 'confirmado', 'items': body['items'],
                      'creadoEn': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}
            self.store.guardar(titular, clave, huella, pedido)
        except BaseException:
            self.inventory.liberar(body['items'])  # DP-03
            raise
        return pedido, True

    def consultar(self, titular, pid):
        """DP-02: ajeno e inexistente son indistinguibles (404)."""
        r = self.store.obtener(pid)
        if r is None or r[1] != titular:
            raise DomainError(404, 'Pedido no encontrado.')
        return r[0]

    def listar_propios(self, titular):
        return self.store.listar_de(titular)
