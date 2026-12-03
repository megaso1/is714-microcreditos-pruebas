# IS714 · Unidad 4 · Pruebas y construcción con agente

Un directorio por caso de uso. Cada uno es independiente (su propio `pytest.ini`, `tests/` y `src/`), así que sus dobles de prueba y nombres no chocan.

| Caso de uso | Carpeta | Responsable |
| --- | --- | --- |
| CU01 Registrar cliente | `cu01_registrar_cliente/` | (compañero) |
| CU04 Pagar cuota | `cu04_pagar_cuota/` | Miguel Gallego |
| CU05 Consultar listas restrictivas | `cu05_...` (pendiente) | (compañera) |

Ejecutar uno: `cd cu04_pagar_cuota && python -m pytest -q`

## Reglas del grupo
- Las pruebas se suben **antes** que el código (commit propio) y no se modifican después.
- Cada persona trabaja en una rama `cuNN-...` y abre un pull request a `main`.
- No se tocan las carpetas de otros casos de uso.
