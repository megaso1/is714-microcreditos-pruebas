from .errores import EstadoInvalido, ValorInvalido
from .valor import evaluar_valor

EN_VERIFICACION = "En verificación"
RECHAZADO = "Rechazado"
CONFIRMADO = "Confirmado"


class Pago:
    """Pago registrado por una cajera. Creador de sí mismo (Larman)."""

    def __init__(self, referencia, documento, celular, cuotas, valor_recibido,
                 total, excedente, cajera, fecha_registro):
        self.referencia = referencia
        self.documento = documento
        self.celular = celular
        self.cuotas = cuotas
        self.valor_recibido = valor_recibido
        self.total = total
        self.excedente = excedente
        self.cajera = cajera
        self.fecha_registro = fecha_registro
        self.estado = EN_VERIFICACION

    @classmethod
    def registrar(cls, referencia, documento, celular, cuotas, valor_recibido,
                  cajera, ahora):
        ordenadas = sorted(cuotas, key=lambda cuota: cuota.fecha_vencimiento)
        total = sum(cuota.valor for cuota in ordenadas)
        evaluacion = evaluar_valor(valor_recibido, total)
        if not evaluacion.cubre:
            raise ValorInvalido("El valor recibido no cubre las cuotas")
        if not all(cuota.pagable for cuota in ordenadas):
            raise EstadoInvalido("Alguna cuota no se puede pagar")
        for cuota in ordenadas:
            cuota.pasar_a_verificacion()
        return cls(referencia, documento, celular, ordenadas, valor_recibido,
                   total, evaluacion.excedente, cajera, ahora)

    def confirmar(self):
        """La conciliación confirmó el pago (RF17, hecho 6)."""
        if self.estado != EN_VERIFICACION:
            raise EstadoInvalido(f"El pago está «{self.estado}»")
        self.estado = CONFIRMADO
        for cuota in self.cuotas:
            cuota.confirmar_conciliacion()

    def rechazar(self, notificador):
        """La verificación falló: pago rechazado, mora reactivada, aviso (RF18)."""
        if self.estado != EN_VERIFICACION:
            raise EstadoInvalido(f"El pago está «{self.estado}»")
        self.estado = RECHAZADO
        for cuota in self.cuotas:
            cuota.rechazar_verificacion()
        notificador.avisar(
            self.celular,
            f"Tu pago {self.referencia} no pudo verificarse; la cuota sigue pendiente.",
        )
