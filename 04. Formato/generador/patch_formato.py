"""Formato de gráficos con la paleta de las láminas y reemplazo del plan mensual."""
import json, glob, os, sys, copy
REP = sys.argv[1]; OPEX = sys.argv[2]
def lit(v): return {"expr": {"Literal": {"Value": v}}}
def color(c): return {"solid": {"color": lit(f"'{c}'")}}
COL = {"_Medidas.Presupuesto 2027": "#F2B300", "_Medidas.Post Resolución 2026": "#9A9388", "_Medidas.Ejecución 2026": "#1B1A17"}
pages = os.path.join(REP, 'definition', 'pages')
n = 0
for f in glob.glob(pages + '/*/visuals/*/visual.json'):
    d = json.load(open(f, encoding='utf-8')); v = d['visual']
    if v['visualType'] not in ('clusteredBarChart', 'clusteredColumnChart'):
        continue
    series = [p['queryRef'] for p in v['query']['queryState']['Y']['projections']]
    o = v.setdefault('objects', {})
    o['dataPoint'] = [{"properties": {"fill": color(COL.get(s, '#F2B300'))}, "selector": {"metadata": s}} for s in series]
    o['labels'] = [{"properties": {"show": lit("true"), "labelDisplayUnits": lit("1D"), "labelPrecision": lit("0L"),
                                   "fontSize": lit("10D"), "color": color('#1B1A17')}}]
    o['valueAxis'] = [{"properties": {"show": lit("false"), "gridlineShow": lit("false")}}]
    o['legend'] = [{"properties": {"show": lit("true" if len(series) > 1 else "false"), "position": lit("'Top'"), "fontSize": lit("10D")}}]
    o['categoryAxis'] = [{"properties": {"fontSize": lit("10D"), "labelColor": color('#1B1A17'), "maxMarginFactor": lit("45L")}}]
    # Escuela / unidad: solo las que tienen presupuesto 2027
    cat = v['query']['queryState']['Category']['projections'][0]['queryRef']
    if cat == 'Dim_Unidad.Unidad':
        for flt in d.get('filterConfig', {}).get('filters', []):
            fld = flt['field'].get('Measure', {})
            if fld.get('Property') == 'Presupuesto 2027':
                flt['filter'] = {"Version": 2, "From": [{"Name": "m", "Entity": "_Medidas", "Type": 0}],
                                 "Where": [{"Condition": {"Comparison": {"ComparisonKind": 1,
                                     "Left": {"Measure": {"Expression": {"SourceRef": {"Source": "m"}}, "Property": "Presupuesto 2027"}},
                                     "Right": {"Literal": {"Value": "0D"}}}}}]}
                flt['howCreated'] = 'User'
        v['visualContainerObjects']['title'][0]['properties']['text'] = lit("'Escuela / unidad con presupuesto 2027 · MM$'")
    json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=2); n += 1
print('gráficos con formato:', n)

# Plan mensual -> matriz tipo de ítem × agrupación
tpl = json.load(open(os.path.join(OPEX, 'definition/pages/7bc3845a1a829ff2c6f1/visuals/0483a70b87062a323f39/visual.json'), encoding='utf-8'))['visual']['objects']
tpl = {k: [x for x in vv if 'metadata' not in (x.get('selector') or {})] for k, vv in tpl.items()}; tpl.pop('columnWidth', None)
def proj(ent, prop, label, active=None, measure=False):
    fld = {"Measure" if measure else "Column": {"Expression": {"SourceRef": {"Entity": ent}}, "Property": prop}}
    p = {"field": fld, "queryRef": f"{ent}.{prop}", "nativeQueryRef": prop, "displayName": label}
    if active is not None: p["active"] = active
    return p
for f in glob.glob(pages + '/*/visuals/*/visual.json'):
    d = json.load(open(f, encoding='utf-8')); v = d['visual']
    refs = [p['queryRef'] for b in v.get('query', {}).get('queryState', {}).values() for p in b['projections']]
    if 'Plan_Mensual_2027.Mes' not in refs:
        continue
    objs = copy.deepcopy(tpl)
    objs['columnWidth'] = [{"properties": {"value": lit("520D")}, "selector": {"metadata": "Presupuesto_CAPEX_2027.Tipo_Item"}},
                           {"properties": {"value": lit("200D")}, "selector": {"metadata": "_Medidas.Presupuesto 2027"}},
                           {"properties": {"value": lit("200D")}, "selector": {"metadata": "_Medidas.% del total 2027"}},
                           {"properties": {"value": lit("200D")}, "selector": {"metadata": "_Medidas.Líneas 2027"}}]
    d['visual'] = {
        "visualType": "pivotTable",
        "query": {"queryState": {
            "Rows": {"projections": [proj('Presupuesto_CAPEX_2027', 'Tipo_Item', 'Tipo de ítem', True),
                                     proj('Dim_Agrupacion', 'Agrupacion', 'Agrupación', False)]},
            "Values": {"projections": [proj('_Medidas', 'Presupuesto 2027', 'Presupuesto 2027', measure=True),
                                       proj('_Medidas', '% del total 2027', '% del total', measure=True),
                                       proj('_Medidas', 'Líneas 2027', 'Líneas', measure=True)]}},
            "sortDefinition": {"sort": [{"field": {"Measure": {"Expression": {"SourceRef": {"Entity": "_Medidas"}}, "Property": "Presupuesto 2027"}},
                                         "direction": "Descending"}], "isDefaultSort": True}},
        "objects": objs,
        "visualContainerObjects": {"title": [{"properties": {"show": lit("true"),
            "text": lit("'Presupuesto 2027 por tipo de ítem y agrupación · MM$'"), "fontSize": lit("13D")}}]},
        "drillFilterOtherVisuals": True}
    d.pop('filterConfig', None)
    json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print('plan mensual reemplazado en', f.split('/')[-4])
