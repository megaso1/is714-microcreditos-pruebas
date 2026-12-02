import threading
from dataclasses import dataclass
from typing import Any

from .pago import Pago


@dataclass
class ResultadoPago:
    registrado: bool
    faltante: int = 0
    excedente: int = 0
    pago: Any = None
    comprobante: Any = None
    duplicado: bool = False


class ProcesadorPago:
    """Componente que registra el pago una sola vez y entrega el comprobante."""

    def __init__(self, registro_pagos, servicio_comprobante):
        self._registro = registro_pagos
        self._comprobantes = servicio_comprobante
        self._candado = threading.Lock()

    def procesar(self, documento, celular, cuotas, valor_recibido, referencia,
                 cajera, tiene_impresora, ahora):
        with self._candado:
            existente = self._registro.buscar(referencia)
            if existente is not None:
                return ResultadoPago(
                    registrado=True, excedente=existente.excedente,
                    pago=existente, duplicado=True,
                )
            pago = Pago.registrar(referencia, documento, celular, cuotas,
                                  valor_recibido, cajera, ahora)
            self._registro.registrar(pago)
        comprobante = self._comprobantes.entregar(pago, tiene_impresora)
        return ResultadoPago(
            registrado=True, excedente=pago.excedente, pago=pago,
            comprobante=comprobante,
        )
