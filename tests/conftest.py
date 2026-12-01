import pytest
from registro_cliente import (ValidadorIdentidad, ConsultorListas, VerificacionCliente,
                              RegistroClientes, RegistroRechazos, ControladorRegistrarCliente)
from dobles import HOY, ProveedorKYCAprueba, ProveedorListasLimpio


class Sistema:
    """Sistema integrado: clases propias REALES; solo lo externo es doble."""
    def __init__(self, kyc, listas):
        self.registro = RegistroClientes()
        self.rechazos = RegistroRechazos(reloj=lambda: HOY)
        self.verificacion = VerificacionCliente(ValidadorIdentidad(kyc), ConsultorListas(listas))

    def controlador(self):
        return ControladorRegistrarCliente(self.verificacion, self.registro, self.rechazos,
                                           reloj=lambda: HOY)

@pytest.fixture
def sistema_de_prueba():
    def _crear(kyc=None, listas=None):
        return Sistema(kyc or ProveedorKYCAprueba(), listas or ProveedorListasLimpio())
    return _crear
