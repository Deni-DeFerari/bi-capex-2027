# -*- coding: utf-8 -*-
"""v2_16: franja de filtros más baja y arriba (segmentadores y=114, alto 38), contenido sube 26 px,
título de sociedad centrado, Aprobado / Por aprobar tenues, filtro Escuela / Unidad en el Resumen,
tooltip de sede y escuela en la tabla (no en el gráfico) con N° de proyectos, sin subtítulo en sede."""
import json, os, sys, glob, copy, re
R, SM = sys.argv[1], sys.argv[2]          # carpeta .Report y carpeta .SemanticModel
P = os.path.join(R, 'definition', 'pages')
lit = lambda v: {"expr": {"Literal": {"Value": v}}}
col = lambda c: {"solid": {"color": lit(f"'{c}'")}}
meas = lambda m: {"Measure": {"Expression": {"SourceRef": {"Entity": "_Medidas"}}, "Property": m}}
def rd(p): return json.load(open(p, encoding='utf-8'))
def wr(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8', newline='\n').write(json.dumps(d, ensure_ascii=False, indent=2))
RES, SEDE, ESC = '3607bbc561e0be9d6890', 'ee02938a39256989ced8', 'd9d8415b7317753abe26'
DY = 26
# 1 · posiciones en todas las páginas (no tooltips)
for pg in glob.glob(os.path.join(P, '*', 'page.json')):
    pd_ = rd(pg)
    if pd_.get('type') == 'Tooltip':
        continue
    for vf in glob.glob(os.path.join(os.path.dirname(pg), 'visuals', '*', 'visual.json')):
        d = rd(vf); pos = d['position']; vt = d.get('visual', {}).get('visualType')
        if vt == 'pageNavigator' or 'parentGroupName' in d:
            continue
        if 120 <= pos['y'] <= 140 and pos['height'] <= 44:          # segmentadores, íconos, botón volver
            pos['y'], pos['height'] = 114, 38
        elif pos['y'] >= 180:
            if pos['y'] + pos['height'] >= 1055:
                pos['height'] += DY
            pos['y'] -= DY
        else:
            continue
        wr(vf, d)
V = lambda pg, v: os.path.join(P, pg, 'visuals', v, 'visual.json')
# 2 · Resumen: título de sociedad centrado con el título de la página (centro x = 1056)
p = V(RES, '0fce005a749f47e49c97'); d = rd(p)
d['position']['x'] = 1056 - d['position']['width'] // 2
for t in d['visual']['objects']['text']:
    if 'horizontalAlignment' in t['properties']:
        t['properties']['horizontalAlignment'] = lit("'center'")
        t['properties'].pop('leftMargin', None)
wr(p, d)
# 3 · Aprobado / Por aprobar en colores tenues
for v, fondo, letra in (('9429d26f87bf4c1ab531', '#E8EDF2', '#344A5E'), ('44a89ab4be224c32b409', '#FFF6DB', '#5C4A00')):
    p = V(RES, v); d = rd(p); o = d['visual']['objects']
    for f in o['fill']:
        if 'fillColor' in f['properties']:
            f['properties']['fillColor'] = col(fondo)
    for t in o['text']:
        if 'fontColor' in t['properties']:
            t['properties']['fontColor'] = col(letra)
    wr(p, d)
# 4 · Resumen: filtro Escuela / Unidad (con búsqueda) después de Sede; Obra de verano se corre
p = V(RES, '5ede0001a2027c0de001'); d = copy.deepcopy(rd(p))
d['name'] = '5ede0002a2027c0de002'
d['position'].update(x=1252, z=10500, tabOrder=10500)
pr = d['visual']['query']['queryState']['Values']['projections'][0]
pr.update(field={"Column": {"Expression": {"SourceRef": {"Entity": "Dim_Unidad"}}, "Property": "Unidad"}},
          queryRef="Dim_Unidad.Unidad", nativeQueryRef="Unidad")
d['visual']['objects']['general'][0]['properties']['selfFilterEnabled'] = lit("true")
d['visual'].pop('syncGroup', None)   # syncGroup va dentro de 'visual', no en la raíz
d['visual']['syncGroup'] = {"groupName": "Dim_Unidad_Unidad_Resumen", "fieldChanges": True, "filterChanges": True}
wr(V(RES, d['name']), d)
p = V(RES, 'b6aa9b8d' + [x for x in os.listdir(os.path.join(P, RES, 'visuals')) if x.startswith('b6aa9b8d')][0][8:]); d = rd(p)
d['position']['x'] = 1580; wr(p, d)
# 5 · Sede y escuela: el tooltip de página pasa del gráfico a la tabla; sede sin subtítulo
for pg, barra, tabla in ((SEDE, '3cef92c33c73a1bb549e', '4679aa0b09711757587b'), (ESC, '47aed76f3cbb27b61f71', '10daab6013bedabd578d')):
    pb = V(pg, barra); db = rd(pb)
    tt = db['visual'].get('visualContainerObjects', {}).pop('visualTooltip', None)
    if pg == SEDE:
        st = db['visual'].get('visualContainerObjects', {}).get('subTitle')
        if st:
            st[0]['properties']['show'] = lit("false")
    wr(pb, db)
    pt = V(pg, tabla); dt = rd(pt)
    if tt:
        dt['visual'].setdefault('visualContainerObjects', {})['visualTooltip'] = tt
    wr(pt, dt)
# 6 · fichas: N° de proyectos
proj = lambda m, dn: {"field": meas(m), "queryRef": f"_Medidas.{m}", "nativeQueryRef": m, "displayName": dn}
for pg, v in (('b7c0f1e2a3d4c5b60226', 'c26a00000000000000a1'), ('b7c0f1e2a3d4c5b60227', 'c27a00000000000000a1')):
    p = V(pg, v); d = rd(p); ps = d['visual']['query']['queryState']['Data']['projections']
    ps[:] = [x for x in ps if x['queryRef'] != '_Medidas.Solicitudes 2027']
    if not any(x['queryRef'] == '_Medidas.N° de proyectos 2027' for x in ps):
        ps.insert(1, proj('N° de proyectos 2027', 'N° de proyectos'))
    wr(p, d)
# 7 · modelo: medida N° de proyectos y título del tooltip con Sede_2027 / Unidad_2027
mp = os.path.join(SM, 'definition', 'tables', '_Medidas.tmdl')
t = open(mp, encoding='utf-8', newline='').read()
nl = '\r\n' if '\r\n' in t else '\n'
old_s = "VAR s = IF ( ISFILTERED ( Dim_Sede[Sede] ) && HASONEVALUE ( Dim_Sede[Sede] ), \"Sede \" & VALUES ( Dim_Sede[Sede] ) )"
new_s = ("VAR s = SWITCH ( TRUE (), ISFILTERED ( Dim_Sede[Sede] ) && HASONEVALUE ( Dim_Sede[Sede] ), \"Sede \" & VALUES ( Dim_Sede[Sede] ), "
         "ISFILTERED ( Dim_Sede[Sede_2027] ) && HASONEVALUE ( Dim_Sede[Sede_2027] ), \"Sede \" & VALUES ( Dim_Sede[Sede_2027] ) )")
old_u = "VAR u = IF ( ISFILTERED ( Dim_Unidad[Unidad] ) && HASONEVALUE ( Dim_Unidad[Unidad] ), VALUES ( Dim_Unidad[Unidad] ) )"
new_u = ("VAR u = SWITCH ( TRUE (), ISFILTERED ( Dim_Unidad[Unidad] ) && HASONEVALUE ( Dim_Unidad[Unidad] ), VALUES ( Dim_Unidad[Unidad] ), "
         "ISFILTERED ( Dim_Unidad[Unidad_2027] ) && HASONEVALUE ( Dim_Unidad[Unidad_2027] ), VALUES ( Dim_Unidad[Unidad_2027] ) )")
assert t.count(old_s) == 1 and t.count(old_u) == 1
t = t.replace(old_s, new_s).replace(old_u, new_u)
if "measure 'N° de proyectos 2027'" not in t:
    i = t.index("\t/// Título de los tooltips") if "\t/// Título de los tooltips" in t else t.index("\tmeasure 'Tooltip Título'")
    m = nl.join([
        "\t/// Proyectos con Presupuesto 2027: cada combinación nombre de solicitud + sede es un proyecto.",
        "\tmeasure 'N° de proyectos 2027' = COUNTROWS ( SUMMARIZE ( FILTER ( Presupuesto_CAPEX_2027, Presupuesto_CAPEX_2027[Monto] <> 0 ), Presupuesto_CAPEX_2027[Nombre_Solicitud], Presupuesto_CAPEX_2027[Sede] ) ) + 0",
        "\t\tformatString: #,0",
        "\t\tdisplayFolder: 5. Detalle",
        "\t\tlineageTag: 7d0c5a11-2027-4b16-9e16-0a2f1e2d2716", "", ""])
    t = t[:i] + m + t[i:]
open(mp, 'w', encoding='utf-8', newline='').write(t)
print('ok')
