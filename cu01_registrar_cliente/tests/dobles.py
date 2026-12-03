"""Dobles de prueba: SOLO para lo externo (proveedor KYC y proveedor de listas)."""
from registro_cliente import TiempoAgotado
from datetime import datetime

HOY = datetime(2026, 12, 1, 9, 0)

DATOS = dict(documento="1088123456", nombre="Luz Marina Gómez", celular="3001234567",
             correo="luz@correo.com", ingresoMensual=900000, fotoKB=250)


class ProveedorListasLimpio:
    def consultar(self, documento): return False

class ProveedorListasConCoincidencia:
    def __init__(self, documentos): self.documentos = set(documentos)
    def consultar(self, documento): return documento in self.documentos

class ProveedorListasCaido:
    def consultar(self, documento): raise TiempoAgotado()

class ProveedorKYCAprueba:
    def validar(self, documento, nombre): return True

class ProveedorKYCRechaza:
    def validar(self, documento, nombre): return False

class _SoloDigitos:
    """Proveedor estricto: solo acepta documentos con dígitos (mala comprensión)."""
    def __init__(self): self.recibidos = []
    def _revisar(self, documento):
        if not documento.isdigit():
            raise ValueError("formato inválido: solo dígitos")
        self.recibidos.append(documento)

class KYCSoloDigitos(_SoloDigitos):
    def validar(self, documento, nombre): self._revisar(documento); return True

class ListasSoloDigitos(_SoloDigitos):
    def consultar(self, documento): self._revisar(documento); return False
