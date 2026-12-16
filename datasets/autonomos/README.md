# autonomos

Trabajadores autonomos en **Las Palmas de Gran Canaria** (35016), serie
2010-2026, combinando dos fuentes ISTAC.

## Fuentes

| Fuente | Cubo | Frecuencia | Periodo |
|---|---|---|---|
| Afiliaciones | `E58015B_000054` | mensual | 2010-2025 |
| Poblacion ocupada registrada | `C00069A_000005` | trimestral | 2011-2026 |

- E58015B: `EMPLEOS_CUENTA_PROPIA`, actividad total, sexo total.
- C00069A: `SELF_REG`, sexo total.
- Corte de la serie anual: E58015B hasta 2025; C00069A desde 2026.

## Capas

| Capa | Contenido |
|---|---|
| RAW | dos CSV originales del ISTAC |
| CLEAN | union normalizada, `year`/`month`/`quarter`, `fuente` |
| MART | `mart_autonomos_trend` (media anual) |

## Ejecucion

```bash
make run/autonomos
make publish
```
