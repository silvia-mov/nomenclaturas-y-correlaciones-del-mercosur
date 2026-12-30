# Datos

Resultados generados con los programas de [`python/`](../python/). Fuente: SAREM (MERCOSUR).

| Archivo | Contenido |
|---|---|
| `versiones.csv` | Las 63 versiones de la NCM, 2002–2026: año, mes y cantidad de códigos de 8 dígitos |
| `mapeo_2002_2026.csv` | Para cada código y período de validez, su código (o códigos) en la NCM de noviembre 2026. Una fila por destino |
| `caminos_2002_2026.csv` | Para cada código y período que cambia: descripción, destinos, camino y notas |
| `cambios_por_paso_2002_2026.csv` | Solo los códigos que cambiaron en cada paso entre versiones seguidas |
| `vinculos_sarem_no_usados.csv` | Vínculos de las tablas de SAREM que no se usan en la cadena, con su motivo |

## Listas de la nomenclatura (`datos/listas/`)

| Archivo | Contenido |
|---|---|
| `listas_notificadas.csv` | Una fila por lista (BK, BIT, LNE, RMP), notificación y código: arancel nacional vigente, versión de la NCM de esa fecha, tipo de cambio y códigos en la NCM vigente |
| `listas_resumen.csv` | Cantidad de códigos de cada lista en cada notificación |
| `ncm_2026_11.csv` | La NCM vigente (noviembre 2026): código, descripción y AEC |

En `listas_notificadas.csv`, la columna `aviso` indica cuando el código no existe en la versión de la NCM
de la fecha de la notificación (por ejemplo, la de enero 2022 todavía usa códigos de la NCM 2017): en
ese caso se tradujo desde la versión más cercana en la que existe. En el régimen de materias primas el
arancel es 0 % dentro del régimen.

## NALADISA (`datos/naladisa/`)

Fuente: ALADI, Acceso a Mercados. Se genera con `python/naladisa.py`. Cada CSV tiene su Excel.

| Archivo | Contenido |
|---|---|
| `naladisa_a_ncm_2026.csv` | Cada código de NALADISA llevado a la NCM de noviembre 2026. Una fila por destino |
| `naladisa_pasos.csv` | Los vínculos de la ALADI entre versiones seguidas, con el tipo de cambio de cada código |
| `puente_ncm_naladisa.csv` | Los vínculos entre la NCM de Paraguay y la NALADISA en 2012, 2017 y 2022 (SICONA) |
| `naladisa_codigos.csv` | Los textos de las 8 versiones. `es_codigo_final` separa los códigos (8 dígitos; 7 en 1983) de los títulos |
| `naladisa_resumen.csv`, `naladisa_resumen_pasos.csv` | Cantidades por versión y por paso |

Columnas de `naladisa_a_ncm_2026.csv`:

| Columna | Qué es |
|---|---|
| `version_naladisa`, `codigo_naladisa` | Versión y código de origen, sin puntos |
| `codigo_ncm`, `version_ncm` | Código de destino en la NCM vigente. Vacío si no tiene destino |
| `n_destinos` | Cuántos códigos de la NCM vigente tiene. Si es más de 1, la correspondencia es parcial |
| `n_destinos_2022` | Cuántos códigos de la NALADISA 2022 tiene |
| `vinculo` | "ALADI" si sale de las tablas de la ALADI; "posible" si no figura en la de 2017 a 2022, pero sí en todas las otras rutas (ver abajo). Los posibles no se cuentan en `n_destinos` |
| `confirmado_otra_ruta` | "sí" si se llega al mismo destino por el puente de 2012 o el de 2017; "no" si solo por el de 2022. Vacío en la versión 2022, que tiene una sola ruta, y en los posibles |

**Controles.**

1. Cada código de una versión tiene destino en la siguiente y cada código nuevo tiene origen, salvo los casos de abajo.
2. Los puentes cubren todos los códigos de la NALADISA de su año. La tabla de 2022 de Paraguay a NALADISA y la de
   NALADISA a Paraguay dicen lo mismo en los capítulos 01 a 90 (0 diferencias). Los capítulos 91 a 97 de ese año salen de la segunda.
3. Los 10.516 códigos de la NCM de noviembre 2026 se alcanzan desde la NALADISA, y ningún destino queda fuera de ella.
4. Entre el 97,8 % y el 98,9 % de los vínculos de cada versión se confirma por otra ruta (puente de 2012 o de 2017).

5. La tabla del MERCOSUR en SICONA dice casi lo mismo que la de Paraguay: en 2022, 11.437 de 11.490 vínculos son iguales. Con la del
   MERCOSUR no se agrega ningún destino y saldrían entre 53 y 117 por versión.
6. Los códigos NCM que citan las observaciones del ACE 18: en NALADISA 2022, 657 de 666 citas coinciden; en NALADISA 1996, 740 de las
   790 que se pueden controlar (en 527 de ellas solo faltan códigos nuevos de 2022), 43 coinciden en parte y 7 no.

**Vínculos posibles.** La tabla de la ALADI de 2017 a 2022 trae menos vínculos que las de SAREM y la OMA para la misma enmienda. Los
destinos que faltan y aparecen en todas las otras rutas (puentes de 2012 y 2017, seguidos por la NCM) están marcados como "posible": entre
164 y 396 por versión, 1.665 en total. Por ejemplo, la ALADI lleva 6815.10.00 solo a 6815.19.00, y por la NCM también va a 6815.11.00,
6815.12.00 y 6815.13.00.

No se listan unos 10.900 vínculos por versión hacia códigos que la enmienda de 2022 creó con una parte de muchísimos otros: 85.24 y
8529.90.50 (pantallas planas), 85.49 (residuos electrónicos), 8541.51, 8541.59 y 9021.10.91.

**Casos dudosos o particulares** (en la columna `nota` cuando corresponde). No se completó ningún vínculo por cuenta propia.

- **1983:** 236 códigos del texto no están en la tabla de la ALADI. 216 terminan en 0 y parecen títulos de grupo, 18 son
  especiales del capítulo 99 y 2 son dudosos (2302099 y 8501699).
- **2002:** 4823.12.00 y 4823.19.00 no tienen destino en la tabla de la ALADI. Los mismos códigos de la NCM van a 4811.41 y
  4811.49 según SAREM. Quedan sin destino y marcados como dudosos.
- **2012:** el Excel de textos trae 2941.20.10 y 2941.20.90, de la versión 2007, junto con 2941.20.00, que los reemplaza.
  No se cuentan. En SICONA 2012, los códigos de la NCM 2935.00.23 y 2935.00.24 figuran sin correspondencia.
- **2022:** los 6 códigos de la partida 85.24 (módulos de pantalla plana) figuran sin origen en 2017.
- **1983 → 1993 y 1993 → 1996:** 14 códigos están marcados como parciales (ex), pero la tabla trae un solo destino.
- **Capítulo 99, 1993 → 1996:** los códigos especiales no se usan, porque no están en los textos de las versiones.
- **SICONA 2017** coincide con la NCM de enero 2019, salvo cinco códigos (3923.30.10, 3923.30.90, 9021.90.12, 9021.90.13 y
  9021.90.80), que se siguen desde la versión más cercana en la que existen. Los de 2012 siguen a la NCM de abril 2012.

## Preferencias de los acuerdos (`datos/preferencias_aladi/`)

Fuente: ALADI, consolidado de preferencias de Paraguay (archivos consultados el 30/12/2026; no indican su fecha de actualización).
Se genera con `python/preferencias_aladi.py`. Cada CSV tiene su Excel.

| Archivo | Contenido |
|---|---|
| `por_acuerdo/<acuerdo>.csv` | Cada registro del consolidado con sus códigos de la NCM de noviembre 2026. 17 acuerdos |
| `preferencias_recibe_por_ncm.csv` | Una fila por código de la NCM y una columna por acuerdo y país: lo que Paraguay recibe |
| `preferencias_otorga_por_ncm.csv` | Lo mismo, para lo que Paraguay otorga |
| `resumen_preferencias.csv` | Registros y códigos (`total`) por acuerdo, sentido y país |

Columnas de `por_acuerdo/`:

| Columna | Qué es |
|---|---|
| `sentido`, `socio` | "recibe" (el socio da la preferencia a Paraguay) u "otorga" (Paraguay se la da al socio) |
| `version_naladisa`, `codigo_naladisa`, `descripcion` | Código tal como está en el acuerdo. La versión 1983 es la NALADI |
| `nivel` | 1, 2, 3...: un mismo código puede tener varios registros, cada uno para una parte de sus productos |
| `estado` | "preferencia", "arancel residual", "excluido", "no aplica" o "ver observaciones" (la fuente no trae porcentaje) |
| `preferencia_porcentual` | Rebaja sobre el arancel, en %. 100 es arancel 0 |
| `arancel_residual` | Arancel acordado, en %, en los acuerdos que no usan porcentaje de rebaja |
| `n_destinos`, `codigos_ncm_2026` | Cuántos y cuáles códigos de la NCM vigente le corresponden. Si hay más de 1, la correspondencia es parcial |
| `destinos_sin_confirmar` | Cuántos de esos destinos no se confirman por otra ruta (ver la sección NALADISA) |
| `codigos_ncm_posibles` | Códigos de la NCM que no figuran en la tabla de la ALADI de 2017 a 2022 y son posibles (ver la sección NALADISA). No se cuentan en `n_destinos` |
| `observaciones` | Texto de la ALADI, sin interpretar: cronogramas, cupos, productos incluidos o excluidos |

Cómo leer las tablas por NCM:

- `100`: todos los códigos de NALADISA que llegan a ese código tienen 100 %. `20 a 100`: varían.
- `hasta 100`: alguno de esos códigos no tiene preferencia en el acuerdo. `arancel 0`: acuerdos con arancel residual.
- `*`: hay observaciones que pueden limitar el producto, el cupo o las condiciones. Hay que leerlas en `por_acuerdo/`.
- `?`: hay vínculos posibles que pueden cambiar ese valor. `hasta 100?` puede ser un valor que sale solo de ellos.
- Vacío: no figura en ese acuerdo.

**Controles.** Todos los códigos figuran en los textos de su versión. Las preferencias coinciden con los archivos por acuerdo de la
ALADI en el ACE 13 A, 58 (recibe), 62 (recibe) y 72 (recibe). En los demás comparados hay pocas diferencias: ACE 74, 17 registros (25 % en
el consolidado y 100 % en el otro archivo); ACE 59, 40 (sin porcentaje en el consolidado y 0 en el otro); ACE 35, 4 y AAP.R 38, 41
que están en uno solo. Se usa el consolidado.

**Casos particulares.**

- **ACE 36 (Bolivia), lo que Paraguay otorga:** el archivo de los capítulos 31 a 40 no trae este acuerdo. Esos 699 códigos se toman del
  consolidado de Bolivia, de lo que recibe del MERCOSUR, que en los demás capítulos es idéntico (5.892 registros, 0 diferencias).
- **ACE 18:** el consolidado está en NALADISA 1996. La ALADI tiene otro archivo de este acuerdo en NALADISA 2022, que no se usa aquí.
  Llevados los dos a la NCM vigente, coinciden 8.196 de los 8.322 códigos con un solo origen en ambos. Casi todas las diferencias son por
  el aviso del sector automotor. En el azúcar, 1701.99.00 figura exceptuado en el consolidado y con 100 % en el otro archivo.
- **ACE 62:** 4823.12.00 y 4823.19.00 no tienen destino (ver la sección NALADISA).
- **AR.PAR 4, lo que Paraguay otorga a Perú:** la fuente trae un porcentaje y la nota "Preferencia no aplicable a Perú". Se pone "no aplica".
- Los textos de la ALADI a veces unen o cortan palabras al final de un renglón. Se copian como están.

Estas tablas no tienen valor legal: la preferencia de un producto se rige por el texto del acuerdo y sus protocolos.

## Columnas de `mapeo_2002_2026.csv`

| Columna | Qué es |
|---|---|
| `codigo` | Código NCM de 8 dígitos, sin puntos |
| `valido_desde`, `valido_hasta` | Versiones (por ejemplo `NCM_2002_1` = enero 2002) entre las que el código llega a los mismos destinos |
| `tipo_cambio` | igual, renumerado, se divide, se fusiona, complejo |
| `codigo_final` | Código de destino en la última versión de la cadena (una fila por destino) |
| `version_final` | Última versión de la cadena (hoy `NCM_2026_11`, noviembre 2026) |
| `n_destinos` | Cuántos destinos tiene el código |
| `con_notas` | "sí" si el camino usa vínculos agregados o sin respaldo de la OMA (el detalle está en `caminos_2002_2026.csv`) |

`caminos_2002_2026.csv` repite `codigo`, `valido_desde`, `valido_hasta` y `tipo_cambio`, y agrega la
descripción, los destinos, el camino (en qué paso cambió y cómo) y las notas. Solo trae los códigos que
cambian.

Los archivos `datos/*.json` son intermedios y no se publican: se regeneran con los programas. Entre
ellos, `oma_2012_2017.json` y `oma_2017_2022.json` (las tablas de la OMA leídas por `python/leer_oma.py`).
