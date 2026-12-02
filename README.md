# CU04 Pagar cuota · Trabajo final IS714

Pruebas (`tests/`) y código (`src/pagar_cuota/`) de la entrega final de la Unidad 4.

    pip install pytest pytest-cov
    python -m pytest -q                                   # 12 pruebas automatizadas
    python -m pytest -q --cov=pagar_cuota --cov-branch --cov-report=term-missing

Las pruebas se escribieron y se guardaron en Git (commit `c459cff`) antes de existir el código.
No se modifican: `git diff c459cff -- tests/` debe salir vacío.
CP11 a CP16 son manuales, de carga o con usuarios reales: están diseñados en el documento, no en código.
