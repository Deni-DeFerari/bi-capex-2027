"""Implementación de referencia (Python) de las reglas del M, para obtener cifras esperadas."""
import pandas as pd, numpy as np
UNI={"Escuela de Ingeniería, Recursos Naturales y Medio Ambiente":"Escuela de Ingeniería y Recursos Naturales",
"Escuela de Ingeniería, Medio Ambiente y Recursos Naturales":"Escuela de Ingeniería y Recursos Naturales",
"Escuela de Turismo y Hotelería":"Escuela de Turismo y Hospitalidad",
"Escuela de Turismo y Hospitalidad y Hospitalidad":"Escuela de Turismo y Hospitalidad",
"Dirección General de Admisión, Comunicaciones y Extensión":"Dirección General de Admisión Comunicación y Extensión",
"Escuela Diseño":"Escuela de Diseño"}
SEDE={"Viña Del Mar":"Viña del Mar","Valparaíso - Quillota":"Valparaíso"}
def tx(v):
    if v is None or (isinstance(v,float) and np.isnan(v)) or v is pd.NA: return None
    t=" ".join(str(v).split()).strip(); return t or None
def sede(v): t=tx(v); return "(Sin sede)" if t is None else SEDE.get(t,t)
def uni(v): t=tx(v); return "(Sin unidad)" if t is None else UNI.get(t,t)
CART={"SIS-ERP":"Continuidad SIS-ERP","CAPE y APCA":"CAPE 2027"}
def niv27(soc,cart,sub,det):
    s = "FD" if cart=="Infraestructura" else "Liceo" if cart=="Liceo Renca" else soc
    det = det or sub
    if s=="FD": return s,"Infraestructura","Continuidad proyectos 2026" if sub=="Continuidad" else "Proyectos nuevos 2027",det
    if s=="Liceo": return s,"Liceo Renca","Infraestructura Casa Central (normalización)" if sub=="Infraestructura" else "Solicitud Liceo",det
    a=CART.get(cart,cart)
    if cart=="SIS-ERP": sb={"SIS-BANNER":"SIS","ERP-SAP":"ERP"}.get(sub,"Servicios complementarios SIS-ERP")
    elif cart=="CAPE y APCA": sb,det="CAPE y APCA 2027",sub
    else: sb=sub
    return s,a,sb,det
def niv26(r):
    c=(tx(r['Cartera']) or "").upper(); s=(tx(r['Subcartera']) or "").upper(); d=tx(r['Detalle Subcartera'])
    e=tx(r['Empresa']); n=(tx(r['Nombre solicitud']) or "").upper(); ej=(tx(r['Ejecutor']) or "").upper()
    reg="CM 2026 · "+(tx(r['Cartera']) or "(sin cartera)")+((" · "+tx(r['Subcartera'])) if tx(r['Subcartera']) else "")
    if c=="SIS-ERP":
        sb="Servicios complementarios SIS-ERP" if ("SIS" in n and "ERP" in n) else "SIS" if "SIS" in n else "ERP" if "ERP" in n else "Servicios complementarios SIS-ERP"
        return "IP","Continuidad SIS-ERP",sb,reg
    if c.startswith("RT 2021"): return "IP","Renovación tecnológica (RT)","Renovación tecnológica segmentada",reg
    if c=="CAPE 2024-2025": return "IP","CAPE continuidad","CAPE %s"%int(r['Año']),reg
    if c=="CAPE 2026 Y APCA": return "IP","CAPE continuidad","APCA 2026" if tx(r['Tipo Matriz origen'])=="APCA" else "CAPE 2026",reg
    if c.startswith("CAPEX REGULAR"):
        if d=="03. Infraestructura Crítica": return "IP","Inversión Sedes","Infraestructura (normalización)",reg
        if s=="DISCIPLINAR": return "IP","Reposición Equipamiento Escuela","Reposición Equipamiento Escuela",reg
        if s=="OPERACIONAL": return "IP","Inversión Sedes","Centralizado" if ej=="CC" else "Directo",reg
        if s=="CORPORATIVO": return "IP","Inversión Corporativo","Inversión Corporativo",reg
    if c=="ESPECIALES (FDR)":
        if e=="FD": return "FD","Infraestructura","Cartera FD 2026",reg
        if "SWITCH" in n: return "IP","Renovación de switches","Renovación de switches",reg
        if "CAPE" in n: return "IP","Renovación tecnológica (RT)","PC CAPE (A&N 2024 y Diseño 2026)",reg
    if c=="INFRAESTRUCTURA" or c.startswith("GRANDES OBRAS"): return "FD","Infraestructura","Cartera FD 2026",reg
    if c=="LICEO RENCA": return "Liceo","Liceo Renca","Infraestructura Casa Central (normalización)" if d=="Corporativo" else "Solicitud Liceo",reg
    return e or "IP","Sin equivalencia",tx(r['Cartera']) or "(sin cartera)",reg
def b27():
    m=pd.read_pickle('/home/claude/src/m27.pkl')
    out=m.apply(lambda r: pd.Series(niv27(tx(r.Sociedad),tx(r.Cartera),tx(r.Subcartera),tx(r.Detalle_Subcartera)),index=['Soc','Agr','Sub','Det']),axis=1)
    m=pd.concat([m,out],axis=1); m['Sede']=m.Division.map(sede); m['Unidad']=m.Unidad_Escuela.map(uni); m['Monto']=m.Post_Resolucion
    man=pd.DataFrame([dict(Soc='IP',Agr='Continuidad SIS-ERP',Sub='SIS',Det='Carga manual · lámina SIS-ERP',Sede='Casa Central',Unidad='Vicerrectoría Académica',Monto=2031e6),
                      dict(Soc='IP',Agr='Continuidad SIS-ERP',Sub='ERP',Det='Carga manual · lámina SIS-ERP',Sede='Casa Central',Unidad='Vicerrectoría Económica y Gestión',Monto=3435e6)])
    return pd.concat([m,man],ignore_index=True)
def b26():
    t=pd.read_pickle('/home/claude/cm/t26.pkl').astype(object); t=t.where(t.notna(),None)
    e=pd.read_pickle('/home/claude/cm/e26.pkl')
    out=t.apply(lambda r: pd.Series(niv26(r),index=['Soc','Agr','Sub','Det']),axis=1)
    t=pd.concat([t,out],axis=1); t['Sede']=t['División'].map(sede); t['Unidad']=t['Unidad o Escuela'].map(uni)
    t['PR']=pd.to_numeric(t['Post Resolución']).fillna(0).astype(float)
    t['OCOn']=pd.to_numeric(t.OCO,errors='coerce').astype(float)
    g=t.groupby('OCOn')['PR'].agg(['sum','size'])
    t=t.join(g,on='OCOn')
    ej=e.groupby(e['Órdenes.1'].astype(float))['Asignado'].sum().astype(float)
    w=np.where(t.OCOn.isna(),0,np.where(t['sum']>0,t.PR/t['sum'].replace(0,np.nan),1/t['size']))
    t['Ej']=t.OCOn.map(ej).fillna(0).astype(float)*np.nan_to_num(w)
    return t
if __name__=="__main__":
    pd.set_option('display.width',250); pd.set_option('display.max_rows',200)
    a=b27(); b=b26()
    A=a.groupby(['Soc','Agr','Sub'])['Monto'].sum().div(1e6).rename('P27')
    B=b.groupby(['Soc','Agr','Sub'])[['PR','Ej']].sum().div(1e6)
    r=pd.concat([B,A],axis=1).fillna(0).round(0); print(r.to_string()); print(r.groupby(level=0).sum()); print(r.sum())
    print(sorted(set(a.Sede)|set(b.Sede))); print(sorted(set(a.Unidad)|set(b.Unidad)))
