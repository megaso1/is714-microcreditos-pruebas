from dataclasses import dataclass

from .errores import ValorInvalido


@dataclass(frozen=True)
class ResultadoValor:
    cubre: bool
    faltante: int
    excedente: int


def evaluar_valor(valor_recibido, total):
    """Compara el valor recibido con el total de las cuotas (paso 4 de CU04)."""
    if valor_recibido <= 0:
        raise ValorInvalido("El valor recibido debe ser mayor que cero")
    if valor_recibido < total:
        return ResultadoValor(cubre=False, faltante=total - valor_recibido, excedente=0)
    return ResultadoValor(cubre=True, faltante=0, excedente=valor_recibido - total)
