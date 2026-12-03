# Sesión 06 · Prueba de versiones, basada en requerimientos (CP09, CP10)
import pytest
from registro_cliente import AccesoDenegado
from dobles import DATOS, ProveedorKYCRechaza


def test_cp09_rf01_identidad_no_validada_no_registra_y_deja_motivo(sistema_de_prueba):
    s = sistema_de_prueba(kyc=ProveedorKYCRechaza())
    ctl = s.controlador()
    ctl.autorizarTratamientoDatos(True)
    r = ctl.registrarCliente(**DATOS)
    assert r.exitoso is False and r.estado == "Rechazado por identidad"
    assert s.registro.existe(DATOS["documento"]) is False
    assert s.rechazos.todos()[0].regla == "RF01"          # RF11: motivo registrado


def test_cp10_rnf07_punto_aliado_no_puede_ver_datos_del_cliente(sistema_de_prueba):
    # Prohibición: acceso por rol y registro de accesos
    s = sistema_de_prueba()
    ctl = s.controlador()
    ctl.autorizarTratamientoDatos(True)
    ctl.registrarCliente(**DATOS)
    with pytest.raises(AccesoDenegado):
        s.registro.buscarPorDocumento(DATOS["documento"], rol="punto_aliado")
    assert ("punto_aliado", "denegado") in s.registro.accesos
    datos = s.registro.buscarPorDocumento(DATOS["documento"], rol="cumplimiento")
    assert datos["ingresoMensual"] == 900000
