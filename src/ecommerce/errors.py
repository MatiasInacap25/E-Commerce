"""Errores de dominio y construccion de problemas RFC 9457 (sin trazas ni datos de terceros)."""

TYPES = {
    400: ('entrada-invalida', 'Entrada invalida'),
    401: ('no-autenticado', 'No autenticado'),
    403: ('rol-insuficiente', 'Rol insuficiente'),
    404: ('no-encontrado', 'No encontrado'),
    409: ('stock-insuficiente', 'Stock insuficiente'),
    422: ('pago-rechazado', 'Solicitud no procesable'),
    503: ('servicio-no-disponible', 'Servicio no disponible'),
}


class DomainError(Exception):
    def __init__(self, status, detail=None, slug=None, title=None):
        self.status, self.detail = status, detail
        s, t = TYPES[status]
        self.slug, self.title = slug or s, title or t


class DependencyUnavailable(Exception):
    """Un subsistema (BD de inventario/pedidos, identidad) no responde."""


def problem(status, detail=None, slug=None, title=None):
    s, t = TYPES[status]
    body = {'type': f'https://example.invalid/problems/{slug or s}', 'title': title or t, 'status': status}
    if detail:
        body['detail'] = detail[:300]
    return body
