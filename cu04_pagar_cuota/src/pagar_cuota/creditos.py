class RegistroCreditos:
    """Busca clientes por documento (RF20) y muestra «Mi crédito»."""

    def __init__(self):
        self._clientes = {}

    def agregar(self, cliente):
        self._clientes[cliente.documento] = cliente

    def buscar(self, documento):
        return self._clientes.get(documento)

    def mi_credito(self, documento):
        cliente = self._clientes[documento]
        return [(cuota.numero, cuota.estado) for cuota in cliente.cuotas]
