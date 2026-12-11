# -*- coding: utf-8 -*-
"""Gráficos de barras: colores del deck, etiqueta con monto y % del total, y tooltips de página.
Tooltip 2026-2027 (sede, escuela / unidad) y Tooltip 2027 (tipo de ítem, ejecutor)."""
import json, os, sys
R = sys.argv[1]
P = os.path.join(R, 'definition', 'pages')
AM, GR, NE = '#F2B300', '#9A9388', '#1B1A17'
lit = lambda v: {"expr": {"Literal": {"Value": v}}}
col = lambda c: {"solid": {"color": lit(f"'{c}'")}}
meas = lambda m: {"Measure": {"Expression": {"SourceRef": {"Entity": "_Medidas"}}, "Property": m}}
colf = lambda t, c: {"Column": {"Expression": {"SourceRef": {"Entity": t}}, "Property": c}}
proj = lambda m, dn: {"field": meas(m), "queryRef": f"_Medidas.{m}", "nativeQueryRef": m, "displayName": dn}
VC = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.11.0/schema.json"
def rd(p): return json.load(open(p, encoding='utf-8'))
def wr(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

ET = 'Presupuesto 2027 etiqueta'
TT26, TT27 = 'b7c0f1e2a3d4c5b60226', 'b7c0f1e2a3d4c5b60227'
CHARTS = {  # visual: (página, tooltip)
    '4bce5bda428edab6db76': ('6265933d77dac0ac7a9d', TT27),   # tipo de ítem
    '6ef237844346787ee23d': ('6265933d77dac0ac7a9d', TT27),   # ejecutor
    '3cef92c33c73a1bb549e': ('ee02938a39256989ced8', TT26),   # sede
    '47aed76f3cbb27b61f71': ('d9d8415b7317753abe26', TT26),   # escuela / unidad
}
def labels():
    return [{"properties": {"show": lit("true"), "labelDisplayUnits": lit("1D"), "fontSize": lit("10D"), "color": col(NE)}}]

for vis, (page, tt) in CHARTS.items():
    p = os.path.join(P, page, 'visuals', vis, 'visual.json'); d = rd(p); v = d['visual']
    qs = v['query']['queryState']
    for pr in qs['Y']['projections']:
        if pr['queryRef'] == '_Medidas.Presupuesto 2027':
            pr.update(proj(ET, 'Presupuesto 2027'))
    for s in v['query'].get('sortDefinition', {}).get('sort', []):
        if s['field'].get('Measure', {}).get('Property') == 'Presupuesto 2027':
            s['field'] = meas(ET)
    qs.pop('Tooltips', None)
    series = [pr['queryRef'] for pr in qs['Y']['projections']]
    dp = [{"properties": {"fill": col(AM)}}]          # color por defecto (una sola serie)
    for q in series:
        dp.append({"properties": {"fill": col(AM if q.endswith(ET) else GR)}, "selector": {"metadata": q}})
    o = v['objects']; o['dataPoint'] = dp; o['labels'] = labels()
    vco = v.setdefault('visualContainerObjects', {})
    vco['visualTooltip'] = [{"properties": {"show": lit("true"), "type": lit("'ReportPage'"), "section": lit(f"'{tt}'")}}]
    wr(p, d)

# Páginas de tooltip
def page(name, title):
    return {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json",
            "name": name, "displayName": title, "displayOption": "ActualSize", "height": 380, "width": 520,
            "type": "Tooltip", "visibility": "HiddenInViewMode",
            "pageBinding": {"name": name + "b", "type": "Tooltip"},
            "objects": {"background": [{"properties": {"color": col('#FFFFFF'), "transparency": lit("0D")}}]}}
def card(name, measures):
    return {"$schema": VC, "name": name,
            "position": {"x": 8, "y": 8, "z": 1000, "height": 124, "width": 504, "tabOrder": 1000},
            "visual": {"visualType": "cardVisual",
                       "query": {"queryState": {"Data": {"projections": [proj(m, dn) for m, dn in measures]}}},
                       "visualContainerObjects": {"title": [{"properties": {"show": lit("true"), "text": {"expr": meas("Tooltip Título")}, "fontSize": lit("12D")}}]},
                       "drillFilterOtherVisuals": True}}
def barra(name, series, titulo):
    dp = [{"properties": {"fill": col(AM)}}] + [{"properties": {"fill": col(c)}, "selector": {"metadata": f"_Medidas.{m}"}} for m, _, c in series]
    return {"$schema": VC, "name": name,
            "position": {"x": 8, "y": 140, "z": 2000, "height": 232, "width": 504, "tabOrder": 2000},
            "visual": {"visualType": "clusteredBarChart",
                       "query": {"queryState": {
                           "Category": {"projections": [{"field": colf("Dim_Agrupacion", "Agrupacion"), "queryRef": "Dim_Agrupacion.Agrupacion",
                                                          "nativeQueryRef": "Agrupacion", "displayName": "Agrupación", "active": True}]},
                           "Y": {"projections": [proj(m, dn) for m, dn, _ in series]}},
                           "sortDefinition": {"sort": [{"field": meas("Presupuesto 2027"), "direction": "Descending"}]}},
                       "objects": {"dataPoint": dp, "labels": labels(),
                                   "legend": [{"properties": {"show": lit("true" if len(series) > 1 else "false"), "position": lit("'Top'"), "fontSize": lit("9D")}}],
                                   "valueAxis": [{"properties": {"show": lit("false"), "gridlineShow": lit("false")}}],
                                   "categoryAxis": [{"properties": {"fontSize": lit("9D"), "labelColor": col(NE), "maxMarginFactor": lit("45L")}}]},
                       "visualContainerObjects": {"title": [{"properties": {"show": lit("true"), "text": lit(f"'{titulo}'"), "fontSize": lit("10D")}}]},
                       "drillFilterOtherVisuals": True}}

pg = page(TT26, "Tooltip 2026-2027")
wr(os.path.join(P, TT26, 'page.json'), pg)
wr(os.path.join(P, TT26, 'visuals', 'c26a00000000000000a1', 'visual.json'),
   card('c26a00000000000000a1', [("Presupuesto 2027", "Presupuesto 2027"), ("Post Resolución 2026", "Post Resolución 2026"),
                                 ("Var. vs Post Res. 2026", "Var. vs 2026"), ("% Ejecución 2026", "% ejec. 2026")]))
wr(os.path.join(P, TT26, 'visuals', 'c26a00000000000000a2', 'visual.json'),
   barra('c26a00000000000000a2', [("Post Resolución 2026", "Post Resolución 2026", GR), ("Presupuesto 2027", "Presupuesto 2027", AM)],
         'Por agrupación · MM$'))
pg = page(TT27, "Tooltip 2027")
wr(os.path.join(P, TT27, 'page.json'), pg)
wr(os.path.join(P, TT27, 'visuals', 'c27a00000000000000a1', 'visual.json'),
   card('c27a00000000000000a1', [("Presupuesto 2027", "Presupuesto 2027"), ("% del total 2027 (tooltip)", "% del total"),
                                 ("Solicitudes 2027", "Solicitudes"), ("Líneas 2027", "Líneas")]))
wr(os.path.join(P, TT27, 'visuals', 'c27a00000000000000a2', 'visual.json'),
   barra('c27a00000000000000a2', [("Presupuesto 2027", "Presupuesto 2027", AM)], 'Por agrupación · MM$'))

pj = os.path.join(P, 'pages.json'); d = rd(pj)
for t in (TT26, TT27):
    if t not in d['pageOrder']:
        d['pageOrder'].append(t)
wr(pj, d)
print('ok')
