# Versiones

## Sin publicar

- **Vínculos posibles de la NALADISA:** 1.665 destinos que no figuran en la tabla de la ALADI de 2017 a 2022, pero sí al seguir el código por
  la NCM (SAREM y OMA). Van marcados en `datos/naladisa/` (columna `vinculo`), en `datos/preferencias_aladi/` (columna
  `codigos_ncm_posibles` y signo `?`) y en el buscador. Los vínculos que ya estaban no cambian.
- **Buscador de la NCM:** 401 descripciones mostraban marcas de formato (`<i>`, `<b>`, `<sub>`). Ya no aparecen.
- **Sección NALADISA en la página** (`docs/index.html`): buscador de códigos NALADISA de las 8 versiones con su correspondencia en la
  NCM de noviembre 2026, versión que usa cada acuerdo y descargas. Datos: `python/web_naladisa.py` → `docs/datos/naladisa.json`.
- **Preferencias de los acuerdos de la ALADI** (`python/preferencias_aladi.py`, `datos/preferencias_aladi/`): lo que Paraguay
  recibe y otorga en 17 acuerdos, con cada código de NALADISA llevado a la NCM de noviembre 2026. Una tabla por acuerdo y dos
  tablas por código de la NCM, en CSV y Excel. `python/naladisa.py` lee los originales desde `originales/ALADI/`.
- **NALADISA, 1983 – 2022** (`python/naladisa.py`, `datos/naladisa/`): las 8 versiones de la nomenclatura de la ALADI
  (1983, 1993, 1996, 2002, 2007, 2012, 2017 y 2022), sus 7 pasos entre versiones seguidas, el puente con la NCM de
  Paraguay (SICONA 2012, 2017 y 2022) y cada código llevado a la NCM de noviembre 2026. CSV y Excel. Controles y
  casos dudosos en `datos/LEEME.md`.
- **Sección "Normas y regímenes con arancel especial"** en `docs/listas.html`: qué norma crea cada lista o
  régimen (BK, BIT, LNE, materias primas, vehículos eléctricos, maquila, zonas francas, inversión, turismo de compras,
  medicamentos, usados), a qué productos llega, línea de tiempo 1990–2032 y tabla de 39 normas con enlace al PDF.
  `python/normas_regimenes.py` y `datos/listas/normas_regimenes.csv` / `.xlsx`.
- **Página "Listas de la nomenclatura"** (`docs/listas.html`): qué son las listas BK, BIT, LNE y
  materias primas de Paraguay, cuántos códigos tuvo cada una de 2018 a 2026, un buscador por código
  (en qué listas estuvo, con qué arancel y a qué código de hoy corresponde) y descargas.
- `python/listas_notificadas.py`: lee las notificaciones de Paraguay al MERCOSUR y traduce cada código
  a la NCM vigente con el mapeo. `datos/listas/` y `salidas/Listas_BK_BIT_LNE_RMP.xlsx`.
- `python/web_listas.py`: datos del buscador (`docs/datos/listas.json`) y la NCM vigente en CSV.
- **Tramo 6, julio 2022 – noviembre 2026: el mapeo queda completo.** Cualquier código de enero 2002 a
  noviembre 2026 llega a la NCM de noviembre 2026 (`datos/mapeo_2002_2026.csv`,
  `salidas/Mapeo_NCM_2002-2026.xlsx`). Noviembre 2026 no tiene tabla: mismos códigos que octubre.
- **Controles parciales:** las tablas largas de SAREM que solo traen los códigos que cambian se usan
  como control para esos códigos. 38 controles (28 completos y 10 parciales), 0 sin explicar.
- **Enmiendas 2007 y 2012 revisadas con la OMA:** `leer_oma.py` lee también las tablas SA 2002 → 2007
  y 2007 → 2012, y el texto "subpartidas aplicables de..." del lado del destino. Se aplica la misma
  regla que en 2017: se agregan los cambios que la OMA registra y le faltan a SAREM (1.088 en 2007,
  930 en 2012) y se marcan los vínculos de SAREM sin respaldo (134 y 36).
- Los controles explican cada diferencia con la cadena armada solo con SAREM (0 sin explicar).
- `mapeo_2002_2022.csv` se divide en dos archivos (`mapeo_` y `caminos_`) para que no pese 47 MB.
- **Tramo 5, marzo 2019 – enero 2022** (incluye la VII Enmienda del SA): la cadena llega a enero 2022
  (`datos/mapeo_2002_2022.csv`, `salidas/Mapeo_NCM_2002-2022.xlsx`). Marzo 2019 se arma con la tabla de
  SAREM porque no tiene versión descargada. El paso a enero 2022 se revisa con la OMA (SA 2017 → 2022):
  los vínculos que la OMA no registra no se usan y van a `datos/vinculos_sarem_no_usados.csv`.
- **Corrección:** `leer_oma.py` ahora lee las entradas de la OMA escritas en texto ("subpartidas
  aplicables, en particular de las partidas o capítulos..."). Con eso cambia el paso a enero 2017: los
  vínculos hacia circuitos integrados (85.42) y desde 29.33/29.34 hacia 2939.80 sí tienen respaldo de
  la OMA (sin respaldo quedan 6, antes 42).
- **Tramo 4, julio 2015 – enero 2019** (incluye la VI Enmienda del SA): la cadena llega a enero 2019
  (`datos/mapeo_2002_2019.csv`, `salidas/Mapeo_NCM_2002-2019.xlsx`). El paso a enero 2017 se revisa
  contra la tabla de correlación de la OMA (`python/leer_oma.py`): se agregan los cambios que la OMA
  registra y faltaban, y se marcan los vínculos de SAREM que la OMA no respalda. Nueva columna de
  notas. Los controles separan las diferencias explicadas de las sin explicar (0 sin explicar).
- **Tramo 3, octubre 2010 – enero 2015** (incluye la V Enmienda del SA): la cadena llega a enero 2015
  (`datos/mapeo_2002_2015.csv`, `salidas/Mapeo_NCM_2002-2015.xlsx`). A octubre 2011 → enero 2012 se
  le agregan 19 vínculos hacia 9619.00.00 que faltan en SAREM. 21 controles, 0 diferencias.
- **Tramo 2, noviembre 2006 – enero 2010** (incluye la IV Enmienda del SA): la cadena llega ahora a
  enero 2010 (`datos/mapeo_2002_2010.csv`, `salidas/Mapeo_NCM_2002-2010.xlsx`). Aparece el tipo
  *renumerado*. Controles contra 12 tablas directas de SAREM, 0 diferencias. Para noviembre 2006 →
  enero 2007 se usa la tabla de octubre 2006, porque la de noviembre está incompleta.
- `python/encadenar.py` toma la versión final de la cadena y encuentra solo las tablas de SAREM que sirven de control.
- **Tramo 1, enero 2002 – octubre 2006** (`python/encadenar.py`, `datos/mapeo_2002_2006.csv`,
  `salidas/Mapeo_NCM_2002-2006.xlsx`): 12 versiones de la NCM y 10 tablas de correlación de SAREM
  entre versiones seguidas, encadenadas hasta octubre 2006. Control: la cadena coincide exactamente
  con las tablas directas de SAREM desde enero 2002 hasta enero 2003, julio 2003, enero 2004 y
  julio 2004.
- **Lectura de las 63 versiones de la NCM, 2002–2026** (`python/leer_versiones.py`,
  `datos/versiones.csv`).
