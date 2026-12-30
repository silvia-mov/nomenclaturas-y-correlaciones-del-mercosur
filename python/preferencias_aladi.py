"""Lee el consolidado de preferencias de la ALADI (Paraguay) y lleva cada código a la NCM vigente.

Uso: python python/preferencias_aladi.py originales/ALADI/4_preferencias_de_acuerdos datos/naladisa datos/preferencias_aladi

Escribe en la carpeta de salida:
  por_acuerdo/<acuerdo>.csv        cada registro del consolidado, con sus códigos de la NCM vigente
  preferencias_recibe_por_ncm.csv  una fila por código de la NCM vigente y una columna por acuerdo y país (lo que recibe)
  preferencias_otorga_por_ncm.csv  lo mismo, para lo que Paraguay otorga
  resumen_preferencias.csv         cantidad de registros y de códigos por acuerdo, país y sentido
No interpreta las observaciones: las copia. Si una observación limita el producto, el código entero no tiene la preferencia.
"""
import csv, glob, os, re, sys
from collections import Counter, defaultdict

import xlrd

orig, naladisa, salida = sys.argv[1:4]
SENTIDO = {'recibe': 'consolidado_Paraguay_recibe', 'otorga': 'consolidado_Paraguay_otorga'}
CORTO = {'AAP.CE N°13 A': 'ACE_13_A', 'AAP.AG N° 2': 'AAP_AG_2', 'AAP.R N° 38': 'AAP_R_38', 'AR.AM N° 1': 'AR_AM_1', 'AR.AM N° 2': 'AR_AM_2',
         'AR.AM N° 3': 'AR_AM_3', 'AR.CEYC N° 7': 'AR_CEYC_7', 'AR.PAR N° 4': 'AR_PAR_4'}
CRONOGRAMA = re.compile(r'\d+([.,]\d+)?\s*-?\s*Vigente\s+(hasta\s+el|a\s+partir\s+del|desde(\s+el)?)\s*[\d/]+(\s*al\s*[\d/]+)?', re.I)
SIN_PERU = 'PREFERENCIA NO APLICABLE A PERU'
# el archivo de los capítulos 31 a 40 de lo que Paraguay otorga no trae el ACE 36 (su hoja repite otros acuerdos).
# Se toma de lo que Bolivia recibe del MERCOSUR, que en los demás capítulos es idéntico a lo que Paraguay otorga.
BOLIVIA = 'consolidado_Bolivia_recibe/Preferencias_que_Bolivia_recibe_capitulos_31_a_40.xls'


def corto(ac):
    return CORTO.get(ac) or 'ACE_' + re.search(r'(\d+)$', ac)[1]


def limpio(x):
    return re.sub(r'[ \t]+', ' ', re.sub(r'\s*\n\s*', ' | ', str(x).strip())).strip(' |')


def numero(x):
    x = x.replace(',', '.')
    return x[:-2] if x.endswith('.0') else x


def leer(sentido, f):
    """Registros de un archivo. Una fila sin código es otro nivel del código de arriba (otra parte del mismo código)."""
    for s in xlrd.open_workbook(f).sheets():
        n = s.name.strip()
        version = '1983' if n == 'PAR' else '1996' if n.startswith('Mercosur') else n[-4:]
        cod = nivel = None
        for i in range(s.nrows):
            r = [limpio(x) for x in s.row_values(i, 0, 7)]
            if r[0].isdigit():
                cod, desc, ac, socio, nivel = r[0], r[1], r[2], r[3], 1
            elif cod and any(r) and not any(r[:4]):
                nivel += 1
            else:
                continue
            pref, resid, obs = numero(r[4]), numero(r[5]), r[6]
            if 'EXCLUIDO DE LA P' in obs and not pref:
                estado = 'excluido'
            elif socio == 'Perú' and SIN_PERU in obs:
                estado = 'no aplica'
            elif pref:
                estado = 'preferencia'
            elif resid:
                estado = 'arancel residual'
            else:
                estado = 'ver observaciones'
            yield dict(sentido=sentido, acuerdo=ac, socio=socio, version_naladisa=version, codigo_naladisa=cod, descripcion=desc,
                       nivel=nivel, estado=estado, preferencia_porcentual=pref, arancel_residual=resid, observaciones=obs,
                       hoja='Mercosur' if n.startswith('Mercosur') else n)


def escribir(nombre, cab, filas):
    ruta = os.path.join(salida, nombre)
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(cab)
        w.writerows(filas)


# ---- NALADISA -> NCM vigente
DEST, SIN_CONF, ORIGEN = defaultdict(set), Counter(), defaultdict(set)
POSIBLE, ORIGEN_POSIBLE = defaultdict(set), defaultdict(set)      # vínculos que no figuran en la tabla de la ALADI
for r in csv.DictReader(open(os.path.join(naladisa, 'naladisa_a_ncm_2026.csv'), encoding='utf-8')):
    k = r['version_naladisa'], r['codigo_naladisa']
    if r['vinculo'] == 'posible':
        POSIBLE[k].add(r['codigo_ncm'])
        ORIGEN_POSIBLE[r['version_naladisa'], r['codigo_ncm']].add(r['codigo_naladisa'])
        continue
    DEST[k] |= {r['codigo_ncm']} - {''}
    SIN_CONF[k] += r['confirmado_otra_ruta'] == 'no'
    if r['codigo_ncm']:
        ORIGEN[r['version_naladisa'], r['codigo_ncm']].add(r['codigo_naladisa'])

# ---- Registros
REG, vistos, repetidos, raros = [], set(), Counter(), Counter()
for sentido, carpeta in SENTIDO.items():
    todos = [x for f in sorted(glob.glob(os.path.join(orig, carpeta, '*.xls'))) for x in leer(sentido, f)]
    if sentido == 'otorga':
        todos += [dict(x, socio='Bolivia') for x in leer(sentido, os.path.join(orig, BOLIVIA)) if x['acuerdo'] == 'AAP.CE N° 36']
    en_1996 = {(x['acuerdo'], x['socio'], x['codigo_naladisa']) for x in todos if x['version_naladisa'] == '1996' and x['hoja'] != 'Mercosur'}
    for x in todos:
        if x['hoja'] == 'Mercosur' and (x['acuerdo'], x['socio'], x['codigo_naladisa']) in en_1996:
            repetidos[sentido, x['acuerdo']] += 1      # un archivo repite en esa hoja lo de la hoja 1996
            continue
        if (x['version_naladisa'], x['codigo_naladisa']) not in DEST:
            raros[x['acuerdo'], x['version_naladisa'], x['codigo_naladisa']] += 1
        REG.append(x)

# ---- Una tabla por acuerdo
CAB = ['sentido', 'socio', 'version_naladisa', 'codigo_naladisa', 'descripcion', 'nivel', 'estado', 'preferencia_porcentual',
       'arancel_residual', 'n_destinos', 'codigos_ncm_2026', 'destinos_sin_confirmar', 'codigos_ncm_posibles', 'observaciones']
por = defaultdict(list)
for x in REG:
    k = x['version_naladisa'], x['codigo_naladisa']
    x['n_destinos'], x['codigos_ncm_2026'], x['destinos_sin_confirmar'] = len(DEST[k]), ' '.join(sorted(DEST[k])), SIN_CONF[k]
    x['codigos_ncm_posibles'] = ' '.join(sorted(POSIBLE[k]))
    por[corto(x['acuerdo'])].append(x)
for ac, L in sorted(por.items()):
    L.sort(key=lambda x: (x['sentido'] != 'recibe', x['socio'], x['codigo_naladisa'], x['nivel']))
    escribir(f'por_acuerdo/{ac}.csv', CAB, [[x[c] for c in CAB] for x in L])

# ---- Resumen
G = defaultdict(list)
for x in REG:
    G[corto(x['acuerdo']), x['sentido'], x['socio'], x['version_naladisa']].append(x)
filas = []
for (ac, se, so, v), L in sorted(G.items()):
    cods = {x['codigo_naladisa'] for x in L}
    con = {x['codigo_naladisa'] for x in L if x['estado'] == 'arancel residual' or x['estado'] == 'preferencia' and float(x['preferencia_porcentual']) > 0}
    filas.append([ac, se, so, v, len(L), len(cods), len(con), sum(len(DEST[v, c]) == 1 for c in cods), sum(len(DEST[v, c]) > 1 for c in cods),
                  sum(not DEST[v, c] for c in cods)])
escribir('resumen_preferencias.csv', ['acuerdo', 'sentido', 'socio', 'version_naladisa', 'registros', 'total', 'con_preferencia', 'un_destino',
                                      'varios_destinos', 'sin_destino'], filas)


# ---- Tabla por código de la NCM vigente
def celda(regs, faltan):
    """Resume los registros de todos los códigos de NALADISA que llegan a un código de la NCM."""
    v = {float(x['preferencia_porcentual']) for x in regs if x['estado'] == 'preferencia'}
    residual = any(x['estado'] == 'arancel residual' for x in regs)
    otros = {x['estado'] for x in regs} - {'preferencia', 'arancel residual'}
    marca = '*' if any(re.sub(r'[\W\d]', '', CRONOGRAMA.sub('', x['observaciones'].replace(SIN_PERU, ''))) for x in regs
                       if x['estado'] not in ('excluido', 'no aplica')) else ''
    n = lambda x: f'{x:g}'
    if residual:
        return 'arancel 0' + marca
    if v:
        if faltan or otros:
            return ('hasta ' + n(max(v)) if max(v) else '0') + marca
        return (n(min(v)) if len(v) == 1 else f'{n(min(v))} a {n(max(v))}') + marca
    return (sorted(otros)[0] if otros else '') + marca


NCM = sorted({c for (v, c) in ORIGEN if v == '2022'})
for sentido in SENTIDO:
    cols = sorted(k for k in G if k[1] == sentido)
    idx = {k: defaultdict(list) for k in cols}
    for k in cols:
        for x in G[k]:
            idx[k][x['codigo_naladisa']].append(x)
    filas = []
    for c in NCM:
        fila = [c]
        for k in cols:
            o, p = ORIGEN[k[3], c], ORIGEN_POSIBLE.get((k[3], c), set())
            valor = [celda(regs, any(cn not in idx[k] for cn in g)) if regs else ''
                     for g in (o, o | p) for regs in [[x for cn in g for x in idx[k].get(cn, ())]]]
            # "?": los vínculos posibles cambian el valor. Si no había ninguno, se muestra el que dan los posibles
            fila.append(valor[0] if valor[0] == valor[1] else (valor[0] or valor[1]) + '?')
        filas.append(fila)
    escribir(f'preferencias_{sentido}_por_ncm.csv', ['codigo_ncm'] + [f'{k[0]} {k[2]}' + (f' ({k[3]})' if sum(q[0] == k[0] and q[2] == k[2] for q in cols) > 1 else '')
                                                                      for k in cols], filas)

print('registros', len(REG), Counter(x['estado'] for x in REG))
print('repetidos entre hojas', dict(repetidos))
print('códigos que no están en los textos de su versión', dict(raros))
print('sin destino', Counter((corto(x['acuerdo']), x['version_naladisa'], x['codigo_naladisa'][:2]) for x in REG if not x['n_destinos']))
