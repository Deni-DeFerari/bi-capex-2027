import json,os,glob,sys
A,B=sys.argv[1],sys.argv[2]
def walk(d):
    out={}
    for f in glob.glob(d+'/definition/**/*.json',recursive=True): out[os.path.relpath(f,d)]=json.load(open(f,encoding='utf-8'))
    return out
a,b=walk(A),walk(B)
def diff(x,y,p=''):
    if type(x)!=type(y): print('  ~',p,':',json.dumps(x,ensure_ascii=False)[:150],'->',json.dumps(y,ensure_ascii=False)[:150]); return
    if isinstance(x,dict):
        for k in set(x)|set(y):
            if k in ('$schema',): continue
            if k not in x: print('  +',p+'/'+k,json.dumps(y[k],ensure_ascii=False)[:200])
            elif k not in y: print('  -',p+'/'+k)
            else: diff(x[k],y[k],p+'/'+k)
    elif isinstance(x,list):
        if len(x)!=len(y): print('  ~',p,'len',len(x),'->',len(y), json.dumps(y,ensure_ascii=False)[:300]); return
        for i,(u,v) in enumerate(zip(x,y)): diff(u,v,f'{p}[{i}]')
    elif x!=y: print('  ~',p,':',repr(x)[:120],'->',repr(y)[:120])
for f in sorted(set(a)|set(b)):
    if f not in a: print('+ ARCHIVO',f); continue
    if f not in b: print('- ARCHIVO',f); continue
    if a[f]!=b[f]:
        print('#',f); diff(a[f],b[f])
