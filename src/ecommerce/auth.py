"""BC03 Identidad (DP-01): sesiones opacas. Solo se guarda el hash SHA-256 del token. Sin login por HTTP."""
import hashlib, secrets, sqlite3, time
from .errors import DependencyUnavailable


class AuthService:
    def __init__(self, path, ttl=1800, clock=time.time):
        self.path, self.ttl, self.clock, self.available = path, ttl, clock, True
        with self._c() as c:
            c.execute('CREATE TABLE IF NOT EXISTS sesiones(hash TEXT PRIMARY KEY, usuario TEXT, rol TEXT, expira REAL)')

    def _c(self):
        if not self.available:
            raise DependencyUnavailable('auth')
        return sqlite3.connect(self.path)

    @staticmethod
    def _h(token):
        return hashlib.sha256(token.encode()).hexdigest()

    def emitir_sesion(self, usuario, rol, ttl=None):
        """Herramienta de semilla/pruebas; no expuesta por HTTP."""
        token = secrets.token_urlsafe(32)
        with self._c() as c:
            c.execute('INSERT INTO sesiones VALUES(?,?,?,?)', (self._h(token), usuario, rol, self.clock() + (self.ttl if ttl is None else ttl)))
        return token

    def validar(self, token):
        """Devuelve (usuario, rol) o None si es desconocido o expirado."""
        if not token:
            return None
        with self._c() as c:
            r = c.execute('SELECT usuario, rol, expira FROM sesiones WHERE hash=?', (self._h(token),)).fetchone()
        if not r or r[2] <= self.clock():
            return None
        return r[0], r[1]
