# -*- coding: utf-8 -*-
"""v2_16b · hoja 3 (sede): todas las sedes de la sociedad siempre visibles (en 0 si un filtro las deja sin monto)
y cada sede en su propia fila (sin agrupar en «Sin presupuesto 2027»). Casa Central sigue fuera (no es sede)."""
import json, os, sys
R, SM = sys.argv[1], sys.argv[2]
V = lambda v: os.path.join(R, 'definition', 'pages', 'ee02938a39256989ced8', 'visuals', v, 'visual.json')
def rd(p): return json.load(open(p, encoding='utf-8'))
def wr(p, d): open(p, 'w', encoding='utf-8', newline='\n').write(json.dumps(d, ensure_ascii=False, indent=2))
CAMBIO = {'Ejecución 2026': 'Ejecución 2026 (sede)', 'Presupuesto 2027': 'Presupuesto 2027 (sede)',
          'Presupuesto 2027 etiqueta': 'Presupuesto 2027 etiqueta (sede)'}
def walk(o):
    if isinstance(o, dict):
        if 'Measure' in o and isinstance(o['Measure'], dict) and o['Measure'].get('Property') in CAMBIO:
            o['Measure']['Property'] = CAMBIO[o['Measure']['Property']]
        for k, v in list(o.items()):
            if k in ('queryRef', 'metadata') and isinstance(v, str) and v.startswith('_Medidas.') and v[9:] in CAMBIO:
                o[k] = '_Medidas.' + CAMBIO[v[9:]]
            elif k == 'nativeQueryRef' and v in CAMBIO:
                o[k] = CAMBIO[v]
            else:
                walk(v)
    elif isinstance(o, list):
        for v in o:
            walk(v)
def campo(f):
    fl = f.get('field', {}); k = next(iter(fl))
    return fl[k].get('Property')
# tabla
p = V('4679aa0b09711757587b'); d = rd(p)
rows = d['visual']['query']['queryState']['Rows']['projections'][0]
rows.update(field={"Column": {"Expression": {"SourceRef": {"Entity": "Dim_Sede"}}, "Property": "Sede"}},
            queryRef="Dim_Sede.Sede", nativeQueryRef="Sede")
s = json.dumps(d, ensure_ascii=False).replace('"Dim_Sede.Sede_2027"', '"Dim_Sede.Sede"')
d = json.loads(s)
for pr in d['visual']['query']['queryState']['Values']['projections']:
    pr.setdefault('displayName', pr['nativeQueryRef'])
walk(d)
fc = d.get('filterConfig', {})
fc['filters'] = [f for f in fc.get('filters', []) if campo(f) != 'Fila con datos']
wr(p, d)
# gráfico
p = V('3cef92c33c73a1bb549e'); d = rd(p)
for pr in d['visual']['query']['queryState']['Y']['projections']:
    pr.setdefault('displayName', pr['nativeQueryRef'])
walk(d)
fc = d.get('filterConfig', {})
fc['filters'] = [f for f in fc.get('filters', []) if not (campo(f) == 'Presupuesto 2027' and f.get('filter'))]
wr(p, d)
# modelo
mp = os.path.join(SM, 'definition', 'tables', '_Medidas.tmdl')
t = open(mp, encoding='utf-8', newline='').read(); nl = '\r\n' if '\r\n' in t else '\n'
if "measure 'Sede visible'" not in t:
    FSD = '"#,0"" · " & SUBSTITUTE ( FORMAT ( [% del total 2027], "0.0 %" ), ".", "," ) & """"'
    bloques = [
        ["\t/// 1 si la sede tiene Presupuesto 2027 o Ejecución 2026 en la sociedad elegida, sin mirar Agrupación, Subagrupación, Escuela ni Obra de verano.",
         "\tmeasure 'Sede visible' = CALCULATE ( NOT ISBLANK ( [Presupuesto 2027] ) || ( NOT ISBLANK ( [Ejecución 2026] ) && [Ejecución 2026] <> 0 ), REMOVEFILTERS ( Dim_Agrupacion[Agrupacion] ), REMOVEFILTERS ( Dim_Agrupacion[Subagrupacion] ), REMOVEFILTERS ( Dim_Unidad ), REMOVEFILTERS ( Dim_ODV ) )",
         "\t\tisHidden", "\t\tdisplayFolder: 9. Interactivo", "\t\tlineageTag: 7d0c5a11-2027-4b16-9e16-0a2f1e2d2717"],
        ["\t/// Hoja Sede: Ejecución 2026 en 0 (no en blanco) para las sedes de la sociedad, aunque un filtro las deje sin monto.",
         "\tmeasure 'Ejecución 2026 (sede)' = IF ( [Sede visible], [Ejecución 2026] + 0 )",
         "\t\tformatString: #,0;-#,0;0", "\t\tdisplayFolder: 9. Interactivo", "\t\tlineageTag: 7d0c5a11-2027-4b16-9e16-0a2f1e2d2718"],
        ["\t/// Hoja Sede: Presupuesto 2027 en 0 (no en blanco) para las sedes de la sociedad.",
         "\tmeasure 'Presupuesto 2027 (sede)' = IF ( [Sede visible], [Presupuesto 2027] + 0 )",
         "\t\tformatString: #,0;-#,0;0", "\t\tdisplayFolder: 9. Interactivo", "\t\tlineageTag: 7d0c5a11-2027-4b16-9e16-0a2f1e2d2719"],
        ["\t/// Hoja Sede: etiqueta «MM$ · %» del gráfico, en 0 para las sedes sin monto.",
         "\tmeasure 'Presupuesto 2027 etiqueta (sede)' = IF ( [Sede visible], [Presupuesto 2027] + 0 )",
         "\t\tisHidden", "\t\tdisplayFolder: 9. Interactivo", "\t\tlineageTag: 7d0c5a11-2027-4b16-9e16-0a2f1e2d2720", "",
         "\t\tformatStringDefinition = " + FSD],
    ]
    txt = nl.join(nl.join(b) + nl for b in bloques) + nl
    i = t.index("\t/// Proyectos con Presupuesto 2027")
    t = t[:i] + txt + t[i:]
    open(mp, 'w', encoding='utf-8', newline='').write(t)
print('ok')
# tabla: misma condición del gráfico («Presupuesto 2027 (sede)» no en blanco) para no mostrar sedes ajenas a la sociedad
pc = rd(V('3cef92c33c73a1bb549e')); pt = V('4679aa0b09711757587b'); dt = rd(pt)
f = next(x for x in pc['filterConfig']['filters'] if campo(x) == 'Presupuesto 2027 (sede)' and x.get('filter'))
if not any(campo(x) == 'Presupuesto 2027 (sede)' and x.get('filter') for x in dt['filterConfig']['filters']):
    g = json.loads(json.dumps(f)); g['name'] = 'a216f0000000000sede1'; g.pop('ordinal', None)
    dt['filterConfig']['filters'].append(g); wr(pt, dt)
print('filtro tabla ok')
