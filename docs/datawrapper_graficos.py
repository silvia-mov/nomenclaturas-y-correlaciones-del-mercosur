"""Gráficos interactivos de Datawrapper para docs/index.html y docs/listas.html, hechos con los mismos datos que las imágenes.

Uso (desde la raíz del repositorio, con acceso a api.datawrapper.de y la clave de la API ya configurada en el entorno):
    python docs/datawrapper_graficos.py

Crea cada gráfico la primera vez y lo actualiza las siguientes. Los números de los gráficos quedan en docs/datawrapper_ids.json.
Las imágenes PNG (python/grafico_tarjeta.py y python/grafico_listas.py) se siguen usando al imprimir.
"""
import json
import os
from pathlib import Path

import pandas as pd
import requests

RAIZ = Path(__file__).resolve().parent.parent
IDS = RAIZ / "docs" / "datawrapper_ids.json"
API = "https://api.datawrapper.de/v3"
H = {"Authorization": "Bearer " + os.environ.get("DATAWRAPPER_TOKEN", "proxy-injected")}
FUENTE = {"source-name": "SAREM (MERCOSUR), cálculo propio",
          "source-url": "https://silvia-mov.github.io/nomenclaturas-y-correlaciones-del-mercosur/", "byline": ""}
VERDE, AZUL, ROSA, GRIS, TEXTO = "#3c6e71", "#284b63", "#d8a7b1", "#8c8486", "#3a3536"
PUBLICAR = {"blocks": {"logo": {"enabled": False}, "embed": False, "download-pdf": False, "download-svg": False,
                       "get-the-data": True, "download-image": True}, "autoDarkMode": True}


def grafico(clave, tipo, titulo, df, describe, visualize, notas="", datos=None):
    ids = json.loads(IDS.read_text()) if IDS.exists() else {}
    if clave not in ids:
        r = requests.post(f"{API}/charts", headers=H, json={"title": titulo, "type": tipo}, timeout=60)
        r.raise_for_status()
        ids[clave] = r.json()["id"]
        IDS.write_text(json.dumps(ids, indent=1, ensure_ascii=False))
    cid = ids[clave]
    requests.put(f"{API}/charts/{cid}/data", headers={**H, "Content-Type": "text/csv"},
                 data=df.to_csv(index=False).encode("utf-8"), timeout=60).raise_for_status()
    meta = {"describe": {**FUENTE, **describe}, "annotate": {"notes": notas},
            "visualize": {"dark-mode-invert": True, "show-tooltips": True} | visualize, "publish": PUBLICAR}
    if datos:
        meta["data"] = datos
    requests.patch(f"{API}/charts/{cid}", headers=H, timeout=60,
                   json={"title": titulo, "type": tipo, "language": "es-AR", "metadata": meta}).raise_for_status()
    requests.post(f"{API}/charts/{cid}/publish", headers=H, timeout=120).raise_for_status()
    print(clave, f"https://datawrapper.dwcdn.net/{cid}/")
    return cid


def cambios_ncm():
    d = pd.read_csv(RAIZ / "datos" / "cambios_por_paso_2002_2026.csv")
    d["anio"] = d.version_nueva.str.replace("NCM_", "").str.split("_").str[0].astype(int)
    t = d.groupby(["anio", "version_nueva", "tipo_cambio"]).codigo_viejo.nunique().groupby(["anio", "tipo_cambio"]).sum()
    t = t.unstack(fill_value=0).reindex(range(2003, 2027), fill_value=0)
    nombres = {"complejo": "Complejo", "renumerado": "Renumerado", "se divide": "Se divide", "se fusiona": "Se fusiona"}
    w = t.rename(columns=nombres).reset_index().rename(columns={"anio": "Año"})
    w["Año"] = w["Año"].astype(str)
    return grafico("cambios_ncm", "stacked-column-chart", "Códigos NCM que cambian en cada nueva versión, 2002–2026", w,
                   {"intro": "Cantidad de códigos de 8 dígitos de la versión anterior, por tipo de cambio. Los picos son las enmiendas "
                             "del Sistema Armonizado: IV (2007), V (2012), VI (2017) y VII (2022).", "number-format": "0,0"},
                   {"custom-colors": {"Complejo": VERDE, "Renumerado": AZUL, "Se divide": ROSA, "Se fusiona": GRIS},
                    "stack-percentages": False, "grid-lines": "show", "show-color-key": True, "direct-labeling": False, "labeling": "off", "value-labels-format": "0,0",
                    "tooltip-number-format": "0,0", "y-grid-format": "0,0", "base-color": VERDE},
                   "Versiones del mismo año sumadas. Sin las enmiendas, los cambios son pocos y menores.", {"transpose": True})


def listas():
    d = pd.read_csv(RAIZ / "datos" / "listas" / "listas_resumen.csv")
    nom = {"BK": "Bienes de capital (BK)", "LNE": "Excepciones (LNE)", "RMP": "Materias primas", "BIT": "Informática y telecom. (BIT)"}
    w = d.pivot_table(index="fecha", columns="lista", values="codigos", aggfunc="last").rename(columns=nom)[list(nom.values())]
    # Las listas se notifican en fechas distintas: cada línea une sus propias notificaciones (sin estirarse antes ni después)
    w.index = pd.to_datetime(w.index)
    w = w.interpolate(method="time", limit_area="inside").round(0)
    w.index = w.index.strftime("%Y-%m-%d")
    w["Tope de la LNE (649)"] = 649
    w = w.reset_index().rename(columns={"fecha": "Fecha"})
    return grafico("listas", "d3-lines", "Cuántos códigos tuvo cada lista de Paraguay, 2018–2026", w,
                   {"intro": "Códigos NCM de 8 dígitos en cada notificación al MERCOSUR. Faltan las de 2018 (2.º semestre), 2019 y 2024, "
                             "y materias primas 2021–2022.", "number-format": "0,0",
                    "source-name": "Notificaciones de Paraguay al MERCOSUR (cálculo propio)"},
                   {"custom-colors": {nom["BK"]: VERDE, nom["BIT"]: AZUL, nom["LNE"]: ROSA, nom["RMP"]: GRIS, "Tope de la LNE (649)": TEXTO},
                    "lines": {"Tope de la LNE (649)": {"dash": "style2", "width": "style0"},
                              **{n: {"symbols": {"enabled": True, "on": "last", "style": "fill"}} for n in nom.values()}},
                    "connector-lines": True, "labeling": "right", "label-colors": True, "label-margin": 190,
                    "y-grid-format": "0,0", "show-tooltips": False, "x-tick-format": "YYYY",
                    "custom-range-y": [0, 1400], "interpolation": "linear"},
                   "Tope de la LNE de Paraguay: 649 códigos (Dec. CMC 11/21); desde 2025, hasta 50 más temporarios (Dec. CMC 01/25).")


if __name__ == "__main__":
    cambios_ncm()
    listas()
