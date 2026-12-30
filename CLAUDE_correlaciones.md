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

## Nuevo en este chat: NALADISA (pedido del 25/12/2026)

La NALADISA es la nomenclatura de la **ALADI**, basada en el Sistema Armonizado. Sirve para leer las preferencias de los
acuerdos de la ALADI (ACE 35, 36, 58, 59, 62, 72…), que muchas veces están escritas en NALADISA y no en NCM.

Plan propuesto. No empezar sin su «listo», y avanzar un paso por mensaje:

1. **Inventario de fuentes.**
   - Qué versiones publica la ALADI: NALADISA 93, 96, 2002, 2007, 2012, 2017 y 2022, según las enmiendas del SA.
   - Si hay tablas de correlación oficiales entre versiones de NALADISA y entre NALADISA y NCM.
   - Dónde están (sitio de la ALADI) y si se pueden bajar desde la nube. Si un sitio bloquea la nube, lo baja Cowork en
     la PC de Silvia o ella a mano; nunca saltear la protección.
   - Anotar cada fuente con su dirección y fecha de consulta.
2. **Originales a releases.** Ella sube los archivos a una release nueva (por ejemplo `naladisa`). En el código va solo
   lo que se lee de ellos.
3. **Leer y encadenar.** Usar la misma lógica que para la NCM:
   - versiones → tablas entre versiones seguidas → cadena → tipo de cambio;
   - controles: cada código que desaparece tiene destino y cada código que aparece tiene origen;
   - en los pasos de enmienda, revisar con la OMA, que ya está en `originales/oma/` o en la release «OMA» del repositorio
     privado `varios`.
4. **Puente NALADISA ↔ NCM.** Usar la tabla oficial si existe. Si no existe, comparar a 6 dígitos (las dos siguen al SA)
   y marcar los casos de 8 dígitos que no se pueden asegurar. Nunca inventar una correspondencia: lo dudoso se marca como
   dudoso.
5. **Página.** Agregar una sección o pestaña NALADISA en la misma página (buscador por código, tipos de cambio, descargas
   CSV + Excel), con fuente y nota, y una línea en el README y en el CHANGELOG.

## Relación con otras páginas

- Textos de los acuerdos y sus listas de preferencias: repositorio `textos-acuerdos-paraguay`. La NALADISA sirve para
  traducir esas listas, pero ese repositorio se trabaja en su propio chat.
- Uso real de los acuerdos (DNIT, VUE): `comercio-exterior-paraguay-acuerdos`.
- Listas BK, BIT, LNE y materias primas: `docs/listas.html` de este mismo repositorio, en su propio chat.

## Para revisar más tarde (NO empezar sin pedido)

- **NALADISA 2002, 4823.12.00 y 4823.19.00 (están en el ACE 62, Cuba):** sin destino en la NCM vigente. La tabla de SAREM lleva
  los mismos códigos de la NCM a 4811.41 y 4811.49, pero no se confirmó por otra ruta. Falta decidir si se ponen como dudosos.

## Ideas guardadas (NO empezar sin pedido)

- Completar los aranceles residuales y traducir los códigos de las listas de preferencias a la NCM 2024/2026
  (planillas ARANCELES_RESIDUALES_PARAGUAY y TABLAS_DE_CORRELACIONES 2002–2024; usar la versión «_2», porque la otra tiene
  cortado de NCM_2002_01 a NCM_2002_07).
- Si se consiguen las actas del Comité Técnico N.° 1 del MERCOSUR, ajustar las notas de los vínculos SAREM–OMA.
