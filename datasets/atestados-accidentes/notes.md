# Notas — atestados-accidentes

## Quirks de la fuente

- Un CSV por ano, con el mismo esquema de 12 columnas.
- 1998-2013 tienen header entre comillas (`"DILIG","LUGAR",...`); 2014-2016
  tienen header sin comillas y con espacios (`DILIG, LUGAR, ...`).
  `clean.read.columns` fija el esquema posicional y evita columnas duplicadas.
- Encoding real: UTF-8. El pipeline legacy leia latin1 y corrompia acentos.
- `HORA` puede estar vacia; se normaliza a NULL.
- `FECHA` tiene formato `DD/MM/YYYY`; se conserva como texto (el analisis
  legacy la parsea en SQL).
- `DILIG` no es unico globalmente, pero si dentro de cada ano: PK
  `(dilig, year)`.
- `year` se inyecta desde la fuente (`inject_column`), no se deriva de
  `FECHA`: hay 7.144 filas con fecha nula y 32 con fecha de otro ano.

## Validaciones

- PK `(dilig, year)`.
- `min_rows: 50000`.
- `time_coverage: 1998-2016`.

## Deuda del legacy corregida

- El parquet legacy tenia columnas duplicadas (`VEHICULOS` y `" VEHICULOS"`)
  por los espacios en el header de 2014-2016. Los valores numericos estaban
  repartidos entre las dos columnas; las queries que leian solo `VEHICULOS`
  perdian los datos de 2014-2016. El nuevo CLEAN usa un esquema posicional
  fijo y una sola columna por campo.
- El parquet legacy tenia 11 anos (41.088 filas); el dataset completo tiene
  19 anos (76.178 filas). Faltaban 1998-2000, 2003-2005, 2011 y 2013.
- El fichero de 2008 esta en CP1252 (no UTF-8) y producia mojibake en
  `colision`/`infr_cond`. Se normalizan las cadenas conocidas en `clean.sql`
  y hay un test que verifica que no queden restos (`Ã`, `Ý`, `ß`, `±`).
