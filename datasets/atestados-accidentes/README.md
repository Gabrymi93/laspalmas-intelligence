# atestados-accidentes

Atestados de accidentes de trafico de la **Policia Local de Las Palmas de Gran
Canaria**, serie 1998-2016.

## Fuente

- Portal de datos abiertos del Ayuntamiento de Las Palmas de GC
- Un CSV por ano: `DB_ACC_<year>.csv`
- Encoding: UTF-8
- Granularidad: un registro por accidente

## Capas

| Capa | Contenido |
|---|---|
| RAW | 19 CSV originales (1998-2016) |
| CLEAN | union normalizada, `year` inyectado, texto UTF-8, `HORA` vacia -> NULL |
| MART | `mart_atestados_anual` y `mart_atestados_hora` |

## Ejecucion

```bash
make run/atestados-accidentes
make publish
```

## Nota sobre el legacy

El parquet legacy tenia dos problemas:

- usaba `latin1`, corrompiendo acentos (`ColisiÃ³n`, `vÝa`);
- los CSV 2014+ tienen espacios en el header, y pandas genero columnas
  duplicadas (`LUGAR` y ` LUGAR`).

La nueva pipeline usa UTF-8 y un esquema posicional fijo (`clean.read.columns`),
por lo que corrige ambos problemas. Ademas incorpora los anos que faltaban en
el parquet legacy (1998-2000, 2003-2005, 2011, 2013).
