"""BC07 Pago simulado (DP-07, EX03): doble de prueba. NO es evidencia de integracion con una pasarela real."""
import os


class PagoSimulado:
    def __init__(self, limite=None):
        self.limite = float(os.environ.get('PAGO_LIMITE_SIMULADO', 500000)) if limite is None else limite

    def autorizar(self, monto):
        return monto <= self.limite
