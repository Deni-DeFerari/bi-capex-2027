# -*- coding: utf-8 -*-
"""v2_6: tooltips de página (tipo 'Canvas'), etiquetas sin decimales, página de sede con la tabla primero,
barras de sede/escuela con más alto mínimo (desplazamiento) y tooltip de la cascada."""
import json, os, sys
R = sys.argv[1]; P = os.path.join(R, 'definition', 'pages')
lit = lambda v: {"expr": {"Literal": {"Value": v}}}
meas = lambda m: {"Measure": {"Expression": {"SourceRef": {"Entity": "_Medidas"}}, "Property": m}}
proj = lambda m, dn: {"field": meas(m), "queryRef": f"_Medidas.{m}", "nativeQueryRef": m, "displayName": dn}
def rd(p): return json.load(open(p, encoding='utf-8'))
def wr(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
VC = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.11.0/schema.json"
TT26, TT27, TTC = 'b7c0f1e2a3d4c5b60226', 'b7c0f1e2a3d4c5b60227', 'b7c0f1e2a3d4c5b6022c'
def tooltip(tt):
    return [{"properties": {"show": lit("true"), "type": lit("'Canvas'"), "section": lit(f"'{tt}'")}}]
V = {  # visual: (página, tooltip)
    '4bce5bda428edab6db76': ('6265933d77dac0ac7a9d', TT27),
    '6ef237844346787ee23d': ('6265933d77dac0ac7a9d', TT27),
    '3cef92c33c73a1bb549e': ('ee02938a39256989ced8', TT26),
    '47aed76f3cbb27b61f71': ('d9d8415b7317753abe26', TT26),
    'c4a5cada2027f0e1b2c3': ('3607bbc561e0be9d6890', TTC),
}
for vis, (pg, tt) in V.items():
    p = os.path.join(P, pg, 'visuals', vis, 'visual.json'); d = rd(p); v = d['visual']
    v.setdefault('visualContainerObjects', {})['visualTooltip'] = tooltip(tt)
    lab = v['objects'].get('labels')
    if lab:
        lab[0]['properties']['labelPrecision'] = lit("0L")     # el tema trae 1 decimal
    if vis in ('3cef92c33c73a1bb549e', '47aed76f3cbb27b61f71'):
        ca = v['objects'].setdefault('categoryAxis', [{"properties": {}}])[0]['properties']
        ca['preferredCategoryWidth'] = lit("46D")             # alto mínimo por sede: si no cabe, se desplaza
    if vis == '3cef92c33c73a1bb549e':
        d['position'].update(x=1256, y=196, width=648, height=864)
    wr(p, d)
# sede: tabla primero (izquierda), como en escuela y unidad
p = os.path.join(P, 'ee02938a39256989ced8', 'visuals', '4679aa0b09711757587b', 'visual.json'); d = rd(p)
d['position'].update(x=200, y=196, width=1040, height=864); wr(p, d)
# tooltips existentes: el tamaño se mantiene; página de tooltip de la cascada
pg = {"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json",
      "name": TTC, "displayName": "Tooltip cascada", "displayOption": "ActualSize", "height": 150, "width": 520,
      "pageBinding": {"name": TTC + "b", "type": "Tooltip", "parameters": []},
      "visibility": "HiddenInViewMode", "type": "Tooltip"}
wr(os.path.join(P, TTC, 'page.json'), pg)
card = {"$schema": VC, "name": "c2ca00000000000000a1",
        "position": {"x": 8, "y": 8, "z": 1000, "height": 134, "width": 504, "tabOrder": 1000},
        "visual": {"visualType": "cardVisual",
                   "query": {"queryState": {"Data": {"projections": [
                       proj("Cascada Post Res. 2026", "Post Resolución 2026"), proj("Cascada Presupuesto 2027", "Presupuesto 2027"),
                       proj("Cascada Variación", "Variación MM$"), proj("Cascada Var. %", "Variación %")]}}},
                   "visualContainerObjects": {"title": [{"properties": {"show": lit("true"), "text": {"expr": meas("Tooltip Título")}, "fontSize": lit("12D")}}]},
                   "drillFilterOtherVisuals": True}}
wr(os.path.join(P, TTC, 'visuals', card['name'], 'visual.json'), card)
pj = os.path.join(P, 'pages.json'); d = rd(pj)
if TTC not in d['pageOrder']:
    d['pageOrder'].append(TTC)
wr(pj, d)
print('ok')
