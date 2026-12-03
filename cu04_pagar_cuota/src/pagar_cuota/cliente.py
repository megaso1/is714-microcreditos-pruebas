class Cliente:
    """Cliente con las cuotas de su crédito vigente."""

    def __init__(self, documento, nombre, celular, cuotas):
        self.documento = documento
        self.nombre = nombre
        self.celular = celular
        self.cuotas = cuotas
