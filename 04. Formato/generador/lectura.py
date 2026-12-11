import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m_code as M, build_model as B
out=sys.argv[1]; os.makedirs(out,exist_ok=True)
H="// Copia de lectura. La fuente de verdad es la carpeta 'BI CAPEX 2027.SemanticModel':\n// si se edita algo, se edita allá o en Power BI Desktop.\n\n"
open(f'{out}/01_M_Presupuesto_CAPEX_2027.pq','w',encoding='utf-8').write(H+M.M_P27+'\n')
open(f'{out}/02_M_Base_CAPEX_2026.pq','w',encoding='utf-8').write(H+M.M_B26+'\n')
o=H
for n,src in [('Cifras_Presentacion',M.M_CIFRAS),('Ejecucion_SAP_2026',M.M_SAP),('Fecha_SAP',M.M_FECHA),('Dim_Sociedad',M.M_SOC),('Orden_Agrupacion',M.M_ORDEN),('Orden_Subagrupacion',M.M_ORDEN_SUB),
              ('fnArchivoFuentes',M.FN_ARCHIVO),('fnTexto',M.FN_TEXTO),('fnSede',M.FN_SEDE),('fnUnidad',M.FN_UNIDAD)]:
    o+=f"// ═══ {n} ═══\n{src}\n\n"
o+="// ═══ Consultas copiadas del Cuadro de Mando 2026 (grupo 'CM 2026', no se cargan) ═══\n"
for n,src in M.CM_QUERIES: o+=f"\n// ─── {n} ───\n{src}\n"
open(f'{out}/03_M_otras_consultas.pq','w',encoding='utf-8').write(o)
d=H.replace('//','--')
for t in [B.T_AGR,B.T_SEDE,B.T_UNI,B.T_PLAN,B.T_CONC,B.T_CC,B.T_CASC]: d+=f"-- ═══ {t['name']} ═══\n{t['name']} =\n{t['source'].strip()}\n\n"
open(f'{out}/04_DAX_tablas_calculadas.dax','w',encoding='utf-8').write(d)
d=H.replace('//','--')
for m in B.MEASURES:
    d+=(f"-- {m[4]}\n" if len(m)>4 and m[4] else '')+f"[{m[0]}] =\n{m[1]}\n\n"
open(f'{out}/05_DAX_medidas.dax','w',encoding='utf-8').write(d)
print(os.listdir(out))
