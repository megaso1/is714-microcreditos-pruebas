# Sesión 05 · Prueba del sistema (CP07, CP08): CU01 de punta a punta, por el controlador
from dobles import DATOS, ProveedorListasConCoincidencia, HOY


def test_cp07_registro_principal_queda_registrado_y_cifrado(sistema_de_prueba):
    # Escenario principal de CU01 + comportamiento emergente RNF07
    s = sistema_de_prueba()
    ctl = s.controlador()
    ctl.autorizarTratamientoDatos(True)
    r = ctl.registrarCliente(**DATOS)
    assert r.exitoso is True and r.estado == "Registrado"
    guardado = s.registro.buscarPorDocumento(DATOS["documento"], rol="riesgo")
    assert guardado["nombre"] == "Luz Marina Gómez"
    assert guardado["estado"] == "Registrado"
    crudo = s.registro.almacenamiento_crudo()
    assert "1088123456" not in crudo          # RNF07: documento cifrado
    assert "900000" not in crudo              # RNF07: ingreso cifrado


def test_cp08_coincidencia_en_listas_rechaza_sin_revelar_el_motivo(sistema_de_prueba):
    # Alternativa de CU01: RF04 (rechazar) + RF11 (registrar motivo) + ENT03 (no revelar)
    s = sistema_de_prueba(listas=ProveedorListasConCoincidencia({"1088123456"}))
    ctl = s.controlador()
    ctl.autorizarTratamientoDatos(True)
    r = ctl.registrarCliente(**DATOS)
    assert r.exitoso is False
    assert "lista" not in r.mensaje.lower() and "restrictiv" not in r.mensaje.lower()
    assert s.registro.existe(DATOS["documento"]) is False      # no se vincula
    assert len(s.rechazos.todos()) == 1
    rech = s.rechazos.todos()[0]
    assert (rech.motivo, rech.regla, rech.fecha) == ("Coincidencia en listas restrictivas", "RF04", HOY)
