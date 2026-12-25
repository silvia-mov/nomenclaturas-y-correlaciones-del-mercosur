# Chat de la página «Listas de la nomenclatura» (docs/listas.html)

Leer antes el `CLAUDE.md` de la raíz, que tiene las reglas comunes.
Página: https://silvia-mov.github.io/nomenclaturas-y-correlaciones-del-mercosur/listas.html

## Qué hay hoy

- **Las listas de Paraguay notificadas al MERCOSUR, de 2018 a 2026:**
  - bienes de capital (**BK**);
  - bienes de informática y telecomunicaciones (**BIT**);
  - lista nacional de excepciones (**LNE**);
  - régimen de materias primas (**RMP**).
- **Qué trae cada código:** el arancel nacional vigente y su traducción a la NCM de hoy, hecha con el mapeo de la página
  de correlaciones (`datos/versiones.json` y `datos/cadena.json`).
- **Página:** qué es cada lista, cuántos códigos tuvo cada año, un buscador por código (en qué listas estuvo, con qué
  arancel y a qué código de hoy corresponde) y descargas.
- **Sección «Normas y regímenes con arancel especial»:**
  - qué norma crea cada lista o régimen: BK, BIT, LNE, materias primas, vehículos eléctricos, maquila, zonas francas,
    inversión, turismo de compras, medicamentos y usados;
  - a qué productos llega;
  - una línea de tiempo 1990–2032;
  - una tabla de 39 normas con enlace al PDF.
- **Programas:**
  - `python/listas_notificadas.py` lee los zip de las notificaciones, que vienen de las releases `mercosur_listas` del
    repositorio privado `varios`. Datos en `datos/listas/` y `salidas/Listas_BK_BIT_LNE_RMP.xlsx`.
  - `python/web_listas.py` arma los datos del buscador (`docs/datos/listas.json`) y la NCM vigente en CSV.
  - `python/normas_regimenes.py <lista_release.txt>` arma la sección de normas y regímenes (`datos/listas/normas_regimenes`
    en CSV + Excel).
  - `python/peso_listas_importaciones.py` calcula el peso de las listas en las importaciones; `python/grafico_listas.py`
    hace los gráficos.
  - Los comandos están en el README («Listas de la nomenclatura»).

## Pendientes conocidos

- **Normas sin PDF en la release:** 7 PDF de normas están enlazados a la carpeta `normas/` hasta que Silvia los suba a la
  release `normas_aduanas` del repositorio `comercio-exterior-paraguay-acuerdos`. Cuando estén, volver a correr
  `normas_regimenes.py` con la lista nueva de la release.
- **Notificaciones nuevas:** cuando Paraguay notifique una lista nueva al MERCOSUR, sumarla, volver a correr los dos
  programas y anotar el cambio en el CHANGELOG.
- **NCM nueva:** si la página de correlaciones agrega una versión de la NCM, volver a correr `web_listas.py` para que el
  buscador traduzca a la NCM nueva.

## Cuidados propios de esta página

- **Arancel:** el arancel que se muestra es el notificado o el vigente según la fuente que se cita. Decir siempre de qué
  fecha y de qué norma sale.
- **Traducción a la NCM de hoy:** si un código viejo «se divide» o es «complejo», la traducción es parcial. La página tiene
  que mostrar todos los destinos posibles y no elegir uno.
- **Tono:** describir las listas sin opinar sobre si conviene ampliarlas o reducirlas. Nada de recomendaciones al Gobierno.

## Relación con otras páginas

- Correlaciones NCM (y NALADISA desde el 25/12/2026): `docs/index.html` de este mismo repositorio, en su propio chat.
- Normas de aduana y regímenes (PDF): release `normas_aduanas` de `comercio-exterior-paraguay-acuerdos`.
- Cobros y regímenes especiales: `comercio-exterior-paraguay-acuerdos/regimenes_tributos`, enlazado desde `aduana.html`.
