from dataclasses import dataclass
from datetime import datetime

from .errores import ProveedorNoDisponible


@dataclass
class Comprobante:
    medio: str
    estado_envio: str
    fecha_envio: datetime
    avisar_a_cajera: bool = False


class ServicioComprobante:
    """Entrega el comprobante: impreso en la tienda o por SMS (extensión 7a).

    Cada proveedor externo queda aislado aquí (bajo acoplamiento).
    """

    def __init__(self, impresora, proveedor_sms):
        self._impresora = impresora
        self._sms = proveedor_sms

    def entregar(self, pago, tiene_impresora):
        if tiene_impresora:
            self._impresora.imprimir(self._texto(pago))
            return Comprobante("impreso", "Entregado", pago.fecha_registro)
        return self._enviar_por_sms(pago)

    def _enviar_por_sms(self, pago):
        try:
            self._sms.enviar(pago.celular, self._texto(pago))
        except ProveedorNoDisponible:
            return Comprobante("SMS", "Fallido", pago.fecha_registro, avisar_a_cajera=True)
        return Comprobante("SMS", "Entregado", pago.fecha_registro)

    @staticmethod
    def _texto(pago):
        return f"Pago {pago.referencia} por ${pago.total} recibido; en verificación."
