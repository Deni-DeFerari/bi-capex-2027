import json,glob,uuid,copy,os
B="BI CAPEX 2027"; SM=B+".SemanticModel/definition/"; PG=B+".Report/definition/pages/"
def rw(fn,fun):
    t=open(fn,encoding="utf-8",newline="").read(); crlf="\r\n" in t; u=t.replace("\r\n","\n"); u2=fun(u); assert u2!=u,fn
    open(fn,"w",encoding="utf-8",newline="").write(u2.replace("\n","\r\n") if crlf else u2); print(fn,"ok")
def ld(f): return json.load(open(f,encoding="utf-8"))
def sv(f,o): os.makedirs(os.path.dirname(f),exist_ok=True); json.dump(o,open(f,"w",encoding="utf-8"),indent=2,ensure_ascii=False)
L=lambda v:{"expr":{"Literal":{"Value":v}}}; C=lambda c:{"solid":{"color":L("'"+c+"'")}}
IDS26='{ "2026-0100-0759", "2026-0400-0632", "2026-0500-0243", "2026-0500-0249", "2026-0500-0275", "2026-0600-0678", "2026-0600-0679", "2026-0600-0692", "2026-0600-0693", "2026-0600-0694", "2026-0600-0695", "2026-0600-0698", "2026-0600-0704", "2026-0900-0574", "2026-1000-0143", "2026-1000-0144", "2026-1100-0409", "2026-1100-0414", "2026-1100-0415", "2026-1100-0419", "2026-1200-0388", "2026-1300-0462", "2026-1400-0294", "2026-1400-0296", "2026-1400-0306", "2026-1400-0312", "2026-1400-0314", "2026-1400-0318", "2026-1800-0538", "2026-1900-0368", "2026-1900-0372", "2026-2400-0333", "2026-2600-0163", "2026-2600-0165", "2026-2800-0655", "APCA-2024-0500-0003", "APCA-2026-1800-0002", "CAPE-2024-0600-0041", "CAPE-2024-0800-0007", "CAPE-2024-1000-0004", "CAPE-2024-1100-0026", "CAPE-2024-1200-0024", "CAPE-2024-1300-0028", "CAPE-2024-1400-0013", "CAPE-2024-1800-0032", "CAPE-2024-1900-0022", "CAPE-2026-0600-0014" }'
# ═══ MODELO
open(SM+"tables/Dim_ODV.tmdl","w",encoding="utf-8",newline="").write("\r\n".join([
 "/// Obra de Verano: dimensión común a 2026 (listas del Cuadro de Mando) y 2027 (prefijo ODV_ en la matriz).","table Dim_ODV",f"\tlineageTag: {uuid.uuid4()}","",
 "\tcolumn ODV","\t\tdataType: string",f"\t\tlineageTag: {uuid.uuid4()}","\t\tsummarizeBy: none","\t\tisNameInferred","\t\tsourceColumn: [ODV]","\t\tsortByColumn: Orden_ODV","","\t\tannotation SummarizationSetBy = Automatic","",
 "\tcolumn Orden_ODV","\t\tdataType: int64","\t\tisHidden","\t\tformatString: 0",f"\t\tlineageTag: {uuid.uuid4()}","\t\tsummarizeBy: none","\t\tisNameInferred","\t\tsourceColumn: [Orden_ODV]","","\t\tannotation SummarizationSetBy = Automatic","",
 "\tpartition Dim_ODV = calculated","\t\tmode: import","\t\tsource =",'\t\t\t\tDATATABLE ( "ODV", STRING, "Orden_ODV", INTEGER, { { "Obra de verano", 1 }, { "Resto", 2 } } )',""]))
rw(SM+"model.tmdl",lambda u:u.replace("ref table ODV_2027\n","ref table ODV_2027\nref table Dim_ODV\n",1))
col=lambda expr:("\t/// Obra de verano o Resto (filtro ODV común a 2026 y 2027).\n\tcolumn ODV = "+expr+"\n\t\tdataType: string\n\t\tdisplayFolder: Aprobación\n\t\tsummarizeBy: none\n\n")
rw(SM+"tables/Presupuesto_CAPEX_2027.tmdl",lambda u:u.replace("\tpartition Presupuesto_CAPEX_2027 ",col('IF ( Presupuesto_CAPEX_2027[Es_ODV], "Obra de verano", "Resto" )')+"\tpartition Presupuesto_CAPEX_2027 ",1))
rw(SM+"tables/Base_CAPEX_2026.tmdl",lambda u:u.replace("\tpartition Base_CAPEX_2026 ",col('IF ( Base_CAPEX_2026[ID_Solicitud] IN '+IDS26+', "Obra de verano", "Resto" )').replace("displayFolder: Aprobación","displayFolder: Origen en el CM")+"\tpartition Base_CAPEX_2026 ",1))
rw(SM+"relationships.tmdl",lambda u:u.rstrip("\n")+"\n\n"+"".join(f"relationship {uuid.uuid4()}\n\tfromColumn: {t}.ODV\n\ttoColumn: Dim_ODV.ODV\n\n" for t in ("Presupuesto_CAPEX_2027","Base_CAPEX_2026")))
rw(SM+"tables/_Medidas.tmdl",lambda u:u.replace("\tmeasure 'Dif. 2027 vs Ejec. 2026'","\t/// 1 si la fila tiene Ejecución 2026 o Presupuesto 2027 (para ocultar filas en cero sin cambiar los totales).\n\tmeasure 'Fila con datos' = IF ( NOT ISBLANK ( [Presupuesto 2027] ) || ( NOT ISBLANK ( [Ejecución 2026] ) && [Ejecución 2026] <> 0 ), 1 )\n\t\tformatString: 0\n\t\tdisplayFolder: 9. Interactivo\n\t\tlineageTag: "+str(uuid.uuid4())+"\n\n\tmeasure 'Dif. 2027 vs Ejec. 2026'",1))
# ═══ INFORME
P1,PM,P2,P3,P4="3607bbc561e0be9d6890","a5e7e2027f0e1b2c3d05","ee02938a39256989ced8","d9d8415b7317753abe26","6265933d77dac0ac7a9d"
tpl=ld(PG+P1+"/visuals/e8fdc3adaaf7d158b537/visual.json")
def odv_slicer(p,x,w):
    o=copy.deepcopy(tpl); o["name"]=uuid.uuid4().hex[:20]; o["position"].update(x=x,width=w)
    pr=o["visual"]["query"]["queryState"]["Values"]["projections"][0]
    pr.update(field={"Column":{"Expression":{"SourceRef":{"Entity":"Dim_ODV"}},"Property":"ODV"}},queryRef="Dim_ODV.ODV",nativeQueryRef="ODV",displayName="Obra de verano")
    o["visual"]["objects"].get("general",[{"properties":{}}])[0]["properties"].pop("filter",None)
    o["visual"]["syncGroup"]={"groupName":"Dim_ODV_ODV","fieldChanges":True,"filterChanges":True}
    sv(PG+p+"/visuals/"+o["name"]+"/visual.json",o)
for p,x in [(P1,1252),(P2,1580),(P3,1580),(P4,1580)]: odv_slicer(p,x,320)
# Maestro: 7 segmentadores de 226 px
sl=sorted([f for f in glob.glob(PG+PM+"/visuals/*/visual.json") if ld(f)["visual"]["visualType"]=="slicer"],key=lambda f:ld(f)["position"]["x"])
for i,f in enumerate(sl): o=ld(f); o["position"].update(x=268+i*232,width=226); sv(f,o)
odv_slicer(PM,268+len(sl)*232,226)
# Sede: ocultar filas sin ejecución ni presupuesto (los totales no cambian)
f=PG+P2+"/visuals/4679aa0b09711757587b/visual.json"; o=ld(f); fl=o.setdefault("filterConfig",{"filters":[]})["filters"]
fl.append({"name":uuid.uuid4().hex[:20],"field":{"Measure":{"Expression":{"SourceRef":{"Entity":"_Medidas"}},"Property":"Fila con datos"}},"type":"Advanced",
 "filter":{"Version":2,"From":[{"Name":"_","Entity":"_Medidas","Type":0}],"Where":[{"Condition":{"Not":{"Expression":{"Comparison":{"ComparisonKind":0,"Left":{"Measure":{"Expression":{"SourceRef":{"Source":"_"}},"Property":"Fila con datos"}},"Right":{"Literal":{"Value":"null"}}}}}}}]},"howCreated":"User"})
sv(f,o)
# Escuela: nombre en 200 px con ajuste de texto; tabla y gráfico se reacomodan
f=PG+P3+"/visuals/10daab6013bedabd578d/visual.json"; o=ld(f); ob=o["visual"]["objects"]
for e in ob["columnWidth"]:
    if e["selector"]["metadata"]=="Dim_Unidad.Unidad_2027": e["properties"]["value"]=L("200D")
ob["rowHeaders"][0]["properties"]["wordWrap"]=L("true"); o["position"].update(x=200,width=810); sv(f,o)
f=PG+P3+"/visuals/47aed76f3cbb27b61f71/visual.json"; o=ld(f); o["position"].update(x=1026,width=878)
ca=o["visual"]["objects"].setdefault("categoryAxis",[{"properties":{}}])[0]["properties"]; ca["maxMarginFactor"]=L("30L"); sv(f,o)
# Cascada: rótulos del eje X completos
for f in glob.glob(PG+P1+"/visuals/*/visual.json"):
    o=ld(f)
    if o["visual"]["visualType"]=="waterfallChart":
        ca=o["visual"].setdefault("objects",{}).setdefault("categoryAxis",[{"properties":{}}])[0]["properties"]
        ca["maxMarginFactor"]=L("50L"); ca["fontSize"]=L("9D"); sv(f,o)
    if o["visual"]["visualType"]=="actionButton" and "Drillthrough" in json.dumps(o["visual"].get("visualContainerObjects",{})):
        ob=o["visual"]["objects"]
        ob["text"]=[{"properties":{"show":L("true")}},
          {"properties":{"text":L("'VER EL MONTO SELECCIONADO EN EL MAESTRO  →'"),"fontColor":C("#1B1A17"),"fontSize":L("13D"),"bold":L("true")},"selector":{"id":"default"}},
          {"properties":{"text":L("'→  Haz clic en un monto de la tabla y luego aquí para verlo en el Maestro'"),"fontColor":C("#F2B300"),"fontSize":L("12D"),"bold":L("true")},"selector":{"id":"disabled"}}]
        ob["fill"]=[{"properties":{"show":L("true")}},{"properties":{"fillColor":C("#F2B300"),"transparency":L("0D")},"selector":{"id":"default"}},{"properties":{"fillColor":C("#1B1A17"),"transparency":L("0D")},"selector":{"id":"disabled"}}]
        ob["outline"]=[{"properties":{"show":L("true")}},{"properties":{"lineColor":C("#F2B300"),"weight":L("2D")},"selector":{"id":"default"}},{"properties":{"lineColor":C("#F2B300"),"weight":L("2D")},"selector":{"id":"disabled"}}]
        sv(f,o)
for f in glob.glob(PG+"**/*.json",recursive=True): json.load(open(f,encoding="utf-8"))
print("informe ok")
