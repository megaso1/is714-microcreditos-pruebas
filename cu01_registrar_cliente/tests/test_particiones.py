# Sesión 03 · Particiones y valores límite (CP03, CP04) · RNF08: foto de 300 KB o menos
import pytest
from registro_cliente import ValidadorDatos

CASOS = [
    pytest.param(300, True,  id="CP03"),   # borde exacto: 300 KB se acepta
    pytest.param(301, False, id="CP04"),   # valor siguiente: 301 KB se rechaza
]

@pytest.mark.parametrize("tamanoKB, esperado", CASOS)
def test_foto_del_documento_en_el_limite(tamanoKB, esperado):
    assert ValidadorDatos.fotoValida(tamanoKB) is esperado
