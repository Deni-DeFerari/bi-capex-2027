# v2_17: agrega ID_Proyecto y Tipo_Item_Criterio a Presupuesto_CAPEX_2027
import sys, uuid, re
tmdl, mfile = sys.argv[1], sys.argv[2]
raw = open(tmdl, 'rb').read().decode('utf-8')
nl = '\r\n' if '\r\n' in raw else '\n'
s = raw.replace('\r\n', '\n')
m = open(mfile, encoding='utf-8').read().rstrip('\n').split('\n')
ini = s.index('\tpartition Presupuesto_CAPEX_2027 = m\n')
src = s.index('\t\tsource =\n', ini) + len('\t\tsource =\n')
fin = s.index('\n\n\tannotation PBI_NavigationStepName', src)
s = s[:src] + '\n'.join(('\t\t\t\t' + l) if l else '' for l in m) + s[fin:]

def col(nombre, carpeta, desc):
    return (f'\t/// {desc}\n\tcolumn {nombre}\n\t\tdataType: string\n\t\tdisplayFolder: {carpeta}\n'
            f'\t\tlineageTag: {uuid.uuid4()}\n\t\tsummarizeBy: none\n\t\tsourceColumn: {nombre}\n\n'
            f'\t\tannotation SummarizationSetBy = Automatic\n\n')
if 'column Tipo_Item_Criterio' not in s:
    k = s.index('\tcolumn Item\n')
    s = s[:k] + col('Tipo_Item_Criterio', 'Presentación', 'Tipo de ítem (criterio) tal cual viene en la matriz; las Obras de Verano traen el prefijo «ODV_».') + s[k:]
if 'column ID_Proyecto' not in s:
    k = s.index('\tcolumn Sede_Origen\n')
    s = s[:k] + col('ID_Proyecto', 'Origen en la matriz', 'ID de proyecto de la lista SharePoint Matriz_CAPEX_2027 (o del Excel si lo trae).') + s[k:]
open(tmdl, 'wb').write(s.replace('\n', nl).encode('utf-8'))
print('ok', s.count('column '), 'columnas')
