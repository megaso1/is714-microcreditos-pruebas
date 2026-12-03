# Sesión 04 · Prueba de componentes (CP05, CP06)
# Componente de verificación: VerificacionCliente + ValidadorIdentidad + ConsultorListas (REALES)
# Se simulan solo el proveedor KYC y el proveedor de listas (externos).
from registro_cliente import VerificacionCliente, ValidadorIdentidad, ConsultorListas
from dobles import (ProveedorKYCAprueba, ProveedorListasCaido, KYCSoloDigitos, ListasSoloDigitos)


def test_cp05_listas_sin_respuesta_queda_en_revision_manual_y_conserva_la_identidad():
    # Lineamiento 5 (hacer fallar al colaborador). Fuente: ENT03 hallazgo 3 [VALIDAR con TI]
    componente = VerificacionCliente(ValidadorIdentidad(ProveedorKYCAprueba()),
                                     ConsultorListas(ProveedorListasCaido()))
    v = componente.verificar("1088123456", "Luz Marina Gómez")
    assert v.estado == "Pendiente de revisión manual"
    assert v.identidad_valida is True            # el KYC ya hecho no se pierde
    assert v.resultado_listas == "SIN_RESPUESTA"


def test_cp06_documento_con_puntos_se_normaliza_antes_de_salir_al_proveedor():
    # Error de mala comprensión: los proveedores esperan solo dígitos [VALIDAR con TI]
    kyc, listas = KYCSoloDigitos(), ListasSoloDigitos()
    componente = VerificacionCliente(ValidadorIdentidad(kyc), ConsultorListas(listas))
    v = componente.verificar("1.088.123.456", "Luz Marina Gómez")
    assert v.estado == "Verificado"
    assert kyc.recibidos == ["1088123456"]
    assert listas.recibidos == ["1088123456"]
