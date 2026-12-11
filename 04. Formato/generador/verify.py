import os, re, json, glob, sys
SM, REP = sys.argv[1], sys.argv[2]
cols, meas = {}, set()
for f in glob.glob(os.path.join(SM,'definition/tables/*.tmdl')):
    t=os.path.basename(f)[:-5]; txt=open(f,encoding='utf-8').read()
    cols[t]=set(re.findall(r"^\tcolumn '?([^'\n]+?)'?$",txt,re.M))
    for m in re.findall(r"^\tmeasure '?(.+?)'? =",txt,re.M): meas.add(m.strip("'"))
err=[]
for f in glob.glob(os.path.join(REP,'definition/pages/*/visuals/*/visual.json'))+glob.glob(os.path.join(REP,'definition/pages/*/page.json')):
    s=open(f,encoding='utf-8').read()
    for kind,ent,prop in re.findall(r'"(Column|Measure)": \{\s*"Expression": \{\s*"SourceRef": \{\s*"Entity": "([^"]+)"\s*\}\s*\},\s*"Property": "([^"]+)"',s):
        if kind=='Measure' and prop not in meas: err.append(('measure',prop,f))
        if kind=='Column' and prop not in cols.get(ent,()): err.append(('column',ent,prop,f))
    for m in re.findall(r'"metadata": "([^"]+)"',s):
        e,p=m.split('.',1)
        if not (p in meas or p in cols.get(e,())): err.append(('metadata',m))
# DAX refs
dax=''
for f in glob.glob(os.path.join(SM,'definition/tables/*.tmdl')): dax+=open(f,encoding='utf-8').read()
part = re.split(r'\tpartition ',dax)
for t,c in set(re.findall(r'\b([A-Z][A-Za-z_0-9]+)\[([^\]]+)\]',dax)):
    if t in cols and c not in cols[t]: err.append(('dax col',t,c))
for m in set(re.findall(r"(?<![\w\]'])\[([^\]]+)\]",dax)):
    pass
print('tablas',{k:len(v) for k,v in cols.items()}); print('medidas',len(meas))
print('ERRORES' if err else 'sin errores de referencia'); [print(e) for e in err[:40]]
