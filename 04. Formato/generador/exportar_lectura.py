# -*- coding: utf-8 -*-
"""Exporta una copia de lectura del modelo (M y DAX) desde los TMDL vigentes.

Uso: python exportar_lectura.py "<BI CAPEX 2027.SemanticModel>" "<01. Modelo>"

Reemplaza a lectura.py (que leía build_model.py): desde v2_7 el modelo se edita con
parches y en Power BI Desktop, así que la fuente de verdad son los TMDL, no el generador.

Archivos que escribe:
  01_M_Presupuesto_CAPEX_2027.pq  partición M de Presupuesto_CAPEX_2027
  02_M_Base_CAPEX_2026.pq         partición M de Base_CAPEX_2026
  03_M_otras_consultas.pq         parámetros, funciones y el resto de las particiones M
  04_DAX_tablas_calculadas.dax    tablas y columnas calculadas
  05_DAX_medidas.dax              medidas, por carpeta
"""
import os, re, sys, glob, collections

SM, OUT = sys.argv[1], sys.argv[2]
DEF = os.path.join(SM, 'definition')
CAB = ("-- Copia de lectura generada por exportar_lectura.py desde los TMDL de 'BI CAPEX 2027.SemanticModel'.\n"
       "-- Si se edita algo, se edita allá o en Power BI Desktop, y se vuelve a exportar.\n\n")
CAB_M = CAB.replace('-- ', '// ')


def tabs(l):
    return len(l) - len(l.lstrip('\t'))


def nombre(h):
    h = h.strip()
    if h.startswith("'"):
        i = 1
        while True:
            j = h.index("'", i)
            if j + 1 < len(h) and h[j + 1] == "'":
                i = j + 2
                continue
            return h[1:j].replace("''", "'"), h[j + 1:]
    m = re.match(r'([^\s=]+)(.*)', h)
    return m.group(1), m.group(2)


def bloque_expr(lines, i, primera, nivel):
    """Devuelve (expresión, índice siguiente). `primera` es lo que sigue a ' = ' en la cabecera."""
    out = []
    p = primera.strip()
    if p and p != '```':
        out.append(p)
    fence = p == '```'
    j = i + 1
    while j < len(lines):
        l = lines[j]
        if fence:
            if l.strip() == '```':
                j += 1
                break
            out.append(l[nivel:] if l.startswith('\t' * nivel) else l.strip())
            j += 1
            continue
        if l.strip() == '':
            out.append('')
            j += 1
            continue
        if tabs(l) >= nivel:
            out.append(l[nivel:])
            j += 1
            continue
        break
    while out and out[-1] == '':
        out.pop()
    return '\n'.join(out), j


def leer_tabla(ruta):
    lines = open(ruta, encoding='utf-8').read().replace('\r\n', '\n').split('\n')
    tabla, desc = None, []
    res = {'medidas': [], 'columnas_calc': [], 'particiones': []}
    i = 0
    while i < len(lines):
        l = lines[i]
        s = l.strip()
        if l.startswith('table '):
            tabla = nombre(l[6:])[0]
            i += 1
            continue
        if tabs(l) == 1 and s.startswith('///'):
            desc.append(s[3:].strip())
            i += 1
            continue
        if tabs(l) == 1 and s.startswith('measure '):
            n, resto = nombre(s[8:])
            expr, j = bloque_expr(lines, i, resto.split('=', 1)[1] if '=' in resto else '', 3)
            props = {}
            while j < len(lines) and (tabs(lines[j]) >= 2 or lines[j].strip() == ''):
                t = lines[j].strip()
                if t.startswith('displayFolder:'):
                    props['carpeta'] = t.split(':', 1)[1].strip()
                if t.startswith('formatStringDefinition ='):
                    props['formato_dinamico'] = t.split('=', 1)[1].strip()
                if t == 'isHidden':
                    props['oculta'] = True
                j += 1
            res['medidas'].append((n, expr, ' '.join(desc), props))
            desc = []
            i = j
            continue
        if tabs(l) == 1 and s.startswith('column ') and '=' in nombre(s[7:])[1]:
            n, resto = nombre(s[7:])
            expr, j = bloque_expr(lines, i, resto.split('=', 1)[1], 3)
            res['columnas_calc'].append((n, expr, ' '.join(desc)))
            desc = []
            i = j
            continue
        if tabs(l) == 1 and s.startswith('partition '):
            n, resto = nombre(s[10:])
            tipo = resto.split('=', 1)[1].strip()
            j = i + 1
            while j < len(lines) and not lines[j].strip().startswith('source ='):
                j += 1
            expr, j = bloque_expr(lines, j, lines[j].strip()[len('source ='):], 4)
            res['particiones'].append((n, tipo, expr))
            desc = []
            i = j
            continue
        if tabs(l) <= 1 and s and not s.startswith('///'):
            desc = []
        i += 1
    return tabla, res


def leer_expresiones(ruta):
    lines = open(ruta, encoding='utf-8').read().replace('\r\n', '\n').split('\n')
    out, desc, i = [], [], 0
    while i < len(lines):
        s = lines[i].strip()
        if lines[i].startswith('///'):
            desc.append(s[3:].strip()); i += 1; continue
        if lines[i].startswith('expression '):
            n, resto = nombre(lines[i][11:])
            expr, j = bloque_expr(lines, i, resto.split('=', 1)[1], 2)
            expr = re.sub(r'\n(lineageTag|queryGroup|annotation)\b.*', '', expr)
            out.append((n, expr.strip(), ' '.join(desc)))
            desc = []
            i = j
            continue
        if s and not s.startswith('///'):
            desc = []
        i += 1
    return out


tablas = {}
for f in sorted(glob.glob(os.path.join(DEF, 'tables', '*.tmdl'))):
    t, r = leer_tabla(f)
    tablas[t] = r
os.makedirs(OUT, exist_ok=True)


def m_de(t):
    return [p for p in tablas.get(t, {}).get('particiones', []) if p[1] == 'm']


def escribir(nombre_archivo, texto):
    open(os.path.join(OUT, nombre_archivo), 'w', encoding='utf-8', newline='\n').write(texto.rstrip() + '\n')


for archivo, t in (('01_M_Presupuesto_CAPEX_2027.pq', 'Presupuesto_CAPEX_2027'), ('02_M_Base_CAPEX_2026.pq', 'Base_CAPEX_2026')):
    escribir(archivo, CAB_M + '\n\n'.join(f'// ── {t} ──\n{e}' for _, _, e in m_de(t)))

partes = [CAB_M + '// ═══ Parámetros, funciones y consultas sin carga (expressions.tmdl) ═══\n']
for n, e, d in leer_expresiones(os.path.join(DEF, 'expressions.tmdl')):
    partes.append((f'// {d}\n' if d else '') + f'// ── {n} ──\n{n} = {e}\n')
partes.append('// ═══ Particiones M del resto de las tablas ═══\n')
for t, r in tablas.items():
    if t in ('Presupuesto_CAPEX_2027', 'Base_CAPEX_2026'):
        continue
    for _, tipo, e in r['particiones']:
        if tipo == 'm':
            partes.append(f'// ── {t} ──\n{e}\n')
escribir('03_M_otras_consultas.pq', '\n'.join(partes))

partes = [CAB + '-- ═══ Tablas calculadas ═══\n']
for t, r in tablas.items():
    for _, tipo, e in r['particiones']:
        if tipo == 'calculated':
            partes.append(f'-- ── {t} ──\n{t} =\n{e}\n')
partes.append('-- ═══ Columnas calculadas ═══\n')
for t, r in tablas.items():
    for n, e, d in r['columnas_calc']:
        partes.append((f'-- {d}\n' if d else '') + f"{t}[{n}] =\n{e}\n")
escribir('04_DAX_tablas_calculadas.dax', '\n'.join(partes))

por_carpeta = collections.OrderedDict()
for t, r in tablas.items():
    for n, e, d, props in r['medidas']:
        por_carpeta.setdefault(props.get('carpeta', '(sin carpeta)'), []).append((t, n, e, d, props))
partes = [CAB]
for c in sorted(por_carpeta):
    partes.append(f'-- ═══ {c} ═══\n')
    for t, n, e, d, props in por_carpeta[c]:
        extra = []
        if props.get('oculta'):
            extra.append('oculta')
        if t != '_Medidas':
            extra.append(f'tabla {t}')
        cab = (f'-- {d}\n' if d else '') + (f"-- ({', '.join(extra)})\n" if extra else '')
        fd = f"\n-- Formato dinámico: {props['formato_dinamico']}" if 'formato_dinamico' in props else ''
        partes.append(f'{cab}[{n}] =\n{e}{fd}\n')
escribir('05_DAX_medidas.dax', '\n'.join(partes))
n_med = sum(len(r['medidas']) for r in tablas.values())
print(f'{len(tablas)} tablas · {n_med} medidas → {OUT}')
