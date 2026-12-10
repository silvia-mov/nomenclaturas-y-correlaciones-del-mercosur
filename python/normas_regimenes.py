"""Sección «Normas y regímenes con arancel especial» de docs/listas.html.

Arma la tabla de normas (datos/listas/normas_regimenes.csv y su Excel) y escribe en la página, entre las marcas
<!-- normas-regimenes:inicio --> y <!-- normas-regimenes:fin -->, la explicación, el mapa
norma -> régimen -> productos y la línea de tiempo.

Los PDF están en la release «normas_aduanas» del repo comercio-exterior-paraguay-acuerdos. Si un archivo todavía no se
subió a la release pero está en la carpeta normas/ de ese repo, se enlaza ahí.

Uso:
    python python/normas_regimenes.py [lista_de_archivos_de_la_release.txt]
(el txt es opcional: una línea por archivo de la release; si no se da, se consulta con `gh api`)
"""
import csv
import html
import json
import re
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
PAGINA = RAIZ / "docs" / "listas.html"
CSV = RAIZ / "datos" / "listas" / "normas_regimenes.csv"
REPO = "silvia-mov/comercio-exterior-paraguay-acuerdos"
REL = f"https://github.com/{REPO}/releases/download/normas_aduanas/"
CARPETA = f"https://github.com/{REPO}/raw/main/normas/"
NM = "https://github.com/silvia-mov/normativa-mercosur/blob/main/decisiones/"

# Regímenes: clave, nombre, tipo, beneficio, productos, fin conocido (año) o None
REGIMENES = [
    ("BK", "Bienes de capital", "lista", "Arancel más bajo que el común, muchas veces 0%.",
     "1.257 códigos (enero 2026), sobre todo de los capítulos 84, 85 y 90.", 2030),
    ("BIT", "Informática y telecomunicaciones", "lista", "Arancel propio, distinto del común.",
     "361 códigos (enero 2026): computadoras, equipos de comunicación y componentes.", 2030),
    ("LNE", "Lista nacional de excepciones", "lista", "Arancel distinto del común, más alto o más bajo.",
     "715 códigos (enero 2026), de cualquier capítulo.", 2030),
    ("RMP", "Materias primas", "lista", "Arancel 0% para insumos de la industria, con autorización.",
     "683 códigos (lista 2025).", None),
    ("ELEC", "Vehículos eléctricos", "regimen", "Sin Impuesto Aduanero ni IVA.",
     "Vehículos eléctricos (8703 y 8711.60), repuestos del motor eléctrico, baterías y equipos de recarga; los híbridos, por la Ley 4601/2012.", 2032),
    ("MAQ", "Maquila", "regimen", "Importación temporal sin tributos de lo que se usa para producir y exportar.",
     "Cualquier capítulo.", None),
    ("ZF", "Zonas francas", "regimen", "Sin tributos aduaneros al entrar; impuesto de zona franca del 0,5%.",
     "Cualquier capítulo.", None),
    ("INV", "Inversión", "regimen", "Sin Impuesto Aduanero (a veces también sin IVA) para proyectos aprobados.",
     "Bienes de capital del proyecto y sus insumos.", None),
    ("TUR", "Turismo de compras", "regimen", "IVA especial para vender a turistas extranjeros.",
     "Bienes de la lista del Decreto 2063/2024, en 6 ciudades.", None),
    ("MED", "Medicamentos", "regimen", "Sin tributos aduaneros ni internos.",
     "Insulina, hipoglucemiantes, reactivos, jeringas y oncológicos.", None),
    ("USA", "Usados", "regimen", "Permite importar bienes usados de hasta 10 años.",
     "Vehículos y maquinaria agrícola y de construcción (capítulos 84 y 87).", None),
]
NOMBRE = {k: n for k, n, *_ in REGIMENES}

# Normas: fecha (AAAA-MM-DD o AAAA), norma, regímenes, qué hace, archivo (nombre en la release), archivo en la carpeta
# normas/ si todavía no está en la release, otra fuente (URL)
NORMAS = [
    ("1990", "Ley 60/1990", "INV", "Incentivos a la inversión; la reemplaza la Ley 7548/2025", "", "",
     "https://www.bacn.gov.py/leyes-paraguayas/2401"),
    ("1992-12-03", "Ley 77/1992", "MED", "Exonera la insulina, los productos para la diabetes y los oncológicos",
     "Ley_77-1992_Exoneracion_Insulina_y_Medicamentos_Oncologicos.pdf", "", ""),
    ("1993-11-11", "Decreto 1053/1993", "RMP", "Base del régimen de materias primas", "", "", ""),
    ("1995-01-16", "Ley 523/1995", "ZF", "Autoriza y establece el régimen de zonas francas", "F29_Ley_523-1995_Zonas_Francas.pdf", "", ""),
    ("1996-11-29", "Decreto 15.554/1996", "ZF", "Reglamenta la Ley 523/1995",
     "F29_Decreto_15554-1996_Reglamenta_Ley_523_Zonas_Francas.pdf", "Decreto_15554_1996_Zonas_Francas.pdf", ""),
    ("1997-02-27", "Decreto 16.416/1997", "RMP", "Modifica el régimen de materias primas", "F43_Decreto_16416-1997_Materias_Primas.pdf", "", ""),
    ("1997-05-13", "Ley 1064/1997", "MAQ", "Industria maquiladora de exportación; la reemplaza la Ley 7547/2025", "F46_Ley_1064-1997_Maquila.pdf", "", ""),
    ("2000-07-17", "Decreto 9585/2000", "MAQ", "Reglamenta la Ley 1064/1997",
     "F46_Decreto_9585-2000_Reglamento_Maquila.pdf", "Decreto_9585_2000_maquila.pdf", ""),
    ("2000-12-29", "Decreto 11.771/2000", "RMP", "Modifica el art. 12 del Decreto 1053/1993 y el art. 4 del 16.416/1997",
     "F43_Decreto_11771-2000_Materias_Primas.pdf", "Decreto_11771_2000_Materias_Primas.pdf", ""),
    ("2002-08-12", "Decreto 18.260/2002", "LNE BK BIT", "Arancel Externo Común con anexos de excepciones, bienes de capital e informática", "", "", ""),
    ("2002-11-08", "Ley 2018/2002", "USA", "Libre importación de bienes usados", "Ley_2018-2002_Importacion_Vehiculos_y_Maquinarias_Usados.pdf", "", ""),
    ("2002-11-22", "Decreto 19.461/2002", "ZF", "Reglamento de funcionamiento y operación de las zonas francas",
     "F29_Decreto_19461-2002_Reglamento_Zonas_Francas.pdf", "Decreto_19461_2002_Zonas_Francas.pdf", ""),
    ("2003-06-10", "Decreto 21.309/2003", "ZF", "Modifica los Decretos 15.554/1996, 19.461/2002 y 20.395/2003",
     "F29_Decreto_21309-2003_Modifica_Decretos_Zonas_Francas.pdf", "Decreto_21309_2003_Zonas_Francas.pdf", ""),
    ("2004-05-12", "Decreto 2545/2004", "BIT", "Lista de bienes de informática y telecomunicaciones", "", "", ""),
    ("2005-12-30", "Decreto 6.957/2005", "RMP", "Modifica el art. 3 del Decreto 11.771/2000", "", "", ""),
    ("2007-01-08", "Decreto 8850/2007", "LNE BK BIT", "Pone en vigencia el AEC de la Res. GMC 70/2006 y reúne las listas en un solo decreto (el PDF no trae los anexos)",
     "F68_Decreto_8850-2007_AEC_y_listas_sin_anexos.pdf", "Decreto_8850_2007_AEC_y_listas.pdf", ""),
    ("2007", "Decreto 11.525/2007", "RMP", "Modifica el art. 1 del Decreto 6.957/2005",
     "F43_Decreto_11525-2007_Prorroga_Materias_Primas.pdf", "Decreto_11525_2007_Prorroga_Materias_Primas.pdf", ""),
    ("2009-06-26", "Decreto 2339/2009", "BK", "Modifica los aranceles de los bienes de capital del Decreto 8850/2007",
     "F69_Decreto_2339-2009_Modifica_Aranceles_BK_Dec_8850-2007.pdf", "", ""),
    ("2010", "Decreto 4913/2010", "LNE BK", "Actualiza las excepciones y los bienes de capital", "F70_Decreto_4913-2010_LNE_y_BK.pdf", "", ""),
    ("2010", "Decreto 5241/2010", "LNE BK BIT", "Arancel Externo Común, antecedente de las listas actuales", "F21_Decreto_5241-2010_AEC.pdf", "", ""),
    ("2011", "Decreto 6118/2011", "MAQ", "Maquila virtual", "F52_Decreto_6118-2011_Maquila_Virtual.pdf", "", ""),
    ("2012-04-30", "Ley 4601/2012", "ELEC", "Exonera los vehículos eléctricos e híbridos", "F26_Ley_4601-2012_Incentivos_Vehiculos_Electricos.pdf", "", ""),
    ("2013", "Decreto 11.288/2013", "ELEC", "Reglamenta la Ley 4601/2012", "F26_Decreto_11288-2013_Reglamento_Ley_4601_Vehiculos_Electricos.pdf", "", ""),
    ("2014-05-22", "Ley 5183/2014", "ELEC", "Modifica la Ley 4601/2012", "F26_Ley_5183-2014_Modifica_Ley_4601_Vehiculos_Electricos.pdf", "", ""),
    ("2019-06-13", "Decreto 1931/2019", "TUR", "Régimen anterior de turismo de compras; lo deroga el Decreto 2063/2024", "", "",
     "https://www.dnit.gov.py/web/portal-institucional/normativas1"),
    ("2021", "Decisión CMC 08/21", "BK BIT", "El MERCOSUR autoriza las listas de bienes de capital e informática hasta 2030", "", "",
     NM + "2021/DEC_008-2021_ES_texto_bienes-de-capital-y-bienes-de-informatica-y.txt"),
    ("2021", "Decisión CMC 11/21", "LNE", "El MERCOSUR autoriza la lista de excepciones hasta 2030", "", "",
     NM + "2021/DEC_011-2021_ES_texto_modificacion-de-la-decision-cmc-n-58-10.txt"),
    ("2022", "Decreto 8664/2022", "RMP", "Prorroga el Decreto 11.771/2000", "F43_Decreto_8664-2022_Prorroga_Dec_11771-2000_Materias_Primas.pdf", "", ""),
    ("2022-10-25", "Ley 6925/2022", "ELEC", "Transporte eléctrico: exoneración por 10 años", "F26_Ley_6925-2022_Incentivos_Transporte_Electrico.pdf", "", ""),
    ("2024-07-09", "Decreto 2063/2024", "TUR", "Crea el régimen de turismo de compras en 6 ciudades", "F47_Decreto_2063-2024_Turismo_de_Compras.pdf", "", ""),
    ("2024-07-18", "Decreto 2167/2024", "TUR", "Rectifica el art. 11 del Decreto 2063/2024", "F47_Decreto_2167-2024_Rectifica_art_11_Dec_2063_Turismo_de_Compras.pdf", "", ""),
    ("2025-01-16", "Decreto 3237/2025", "TUR", "Modifica los arts. 4 y 25 del Decreto 2063/2024", "F47_Decreto_3237-2025_Modifica_Dec_2063_Turismo_de_Compras.pdf", "", ""),
    ("2025-03-24", "RG DNIT 26/2025", "TUR", "Inscripción en el registro del régimen, válida por 2 años", "F47_RG_DNIT_26-2025_Inscripcion_Turismo_de_Compras.pdf", "", ""),
    ("2025", "Decisión CMC 01/25", "LNE", "Repite el tope de 649 códigos y agrega hasta 50 temporarios", "", "",
     NM + "2025/DEC_001-2025_ES_texto_modificacion-de-la-decision-cmc-n-58-10.txt"),
    ("2025-09-08", "Ley 7547/2025", "MAQ", "Nuevo régimen de maquila", "F36_Ley_7547-2025_Regimen_de_Maquila.pdf", "", ""),
    ("2025-09-08", "Ley 7548/2025", "INV", "Nuevo régimen de inversión; deroga la Ley 60/1990", "F27_Ley_7548-2025_Incentivos_Fiscales_Inversion.pdf", "", ""),
    ("2026", "Decreto 5432/2026", "INV", "Reglamenta la Ley 7548/2025", "F27_Decreto_5432-2026_Reglamento_Ley_7548_Inversion.pdf", "", ""),
    ("2026", "Decreto 5714/2026", "MAQ", "Reglamenta la Ley 7547/2025", "F36_Decreto_5714-2026_Reglamento_Ley_7547_Maquila.pdf", "", ""),
    ("2026", "Decreto 6818/2026", "LNE", "Incorpora la Decisión CMC 01/25: nueva lista de excepciones", "F19_Decreto_6818-2026_Dec_CMC_01-25_Excepciones.pdf", "", ""),
]

MESES = ["ene.", "feb.", "mar.", "abr.", "may.", "jun.", "jul.", "ago.", "sep.", "oct.", "nov.", "dic."]


def archivos_release(ruta=None):
    if ruta:
        return {l.strip() for l in open(ruta, encoding="utf-8") if l.strip()}
    r = subprocess.run(["gh", "api", f"repos/{REPO}/releases/tags/normas_aduanas", "--jq", ".assets[].name"],
                       capture_output=True, text=True, check=True)
    return set(r.stdout.split())


def enlace(n, en_release):
    _, _, _, _, arch, carpeta, otra = n
    if arch and arch in en_release:
        return REL + arch, "PDF"
    if carpeta:
        return CARPETA + carpeta, "PDF"
    if otra:
        return otra, "texto" if otra.endswith(".txt") else "web"
    return "", ""


def fecha_txt(f):
    if len(f) == 4:
        return f
    a, m, d = f.split("-")
    return f"{int(d)} {MESES[int(m) - 1]} {a}"


def e(s):
    return html.escape(s, quote=True)


def tabla_csv(en_release):
    CSV.parent.mkdir(parents=True, exist_ok=True)
    with open(CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["fecha", "norma", "regimen", "que_hace", "archivo", "fuente"])
        for n in NORMAS:
            url, _ = enlace(n, en_release)
            arch = url.rsplit("/", 1)[-1] if url.startswith(("https://github.com/" + REPO)) else ""
            fuente = url if url else "sin texto publicado encontrado"
            w.writerow([n[0], n[1], "; ".join(NOMBRE[k] for k in n[2].split()), n[3], arch, fuente])


def mapa(en_release):
    filas = []
    for k, nombre, tipo, benef, prods, fin in REGIMENES:
        chips = []
        for n in NORMAS:
            if k not in n[2].split():
                continue
            url, _ = enlace(n, en_release)
            t = e(f"{n[1]} ({fecha_txt(n[0])}): {n[3]}")
            if url:
                chips.append(f'<a class="nr-chip" href="{e(url)}" title="{t}">{e(n[1])}</a>')
            else:
                chips.append(f'<span class="nr-chip sin" title="{t} (sin texto encontrado)">{e(n[1])}</span>')
        hasta = f' <span class="nr-fin">hasta {fin}</span>' if fin else ""
        filas.append(
            f'<div class="nr-fila" data-reg="{k}">'
            f'<div class="nr-normas">{"".join(chips)}</div>'
            f'<div class="nr-flecha" aria-hidden="true"></div>'
            f'<div class="nr-reg {tipo}"><b>{e(nombre)}</b>{hasta}<span>{e(benef)}</span></div>'
            f'<div class="nr-flecha" aria-hidden="true"></div>'
            f'<div class="nr-prod">{e(prods)}</div></div>')
    return "\n".join(filas)


def linea_tiempo(en_release):
    a0, a1, hoy = 1990, 2032, 2026
    W, izq, der, alto, arr = 940, 225, 44, 26, 28
    x = lambda a: izq + (a - a0) / (a1 - a0) * (W - izq - der)
    H = arr + alto * len(REGIMENES) + 8
    p = [f'<svg class="nr-svg" viewBox="0 0 {W} {H}" role="img" aria-label="Línea de tiempo de las normas de cada régimen, de 1990 a 2032">']
    for a in range(a0, a1 + 1, 5):
        p.append(f'<line x1="{x(a):.1f}" y1="{arr - 6}" x2="{x(a):.1f}" y2="{H - 4}" style="stroke:var(--line)"/>'
                 f'<text x="{x(a):.1f}" y="{arr - 12}" text-anchor="middle" class="nr-eje">{a}</text>')
    p.append(f'<line x1="{x(hoy):.1f}" y1="{arr - 6}" x2="{x(hoy):.1f}" y2="{H - 4}" style="stroke:var(--accent);stroke-dasharray:3 3"/>'
             f'<text x="{x(hoy) + 4:.1f}" y="{H - 6}" class="nr-eje" style="fill:var(--accent)">hoy</text>')
    for i, (k, nombre, tipo, _, _, fin) in enumerate(REGIMENES):
        y = arr + alto * i + alto / 2
        color = "var(--s1)" if tipo == "lista" else "var(--s3)"
        anios = []
        for n in NORMAS:
            if k in n[2].split():
                anios.append((int(n[0][:4]) + (int(n[0][5:7]) - 0.5) / 12 if len(n[0]) > 4 else int(n[0][:4]) + .5, n))
        ini = min(a for a, _ in anios)
        g = [f'<g class="nr-carril" data-reg="{k}"><text x="{izq - 10}" y="{y + 4:.1f}" text-anchor="end" class="nr-nom">{e(nombre)}</text>',
             f'<line x1="{x(ini):.1f}" y1="{y:.1f}" x2="{x(hoy):.1f}" y2="{y:.1f}" style="stroke:{color};stroke-width:6;opacity:.28;stroke-linecap:round"/>']
        if fin:
            g.append(f'<line x1="{x(hoy):.1f}" y1="{y:.1f}" x2="{x(fin):.1f}" y2="{y:.1f}" style="stroke:{color};stroke-width:2.5;stroke-dasharray:4 4"/>'
                     f'<text x="{x(fin) + 5:.1f}" y="{y + 4:.1f}" class="nr-eje">{fin}</text>')
        for a, n in anios:
            url, _ = enlace(n, en_release)
            t = e(f"{n[1]} ({fecha_txt(n[0])}): {n[3]}")
            relleno = color if url else "var(--panel)"
            c = f'<circle cx="{x(a):.1f}" cy="{y:.1f}" r="5.5" style="fill:{relleno};stroke:{color};stroke-width:2"><title>{t}</title></circle>'
            g.append(f'<a href="{e(url)}">{c}</a>' if url else c)
        g.append("</g>")
        p.append("".join(g))
    p.append("</svg>")
    return "".join(p)


def cronologia(en_release):
    filas = []
    for n in sorted(NORMAS, key=lambda n: n[0]):
        url, tipo = enlace(n, en_release)
        nom = f'<a href="{e(url)}">{e(n[1])}</a>' if url else e(n[1])
        regs = " ".join(f'<span class="tag">{e(k if k in ("BK", "BIT", "LNE", "RMP") else NOMBRE[k])}</span>' for k in n[2].split())
        filas.append(f'<tr data-reg="{n[2]}"><td>{fecha_txt(n[0])}</td><td>{nom}</td><td class="nr-reg-td">{regs}</td><td class="nr-txt">{e(n[3])}</td></tr>')
    return "\n".join(filas)


def seccion(en_release):
    botones = '<button type="button" class="nr-btn activo" data-f="todos">Todos</button>' + "".join(
        f'<button type="button" class="nr-btn" data-f="{k}">{e(k if k in ("BK", "BIT", "LNE", "RMP") else n)}</button>'
        for k, n, *_ in REGIMENES)
    con = sum(1 for n in NORMAS if enlace(n, en_release)[0])
    return f"""<!-- normas-regimenes:inicio -->
<style>
.nr-filtros {{ display: flex; flex-wrap: wrap; gap: 6px; margin: 14px 0 6px; }}
.nr-btn {{ font: inherit; font-size: 14px; font-weight: 600; padding: 6px 12px; border-radius: 99px; border: 1px solid var(--line); background: var(--panel); color: var(--text); cursor: pointer; }}
.nr-btn.activo {{ background: var(--btn); border-color: var(--btn); color: var(--btntext); }}
.nr-mapa {{ display: grid; gap: 10px; }}
.nr-fila {{ display: grid; grid-template-columns: minmax(0, 1.3fr) 22px minmax(0, 1.2fr) 22px minmax(0, 1.2fr); align-items: center; gap: 4px; padding: 10px 0; border-bottom: 1px solid var(--line); }}
.nr-normas {{ display: flex; flex-wrap: wrap; gap: 5px; justify-content: flex-end; }}
.nr-chip {{ display: inline-block; font-size: 13px; padding: 3px 9px; border-radius: 6px; border: 1px solid var(--line); background: var(--panel); color: var(--link); text-decoration: none; white-space: nowrap; }}
a.nr-chip:hover {{ border-color: var(--link); }}
.nr-chip.sin {{ color: var(--text2); border-style: dashed; }}
.nr-flecha {{ height: 2px; background: var(--line); position: relative; }}
.nr-flecha::after {{ content: ""; position: absolute; right: -1px; top: -4px; border: 5px solid transparent; border-left-color: var(--line); border-right: 0; }}
.nr-reg {{ border-radius: 10px; padding: 10px 12px; background: var(--panel); border: 1px solid var(--line); border-left: 5px solid var(--s3); font-size: 14px; line-height: 1.4; }}
.nr-reg.lista {{ border-left-color: var(--s1); }}
.nr-reg b {{ font-size: 15px; }}
.nr-reg span {{ display: block; color: var(--text2); margin-top: 2px; }}
.nr-reg .nr-fin {{ display: inline; font-size: 12px; color: var(--accent); font-weight: 600; margin-left: 4px; }}
.nr-prod {{ font-size: 14px; color: var(--text2); line-height: 1.4; }}
.nr-svg {{ width: 100%; height: auto; display: block; }}
.nr-eje {{ font-size: 11px; fill: var(--text2); }}
.nr-nom {{ font-size: 12.5px; fill: var(--text); }}
.nr-svg a circle {{ cursor: pointer; }}
.nr-leyenda {{ display: flex; flex-wrap: wrap; gap: 6px 18px; font-size: 13.5px; color: var(--text2); margin: 8px 0 0; }}
.nr-leyenda i {{ display: inline-block; width: 11px; height: 11px; border-radius: 50%; margin-right: 6px; vertical-align: -1px; border: 2px solid var(--s3); }}
.nr-crono th, .nr-crono td {{ white-space: normal; vertical-align: top; text-align: left; }}
.nr-crono td:first-child, .nr-crono td:nth-child(2) {{ white-space: nowrap; }}
.nr-crono td.nr-txt {{ text-align: left; color: var(--text2); }}
.nr-crono td.nr-reg-td {{ text-align: left; }}
.nr-crono .tag {{ font-size: 12px; margin: 0 4px 2px 0; }}
[data-reg].oculto {{ display: none; }}
@media (max-width: 700px) {{
  .nr-fila {{ grid-template-columns: 1fr; }}
  .nr-normas {{ justify-content: flex-start; }}
  .nr-flecha {{ width: 2px; height: 14px; margin-left: 18px; }}
  .nr-flecha::after {{ right: -4px; top: auto; bottom: -1px; border: 5px solid transparent; border-top-color: var(--line); border-bottom: 0; }}
  .nr-tl {{ overflow-x: auto; }}
  .nr-svg {{ min-width: 640px; }}
}}
</style>
<section id="normas">
  <h2>Normas y regímenes con arancel especial</h2>
  <p>Hay dos formas de que un producto pague menos (o más) que el arancel común. Las <b>listas notificadas al MERCOSUR</b> (bienes de capital, informática, excepciones y materias primas) cambian el arancel de una lista cerrada de códigos NCM, para cualquiera que importe. Los <b>regímenes nacionales</b>, creados por ley o decreto, dependen sobre todo de quién importa y para qué: una maquiladora, una empresa en zona franca o un proyecto de inversión aprobado.</p>
  <div class="nr-filtros" role="group" aria-label="Elegir un régimen">{botones}</div>
  <h3>Qué norma crea cada régimen y a qué productos llega</h3>
  <p class="note">Cada botón de la izquierda abre el texto de la norma. Los de borde punteado son normas de las que no encontramos el texto publicado.</p>
  <div class="card nr-mapa">
{mapa(en_release)}
  </div>
  <h3>Cuándo se dictó cada norma</h3>
  <div class="card nr-tl">{linea_tiempo(en_release)}
    <div class="nr-leyenda"><span><i style="background:var(--s1);border-color:var(--s1)"></i>Listas notificadas al MERCOSUR</span><span><i style="background:var(--s3)"></i>Regímenes nacionales</span><span><i style="background:var(--panel)"></i>Sin texto encontrado</span><span>Línea punteada: hasta cuándo rige, cuando una norma lo fija</span></div>
  </div>
  <div class="card tw nr-crono"><table>
    <thead><tr><th>Fecha</th><th>Norma</th><th>Régimen</th><th>Qué hace</th></tr></thead>
    <tbody>
{cronologia(en_release)}
    </tbody></table></div>
  <p class="note">{len(NORMAS)} normas; de {con} hay texto para leer. Cuando solo se conoce el año, la norma se ubica a mitad de año en la línea de tiempo. Los PDF son copias de la Gaceta Oficial, la Biblioteca y Archivo Central del Congreso, el portal de decretos de la Presidencia y los sitios de la DNIT y del Consejo Nacional de Zonas Francas. Datos: <a href="https://github.com/silvia-mov/nomenclaturas-y-correlaciones-del-mercosur/blob/main/datos/listas/normas_regimenes.csv">CSV</a> · <a href="https://github.com/silvia-mov/nomenclaturas-y-correlaciones-del-mercosur/raw/main/datos/listas/normas_regimenes.xlsx">Excel</a>. Es un resumen para orientarse, sin valor legal: para aplicar una norma, consulte el texto oficial vigente.</p>
</section>
<script>
(function () {{
  var bs = document.querySelectorAll(".nr-btn");
  function filtrar(f) {{
    bs.forEach(function (b) {{ b.classList.toggle("activo", b.dataset.f === f); }});
    document.querySelectorAll("#normas [data-reg]").forEach(function (el) {{
      var regs = el.getAttribute("data-reg").split(" ");
      el.classList.toggle("oculto", f !== "todos" && regs.indexOf(f) < 0);
    }});
  }}
  bs.forEach(function (b) {{ b.addEventListener("click", function () {{ filtrar(b.dataset.f); }}); }});
}})();
</script>
<!-- normas-regimenes:fin -->"""


def main():
    en_release = archivos_release(sys.argv[1] if len(sys.argv) > 1 else None)
    tabla_csv(en_release)
    s = PAGINA.read_text(encoding="utf-8")
    nueva = seccion(en_release)
    if "<!-- normas-regimenes:inicio -->" in s:
        s = re.sub(r"<!-- normas-regimenes:inicio -->.*?<!-- normas-regimenes:fin -->", lambda m: nueva, s, flags=re.S)
    else:
        s = s.replace('<section id="buscar">', nueva + '\n\n<section id="buscar">', 1)
        s = s.replace('  <a href="#buscar">Buscar un código</a>', '  <a href="#normas">Normas y regímenes</a>\n  <a href="#buscar">Buscar un código</a>', 1)
    PAGINA.write_text(s, encoding="utf-8")
    faltan = [n[4] for n in NORMAS if n[4] and n[4] not in en_release]
    print(f"{len(NORMAS)} normas; en la release: {sum(1 for n in NORMAS if n[4] in en_release)}; "
          f"falta subir a la release: {len(faltan)}")
    for f in faltan:
        print("  ", f)


if __name__ == "__main__":
    main()
