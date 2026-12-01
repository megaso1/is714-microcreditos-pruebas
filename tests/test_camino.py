# Sesión 08 · Prueba del camino básico (CP17, CP18)
# Método: ControladorRegistrarCliente.autorizarTratamientoDatos(acepta) -> V(G) = 2
from registro_cliente import ControladorRegistrarCliente
from dobles import HOY


def _controlador():
    return ControladorRegistrarCliente(None, None, None, reloj=lambda: HOY)


def test_cp17_camino_C1_no_acepta_la_autorizacion():     # nodos 1, 2, 3, 6
    ctl = _controlador()
    assert ctl.autorizarTratamientoDatos(False) is False
    assert ctl.fechaAutorizacion is None


def test_cp18_camino_C2_acepta_la_autorizacion():        # nodos 1, 4, 5, 6
    ctl = _controlador()
    assert ctl.autorizarTratamientoDatos(True) is True
    assert ctl.fechaAutorizacion == HOY
