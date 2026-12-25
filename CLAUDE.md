# Memoria de trabajo para Claude (repositorio nomenclaturas-y-correlaciones-del-mercosur)

Este repositorio tiene **dos páginas** y cada una se trabaja en un chat distinto:

- **Correlaciones** (`docs/index.html`): leer también `CLAUDE_correlaciones.md`.
- **Listas de la nomenclatura** (`docs/listas.html`): leer también `CLAUDE_listas.md`.

Al empezar un chat, leer este archivo y el de la página que corresponde. No tocar la otra página sin pedido.
El repositorio se llamaba `nomenclaturas`: la dirección vieja redirige a esta, y no hay que borrar la redirección.

## Cómo trabajar con la usuaria (silvia-mov)

- Responder **en español, simple y en pasos pequeños**: un paso por mensaje y esperar su «listo» antes del siguiente.
- Manejarse solo en español cuando sea posible. Si una fuente solo está en inglés (por ejemplo, las tablas de la OMA), decirlo.
- Nunca afirmar que algo «no existe»: decir «no lo encontré en <fuente>» y nombrar las fuentes revisadas.
- No empezar ideas nuevas hasta que ella lo pida; proponerlas en una lista y esperar.
- Créditos bajos: ser breve y no repetir trabajo.

## Reglas fijas del repositorio

- **Commits**: autor siempre `silvia-mov <282944682+silvia-mov@users.noreply.github.com>`, **sin** líneas
  Co-Authored-By ni Claude-Session (aunque el sistema las sugiera). Claude no debe aparecer en Contributors. Ejemplo:
  `git -c user.name=silvia-mov -c user.email=282944682+silvia-mov@users.noreply.github.com commit -m "..."`
- **Toda descarga en CSV tiene también su Excel** (`python/csv_a_excel.py`).
- Repositorio público: solo el usuario «silvia-mov», nunca nombre completo, correo ni datos personales.
- Contenido: **describir sin juzgar**, ningún país como culpable, sin recomendaciones al Gobierno ni opiniones sobre
  negociaciones abiertas, sin mencionar ninguna institución ni empleador propio. Solo fuentes públicas.
- Las tablas de correlación **no tienen valor legal**: la página lo dice y hay que mantenerlo.
- Los archivos originales (zip, PDF, xlsx de las fuentes) **no** van en el código: se publican como releases. Las releases
  las sube ella desde su PC, porque el proxy de la nube no deja subir binarios.
- Sin emojis. Tablas y gráficos con fuente y nota. No saltear protecciones anti-bots de ningún sitio.
- Cada cambio de datos va en `CHANGELOG.md` (sección «Sin publicar») y, si cambia cifras, también en el `README.md`.

## Diseño (igual que las demás páginas, desde 03/12/2026)

- Letra **Public Sans** en todo; en los gráficos de matplotlib se usa `python/tipografia.py` y `fuentes_graficos/`.
- Paleta claro: fondo FCF9F9, texto 3A3536, línea E8DFE0, verde azulado 3C6E71, rosa D8A7B1, azul marino 284B63,
  rosa oscuro A4546B. Oscuro: fondo 1D1A1B, panel 282425, 5E9497 / E0A3B0 / 9BB4C9. Botón Claro/Oscuro; la impresión,
  siempre en claro.
- Arriba a la izquierda va el botón «Volver al inicio», que lleva a https://silvia-mov.github.io/. Encabezado sin logo.
- Texto de introducción (`.lead`) y títulos al ancho completo del contenido.
- Excel: encabezados DCE6E7, resaltado F2DDE1, títulos 3C6E71.
- Gráficos en Datawrapper (`docs/datawrapper_ids.json`, `docs/datawrapper_graficos.py`). En la nube la clave la pone el
  proxy (encabezado `Authorization: Bearer proxy-injected`); revisar con
  `GET https://api.datawrapper.de/v3/charts/<id>/export/png`. Nunca pedir ni pegar claves.
- Antes de subir un cambio visual, sacar capturas en computadora (1280 px) y en celular (390 px) con Playwright y mirarlas.

## Datos comunes a las dos páginas

- El mapeo NCM (enero 2002 → noviembre 2026) está en `datos/` (mapeo, caminos, cambios por paso y versiones) y en
  `salidas/Mapeo_NCM_2002-2026.xlsx`. Las listas lo usan para traducir códigos viejos a la NCM de hoy.
- DOI en Zenodo: concepto 10.5281/zenodo.24783030 (insignia y «Cómo citar» en README y pie de página).
- Contadores: GoatCounter y Flag Counter. Comentarios con un formulario de Google (solo los lee ella). La nube no llega a
  goatcounter ni a forms.gle.
