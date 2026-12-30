# Chat de la página de correlaciones (docs/index.html)

Leer antes el `CLAUDE.md` de la raíz, que tiene las reglas comunes.
Página: https://silvia-mov.github.io/nomenclaturas-y-correlaciones-del-mercosur/

## Qué hay hoy: NCM 2002–2026

- **Pregunta de la página:** ¿a qué código de hoy corresponde un código NCM de otro año?
- **Fuente principal:** el **sistema SAREM** de la Secretaría del MERCOSUR. Son 63 versiones de la NCM y las tablas de
  correlación entre versiones seguidas. Los originales están en las releases `nomenclaturas` y `correlaciones`; ver
  `originales/LEEME.md`.
- **Las cuatro enmiendas del SA (2007, 2012, 2017 y 2022)** se revisaron con las tablas oficiales de la **OMA** (Tabla II,
  a 6 dígitos):
  - los vínculos que la OMA registra y le faltan a SAREM se agregan;
  - los vínculos de SAREM sin respaldo de la OMA se marcan (en 2022 no se usan: `datos/vinculos_sarem_no_usados.csv`);
  - cada vínculo agregado o marcado tiene su nota.
- **Estado:** los 6 tramos están listos y controlados. Hay 38 controles contra tablas directas de SAREM (28 completos y
  10 parciales) y 0 diferencias sin explicar.
- **Tipos de cambio:** Igual, Renumerado, Se divide, Se fusiona y Complejo. Se calculan con los datos, no con la marca «ex»
  de SAREM.
- **Casos especiales:**
  - marzo 2019 no tiene versión en SAREM: se arma con la tabla de correlación;
  - la carpeta «49. 2022» es `NCM_2022`;
  - la carpeta «62. FEBRERO 2023» es en realidad febrero 2026;
  - noviembre 2026 no tiene tabla porque tiene los mismos códigos que octubre.
- **Programas, en orden:** `leer_versiones.py` → `leer_oma.py` → `encadenar.py` → `exportar_csv.py` → `excel_mapeo.py`
  (ver «Inicio rápido» en el README). Gráficos: `docs/datawrapper_graficos.py`; ids en `docs/datawrapper_ids.json`.
- **Actualización mensual:** cuando SAREM publica una versión nueva de la NCM y su tabla, se agrega un paso más a la cadena.
  Si no cambian los códigos, alcanza con registrarlo, como pasó con noviembre 2026.

## NALADISA (ALADI): datos y página listos, falta la release

La NALADISA es la nomenclatura de la **ALADI**, basada en el Sistema Armonizado. Sirve para leer las preferencias de los
acuerdos de la ALADI (ACE 35, 36, 58, 59, 62, 72…), que muchas veces están escritas en NALADISA y no en NCM.
Columnas, controles y casos particulares: `datos/LEEME.md`. Originales y carpetas: `originales/LEEME.md`.

**Hecho (30/12/2026, en `main`):**

- **Tablas** (`python/naladisa.py` → `datos/naladisa/`): 8 versiones (NALADI 1983 y NALADISA 1993, 1996, 2002, 2007, 2012, 2017
  y 2022), los 7 pasos entre versiones seguidas y cada código llevado a la NCM de noviembre 2026. El puente con la NCM sale de
  SICONA 2012, 2017 y 2022. Lo que no se confirma por otra ruta está marcado. La tabla de la ALADI de 2017 a 2022 está incompleta: los
  destinos que faltan van como "posible" (columna `vinculo`), salvo los códigos nuevos de 2022 (85.24, 85.49…), que solo tienen nota.
- **Preferencias de Paraguay** (`python/preferencias_aladi.py` → `datos/preferencias_aladi/`): lo que recibe y lo que otorga en
  17 acuerdos (304.168 registros), con sus códigos de la NCM de noviembre 2026. Una tabla por acuerdo y dos por código de la NCM.
  - El ACE 36 que Paraguay otorga, capítulos 31 a 40, sale del consolidado de Bolivia, porque falta en el de Paraguay. Es igual
    en los archivos de Argentina y de Brasil (708 registros).
  - Lo que cada país otorga a Paraguay coincide con lo que Paraguay recibe, salvo 38 códigos del AR.PAR 4 en el archivo de
    Uruguay (capítulos 11 y 20). Se usa el de Paraguay.

- **Página:** sección `#naladisa` de `docs/index.html` (buscador, versión de cada acuerdo, resumen y descargas). Datos:
  `python/web_naladisa.py` → `docs/datos/naladisa.json`. Enlace directo a un código: `?naladisa=01011100&version=1996#naladisa`.
  Las preferencias de los acuerdos no están en la página.

**Falta (con su «listo»):**

- **Release `naladisa`** con los originales. La sube ella desde su PC: zip general, matrices de empalme y 13 zips de preferencias,
   uno por país. No están en el repositorio.

**A tener en cuenta:**

- `www2.aladi.org`, donde están los `.xls` del consolidado, corta la conexión de la nube: los baja ella. `aam.aladi.org` sí abre.
- Los consolidados de los otros 12 países ya están bajados y revisados, sin traducir. Antes de usarlos hay que ajustar el
  programa: en algunas hojas de Argentina, Brasil, Cuba y Venezuela el código está guardado como número y esas filas se saltean.
  Fallas de la fuente: Uruguay (otorga) no trae el ACE 36 en los capítulos 31 a 40 y repite registros de otros acuerdos, y a
  Cuba (recibe) le faltan 143 códigos del ACE 62.

## Relación con otras páginas

- Textos de los acuerdos y sus listas de preferencias: repositorio `textos-acuerdos-paraguay`. La NALADISA sirve para
  traducir esas listas, pero ese repositorio se trabaja en su propio chat.
- Uso real de los acuerdos (DNIT, VUE): `comercio-exterior-paraguay-acuerdos`.
- Listas BK, BIT, LNE y materias primas: `docs/listas.html` de este mismo repositorio, en su propio chat.

## Para revisar más tarde (NO empezar sin pedido)

- **NALADISA 2002, 4823.12.00 y 4823.19.00 (están en el ACE 62, Cuba):** sin destino en la NCM vigente. La tabla de SAREM lleva
  los mismos códigos de la NCM a 4811.41 y 4811.49, pero no se confirmó por otra ruta. Falta decidir si se ponen como dudosos.

- **ACE 18, azúcar 1701.99.00:** el consolidado (NALADISA 1996) lo da como exceptuado y el archivo por acuerdo (NALADISA 2022) le
  pone 100 %. Verificar en el texto del acuerdo.
- **NALADISA contra la OMA a 6 dígitos:** falta ese cruce. Los archivos están en la release «OMA» del repositorio privado `varios`.

## Ideas guardadas (NO empezar sin pedido)

- Traducir a la NCM las preferencias de los otros 12 países de la ALADI.
- Sumar las versiones 1991 y 1992 de la NALADISA (la tabla de la ALADI las trae).
- Sumar los aranceles consolidados de la OMC.
- Completar los aranceles residuales de Paraguay
  (planillas ARANCELES_RESIDUALES_PARAGUAY y TABLAS_DE_CORRELACIONES 2002–2024; usar la versión «_2», porque la otra tiene
  cortado de NCM_2002_01 a NCM_2002_07).
- Si se consiguen las actas del Comité Técnico N.° 1 del MERCOSUR, ajustar las notas de los vínculos SAREM–OMA.
