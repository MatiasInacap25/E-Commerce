"""BC04 Catalogo e inventario. La reserva es atomica (todo o nada) por transaccion."""
import sqlite3
from .errors import DependencyUnavailable, DomainError


class Inventory:
    def __init__(self, path):
        self.path, self.available = path, True
        with self._c() as c:
            c.execute('CREATE TABLE IF NOT EXISTS productos(id TEXT PRIMARY KEY, nombre TEXT, precio REAL, stock INTEGER)')

    def _c(self):
        if not self.available:
            raise DependencyUnavailable('inventario')
        return sqlite3.connect(self.path)

    def sembrar(self, productos):
        with self._c() as c:
            for p in productos:
                c.execute('INSERT OR REPLACE INTO productos VALUES(?,?,?,?)', (p['id'], p['nombre'], p['precio'], p['stock']))

    def listar(self):
        with self._c() as c:
            rows = c.execute('SELECT id,nombre,precio,stock FROM productos ORDER BY id').fetchall()
        return [{'id': i, 'nombre': n, 'precio': p, 'disponibilidad': s} for i, n, p, s in rows]

    def stock(self, pid):
        with self._c() as c:
            r = c.execute('SELECT stock FROM productos WHERE id=?', (pid,)).fetchone()
        return None if r is None else r[0]

    def reservar(self, items):
        """items: [{productoId, cantidad}]. Devuelve el total. 409 si falta stock o el producto no existe."""
        total = 0.0
        c = self._c()
        try:
            c.execute('BEGIN IMMEDIATE')
            for it in items:
                r = c.execute('SELECT precio, stock FROM productos WHERE id=?', (it['productoId'],)).fetchone()
                if r is None or r[1] < it['cantidad']:
                    raise DomainError(409, 'Stock insuficiente para uno o mas productos.')
                total += r[0] * it['cantidad']
            for it in items:
                c.execute('UPDATE productos SET stock=stock-? WHERE id=?', (it['cantidad'], it['productoId']))
            c.commit()
            return total
        except BaseException:
            c.rollback()
            raise
        finally:
            c.close()

    def liberar(self, items):
        """Compensacion (DP-03)."""
        with self._c() as c:
            for it in items:
                c.execute('UPDATE productos SET stock=stock+? WHERE id=?', (it['cantidad'], it['productoId']))
