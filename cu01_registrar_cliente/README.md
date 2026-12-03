# CU01 Registrar cliente · pruebas y construcción (IS714, Unidad 4)
tests/  -> pruebas escritas ANTES del código (commit 9b7f57d). No se modificaron.
src/    -> registro_cliente.py, construido para hacer pasar tests/.
Ejecutar: pip install pytest pytest-cov cryptography && python -m pytest -v
Cobertura de ramas: python -m pytest --cov=registro_cliente --cov-branch --cov-report=term-missing
