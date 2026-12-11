import re,os,glob,json,sys
def model(d):
    out={}
    for f in glob.glob(d+'/definition/tables/*.tmdl'):
        t=open(f,encoding='utf-8').read().replace('\r\n','\n'); tn=os.path.basename(f)[:-5]
        # measures
        for m in re.finditer(r"^\tmeasure ('(?:[^']|'')+'|\S+) =(.*?)(?=^\t\t(?:formatString|displayFolder|lineageTag|isHidden)|\Z)",t,re.M|re.S):
            out[('M',tn,m.group(1).strip("'"))]=re.sub(r'\s+',' ',m.group(2)).strip()
        for c in re.findall(r"^\tcolumn ('(?:[^']|'')+'|\S+)",t,re.M): out[('C',tn,c.strip("'"))]=''
        p=re.search(r"\tpartition .*?source =(.*?)(?=^\tannotation|\Z)",t,re.S|re.M)
        if p: out[('P',tn,'')]=re.sub(r'\s+',' ',p.group(1)).strip()
    r=open(d+'/definition/relationships.tmdl',encoding='utf-8').read().replace('\r\n','\n')
    for a,b in re.findall(r"fromColumn: (.*)\n\ttoColumn: (.*)",r): out[('R',a.strip(),b.strip())]=''
    e=open(d+'/definition/expressions.tmdl',encoding='utf-8').read().replace('\r\n','\n')
    for m in re.finditer(r"^expression ('(?:[^']|'')+'|\S+) =(.*?)(?=^\tlineageTag)",e,re.M|re.S): out[('E',m.group(1).strip("'"),'')]=re.sub(r'\s+',' ',m.group(2)).strip()
    return out
a=model(sys.argv[1]); b=model(sys.argv[2])
for k in sorted(set(a)|set(b)):
    if k not in a: print('+ NUEVO',k, b[k][:300])
    elif k not in b: print('- QUITADO',k)
    elif a[k]!=b[k]: print('~ CAMBIO',k,'\n   antes:',a[k][:300],'\n   ahora:',b[k][:300])
