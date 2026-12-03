"""Objetos simulados (dobles) y armado del sistema para las pruebas de CU04.

Reemplazan lo que está fuera del sistema: el servicio de SMS, la impresora y el
envío de avisos al cliente. Las clases propias del diseño se usan reales.
"""
from datetime import datetime
from types import SimpleNamespace

from pagar_cuota.cliente import Cliente
from pagar_cuota.comprobante import ServicioComprobante
from pagar_cuota.controlador import ControladorPagarCuota
from pagar_cuota.creditos import RegistroCreditos
from pagar_cuota.errores import ProveedorNoDisponible
from pagar_cuota.procesador import ProcesadorPago
from pagar_cuota.registro_pagos import RegistroPagos

DOCUMENTO = "1088123456"
CELULAR = "3001234567"
CAJERA = "C-017"


class ProveedorSMSSimulado:
    def __init__(self):
        self.enviados = []

    def enviar(self, celular, texto):
        self.enviados.append((celular, texto))


class ProveedorSMSCaido:
    def enviar(self, celular, texto):
        raise ProveedorNoDisponible()


class ImpresoraSimulada:
    def __init__(self):
        self.impresos = []

    def imprimir(self, texto):
        self.impresos.append(texto)


class NotificadorSimulado:
    def __init__(self):
        self.avisos = []

    def avisar(self, celular, mensaje):
        self.avisos.append((celular, mensaje))


def sistema_con(cuotas, sms=None, reloj=None, referencia="REF-0001"):
    """Arma el sistema completo con la cajera C-017 y un solo cliente."""
    sms = sms if sms is not None else ProveedorSMSSimulado()
    impresora = ImpresoraSimulada()
    registro = RegistroPagos()
    creditos = RegistroCreditos()
    creditos.agregar(Cliente(DOCUMENTO, "Luz Marina Gómez", CELULAR, cuotas))
    procesador = ProcesadorPago(registro, ServicioComprobante(impresora, sms))
    reloj = reloj or (lambda: datetime(2027, 3, 10, 9, 30))
    controlador = ControladorPagarCuota(
        creditos, procesador, cajera=CAJERA, reloj=reloj,
        generar_referencia=lambda: referencia,
    )
    return SimpleNamespace(
        controlador=controlador, registro=registro, creditos=creditos,
        impresora=impresora, sms=sms, cuotas=cuotas,
    )
