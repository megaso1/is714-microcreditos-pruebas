from .errores import (ClienteNoEncontrado, ClienteNoIdentificado,
                      CuotaNoDisponible, SinCuotasPendientes)
from .procesador import ResultadoPago
from .valor import evaluar_valor


class ControladorPagarCuota:
    """Controlador de caso de uso: recuerda el estado de la conversación.

    Las operaciones llevan el nombre de los mensajes del DSS de la Sesión 07.
    """

    def __init__(self, creditos, procesador, cajera, reloj, generar_referencia):
        self._creditos = creditos
        self._procesador = procesador
        self._cajera = cajera
        self._reloj = reloj
        self._generar_referencia = generar_referencia
        self._reiniciar()

    def _reiniciar(self):
        self._cliente = None
        self._seleccion = []

    def identificarCliente(self, documento):
        cliente = self._creditos.buscar(documento)
        if cliente is None:
            raise ClienteNoEncontrado(documento)
        hoy = self._reloj().date()
        for cuota in cliente.cuotas:
            cuota.actualizar_por_fecha(hoy)
        pendientes = sorted((c for c in cliente.cuotas if c.pagable),
                            key=lambda c: c.fecha_vencimiento)
        if not pendientes:
            raise SinCuotasPendientes(documento)
        self._cliente = cliente
        self._seleccion = []
        return pendientes

    def seleccionarCuota(self, numero):
        self._exigir_cliente()
        cuota = next((c for c in self._cliente.cuotas
                      if c.numero == numero and c.pagable), None)
        if cuota is None:
            raise CuotaNoDisponible(numero)
        if cuota not in self._seleccion:
            self._seleccion.append(cuota)
        return sum(c.valor for c in self._seleccion)

    def ingresarValorRecibido(self, valor, tiene_impresora=True):
        self._exigir_cliente()
        cuotas = self._cuotas_a_pagar()
        total = sum(c.valor for c in cuotas)
        evaluacion = evaluar_valor(valor, total)
        if not evaluacion.cubre:
            return ResultadoPago(registrado=False, faltante=evaluacion.faltante)
        resultado = self._procesador.procesar(
            documento=self._cliente.documento, celular=self._cliente.celular,
            cuotas=cuotas, valor_recibido=valor,
            referencia=self._generar_referencia(), cajera=self._cajera,
            tiene_impresora=tiene_impresora, ahora=self._reloj(),
        )
        self._reiniciar()
        return resultado

    def cancelarPago(self):
        """Extensión 4a: la cajera cancela y no se registra nada."""
        self._reiniciar()

    def _exigir_cliente(self):
        if self._cliente is None:
            raise ClienteNoIdentificado()

    def _cuotas_a_pagar(self):
        if self._seleccion:
            return list(self._seleccion)
        pendientes = [c for c in self._cliente.cuotas if c.pagable]
        return [min(pendientes, key=lambda c: c.fecha_vencimiento)]
