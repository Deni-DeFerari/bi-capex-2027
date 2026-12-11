# -*- coding: utf-8 -*-
"""Resumen: matriz más baja + cascada Post Res. 2026 -> Presupuesto 2027 (como el BI OPEX).
Tipo de ítem y ejecutor: quita la tabla tipo de ítem x agrupación; los dos gráficos pasan a alto completo
y el de tipo de ítem se abre a agrupación (drill)."""
import json, os, sys, shutil
R = sys.argv[1]  # carpeta 'BI CAPEX 2027.Report'
P = os.path.join(R, 'definition', 'pages')
RES, TIPO = '3607bbc561e0be9d6890', '6265933d77dac0ac7a9d'
lit = lambda v: {"expr": {"Literal": {"Value": v}}}
col = lambda c: {"solid": {"color": lit(f"'{c}'")}}
meas = lambda m: {"Measure": {"Expression": {"SourceRef": {"Entity": "_Medidas"}}, "Property": m}}
colf = lambda t, c: {"Column": {"Expression": {"SourceRef": {"Entity": t}}, "Property": c}}

def rd(p): return json.load(open(p, encoding='utf-8'))
def wr(p, d):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)

# 1 · Resumen: matriz arriba, cascada abajo
pv = os.path.join(P, RES, 'visuals', '00296ee909c9c38accf2', 'visual.json')
d = rd(pv); d['position'].update(x=200, y=192, width=1704, height=532); wr(pv, d)
cas = {
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.11.0/schema.json",
  "name": "c4a5cada2027f0e1b2c3",
  "position": {"x": 200, "y": 736, "z": 9000, "height": 324, "width": 1704, "tabOrder": 9000},
  "visual": {"visualType": "waterfallChart",
    "query": {"queryState": {
      "Category": {"projections": [
        {"field": colf("Cascada_Pasos", "Paso"), "queryRef": "Cascada_Pasos.Paso", "nativeQueryRef": "Paso", "displayName": "Agrupación", "active": True},
        {"field": colf("Cascada_Pasos", "Subagrupacion"), "queryRef": "Cascada_Pasos.Subagrupacion", "nativeQueryRef": "Subagrupacion", "displayName": "Subagrupación", "active": False},
        {"field": colf("Cascada_Pasos", "Detalle"), "queryRef": "Cascada_Pasos.Detalle", "nativeQueryRef": "Detalle", "displayName": "Detalle", "active": False}]},
      "Y": {"projections": [{"field": meas("Cascada"), "queryRef": "_Medidas.Cascada", "nativeQueryRef": "Cascada", "displayName": "MM$"}]},
      "Tooltips": {"projections": [{"field": meas("Cascada Orden"), "queryRef": "_Medidas.Cascada Orden", "nativeQueryRef": "Cascada Orden", "displayName": "Orden"}]}},
      "sortDefinition": {"sort": [{"field": meas("Cascada Orden"), "direction": "Ascending"}]}},
    "objects": {
      "sentimentColors": [{"properties": {"increaseFill": col('#F2B300'), "decreaseFill": col('#9A9388'), "totalFill": col('#1B1A17')}}],
      "labels": [{"properties": {"show": lit("true"), "labelDisplayUnits": lit("1D"), "labelPrecision": lit("0L"),
                                 "fontSize": lit("10D"), "color": col('#1B1A17')}}],
      "valueAxis": [{"properties": {"show": lit("false"), "gridlineShow": lit("false"), "start": {"expr": meas("Cascada Eje Mínimo")}}}],
      "categoryAxis": [{"properties": {"fontSize": lit("10D"), "labelColor": col('#1B1A17')}}],
      "legend": [{"properties": {"show": lit("false")}}]},
    "visualContainerObjects": {"title": [{"properties": {"show": lit("true"), "text": {"expr": meas("Título Cascada")}, "fontSize": lit("13D")}}]},
    "drillFilterOtherVisuals": True}}
wr(os.path.join(P, RES, 'visuals', cas['name'], 'visual.json'), cas)

# 2 · Tipo de ítem y ejecutor
V = os.path.join(P, TIPO, 'visuals')
tab = os.path.join(V, '9175003c8056830dabdb')
if os.path.isdir(tab):
    shutil.rmtree(tab)
for name in ('4bce5bda428edab6db76', '6ef237844346787ee23d'):
    p = os.path.join(V, name, 'visual.json'); d = rd(p)
    d['position']['height'] = 864
    qs = d['visual']['query']['queryState']
    qs['Tooltips'] = {"projections": [
        {"field": meas("% del total 2027"), "queryRef": "_Medidas.% del total 2027", "nativeQueryRef": "% del total 2027", "displayName": "% del total"},
        {"field": meas("Líneas 2027"), "queryRef": "_Medidas.Líneas 2027", "nativeQueryRef": "Líneas 2027", "displayName": "Líneas"}]}
    if name == '4bce5bda428edab6db76':
        cat = qs['Category']['projections']
        if not any(c['queryRef'] == 'Dim_Agrupacion.Agrupacion' for c in cat):
            cat.append({"field": colf("Dim_Agrupacion", "Agrupacion"), "queryRef": "Dim_Agrupacion.Agrupacion",
                        "nativeQueryRef": "Agrupacion", "displayName": "Agrupación", "active": False})
    wr(p, d)
print('ok')
