# v2_18: Presupuesto_CAPEX_2027 se lee directo de la lista SharePoint de la matriz
import sys, uuid
tmdl, mfile = sys.argv[1], sys.argv[2]
s = open(tmdl, 'rb').read().decode('utf-8').replace('\r\n', '\n')
m = open(mfile, encoding='utf-8').read().rstrip('\n').split('\n')
ini = s.index('\tpartition Presupuesto_CAPEX_2027 = m\n')
src = s.index('\t\tsource =\n', ini) + len('\t\tsource =\n')
fin = s.index('\n\n\tannotation PBI_NavigationStepName', src)
s = s[:src] + '\n'.join('\t\t\t\t' + l for l in m) + s[fin:]
if 'column Estado_Linea' not in s:
    k = s.index('\tcolumn Sede_Origen\n')
    s = s[:k] + ('\t/// Estado de la línea en la lista SharePoint de la matriz (p. ej. Vigente).\n\tcolumn Estado_Linea\n\t\tdataType: string\n'
                 '\t\tdisplayFolder: Origen en la matriz\n\t\tlineageTag: ' + str(uuid.uuid4()) + '\n\t\tsummarizeBy: none\n'
                 '\t\tsourceColumn: Estado_Linea\n\n\t\tannotation SummarizationSetBy = Automatic\n\n') + s[k:]
s = s.replace('\t/// Fila de Excel en la hoja Matriz 2027.\n', '\t/// ID del elemento en la lista SharePoint de la matriz.\n')
s = s.replace('\t/// ID de proyecto de la lista SharePoint Matriz_CAPEX_2027 (o del Excel si lo trae).\n', '\t/// ID de proyecto de la lista SharePoint de la matriz.\n')
s = s.replace('la línea viene marcada con el prefijo «ODV_» en Tipo_Item de la matriz.', 'la línea viene marcada con el prefijo «ODV_» en Tipo_Item_Criterio de la matriz.')
open(tmdl, 'wb').write(s.replace('\n', '\r\n').encode('utf-8'))
print('ok')
