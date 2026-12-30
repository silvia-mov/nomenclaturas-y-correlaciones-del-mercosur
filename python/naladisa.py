"""Lee la NALADISA (ALADI), encadena sus versiones de 1983 a 2022 y la une con la NCM.

Uso: python python/naladisa.py originales/ALADI datos/mapeo_2002_2026.csv datos/versiones.csv datos/naladisa

Escribe en la carpeta de salida:
  naladisa_codigos.csv        los textos de cada versión: capítulos, partidas, subpartidas y códigos finales
  naladisa_pasos.csv          los vínculos entre versiones seguidas
  naladisa_resumen_pasos.csv  cantidad de códigos por tipo de cambio en cada paso
  puente_ncm_naladisa.csv     los vínculos NCM - NALADISA de SICONA (2012, 2017 y 2022)
  naladisa_a_ncm_2026.csv     cada código de NALADISA llevado a la NCM vigente (una fila por destino)
  naladisa_resumen.csv        cuántos códigos de cada versión llegan a uno o a varios destinos

Los tipos de cambio se calculan con los vínculos, no con la marca "ex" de la ALADI (igual que en la NCM).
"""
import csv, glob, io, os, re, sys, zipfile
from collections import Counter, defaultdict

import openpyxl
import xlrd

orig, mapeo_path, vers_path, salida = sys.argv[1:5]
ANIOS = ['1983', '1993', '1996', '2002', '2007', '2012', '2017', '2022']
PASOS = list(zip(ANIOS, ANIOS[1:]))
PUENTES = ['2012', '2017', '2022']
# versión de la NCM que usa Paraguay en cada archivo de SICONA (comprobado código por código)
NCM_SICONA = {'2012': 'NCM_2012_4', '2017': 'NCM_2019_1', '2022': 'NCM_2022_1'}
# códigos de 2007 que quedaron en el Excel de la NALADISA 2012: 2941.20.00 ya los reemplaza
RESTOS_2012 = {'29412010', '29412090'}
SIN_PAR_2002 = {'48231200': '4811.41', '48231900': '4811.49'}


def limpio(v, largo=0):
    if v is None:
        return ''
    if isinstance(v, (int, float)):
        return str(int(v)).zfill(largo)
    return re.sub(r'\s+', ' ', str(v)).strip()


def abrir(f):
    """Los Excel de la consulta de la ALADI traen una alineación que openpyxl no acepta: se quita al leer."""
    b = io.BytesIO()
    with zipfile.ZipFile(f) as e, zipfile.ZipFile(b, 'w') as s:
        for n in e.namelist():
            d = e.read(n)
            s.writestr(n, re.sub(rb'<alignment[^>]*/>', b'', d) if n.endswith('styles.xml') else d)
    return openpyxl.load_workbook(b, read_only=False)


def filas(f, columnas):
    if f.endswith('.xls'):
        h = xlrd.open_workbook(f).sheet_by_index(0)
        return [h.row_values(i, 0, columnas) for i in range(h.nrows)]
    return list(openpyxl.load_workbook(f, read_only=True).worksheets[0].iter_rows(max_col=columnas, values_only=True))


def tipos(rel):
    """Clasifica cada origen: igual, renumerado, se divide, se fusiona, complejo (mismas reglas que encadenar.py)."""
    inv = defaultdict(set)
    for o, ds in rel.items():
        for d in ds:
            inv[d].add(o)
    out = {}
    for o, ds in rel.items():
        compartido = any(len(inv[d]) > 1 for d in ds)
        if len(ds) == 1:
            out[o] = 'se fusiona' if compartido else 'igual' if ds == {o} else 'renumerado'
        else:
            out[o] = 'complejo' if compartido else 'se divide'
    return out


def seguir(rel, paso):
    return {o: set().union(*(paso.get(d, set()) for d in ds)) if ds else set() for o, ds in rel.items()}


def escribir(nombre, cab, datos):
    with open(os.path.join(salida, nombre), 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(cab)
        w.writerows(datos)
    print(nombre, len(datos))


os.makedirs(salida, exist_ok=True)

# ---- 1. Códigos de cada versión
TXT, COD = {}, {}
for a in ANIOS:
    f = glob.glob(os.path.join(orig, '1_nomenclaturas', f'NALADI*_{a}_textos.xlsx'))[0]
    TXT[a] = {limpio(c): limpio(t) for c, t in filas(f, 2)[2:] if c}
    n = 7 if a == '1983' else 8
    COD[a] = {c for c in TXT[a] if len(c) == n} - (RESTOS_2012 if a == '2012' else set())

# ---- 2. Vínculos entre versiones seguidas
ARCHIVO = {('1983', '1993'): 'NALADI_1983_a_NALADISA_1991_1992_y_1993.xlsx'}
PASO, MARCA, ESPECIALES = {}, {}, Counter()
for a, b in PASOS:
    rel, marca = defaultdict(set), {}
    hoja = abrir(os.path.join(orig, '2_correlaciones_entre_versiones', ARCHIVO.get((a, b), f'NALADISA_{a}_a_{b}.xlsx'))).worksheets[0]
    for r in hoja.iter_rows(min_row=2, max_col=8, values_only=True):
        a1, c1, _, e1, a2, c2, _, e2 = [limpio(x) for x in r]
        if (a1, a2) != (a, b):      # el archivo de 1983 trae también 1991 y 1992
            continue
        if c1 not in COD[a] or c2 not in COD[b]:
            ESPECIALES[a, b, c1 if c1 not in COD[a] else c2] += 1
            continue
        rel[c1].add(c2)
        marca[c1, c2] = (e1 and 'ex', e2 and 'ex')
    PASO[a, b], MARCA[a, b] = dict(rel), marca

# ---- 3. Puente NCM - NALADISA (SICONA)
PUENTE = {a: set() for a in PUENTES}
SIN_CORR = {a: set() for a in PUENTES}
for a in PUENTES:
    por_origen = {'PAR': set(), 'NAL': set(), 'NCM': set()}
    for f in sorted(f for c in ('Paraguay', 'ALADI_NALADISA') for f in glob.glob(os.path.join(orig, '3_sicona_paises', a, c, '*.xls*'))):
        for r in filas(f, 6):
            p1, c1, _, p2, c2, _ = [limpio(x, 8) for x in r]
            p1, p2 = ('NAL' if p == 'N22' else p for p in (p1, p2))
            if p1 == 'PAR' and p2 == 'NAL':
                if c2.startswith('99999999'):
                    SIN_CORR[a].add(c1)
                else:
                    por_origen['PAR'].add((c1, c2))
            elif p1 == 'NAL' and p2 == 'PAR':
                por_origen['NAL'].add((c2, c1))
    if por_origen['NAL']:           # 2022: falta el archivo de Paraguay de los capítulos 91 a 97
        P, N = por_origen['PAR'], por_origen['NAL']
        caps = {c[:2] for c, _ in P}
        dif = P ^ {x for x in N if x[0][:2] in caps}
        print('SICONA', a, 'diferencias entre Paraguay->NALADISA y NALADISA->Paraguay:', len(dif))
        PUENTE[a] = P | N
    else:
        PUENTE[a] = por_origen['PAR']

# ---- 4. La NCM de cada puente hasta la vigente, con el mapeo del repositorio
ORDEN = [r['version'] for r in csv.DictReader(open(vers_path, encoding='utf-8'))]
ORDEN.sort(key=lambda v: (int(v.split('_')[1]), int((v.split('_') + ['0'])[2])))
IDX = {v: i for i, v in enumerate(ORDEN)}
MAPEO = defaultdict(set)
for r in csv.DictReader(open(mapeo_path, encoding='utf-8')):
    MAPEO[r['codigo']].add((IDX[r['valido_desde']], IDX[r['valido_hasta']], r['codigo_final']))
    FIN = r['version_final']


def a_vigente(codigo, version):
    """Destinos en la NCM vigente. Si el código no está en esa versión, se usa la más cercana en que está."""
    i, v = IDX[version], MAPEO.get(codigo, set())
    if not v:
        return set(), 'no está'
    lejos = min(max(d - i, i - h, 0) for d, h, _ in v)
    return {c for d, h, c in v if max(d - i, i - h, 0) == lejos}, 'otra versión' if lejos else ''


NCM_HOY, OTRA = {}, defaultdict(set)
for a in PUENTES:
    m = defaultdict(set)
    for ncm, nal in PUENTE[a]:
        d, aviso = a_vigente(ncm, NCM_SICONA[a])
        if aviso:
            OTRA[a, aviso].add(ncm)
        m[nal] |= d
    NCM_HOY[a] = m

# ---- 5. Cada versión hasta la NALADISA 2022 y la NCM vigente. Las otras rutas (puentes 2012 y 2017) sirven de control
FINAL = {}
for i, a in enumerate(ANIOS):
    rel = {c: {c} for c in COD[a]}
    rutas = {}
    for j in range(i, len(ANIOS)):
        if ANIOS[j] in PUENTES:
            rutas[ANIOS[j]] = seguir(rel, NCM_HOY[ANIOS[j]])
        if ANIOS[j] == '2022':
            n22 = rel
        else:
            rel = seguir(rel, PASO[ANIOS[j], ANIOS[j + 1]])
    FINAL[a] = (n22, rutas)

# Destinos posibles: no salen de la tabla de la ALADI de 2017 a 2022, pero sí de todas las otras rutas, que cruzan ese paso por la NCM
# (SAREM y OMA). No se listan los códigos que la enmienda de 2022 creó con una parte de muchísimos códigos (unos 10.900 vínculos por
# versión): pantallas planas (85.24 y 8529.90.50), residuos electrónicos (85.49), 8541.51, 8541.59 y 9021.10.91.
NUEVOS_2022 = ('8524', '8549', '854151', '854159', '85299050', '90211091')
POSIBLES = {a: {} for a in ANIOS}
for a, (_, rutas) in FINAL.items():
    otras = [r for r in rutas if r != '2022']
    for o in COD[a] if otras else ():
        POSIBLES[a][o] = {d for d in set.intersection(*(rutas[r][o] for r in otras)) - rutas['2022'][o] if not d.startswith(NUEVOS_2022)}

if __name__ == '__main__':
    # códigos
    datos = []
    for a in ANIOS:
        for c in sorted(TXT[a]):
            nota = ''
            final = c in COD[a]
            if c in RESTOS_2012 and a == '2012':
                continue
            if final and a != '2022' and c not in PASO[a, ANIOS[ANIOS.index(a) + 1]]:
                nota = 'Sin destino en la tabla de la ALADI'
                if a == '1983' and c[:2] == '99':
                    nota += ': código especial'
                elif a == '1983' and c[-1] == '0':
                    nota += ': parece el título de un grupo'
                elif a == '2002':
                    nota += f'. Dudoso: en la NCM, el mismo código va a {SIN_PAR_2002[c]} (SAREM)'
                else:
                    nota += '. Dudoso'
            datos.append([a, c, 'sí' if final else 'no', TXT[a][c], nota])
    escribir('naladisa_codigos.csv', ['version', 'codigo', 'es_codigo_final', 'descripcion', 'nota'], datos)

    # pasos
    datos, resumen = [], []
    for a, b in PASOS:
        rel, t = PASO[a, b], tipos(PASO[a, b])
        cuenta = Counter(t.values())
        for o in sorted(rel):
            for d in sorted(rel[o]):
                e1, e2 = MARCA[a, b][o, d]
                nota = 'La ALADI lo marca como parcial (ex), pero la tabla trae un solo destino: puede faltar un vínculo' \
                    if e1 and len(rel[o]) == 1 else ''
                datos.append([a, b, o, e1, d, e2, t[o], nota])
        resumen.append([a, b, len(COD[a]), *(cuenta[k] for k in ('igual', 'renumerado', 'se divide', 'se fusiona', 'complejo')),
                        len(COD[a]) - len(rel), sum(map(len, rel.values()))])
        print(resumen[-1], 'sin origen en', b, len(COD[b] - set().union(*rel.values())), 'notas', sum(1 for x in datos if x[0] == a and x[-1]))
    escribir('naladisa_pasos.csv', ['version_vieja', 'version_nueva', 'codigo_viejo', 'marca_ex_viejo', 'codigo_nuevo',
                                    'marca_ex_nuevo', 'tipo_cambio', 'nota'], datos)
    escribir('naladisa_resumen_pasos.csv', ['version_vieja', 'version_nueva', 'total', 'igual', 'renumerado', 'se_divide',
                                            'se_fusiona', 'complejo', 'sin_destino', 'vinculos'], resumen)

    # puente
    datos = []
    for a in PUENTES:
        ida, vuelta = defaultdict(set), defaultdict(set)
        for n, l in PUENTE[a]:
            ida[n].add(l)
            vuelta[l].add(n)
        print('puente', a, 'NCM', len(set(ida) | SIN_CORR[a]), 'NALADISA', len(vuelta), 'de', len(COD[a]), 'fuera del texto',
              sorted(set(vuelta) - COD[a]), 'vínculos', len(PUENTE[a]), 'S/C', sorted(SIN_CORR[a]))
        for n, l in sorted(PUENTE[a] | {(n, '') for n in SIN_CORR[a]}):
            if not l:
                rel = 'sin correspondencia'
            else:
                rel = {(True, True): '1 a 1', (True, False): 'varios NCM a un NALADISA', (False, True): 'un NCM a varios NALADISA',
                       (False, False): 'varios a varios'}[len(ida[n]) == 1, len(vuelta[l]) == 1]
            datos.append([a, NCM_SICONA[a], n, l, TXT[a].get(l, ''), rel])
    escribir('puente_ncm_naladisa.csv', ['version_naladisa', 'version_ncm', 'codigo_ncm', 'codigo_naladisa',
                                         'descripcion_naladisa', 'relacion'], datos)
    print('NCM de SICONA que no está en su versión:', {k: sorted(v) for k, v in OTRA.items()})

    # mapeo final
    datos, res = [], []
    for a in ANIOS:
        n22, rutas = FINAL[a]
        principal = rutas['2022']
        c = Counter()
        for o in sorted(COD[a]):
            ds = principal[o]
            otras = [r for r in rutas if r != '2022']
            c['sin' if not ds else 'uno' if len(ds) == 1 else '2 a 5' if len(ds) <= 5 else 'mas'] += 1
            c['n22_uno'] += len(n22[o]) == 1
            for d in sorted(ds):
                conf = '' if not otras else 'sí' if any(d in rutas[r][o] for r in otras) else 'no'
                c['vinc'] += 1
                c['conf ' + conf] += 1
                datos.append([a, o, d, FIN, len(ds), len(n22[o]), conf, 'ALADI'])
            for d in sorted(POSIBLES[a].get(o, ())):
                c['posibles'] += 1
                datos.append([a, o, d, FIN, len(ds), len(n22[o]), '', 'posible'])
            c['con posibles'] += bool(POSIBLES[a].get(o))
            if not ds:
                datos.append([a, o, '', FIN, 0, len(n22[o]), '', ''])
        res.append([a, len(COD[a]), c['n22_uno'], c['uno'], c['2 a 5'], c['mas'], c['sin'], c['vinc'], c['conf no'],
                    c['posibles'], c['con posibles']])
        print(res[-1])
        for r in rutas:
            if r != '2022':
                A = {(o, d) for o in COD[a] for d in principal[o]}
                B = {(o, d) for o in COD[a] for d in rutas[r][o]}
                print('   control', a, 'ruta', r, 'principal', len(A), 'ruta', len(B), 'comunes', len(A & B), 'solo principal', len(A - B),
                      'solo ruta', len(B - A), 'códigos con el mismo resultado', sum(principal[o] == rutas[r][o] for o in COD[a]),
                      'sin nada en común', sum(bool(principal[o]) and not principal[o] & rutas[r][o] for o in COD[a]))
    escribir('naladisa_a_ncm_2026.csv', ['version_naladisa', 'codigo_naladisa', 'codigo_ncm', 'version_ncm', 'n_destinos',
                                         'n_destinos_2022', 'confirmado_otra_ruta', 'vinculo'], datos)
    escribir('naladisa_resumen.csv', ['version_naladisa', 'total', 'un_destino_2022', 'un_destino_final',
                                      'de_2_a_5_destinos', 'mas_de_5_destinos', 'sin_destino', 'vinculos', 'vinculos_sin_confirmar',
                                      'vinculos_posibles', 'total_con_posibles'], res)
    print('filas de las tablas que no se usan (códigos especiales, S/C o restos):', dict(ESPECIALES))
