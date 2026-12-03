class ErrorPagarCuota(Exception):
    """Base de los errores del caso de uso."""


class ProveedorNoDisponible(ErrorPagarCuota):
    """Un servicio externo (por ejemplo, el de SMS) no responde."""


class ValorInvalido(ErrorPagarCuota):
    """El valor recibido no es un valor válido para pagar."""


class EstadoInvalido(ErrorPagarCuota):
    """La cuota o el pago no está en un estado que permita la operación."""


class ClienteNoEncontrado(ErrorPagarCuota):
    """No existe un cliente con ese documento."""


class SinCuotasPendientes(ErrorPagarCuota):
    """El cliente no tiene cuotas que se puedan pagar."""


class CuotaNoDisponible(ErrorPagarCuota):
    """La cuota no existe o no se puede pagar."""


class ClienteNoIdentificado(ErrorPagarCuota):
    """La cajera no ha identificado al cliente."""
