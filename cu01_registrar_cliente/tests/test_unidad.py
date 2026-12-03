# Sesión 02 · Pruebas de unidad (CP01, CP02)
import pytest
from registro_cliente import Cliente, ConsultorListas, AutorizacionRequerida
from dobles import ProveedorListasCaido


def test_cp01_cliente_sin_autorizacion_no_se_crea():
    # Fuente: RF14, RNF02 y diccionario de Cliente: "Sin ella no se registra"
    with pytest.raises(AutorizacionRequerida):
        Cliente(numeroDocumento="1088123456", nombre="Luz Marina Gómez",
                celular="3001234567", correo="luz@correo.com",
                ingresoMensual=900000, fechaAutorizacion=None)


def test_cp02_listas_sin_respuesta_nunca_se_interpreta_como_limpio():
    # Fuente: ENT03 hallazgo 3: si no responde, no se asume cliente limpio
    # 1. Preparación: consultor con el proveedor externo SIMULADO (caído)
    consultor = ConsultorListas(proveedor=ProveedorListasCaido())
    # 2. Llamada
    resultado = consultor.consultar("1088123456")
    # 3. Aserción
    assert resultado == "SIN_RESPUESTA"
    assert resultado != "LIMPIO"
