class RegistroPagos:
    """Persiste los pagos (alta cohesión: solo guarda y busca por referencia)."""

    def __init__(self):
        self._pagos = {}

    def registrar(self, pago):
        self._pagos[pago.referencia] = pago

    def buscar(self, referencia):
        return self._pagos.get(referencia)

    def cantidad(self):
        return len(self._pagos)
