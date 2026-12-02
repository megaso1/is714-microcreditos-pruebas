from .errores import EstadoInvalido

PENDIENTE = "Pendiente"
ATRASADA = "Atrasada"
EN_COBRANZA = "En cobranza"
EN_VERIFICACION = "En verificación"
PAGADA = "Pagada"

DIAS_PRIMER_RECORDATORIO = 3
DIAS_COBRANZA = 7


class Cuota:
    """Cuota de un crédito. Experto en su propio estado y en sus plazos."""

    def __init__(self, numero, valor, fecha_vencimiento):
        self.numero = numero
        self.valor = valor
        self.fecha_vencimiento = fecha_vencimiento
        self.estado = PENDIENTE
        self.recordatorio_activo = True

    @property
    def pagable(self):
        return self.estado in (PENDIENTE, ATRASADA, EN_COBRANZA)

    def dias_de_atraso(self, hoy):
        return max(0, (hoy - self.fecha_vencimiento).days)

    def actualizar_por_fecha(self, hoy):
        """when(llega la fecha límite) y after(7 días) del diagrama de estados."""
        dias = self.dias_de_atraso(hoy)
        if self.estado == PENDIENTE and dias > 0:
            self.estado = ATRASADA
        if self.estado == ATRASADA and dias >= DIAS_COBRANZA:
            self.estado = EN_COBRANZA

    def recordatorios_vencidos(self, hoy):
        """Días de atraso (3 y 7) cuyo recordatorio ya correspondía enviar (RF06)."""
        if not self.recordatorio_activo:
            return []
        dias = self.dias_de_atraso(hoy)
        return [d for d in (DIAS_PRIMER_RECORDATORIO, DIAS_COBRANZA) if dias >= d]

    def pasar_a_verificacion(self):
        if not self.pagable:
            raise EstadoInvalido(f"La cuota {self.numero} está «{self.estado}»")
        self.estado = EN_VERIFICACION
        self.recordatorio_activo = False

    def confirmar_conciliacion(self):
        if self.estado != EN_VERIFICACION:
            raise EstadoInvalido(f"La cuota {self.numero} está «{self.estado}»")
        self.estado = PAGADA

    def rechazar_verificacion(self):
        if self.estado != EN_VERIFICACION:
            raise EstadoInvalido(f"La cuota {self.numero} está «{self.estado}»")
        self.estado = PENDIENTE
        self.recordatorio_activo = True
