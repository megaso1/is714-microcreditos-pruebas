"""Pruebas del CU04 Pagar cuota (CP01 a CP10, CP17 y CP18, automatizadas).

Cada salida esperada sale del requerimiento (catálogo del proyecto, DSS de la
Sesión 07, acta R02), no del código. Datos: cuota de $85.000, cliente con
documento 1088123456, cajera C-017.
"""
import threading
from datetime import date, datetime

import pytest

from dobles import (
    CAJERA, CELULAR, DOCUMENTO, ImpresoraSimulada, NotificadorSimulado,
    ProveedorSMSCaido, ProveedorSMSSimulado, sistema_con,
)
from pagar_cuota.comprobante import ServicioComprobante
from pagar_cuota.cuota import Cuota
from pagar_cuota.pago import Pago
from pagar_cuota.procesador import ProcesadorPago
from pagar_cuota.registro_pagos import RegistroPagos
from pagar_cuota.valor import evaluar_valor

AHORA = datetime(2027, 3, 10, 9, 30)


def pago_de_prueba(cuota=None, referencia="REF-0001"):
    cuota = cuota or Cuota(numero=1, valor=85000, fecha_vencimiento=date(2027, 3, 10))
    return Pago.registrar(
        referencia=referencia, documento=DOCUMENTO, celular=CELULAR,
        cuotas=[cuota], valor_recibido=85000, cajera=CAJERA, ahora=AHORA,
    )


# ---------------------------------------------------------------- Unidad (S02)
def test_cp01_pago_registrado_deja_cuota_en_verificacion_y_suspende_recordatorio():
    # Preparación
    cuota = Cuota(numero=1, valor=85000, fecha_vencimiento=date(2027, 3, 10))
    # Llamada
    pago = pago_de_prueba(cuota)
    # Aserción (RF17, RF06, acta R02)
    assert pago.estado == "En verificación"
    assert cuota.estado == "En verificación"
    assert cuota.recordatorio_activo is False


def test_cp02_verificacion_fallida_rechaza_pago_reactiva_mora_y_avisa_al_cliente():
    # Preparación: el notificador es simulado (no se envía un SMS real)
    cuota = Cuota(numero=1, valor=85000, fecha_vencimiento=date(2027, 4, 10))
    pago = pago_de_prueba(cuota)
    notificador = NotificadorSimulado()
    # Llamada
    pago.rechazar(notificador)
    # Aserción (RF18)
    assert pago.estado == "Rechazado"
    assert cuota.estado == "Pendiente"
    assert cuota.recordatorio_activo is True
    assert len(notificador.avisos) == 1
    assert notificador.avisos[0][0] == CELULAR


# ------------------------------------------------ Particiones y límites (S03)
@pytest.mark.parametrize(
    "valor_recibido, cubre, faltante, excedente",
    [
        (85000, True, 0, 0),   # CP03: borde exacto, "cubre la cuota" incluye el valor igual
        (84999, False, 1, 0),  # CP04: valor siguiente, ya en la partición inválida (4a)
    ],
    ids=["CP03", "CP04"],
)
def test_cp03_cp04_borde_entre_cubrir_y_no_cubrir_la_cuota(
    valor_recibido, cubre, faltante, excedente
):
    resultado = evaluar_valor(valor_recibido=valor_recibido, total=85000)
    assert resultado.cubre is cubre
    assert resultado.faltante == faltante
    assert resultado.excedente == excedente


# ------------------------------------------------------- Componente (S04)
def armar_componente(proveedor_sms):
    registro = RegistroPagos()
    servicio = ServicioComprobante(ImpresoraSimulada(), proveedor_sms)
    return registro, ProcesadorPago(registro, servicio)


def test_cp05_sms_caido_no_pierde_el_pago_y_avisa_a_la_cajera():
    # Preparación: el servicio de SMS lanza ProveedorNoDisponible
    registro, procesador = armar_componente(ProveedorSMSCaido())
    cuota = Cuota(numero=1, valor=85000, fecha_vencimiento=date(2027, 3, 10))
    # Llamada: tienda sin impresora, el comprobante debe ir por SMS (7a)
    resultado = procesador.procesar(
        documento=DOCUMENTO, celular=CELULAR, cuotas=[cuota], valor_recibido=85000,
        referencia="REF-0005", cajera=CAJERA, tiene_impresora=False, ahora=AHORA,
    )
    # Aserción (RF22): el pago no se pierde y la cajera se entera
    assert registro.cantidad() == 1
    assert resultado.pago.estado == "En verificación"
    assert cuota.estado == "En verificación"
    assert resultado.comprobante.estado_envio == "Fallido"
    assert resultado.comprobante.avisar_a_cajera is True


def test_cp06_diez_envios_en_paralelo_dejan_un_solo_pago():
    # Preparación: 10 hilos envían la misma referencia a la vez
    registro, procesador = armar_componente(ProveedorSMSSimulado())
    cuota = Cuota(numero=1, valor=85000, fecha_vencimiento=date(2027, 3, 10))
    barrera = threading.Barrier(10)
    resultados, errores = [], []

    def enviar():
        try:
            barrera.wait()
            resultados.append(procesador.procesar(
                documento=DOCUMENTO, celular=CELULAR, cuotas=[cuota],
                valor_recibido=85000, referencia="REF-0006", cajera=CAJERA,
                tiene_impresora=True, ahora=AHORA,
            ))
        except Exception as error:  # un error en un hilo no debe pasar desapercibido
            errores.append(error)

    hilos = [threading.Thread(target=enviar) for _ in range(10)]
    # Llamada
    for hilo in hilos:
        hilo.start()
    for hilo in hilos:
        hilo.join()
    # Aserción (RNF12): 0 duplicados
    assert errores == []
    assert registro.cantidad() == 1
    assert sum(1 for r in resultados if r.duplicado) == 9
    assert cuota.estado == "En verificación"


# ---------------------------------------------------------- Sistema (S05)
def test_cp07_escenario_principal_registra_pago_en_verificacion_y_no_cobra_mora():
    s = sistema_con([Cuota(1, 85000, date(2027, 3, 10))])
    cuota = s.cuotas[0]
    # P1 y P2: la cajera identifica al cliente y ve la cuota pendiente
    pendientes = s.controlador.identificarCliente(DOCUMENTO)
    assert [(c.numero, c.valor, c.fecha_vencimiento) for c in pendientes] == [
        (1, 85000, date(2027, 3, 10))
    ]
    # P3 a P7: valor recibido, pago en verificación, recordatorio suspendido, comprobante
    resultado = s.controlador.ingresarValorRecibido(85000, tiene_impresora=True)
    assert resultado.registrado is True
    assert resultado.pago.estado == "En verificación"
    assert len(s.impresora.impresos) == 1
    assert s.registro.cantidad() == 1
    # Visible en «Mi crédito»
    assert s.creditos.mi_credito(DOCUMENTO) == [(1, "En verificación")]
    # Comportamiento emergente: pasan 3 y 7 días de la fecha límite y no hay mora
    assert cuota.recordatorios_vencidos(date(2027, 3, 13)) == []
    assert cuota.recordatorios_vencidos(date(2027, 3, 17)) == []
    # RNF07 (registro): queda quién registró y cuándo
    assert resultado.pago.cajera == CAJERA
    assert resultado.pago.fecha_registro == datetime(2027, 3, 10, 9, 30)


def test_cp08_pagar_dos_cuotas_juntas_se_aplica_en_orden_de_vencimiento():
    cuota1 = Cuota(1, 85000, date(2027, 3, 10))
    cuota2 = Cuota(2, 85000, date(2027, 4, 10))
    s = sistema_con([cuota1, cuota2])
    s.controlador.identificarCliente(DOCUMENTO)
    # 2a: la cajera selecciona primero la cuota 2 y luego la 1
    assert s.controlador.seleccionarCuota(2) == 85000
    assert s.controlador.seleccionarCuota(1) == 170000
    resultado = s.controlador.ingresarValorRecibido(170000)
    # RF21: un solo pago, aplicado en orden de vencimiento
    assert resultado.registrado is True
    assert s.registro.cantidad() == 1
    assert [c.numero for c in resultado.pago.cuotas] == [1, 2]
    assert cuota1.estado == "En verificación"
    assert cuota2.estado == "En verificación"
    assert resultado.excedente == 0


# ------------------------------------------- Versión, por requerimientos (S06)
def test_cp09_valor_mayor_informa_el_excedente_y_registra_solo_el_total():
    s = sistema_con([Cuota(1, 85000, date(2027, 3, 10))])
    s.controlador.identificarCliente(DOCUMENTO)
    resultado = s.controlador.ingresarValorRecibido(100000)
    # RF19: se informa el excedente para que la cajera dé el cambio
    assert resultado.registrado is True
    assert resultado.excedente == 15000
    assert resultado.pago.total == 85000
    assert resultado.pago.valor_recibido == 100000


def test_cp10_prohibicion_cuota_en_verificacion_no_recibe_recordatorio_ni_pasa_a_cobranza():
    cuota = Cuota(1, 85000, date(2027, 3, 10))
    # Control: sin pago, a los 3 y 7 días de atraso sí corresponden recordatorios (RF06)
    assert cuota.recordatorios_vencidos(date(2027, 3, 13)) == [3]
    assert cuota.recordatorios_vencidos(date(2027, 3, 17)) == [3, 7]
    # El cliente paga con 2 días de atraso
    s = sistema_con([cuota], reloj=lambda: datetime(2027, 3, 12, 10, 0))
    s.controlador.identificarCliente(DOCUMENTO)
    s.controlador.ingresarValorRecibido(85000)
    # Pasan 7 días de atraso (RF17, acta R02): ningún recordatorio y no pasa a cobranza
    cuota.actualizar_por_fecha(date(2027, 3, 17))
    assert cuota.recordatorios_vencidos(date(2027, 3, 17)) == []
    assert cuota.estado == "En verificación"


# -------------------------------------------------- Camino básico (S08)
def test_cp17_con_impresora_imprime_el_comprobante_y_no_envia_sms():
    impresora, sms = ImpresoraSimulada(), ProveedorSMSSimulado()
    servicio = ServicioComprobante(impresora, sms)
    comprobante = servicio.entregar(pago_de_prueba(), tiene_impresora=True)
    assert comprobante.medio == "impreso"
    assert comprobante.estado_envio == "Entregado"
    assert len(impresora.impresos) == 1
    assert sms.enviados == []


def test_cp18_sin_impresora_envia_el_comprobante_por_sms_al_celular_del_cliente():
    impresora, sms = ImpresoraSimulada(), ProveedorSMSSimulado()
    servicio = ServicioComprobante(impresora, sms)
    comprobante = servicio.entregar(pago_de_prueba(), tiene_impresora=False)
    assert comprobante.medio == "SMS"
    assert comprobante.estado_envio == "Entregado"
    assert [celular for celular, _ in sms.enviados] == [CELULAR]
    assert impresora.impresos == []
