# v2_19 (corregido 14-dic con lo revisado en Power BI: layout Tabular, título blanco, "$" sin espacio): hoja 2 (Maestro) tabla -> matriz sin repetir proyecto + recuadro "Total del proyecto";
#        hoja 5 árbol abierto en Ejecutor y Tipo de ítem (criterio); ID_Proyecto vacío -> "(sin ID)".
import json, os, sys, uuid
R = sys.argv[1]  # carpeta raíz "BI CAPEX"
REP = os.path.join(R, 'BI CAPEX 2027.Report/definition/pages')
SEM = os.path.join(R, 'BI CAPEX 2027.SemanticModel/definition/tables')
T = 'Presupuesto_CAPEX_2027'

def lit(v): return {"expr": {"Literal": {"Value": v}}}
def col(c): return {"solid": {"color": lit("'%s'" % c)}}
def fcol(ent, prop): return {"Column": {"Expression": {"SourceRef": {"Entity": ent}}, "Property": prop}}
def fmea(prop): return {"Measure": {"Expression": {"SourceRef": {"Entity": "_Medidas"}}, "Property": prop}}
def rd(p): return json.load(open(p, encoding='utf-8'))
def wr(p, j): open(p, 'w', encoding='utf-8').write(json.dumps(j, ensure_ascii=False, indent=2))

# ---------- modelo ----------
p = os.path.join(SEM, T + '.tmdl')
s = open(p, 'rb').read().decode('utf-8')
a = 'ID_Proyecto       = fnTexto(Record.FieldOrDefault(_, "ID_Proyecto", null)),'
if a in s:
    s = s.replace(a, 'ID_Proyecto       = fnTexto(Record.FieldOrDefault(_, "ID_Proyecto", null)) ?? "(sin ID)",')
    open(p, 'wb').write(s.encode('utf-8'))
p = os.path.join(SEM, '_Medidas.tmdl')
s = open(p, 'rb').read().decode('utf-8'); nl = '\r\n' if '\r\n' in s else '\n'; s = s.replace('\r\n', '\n')
if "measure 'Tarjeta proyecto $'" not in s:
    m = ("\t/// Recuadro de la hoja Maestro: total del proyecto seleccionado (clic en la matriz), sin el filtro de la línea.\n"
         "\tmeasure 'Tarjeta proyecto $' = VAR t = CALCULATE ( [Presupuesto 2027 $], REMOVEFILTERS ( Presupuesto_CAPEX_2027[Tipo_Item_Criterio], Presupuesto_CAPEX_2027[Item], Presupuesto_CAPEX_2027[Ejecutor], Presupuesto_CAPEX_2027[Cantidad], Presupuesto_CAPEX_2027[OCO], Presupuesto_CAPEX_2027[Cuenta] ) ) RETURN IF ( HASONEVALUE ( Presupuesto_CAPEX_2027[Nombre_Solicitud] ), \"$\" & SUBSTITUTE ( FORMAT ( t, \"#,0\" ), \",\", \".\" ), \"—\" )\n"
         "\t\tdisplayFolder: 5. Detalle\n\t\tlineageTag: %s\n\n"
         "\t/// Título del recuadro: nombre del proyecto seleccionado o la instrucción.\n"
         "\tmeasure 'Tarjeta proyecto título' = IF ( HASONEVALUE ( Presupuesto_CAPEX_2027[Nombre_Solicitud] ), \"Total del proyecto · \" & SELECTEDVALUE ( Presupuesto_CAPEX_2027[Nombre_Solicitud] ), \"Total del proyecto: haz clic en un proyecto de la tabla\" )\n"
         "\t\tdisplayFolder: 5. Detalle\n\t\tlineageTag: %s\n\n") % (uuid.uuid4(), uuid.uuid4())
    k = s.index('\tpartition _Medidas = m\n')
    s = s[:k] + m + s[k:]
    open(p, 'wb').write(s.replace('\n', nl).encode('utf-8'))

# ---------- hoja 2: matriz ----------
pg = os.path.join(REP, 'a5e7e2027f0e1b2c3d05/visuals')
vp = os.path.join(pg, '56379da13fbd498fa084/visual.json')
j = rd(vp)
old = {pr['queryRef']: pr for pr in j['visual']['query']['queryState'].get('Values', {}).get('projections', [])}
if j['visual']['visualType'] == 'tableEx':
    def rp(ent, prop, name):
        return {"field": fcol(ent, prop), "queryRef": f"{ent}.{prop}", "nativeQueryRef": prop, "displayName": name}
    filas = [rp('Dim_Sede', 'Sede', 'Sede'), rp('Dim_Unidad', 'Unidad', 'Escuela / unidad'),
             rp('Dim_Agrupacion', 'Subagrupacion', 'Subagrupación'), rp(T, 'ID_Proyecto', 'ID proyecto'),
             rp(T, 'Nombre_Solicitud', 'Proyecto'), rp(T, 'Tipo_Item_Criterio', 'Tipo de ítem'),
             rp(T, 'Item', 'Ítem'), rp(T, 'Ejecutor', 'Ejecutor'), rp(T, 'Cantidad', 'Cantidad'),
             rp(T, 'OCO', 'OCO'), rp(T, 'Cuenta', 'Cuenta')]
    valores = [{"field": fmea('Presupuesto 2027 $'), "queryRef": "_Medidas.Presupuesto 2027 $",
                "nativeQueryRef": "Presupuesto 2027 $", "displayName": "Monto de la línea $"}]
    v = j['visual']
    v['visualType'] = 'pivotTable'
    v['query']['queryState'] = {"Rows": {"projections": filas}, "Values": {"projections": valores}}
    v['query']['sortDefinition'] = {"sort": [{"field": fmea('Presupuesto 2027 $'), "direction": "Descending"}], "isDefaultSort": True}
    niveles = []
    for n, f in enumerate(filas):
        lv = {"queryRefs": [f['queryRef']], "identityKeys": [f['field']], "isPinned": True}
        if n == len(filas) - 1: lv["isCollapsed"] = True
        niveles.append(lv)
    v['expansionStates'] = [{"roles": ["Rows"], "levels": niveles, "root": {}}]
    o = v['objects']
    anchos = {'Dim_Sede.Sede': 100, 'Dim_Unidad.Unidad': 165, 'Dim_Agrupacion.Subagrupacion': 160,
              T + '.ID_Proyecto': 110, T + '.Nombre_Solicitud': 280, T + '.Tipo_Item_Criterio': 150,
              T + '.Item': 280, T + '.Ejecutor': 75, T + '.Cantidad': 70, T + '.OCO': 80, T + '.Cuenta': 80,
              '_Medidas.Presupuesto 2027 $': 115}
    o['columnWidth'] = [{"properties": {"value": lit(f"{w}D")}, "selector": {"metadata": q}} for q, w in anchos.items()]
    o['rowHeaders'] = [{"properties": {"fontSize": lit("11D"), "fontColor": col('#1B1A17'), "backColor": col('#FFFDF8'),
                                       "wordWrap": lit("true"), "stepped": lit("false"),
                                       "showExpandCollapseButtons": lit("false")}}]
    o['values'][0]['properties']['wordWrap'] = lit("true")
    o['general'] = [{"properties": {"layout": lit("'Tabular'")}}]  # presentación Tabular (Esquema por defecto)
    o['subTotals'] = [{"properties": {"rowSubtotals": lit("false"), "columnSubtotals": lit("false")}}]
    o.pop('total', None)
    st = j['visual']['visualContainerObjects']['subTitle'][0]['properties']
    st['text'] = lit("'Cada proyecto aparece una sola vez. Haz clic en un proyecto para ver su total en el recuadro amarillo de la izquierda. Ordenado de mayor a menor monto.'")
    wr(vp, j)

# recuadro "Total del proyecto"
cid = 'c0a2d7e1f2027b0de019'
cdir = os.path.join(pg, cid); os.makedirs(cdir, exist_ok=True)
semi = "'''Segoe UI Semibold'', wf_segoe-ui_semibold, helvetica, arial, sans-serif'"
card = {
  "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.15.0/schema.json",
  "name": cid,
  "position": {"x": 8, "y": 772, "z": 12000, "height": 280, "width": 184, "tabOrder": 12000},
  "visual": {
    "visualType": "card",
    "query": {"queryState": {"Values": {"projections": [
        {"field": fmea('Tarjeta proyecto $'), "queryRef": "_Medidas.Tarjeta proyecto $",
         "nativeQueryRef": "Tarjeta proyecto $", "displayName": "Total del proyecto"}]}}},
    "objects": {
      "labels": [{"properties": {"color": col('#1B1A17'), "fontSize": lit("18D"), "fontFamily": lit(semi)}}],
      "categoryLabels": [{"properties": {"show": lit("false")}}]
    },
    "visualContainerObjects": {
      "title": [{"properties": {"show": lit("true"),
                                "text": {"expr": fmea('Tarjeta proyecto título')},
                                "fontSize": lit("11D"), "fontColor": col('#FFFFFF'), "bold": lit("true"),
                                "titleWrap": lit("true"), "alignment": lit("'left'")}}],
      "background": [{"properties": {"show": lit("true"), "color": col('#F2B300'), "transparency": lit("0D")}}],
      "border": [{"properties": {"show": lit("true"), "color": col('#1B1A17'), "radius": lit("10D")}}],
      "dropShadow": [{"properties": {"show": lit("true")}}]
    },
    "drillFilterOtherVisuals": True
  }
}
wr(os.path.join(cdir, 'visual.json'), card)

# ---------- hoja 5: árbol ----------
tp = os.path.join(REP, '6265933d77dac0ac7a9d/visuals/97e0e8a0c8cc4bea8ef7/visual.json')
j = rd(tp); v = j['visual']
ex = v['query']['queryState']['ExplainBy']['projections']
byq = {p['queryRef']: p for p in ex}
crit = {"field": fcol(T, 'Tipo_Item_Criterio'), "queryRef": T + ".Tipo_Item_Criterio",
        "nativeQueryRef": "Tipo_Item_Criterio", "displayName": "Tipo de ítem (criterio)"}
orden = [byq[T + '.Ejecutor'], crit] + [byq[q] for q in ['Dim_Sede.Sede', 'Dim_Agrupacion.Agrupacion', 'Dim_Agrupacion.Subagrupacion',
                                                         'Dim_Unidad.Unidad', T + '.Nombre_Solicitud', T + '.Item']]
for n, pr in enumerate(orden): pr['active'] = n < 2
v['query']['queryState']['ExplainBy']['projections'] = orden
lv = []
for n, pr in enumerate(orden):
    d = {"queryRefs": [pr['queryRef']], "identityKeys": [pr['field']], "isCollapsed": True}
    if n < 2: d["isPinned"] = True
    lv.append(d)
v['expansionStates'] = [{"roles": ["ExplainBy"], "levels": lv,
                         "root": {"children": [{"identityValues": [{"Literal": {"Value": "'CC'"}}], "isToggled": True}]}}]
v['visualContainerObjects']['subTitle'][0]['properties']['text'] = lit(
    "'Abre por ejecutor y tipo de ítem (criterio). Haz clic en otra barra para cambiar la rama o en + para abrir otro nivel: sede, agrupación, escuela, proyecto o ítem'")
wr(tp, j)
print('ok v2_19')
