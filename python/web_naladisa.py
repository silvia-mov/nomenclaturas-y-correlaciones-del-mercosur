"""Arma los datos del buscador de NALADISA de la página.

Uso: python python/web_naladisa.py datos/naladisa docs/datos/naladisa.json

Cada código tiene una lista de tramos [versiones, texto, destinos, nota]. Las versiones van como letras (a = 1983 ... h = 2022) y se
juntan cuando el texto, los destinos y la nota son iguales. Un destino con "?" al final no se confirma por otra ruta;
con "*", es posible: no figura en la tabla de la ALADI.
`p` tiene, con las mismas letras, el texto de cada partida (4 dígitos).
"""
import csv, json, os, sys
from collections import defaultdict

carpeta, salida = sys.argv[1:3]
VERSIONES = ['1983', '1993', '1996', '2002', '2007', '2012', '2017', '2022']
LETRA = dict(zip(VERSIONES, 'abcdefgh'))


def filas(nombre):
    with open(os.path.join(carpeta, nombre), encoding='utf-8') as f:
        yield from csv.DictReader(f)


destinos = defaultdict(list)
for r in filas('naladisa_a_ncm_2026.csv'):
    d = destinos[r['version_naladisa'], r['codigo_naladisa']]
    if r['codigo_ncm']:
        d.append(r['codigo_ncm'] + ('*' if r['vinculo'] == 'posible' else '?' if r['confirmado_otra_ruta'] == 'no' else ''))

codigos, partidas = defaultdict(dict), defaultdict(dict)
for r in filas('naladisa_codigos.csv'):
    v, c, texto = r['version'], r['codigo'], ' '.join(r['descripcion'].split())
    if (v, c) in destinos:
        codigos[c].setdefault((texto, ' '.join(sorted(destinos[v, c])), r['nota']), []).append(LETRA[v])
    if len(c) == 4:
        partidas[c].setdefault(texto, []).append(LETRA[v])

D = {'c': {c: [[''.join(vs), t, d] + ([n] if n else []) for (t, d, n), vs in x.items()] for c, x in sorted(codigos.items())},
     'p': {c: [[''.join(vs), t] for t, vs in x.items()] for c, x in sorted(partidas.items())}}
with open(salida, 'w', encoding='utf-8') as f:
    json.dump(D, f, ensure_ascii=False, separators=(',', ':'))
print('códigos', len(D['c']), 'tramos', sum(map(len, D['c'].values())), 'versión y código', sum(len(t[0]) for x in D['c'].values() for t in x),
      'de', len(destinos), 'partidas', len(D['p']), 'MB', round(os.path.getsize(salida) / 1e6, 2))
