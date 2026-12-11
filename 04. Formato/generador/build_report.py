# -*- coding: utf-8 -*-
"""Genera la carpeta 'BI CAPEX 2027.Report' (PBIR) con el diseño del BI OPEX.

Uso: python build_report.py <carpeta_report_OPEX> <carpeta_fondos> <salida>
"""
import copy
import hashlib
import json
import os
import shutil
import sys

OPEX, FONDOS, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
VC = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.11.0/schema.json"
PG = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.1.0/schema.json"
M = '_Medidas'
NAVY, YEL, GRIS, AZUL = '#1D2935', '#FFB800', '#9AA7B4', '#4E6E84'


def hid(*p):
    return hashlib.sha1('|'.join(p).encode()).hexdigest()[:20]


def lit(v):
    return {"expr": {"Literal": {"Value": v}}}


def color(c):
    return {"solid": {"color": lit(f"'{c}'")}}


def load(path):
    return json.load(open(os.path.join(OPEX, 'definition', 'pages', path, 'visual.json'), encoding='utf-8'))


# ── plantillas del OPEX ──────────────────────────────────────────────────────
TPL_PIVOT = load('7bc3845a1a829ff2c6f1/visuals/0483a70b87062a323f39')['visual']['objects']
TPL_PIVOT = {k: [o for o in v if 'metadata' not in (o.get('selector') or {})] for k, v in TPL_PIVOT.items()}
TPL_PIVOT.pop('columnWidth', None)
TPL_TABLE = load('934b6b1e8f187a7f5f65/visuals/6e420ca4d96895bfa8cf')['visual']['objects']
TPL_TABLE = {k: [o for o in v if 'metadata' not in (o.get('selector') or {})] for k, v in TPL_TABLE.items()}
TPL_TABLE.pop('columnWidth', None)
TPL_NAV = load('7bc3845a1a829ff2c6f1/visuals/07df928fa17f839f8ac9')['visual']
TPL_ICON = load('7bc3845a1a829ff2c6f1/visuals/8d900308f8646400ffa7')['visual']
TPL_BACK = load('934b6b1e8f187a7f5f65/visuals/373df32c9ac7c4cd3e0f')['visual']


def F(ent, prop):
    """Campo: columna 'Tabla.Columna' o medida 'Nombre' (sin punto de tabla)."""
    if ent == M:
        return {"Measure": {"Expression": {"SourceRef": {"Entity": M}}, "Property": prop}}
    return {"Column": {"Expression": {"SourceRef": {"Entity": ent}}, "Property": prop}}


def proj(ref, label=None, active=None):
    ent, prop = ref.split('.', 1) if not ref.startswith('#') else (M, ref[1:])
    p = {"field": F(ent, prop), "queryRef": f"{ent}.{prop}", "nativeQueryRef": prop}
    if active is not None:
        p["active"] = active
    if label:
        p["displayName"] = label
    return p


class Page:
    def __init__(self, num, name, fondo, drill=None):
        self.num, self.name, self.fondo, self.drill = num, name, fondo, drill
        self.id = hid('page', name)
        self.visuals = []
        self.z = 1000

    def add(self, x, y, w, h, visual, extra=None):
        self.z += 1000
        name = hid(self.id, str(len(self.visuals)))
        d = {"$schema": VC, "name": name,
             "position": {"x": x, "y": y, "z": self.z, "height": h, "width": w, "tabOrder": self.z},
             "visual": visual}
        if extra:
            d.update(extra)
        self.visuals.append(d)
        return d

    # ── visuales ──
    def nav(self):
        self.add(8, 236, 168, 520, copy.deepcopy(TPL_NAV), {"howCreated": "InsertVisualButton"})

    def icon(self, x=206, w=46):
        self.add(x, 132, w, 40, copy.deepcopy(TPL_ICON))

    def back(self):
        self.add(204, 132, 44, 40, copy.deepcopy(TPL_BACK), {"howCreated": "InsertVisualButton"})

    def slicer(self, x, ref, w=320):
        ent, prop = ref.split('.', 1)
        v = {"visualType": "slicer",
             "query": {"queryState": {"Values": {"projections": [proj(ref, active=True)]}}},
             "objects": {"data": [{"properties": {"mode": lit("'Dropdown'")}}],
                         "general": [{"properties": {"orientation": lit("1D")}}]},
             "drillFilterOtherVisuals": True,
             "syncGroup": {"groupName": f"{ent}_{prop}", "fieldChanges": True, "filterChanges": True}}
        self.add(x, 132, w, 40, v)

    def card(self, x, y, w, h, measure, label):
        v = {"visualType": "cardVisual",
             "query": {"queryState": {"Data": {"projections": [proj('#' + measure, label)]}}},
             "drillFilterOtherVisuals": True}
        self.add(x, y, w, h, v)

    def title(self, text):
        if text.startswith('#'):
            t = {"expr": {"Measure": {"Expression": {"SourceRef": {"Entity": M}}, "Property": text[1:]}}}
        else:
            t = lit("'" + text.replace("'", "''") + "'")
        return {"title": [{"properties": {"show": lit("true"), "text": t, "fontSize": lit("13D")}}]}

    def matrix(self, x, y, w, h, rows, values, title, widths=None, expand=1):
        objs = copy.deepcopy(TPL_PIVOT)
        objs["columnWidth"] = [{"properties": {"value": lit(f"{wd}D")}, "selector": {"metadata": proj(r)['queryRef']}}
                               for r, wd in (widths or {}).items()]
        v = {"visualType": "pivotTable",
             "query": {"queryState": {
                 "Rows": {"projections": [proj(r, l, active=(i == 0)) for i, (r, l) in enumerate(rows)]},
                 "Values": {"projections": [proj(r, l) for r, l in values]}}},
             "objects": objs,
             "visualContainerObjects": self.title(title),
             "drillFilterOtherVisuals": True}
        self.add(x, y, w, h, v)

    def table(self, x, y, w, h, cols, title, sort=None, asc=False, widths=None):
        objs = copy.deepcopy(TPL_TABLE)
        if widths:
            objs["columnWidth"] = [{"properties": {"value": lit(f"{wd}D")}, "selector": {"metadata": proj(r)['queryRef']}}
                                   for r, wd in widths.items()]
        q = {"queryState": {"Values": {"projections": [proj(r, l) for r, l in cols]}}}
        if sort:
            ent, prop = sort.split('.', 1) if not sort.startswith('#') else (M, sort[1:])
            q["sortDefinition"] = {"sort": [{"field": F(ent, prop), "direction": "Ascending" if asc else "Descending"}],
                                   "isDefaultSort": True}
        v = {"visualType": "tableEx", "query": q, "objects": objs,
             "visualContainerObjects": self.title(title), "drillFilterOtherVisuals": True}
        self.add(x, y, w, h, v)

    def chart(self, x, y, w, h, kind, cat, series, title, colors, sort=None):
        objs = {
            "dataPoint": [{"properties": {"fill": color(c)}, "selector": {"metadata": proj('#' + s)['queryRef']}}
                          for s, c in zip([s for s, _ in series], colors)],
            "labels": [{"properties": {"show": lit("true"), "labelDisplayUnits": lit("1D"), "fontSize": lit("9D")}}],
            "legend": [{"properties": {"show": lit("true"), "position": lit("'Top'")}}],
            "valueAxis": [{"properties": {"show": lit("false"), "gridlineShow": lit("false")}}],
            "categoryAxis": [{"properties": {"fontSize": lit("10D")}}],
        }
        q = {"queryState": {"Category": {"projections": [proj(cat[0], cat[1], active=True)]},
                            "Y": {"projections": [proj('#' + s, l) for s, l in series]}}}
        if sort and sort.startswith('='):  # orden por la categoría, ascendente
            q["sortDefinition"] = {"sort": [{"field": F(*cat[0].split('.', 1)), "direction": "Ascending"}], "isDefaultSort": True}
        elif sort:
            q["sortDefinition"] = {"sort": [{"field": F(M, sort), "direction": "Descending"}], "isDefaultSort": True}
        v = {"visualType": kind, "query": q, "objects": objs,
             "visualContainerObjects": self.title(title), "drillFilterOtherVisuals": True}
        self.add(x, y, w, h, v)

    # ── archivo ──
    def write(self, root):
        d = os.path.join(root, 'definition', 'pages', self.id)
        os.makedirs(os.path.join(d, 'visuals'), exist_ok=True)
        page = {"$schema": PG, "name": self.id, "displayName": self.name, "displayOption": "FitToPage",
                "height": 1080, "width": 1920,
                "objects": {"background": [{"properties": {"image": {"image": {
                    "name": lit(f"'{self.fondo}'"),
                    "url": {"expr": {"ResourcePackageItem": {"PackageName": "RegisteredResources", "PackageType": 1,
                                                              "ItemName": self.fondo}}},
                    "scaling": lit("'Fit'")}}}}]}}
        if self.drill:
            filters, params = [], []
            for ref in self.drill:
                ent, prop = ref.split('.', 1)
                fn = hid(self.id, 'f', ref)
                filters.append({"name": fn, "field": F(ent, prop), "type": "Categorical", "howCreated": "Drillthrough"})
                params.append({"name": hid(self.id, 'p', ref), "boundFilter": fn, "fieldExpr": F(ent, prop)})
            page["filterConfig"] = {"filters": filters}
            page["pageBinding"] = {"name": hid(self.id, 'binding'), "type": "Drillthrough", "parameters": params}
        json.dump(page, open(os.path.join(d, 'page.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
        for v in self.visuals:
            vd = os.path.join(d, 'visuals', v['name'])
            os.makedirs(vd, exist_ok=True)
            json.dump(v, open(os.path.join(vd, 'visual.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=2)


# ═════════════════════════════════════════════════════════════════════════════
S = [268, 596, 924, 1252, 1580]
SD = [304, 624, 944, 1264, 1584]
CARD5 = [200, 542, 884, 1226, 1568]
CARD4 = [200, 628, 1056, 1484]
ENT, AGR, SUB, DET = 'Dim_Agrupacion.Entidad', 'Dim_Agrupacion.Agrupacion', 'Dim_Agrupacion.Subagrupacion', 'Dim_Agrupacion.Detalle'
SEDE, UNI, TUNI = 'Dim_Sede.Sede', 'Dim_Unidad.Unidad', 'Dim_Unidad.Tipo_Unidad'
SL_ENT, SL_EST = 'Dim_Sociedad.Entidad', 'Dim_Agrupacion.Estado'
C_SERIES = [('Post Resolución 2026', 'Post Resolución 2026'), ('Ejecución 2026', 'Ejecución 2026'),
            ('Presupuesto 2027', 'Presupuesto 2027')]
C_COLORS = [GRIS, AZUL, YEL]
DRILL = [ENT, AGR, SUB, SEDE, UNI]
pages = []

# 1 · Resumen
p = Page(1, 'Resumen CAPEX 2027', 'fondo_01.png')
p.nav(); p.icon()
for x, f in zip(S, [SL_ENT, SL_EST, AGR]):
    p.slicer(x, f)
for x, (m, l) in zip(CARD5, [('Presupuesto 2027', 'Presupuesto 2027 · MM$'), ('Post Resolución 2026', 'Post Resolución 2026 · MM$'),
                             ('Ejecución 2026', 'Ejecución 2026 · MM$'), ('% Ejecución 2026', 'Ejecución 2026 / Post Resolución'),
                             ('Var. vs Post Res. 2026', 'Presupuesto 2027 vs Post Resolución 2026')]):
    p.card(x, 196, 334, 120, m, l)
p.matrix(200, 328, 1704, 732,
         [(ENT, 'Entidad'), (AGR, 'Agrupación'), (SUB, 'Subagrupación')],
         [('#Ejecución 2025 (lámina)', 'Ejecución 2025 · lámina'),
          ('#Estimación cierre 2026 (lámina)', 'Estimación cierre 2026 · lámina'),
          ('#Post Resolución 2026', 'Post Resolución 2026'), ('#Ejecución 2026', 'Ejecución 2026'),
          ('#% Ejecución 2026', '% ejec. 2026'), ('#Presupuesto 2027', 'Presupuesto 2027'),
          ('#Var. vs Post Res. 2026', 'Var. vs Post Res. 2026'), ('#Estado de aprobación', 'Estado')],
         '#Título Resumen', expand=2,
         widths={ENT: 420, '#Ejecución 2025 (lámina)': 150, '#Estimación cierre 2026 (lámina)': 170,
                 '#Post Resolución 2026': 150, '#Ejecución 2026': 140, '#% Ejecución 2026': 110,
                 '#Presupuesto 2027': 150, '#Var. vs Post Res. 2026': 150, '#Estado de aprobación': 230})
pages.append(p)

# 2 · Comparación por agrupación
p = Page(2, 'Comparación 2026 - 2027 por agrupación', 'fondo_02.png')
p.nav(); p.icon()
for x, f in zip(S, [SL_ENT, AGR, SUB]):
    p.slicer(x, f)
p.chart(200, 196, 1704, 420, 'clusteredBarChart', (AGR, 'Agrupación'), C_SERIES,
        'Post Resolución y ejecución 2026 frente al Presupuesto 2027 · MM$', C_COLORS, sort='Presupuesto 2027')
p.matrix(200, 628, 1704, 432,
         [(ENT, 'Entidad'), (AGR, 'Agrupación'), (SUB, 'Subagrupación'), (DET, 'Detalle')],
         [('#Post Resolución 2026', 'Post Resolución 2026'), ('#Ejecución 2026', 'Ejecución 2026'),
          ('#Presupuesto 2027', 'Presupuesto 2027'), ('#Presupuesto 2027 (lámina)', 'Presupuesto 2027 · lámina'),
          ('#Diferencia vs Post Res. 2026', 'Dif. vs Post Res. 2026'), ('#Var. vs Post Res. 2026', 'Var. vs Post Res. 2026'),
          ('#Var. vs Ejecución 2026', 'Var. vs Ejecución 2026')],
         'Detalle por agrupación · MM$', expand=2, widths={ENT: 480})
pages.append(p)

# 3 · Sede
p = Page(3, 'Presupuesto por sede', 'fondo_03.png')
p.nav(); p.icon()
for x, f in zip(S, [SL_ENT, AGR, SUB, UNI]):
    p.slicer(x, f)
p.chart(200, 196, 830, 864, 'clusteredBarChart', (SEDE, 'Sede'),
        [('Post Resolución 2026', 'Post Resolución 2026'), ('Presupuesto 2027', 'Presupuesto 2027')],
        'Post Resolución 2026 y Presupuesto 2027 por sede · MM$', [GRIS, YEL], sort='Presupuesto 2027')
p.matrix(1046, 196, 858, 864, [(SEDE, 'Sede'), (AGR, 'Agrupación'), (SUB, 'Subagrupación')],
         [('#Post Resolución 2026', 'Post Res. 2026'), ('#Ejecución 2026', 'Ejec. 2026'),
          ('#Presupuesto 2027', 'Ppto 2027'), ('#Var. vs Post Res. 2026', 'Var. vs Post Res.')],
         'Sede · MM$', widths={SEDE: 300})
pages.append(p)

# 4 · Escuela y unidad
p = Page(4, 'Presupuesto por escuela y unidad', 'fondo_04.png')
p.nav(); p.icon()
for x, f in zip(S, [SL_ENT, AGR, SUB, SEDE]):
    p.slicer(x, f)
p.matrix(200, 196, 1040, 864, [(TUNI, 'Tipo'), (UNI, 'Escuela / unidad'), (AGR, 'Agrupación')],
         [('#Post Resolución 2026', 'Post Res. 2026'), ('#Ejecución 2026', 'Ejec. 2026'),
          ('#Presupuesto 2027', 'Ppto 2027'), ('#Diferencia vs Post Res. 2026', 'Dif. vs Post Res.'),
          ('#Var. vs Post Res. 2026', 'Var. vs Post Res.')],
         'Escuela y unidad · MM$', expand=2, widths={TUNI: 420})
p.chart(1256, 196, 648, 864, 'clusteredBarChart', (UNI, 'Escuela / unidad'),
        [('Post Resolución 2026', 'Post Resolución 2026'), ('Presupuesto 2027', 'Presupuesto 2027')],
        'Escuela / unidad · MM$', [GRIS, YEL], sort='Presupuesto 2027')
pages.append(p)

# 5 · Tipo de ítem, ejecutor y plan mensual
p = Page(5, 'Tipo de ítem, ejecutor y plan mensual', 'fondo_05.png')
p.nav(); p.icon()
for x, f in zip(S, [SL_ENT, AGR, SEDE, UNI]):
    p.slicer(x, f)
p.chart(200, 196, 840, 420, 'clusteredBarChart', ('Presupuesto_CAPEX_2027.Tipo_Item', 'Tipo de ítem'),
        [('Presupuesto 2027', 'Presupuesto 2027')], 'Presupuesto 2027 por tipo de ítem · MM$', [YEL], sort='Presupuesto 2027')
p.chart(1056, 196, 848, 420, 'clusteredBarChart', ('Presupuesto_CAPEX_2027.Ejecutor', 'Ejecutor'),
        [('Presupuesto 2027', 'Presupuesto 2027')], 'Presupuesto 2027 por ejecutor · MM$', [YEL], sort='Presupuesto 2027')
p.chart(200, 628, 1704, 432, 'clusteredColumnChart', ('Plan_Mensual_2027.Mes', 'Mes'),
        [('Plan mensual 2027', 'Plan mensual 2027')], 'Plan de gasto 2027 por mes según la matriz · MM$ (sin SIS-ERP)', [NAVY], sort='=')
pages.append(p)

# 6 · Detalle 2027
p = Page(6, 'Detalle de partidas 2027', 'fondo_06.png', drill=DRILL)
p.nav(); p.back(); p.icon(252, 44)
for x, f in zip(SD, [SL_ENT, AGR, SEDE, UNI, 'Presupuesto_CAPEX_2027.Ejecutor']):
    p.slicer(x, f, 312)
for x, (m, l) in zip(CARD4, [('Presupuesto 2027', 'Presupuesto 2027 · MM$'), ('Líneas 2027', 'Líneas de la matriz'),
                             ('Solicitudes 2027', 'Solicitudes'), ('Post Resolución 2026', 'Post Resolución 2026 · MM$')]):
    p.card(x, 196, 420, 120, m, l)
p.table(196, 330, 1704, 730,
        [('Presupuesto_CAPEX_2027.ID_Matriz', 'ID'), (ENT, 'Entidad'), (AGR, 'Agrupación'), (SUB, 'Subagrupación'),
         (SEDE, 'Sede'), (UNI, 'Escuela / unidad'), ('Presupuesto_CAPEX_2027.Nombre_Solicitud', 'Solicitud'),
         ('Presupuesto_CAPEX_2027.Item', 'Ítem'), ('Presupuesto_CAPEX_2027.Tipo_Item', 'Tipo de ítem'),
         ('Presupuesto_CAPEX_2027.Ejecutor', 'Ejecutor'), ('Presupuesto_CAPEX_2027.OCO', 'OCO'),
         ('#Presupuesto 2027 $', 'Presupuesto 2027 $')],
        'Líneas de la Matriz CAPEX 2027', sort='#Presupuesto 2027 $')
pages.append(p)

# 7 · Detalle 2026
p = Page(7, 'Detalle de partidas 2026', 'fondo_07.png', drill=DRILL)
p.nav(); p.back(); p.icon(252, 44)
for x, f in zip(SD, [SL_ENT, AGR, SEDE, UNI, 'Base_CAPEX_2026.Cartera_CM']):
    p.slicer(x, f, 312)
for x, (m, l) in zip(CARD4, [('Post Resolución 2026', 'Post Resolución 2026 · MM$'), ('Ejecución 2026', 'Ejecución 2026 · MM$'),
                             ('% Ejecución 2026', 'Ejecución / Post Resolución'), ('Líneas 2026', 'Líneas del CM 2026')]):
    p.card(x, 196, 420, 120, m, l)
p.table(196, 330, 1704, 730,
        [(ENT, 'Entidad'), (AGR, 'Agrupación 2027'), (SUB, 'Subagrupación 2027'), ('Base_CAPEX_2026.Cartera_CM', 'Cartera CM 2026'),
         (SEDE, 'Sede'), (UNI, 'Escuela / unidad'), ('Base_CAPEX_2026.Nombre_Solicitud', 'Solicitud'),
         ('Base_CAPEX_2026.OCO', 'OCO'), ('#Post Resolución 2026 $', 'Post Resolución 2026 $'),
         ('#Ejecución 2026 $', 'Ejecución 2026 $')],
        '#Corte SAP', sort='#Post Resolución 2026 $')
pages.append(p)

# 8 · Conciliación y control
p = Page(8, 'Conciliación y control', 'fondo_08.png')
p.nav()
for x, (m, l) in zip(CARD5, [('Presupuesto 2027', 'Presupuesto 2027 · BI · MM$'),
                             ('Presentado 2027 (láminas)', 'Presupuesto 2027 · láminas · MM$'),
                             ('Diferencia BI - láminas', 'Diferencia BI - láminas · MM$'),
                             ('Cifras que cuadran', 'Cifras de lámina que cuadran'),
                             ('Estado del Modelo', 'Control de calidad')]):
    p.card(x, 196, 334, 120, m, l)
p.table(200, 328, 1704, 440,
        [('Conciliacion_Laminas.N', 'N°'), ('Conciliacion_Laminas.Sociedad', 'Entidad'),
         ('Conciliacion_Laminas.Lamina', 'Lámina'), ('Conciliacion_Laminas.Agrupacion', 'Agrupación'),
         ('Conciliacion_Laminas.Subagrupacion', 'Subagrupación'), ('Conciliacion_Laminas.Detalle', 'Detalle'),
         ('Conciliacion_Laminas.Monto_Lamina', 'Lámina MM$'), ('Conciliacion_Laminas.Monto_BI', 'BI MM$'),
         ('Conciliacion_Laminas.Diferencia', 'Diferencia'), ('Conciliacion_Laminas.Estado', 'Estado'),
         ('Conciliacion_Laminas.Explicacion', 'Explicación')],
        'Presupuesto 2027: cada cifra de las láminas frente al BI', sort='Conciliacion_Laminas.N', asc=True,
        widths={'Conciliacion_Laminas.N': 50, 'Conciliacion_Laminas.Explicacion': 420})
p.table(200, 780, 1704, 280,
        [('Control_Calidad.Codigo', 'Código'), ('Control_Calidad.Tipo', 'Tipo'), ('Control_Calidad.Chequeo', 'Chequeo'),
         ('Control_Calidad.Filas', 'Filas'), ('Control_Calidad.Monto_MM', 'MM$'), ('Control_Calidad.Estado', 'Estado')],
        'Control de calidad de las fuentes', sort='Control_Calidad.Codigo', asc=True,
        widths={'Control_Calidad.Chequeo': 900})
pages.append(p)

# ═════════════════════════════════════════════════════════════════════════════
if os.path.exists(OUT):
    shutil.rmtree(OUT)
os.makedirs(os.path.join(OUT, 'definition', 'pages'))
# archivos que se mantienen del OPEX
for rel in ['definition/report.json', 'definition/version.json']:
    shutil.copy(os.path.join(OPEX, rel), os.path.join(OUT, rel))
shutil.copytree(os.path.join(OPEX, 'StaticResources'), os.path.join(OUT, 'StaticResources'))
for f in os.listdir(FONDOS):
    shutil.copy(os.path.join(FONDOS, f), os.path.join(OUT, 'StaticResources', 'RegisteredResources', f))
json.dump({"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
           "version": "4.0", "datasetReference": {"byPath": {"path": "../BI CAPEX 2027.SemanticModel"}}},
          open(os.path.join(OUT, 'definition.pbir'), 'w'), indent=2)
json.dump({"$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
           "metadata": {"type": "Report", "displayName": "BI CAPEX 2027"},
           "config": {"version": "2.0", "logicalId": "6c1f3e8a-2027-4ca0-9e01-0c0ffee2027a"}},
          open(os.path.join(OUT, '.platform'), 'w'), indent=2)
for p in pages:
    p.write(OUT)
json.dump({"$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.1.0/schema.json",
           "pageOrder": [p.id for p in pages], "activePageName": pages[0].id},
          open(os.path.join(OUT, 'definition', 'pages', 'pages.json'), 'w'), indent=2)
print('ok', len(pages), 'páginas', sum(len(p.visuals) for p in pages), 'visuales')
