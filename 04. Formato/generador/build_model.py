# -*- coding: utf-8 -*-
"""Genera la carpeta 'BI CAPEX 2027.SemanticModel' (TMDL)."""
import json
import os
import sys
import uuid

sys.path.insert(0, os.path.dirname(__file__))
import m_code as M  # noqa: E402

OUT = sys.argv[1]
NS = uuid.UUID('6c1f3e8a-2027-4ca0-9e01-0c0ffee20270')


def tag(*parts):
    return str(uuid.uuid5(NS, '|'.join(parts)))


def q(name):
    """Nombre TMDL: entre comillas si no es un identificador simple."""
    if name.replace('_', '').isalnum() and not name[0].isdigit():
        return name
    return "'" + name.replace("'", "''") + "'"


def indent(text, n):
    pad = '\t' * n
    return '\n'.join((pad + l) if l.strip() else '' for l in text.split('\n'))


DT = {'s': 'string', 'i': 'int64', 'd': 'double', 'b': 'boolean', 't': 'dateTime'}


def table_tmdl(t):
    L = []
    if t.get('desc'):
        L.append(f"/// {t['desc']}")
    L.append(f"table {q(t['name'])}")
    if t.get('hidden'):
        L.append('\tisHidden')
    L.append(f"\tlineageTag: {tag('t', t['name'])}")
    L.append('')
    for m in t.get('measures', []):
        name, expr, fmt, folder = m[:4]
        desc = m[4] if len(m) > 4 else None
        hidden = m[5] if len(m) > 5 else False
        if desc:
            L.append(f"\t/// {desc}")
        if '\n' in expr:
            L.append(f"\tmeasure {q(name)} =")
            L.append(indent(expr.strip('\n'), 3))
        else:
            L.append(f"\tmeasure {q(name)} = {expr}")
        fsd = m[6] if len(m) > 6 else None
        if fmt and not fsd:
            L.append(f"\t\tformatString: {fmt}")
        if hidden:
            L.append('\t\tisHidden')
        L.append(f"\t\tdisplayFolder: {folder}")
        L.append(f"\t\tlineageTag: {tag('m', t['name'], name)}")
        if fsd:  # objeto hijo: va después de las propiedades
            L.append('')
            L.append(f"\t\tformatStringDefinition = {fsd}")
        L.append('')
    calc = t['kind'] == 'calculated'
    for c in t.get('columns', []):
        name, typ = c[0], c[1]
        o = c[2] if len(c) > 2 else {}
        if o.get('desc'):
            L.append(f"\t/// {o['desc']}")
        L.append(f"\tcolumn {q(name)}")
        L.append(f"\t\tdataType: {DT[typ]}")
        if o.get('hidden'):
            L.append('\t\tisHidden')
        if o.get('fmt'):
            L.append(f"\t\tformatString: {o['fmt']}")
        elif typ == 'i':
            L.append('\t\tformatString: 0')
        elif typ == 'd':
            L.append('\t\tformatString: #,0')
        if o.get('folder'):
            L.append(f"\t\tdisplayFolder: {o['folder']}")
        L.append(f"\t\tlineageTag: {tag('c', t['name'], name)}")
        L.append(f"\t\tsummarizeBy: {o.get('sum', 'none')}")
        if calc:
            L.append('\t\tisNameInferred')
            L.append(f"\t\tsourceColumn: [{name}]")
        else:
            L.append(f"\t\tsourceColumn: {name}")
        if o.get('sortBy'):
            L.append(f"\t\tsortByColumn: {q(o['sortBy'])}")
        L.append('')
        L.append('\t\tannotation SummarizationSetBy = Automatic')
        L.append('')
    if t['kind'] == 'm':
        L.append(f"\tpartition {q(t['name'])} = m")
        L.append('\t\tmode: import')
        L.append('\t\tsource =')
        L.append(indent(t['source'].strip('\n'), 4))
        L.append('')
        L.append('\tannotation PBI_NavigationStepName = Navegación')
        L.append('')
        L.append('\tannotation PBI_ResultType = Table')
    elif calc:
        L.append(f"\tpartition {q(t['name'])} = calculated")
        L.append('\t\tmode: import')
        L.append('\t\tsource =')
        L.append(indent(t['source'].strip('\n'), 4))
        L.append('')
        L.append(f"\tannotation PBI_Id = {tag('t', t['name']).replace('-', '')}")
    elif t['kind'] == 'measures':
        L.append(f"\tpartition {q(t['name'])} = m")
        L.append('\t\tmode: import')
        L.append('\t\tsource =')
        L.append(indent('let\n    Origen = Table.FromRows(Json.Document(Binary.Decompress(Binary.FromText("i44FAA==", BinaryEncoding.Base64), Compression.Deflate)), let _t = ((type nullable text) meta [Serialized.Text = true]) in type table [_Medidas = _t]),\n    #"Tipo cambiado" = Table.TransformColumnTypes(Origen,{{"_Medidas", type text}}),\n    #"Columnas quitadas" = Table.RemoveColumns(#"Tipo cambiado",{"_Medidas"})\nin\n    #"Columnas quitadas"', 4))
        L.append('')
        L.append('\tannotation PBI_ResultType = Table')
    L.append('')
    return '\n'.join(L)


# ═════════════════════════════════════════════════════════════════════════════
# TABLAS
# ═════════════════════════════════════════════════════════════════════════════
P, PR = 'Presentación', 'Origen en la matriz'
MESES = [f'Mes_{i:02d}' for i in range(1, 13)]

T_P27 = dict(
    name='Presupuesto_CAPEX_2027', kind='m', source=M.M_P27,
    desc='Presupuesto final CAPEX 2027: una fila por línea de la Matriz CAPEX 2027.',
    columns=[
        ('Sociedad', 's', dict(folder=P, desc='Entidad: IP, FD o Liceo.')),
        ('Agrupacion', 's', dict(folder=P, desc='Cartera de la matriz.')),
        ('Subagrupacion', 's', dict(folder=P)),
        ('Detalle', 's', dict(folder=P)),
        ('Clave_Detalle', 's', dict(hidden=True)),
        ('Sede', 's', dict(folder=P)),
        ('Unidad', 's', dict(folder=P, desc='Escuela o unidad, con el nombre de la matriz 2027.')),
        ('Nombre_Solicitud', 's', dict(folder=P)),
        ('Descripcion', 's', dict(folder=P)),
        ('Carreras_Destino', 's', dict(folder=P)),
        ('Ejecutor', 's', dict(folder=P)),
        ('Tipo_Item', 's', dict(folder=P)),
        ('Item', 's', dict(folder=P)),
        ('Cantidad', 'd', dict(folder=P)),
        ('OCO', 'i', dict(folder=P)),
        ('CECO', 's', dict(folder=P)),
        ('Cuenta', 's', dict(folder=P)),
        ('Monto', 'd', dict(desc='Post_Resolucion de la matriz, en pesos.', sum='sum')),
        ('Monto_Resolucion', 'd', dict(sum='sum')),
    ] + [(m, 'd', dict(hidden=True, folder='Plan mensual')) for m in MESES] + [
        ('Diferencia_Meses', 'd', dict(hidden=True, folder='Control')),
        ('Es_Disponible', 'b', dict(folder='Control')),
        ('ID_Matriz', 'i', dict(folder=PR)),
        ('Sede_Origen', 's', dict(folder=PR)),
        ('Unidad_Origen', 's', dict(folder=PR)),
        ('Archivo_Origen', 's', dict(folder=PR)),
        ('Fila_Origen', 'i', dict(folder=PR, desc='Fila de Excel en la hoja Matriz 2027.')),
    ])

T_B26 = dict(
    name='Base_CAPEX_2026', kind='m', source=M.M_B26,
    desc='Post Resolución y ejecución 2026 del Cuadro de Mando, llevadas a las agrupaciones 2027.',
    columns=[
        ('Sociedad', 's', dict(folder=P)),
        ('Agrupacion', 's', dict(folder=P)),
        ('Subagrupacion', 's', dict(folder=P)),
        ('Detalle', 's', dict(folder=P, desc='Cartera y subcartera del Cuadro de Mando 2026.')),
        ('Clave_Detalle', 's', dict(hidden=True)),
        ('Sede', 's', dict(folder=P)),
        ('Unidad', 's', dict(folder=P)),
        ('Nombre_Solicitud', 's', dict(folder=P)),
        ('Tipo_Item', 's', dict(folder=P)),
        ('Item', 's', dict(folder=P)),
        ('Ejecutor', 's', dict(folder=P)),
        ('Trimestre', 's', dict(folder=P)),
        ('OCO', 'i', dict(folder=P)),
        ('Resolucion', 'd', dict(sum='sum')),
        ('Post_Resolucion', 'd', dict(sum='sum')),
        ('Ejecucion_Real', 'd', dict(sum='sum')),
        ('Ejecucion_Asignada', 'd', dict(sum='sum', desc='Asignado SAP (real + comprometido) de la OCO, repartido entre sus líneas.')),
        ('Peso_OCO', 'd', dict(hidden=True, fmt='0.0000')),
        ('Lineas_OCO', 'i', dict(hidden=True)),
        ('ID_Solicitud', 's', dict(folder='Origen en el CM')),
        ('Empresa_CM', 's', dict(folder='Origen en el CM')),
        ('Cartera_CM', 's', dict(folder='Origen en el CM')),
        ('Subcartera_CM', 's', dict(folder='Origen en el CM')),
        ('Detalle_CM', 's', dict(folder='Origen en el CM')),
        ('Sede_Origen', 's', dict(folder='Origen en el CM')),
        ('Unidad_Origen', 's', dict(folder='Origen en el CM')),
        ('Fila_2026', 'i', dict(hidden=True)),
    ])

T_SAP = dict(name='Ejecucion_SAP_2026', kind='m', source=M.M_SAP, hidden=True,
             desc='Reporte SAP 2026 por OCO (capex.txt).',
             columns=[('OCO', 'i'), ('Descripcion_OCO', 's'), ('Real', 'd', dict(sum='sum')), ('Asignado', 'd', dict(sum='sum'))])

T_FECHA = dict(name='Fecha_SAP', kind='m', source=M.M_FECHA, hidden=True,
               columns=[('Fecha_SAP', 't', dict(fmt='dd-mm-yyyy')), ('Fecha_SAP_Texto', 's')])

T_CIF = dict(
    name='Cifras_Presentacion', kind='m', source=M.M_CIFRAS,
    desc='Cifras de las láminas del directorio (MM$).',
    columns=[
        ('Sociedad', 's'), ('Agrupacion', 's'), ('Subagrupacion', 's'), ('Detalle', 's'),
        ('Nivel', 'i'), ('Escenario', 's', dict(sortBy='Orden_Escenario')), ('Orden_Escenario', 'i', dict(hidden=True)),
        ('Monto_MM', 'd', dict(sum='sum')), ('Lamina', 's'), ('Archivo', 's'), ('Origen', 's'),
        ('Clave_Agrupacion', 's', dict(hidden=True)), ('Clave_Subagrupacion', 's', dict(hidden=True)),
        ('Clave_Detalle', 's', dict(hidden=True)),
    ])

T_SOC = dict(name='Dim_Sociedad', kind='m', source=M.M_SOC, desc='Entidades del selector.',
             columns=[('Sociedad', 's'), ('Entidad', 's', dict(sortBy='Orden_Entidad')), ('Orden_Entidad', 'i', dict(hidden=True))])

T_ORD = dict(name='Orden_Agrupacion', kind='m', source=M.M_ORDEN, hidden=True,
             columns=[('Sociedad', 's'), ('Agrupacion', 's'), ('Orden_Agrupacion', 'i')])

T_ORDSUB = dict(name='Orden_Subagrupacion', kind='m', source=M.M_ORDEN_SUB, hidden=True,
                columns=[('Subagrupacion', 's'), ('Orden_Subagrupacion', 'i')])

DAX_AGR = r'''
// Agrupaciones de 2027, de 2026 y de las láminas. Ordenar siempre por las columnas Orden_.
VAR k27 = SELECTCOLUMNS ( Presupuesto_CAPEX_2027,
    "Sociedad", Presupuesto_CAPEX_2027[Sociedad], "Agrupacion", Presupuesto_CAPEX_2027[Agrupacion],
    "Subagrupacion", Presupuesto_CAPEX_2027[Subagrupacion], "Detalle", Presupuesto_CAPEX_2027[Detalle] )
VAR k26 = SELECTCOLUMNS ( Base_CAPEX_2026,
    "Sociedad", Base_CAPEX_2026[Sociedad], "Agrupacion", Base_CAPEX_2026[Agrupacion],
    "Subagrupacion", Base_CAPEX_2026[Subagrupacion], "Detalle", Base_CAPEX_2026[Detalle] )
VAR kl = SELECTCOLUMNS ( FILTER ( Cifras_Presentacion, Cifras_Presentacion[Nivel] = 3 ),
    "Sociedad", Cifras_Presentacion[Sociedad], "Agrupacion", Cifras_Presentacion[Agrupacion],
    "Subagrupacion", Cifras_Presentacion[Subagrupacion], "Detalle", Cifras_Presentacion[Detalle] )
VAR base = DISTINCT ( UNION ( k27, k26, kl ) )
RETURN
    ADDCOLUMNS (
        base,
        "Clave_Detalle", [Sociedad] & "|" & [Agrupacion] & "|" & [Subagrupacion] & "|" & [Detalle],
        "Clave_Subagrupacion", [Sociedad] & "|" & [Agrupacion] & "|" & [Subagrupacion],
        "Clave_Agrupacion", [Sociedad] & "|" & [Agrupacion],
        // Mismos nombres que Dim_Sociedad (no se lee de ella: está relacionada con esta tabla).
        "Entidad", SWITCH ( [Sociedad], "IP", "Instituto Profesional", "FD", "Fundación Duoc UC", "Liceo", "Liceo Politécnico Andes", [Sociedad] ),
        "Orden_Entidad", SWITCH ( [Sociedad], "IP", 1, "FD", 2, "Liceo", 3, 9 ),
        "Orden_Agrupacion", VAR s = [Sociedad] VAR a = [Agrupacion]
            RETURN COALESCE ( MINX ( FILTER ( Orden_Agrupacion, Orden_Agrupacion[Sociedad] = s && Orden_Agrupacion[Agrupacion] = a ), Orden_Agrupacion[Orden_Agrupacion] ), 99 ),
        "Orden_Subagrupacion", VAR b = [Subagrupacion]
            RETURN COALESCE ( MINX ( FILTER ( Orden_Subagrupacion, Orden_Subagrupacion[Subagrupacion] = b ), Orden_Subagrupacion[Orden_Subagrupacion] ), 99 ),
        "Estado", VAR s = [Sociedad] VAR a = [Agrupacion] VAR b = [Subagrupacion]
            VAR en2027 = NOT ISEMPTY ( FILTER ( Presupuesto_CAPEX_2027, Presupuesto_CAPEX_2027[Sociedad] = s && Presupuesto_CAPEX_2027[Agrupacion] = a && Presupuesto_CAPEX_2027[Subagrupacion] = b ) )
            RETURN IF ( a = "Sin equivalencia", "Revisar equivalencia", IF ( en2027, "Presupuesto 2027", "Solo 2026" ) )
    )
'''
T_AGR = dict(name='Dim_Agrupacion', kind='calculated', source=DAX_AGR,
             desc='Agrupación > subagrupación > detalle, común a 2026, 2027 y las láminas.',
             columns=[('Sociedad', 's', dict(hidden=True)), ('Agrupacion', 's', dict(sortBy='Orden_Agrupacion')),
                      ('Subagrupacion', 's', dict(sortBy='Orden_Subagrupacion')), ('Detalle', 's'),
                      ('Clave_Detalle', 's', dict(hidden=True)), ('Clave_Subagrupacion', 's', dict(hidden=True)),
                      ('Clave_Agrupacion', 's', dict(hidden=True)), ('Entidad', 's', dict(sortBy='Orden_Entidad')),
                      ('Orden_Entidad', 'i', dict(hidden=True)), ('Orden_Agrupacion', 'i', dict(hidden=True)),
                      ('Orden_Subagrupacion', 'i', dict(hidden=True)),
                      ('Estado', 's', dict(desc='Presupuesto 2027 si la subagrupación está en la matriz final; Solo 2026 si viene solo del Cuadro de Mando.'))])

DAX_SEDE = r'''
DISTINCT ( UNION (
    SELECTCOLUMNS ( Presupuesto_CAPEX_2027, "Sede", Presupuesto_CAPEX_2027[Sede] ),
    SELECTCOLUMNS ( Base_CAPEX_2026, "Sede", Base_CAPEX_2026[Sede] )
) )
'''
T_SEDE = dict(name='Dim_Sede', kind='calculated', source=DAX_SEDE, desc='Sedes de 2026 y 2027.',
              columns=[('Sede', 's')])

DAX_UNI = r'''
VAR u = DISTINCT ( UNION (
    SELECTCOLUMNS ( Presupuesto_CAPEX_2027, "Unidad", Presupuesto_CAPEX_2027[Unidad] ),
    SELECTCOLUMNS ( Base_CAPEX_2026, "Unidad", Base_CAPEX_2026[Unidad] )
) )
RETURN ADDCOLUMNS ( u, "Tipo_Unidad", IF ( LEFT ( [Unidad], 10 ) = "Escuela de", "Escuela", "Unidad / dirección" ) )
'''
T_UNI = dict(name='Dim_Unidad', kind='calculated', source=DAX_UNI, desc='Escuelas y unidades de 2026 y 2027.',
             columns=[('Unidad', 's'), ('Tipo_Unidad', 's')])

_mes = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio', 'Agosto', 'Septiembre', 'Octubre',
        'Noviembre', 'Diciembre']
DAX_PLAN = ('// Plan mensual 2027 de la matriz (columnas 01_Enero a 12_Diciembre), una fila por línea y mes.\n'
            'VAR meses = DATATABLE ( "Orden_Mes", INTEGER, "Mes", STRING, {\n    '
            + ',\n    '.join(f'{{ {i}, "{m}" }}' for i, m in enumerate(_mes, 1)) + '\n} )\n'
            'VAR lineas = SELECTCOLUMNS ( Presupuesto_CAPEX_2027,\n'
            '    "Clave_Detalle", Presupuesto_CAPEX_2027[Clave_Detalle], "Sede", Presupuesto_CAPEX_2027[Sede],\n'
            '    "Unidad", Presupuesto_CAPEX_2027[Unidad], "Tipo_Item", Presupuesto_CAPEX_2027[Tipo_Item],\n'
            '    "Ejecutor", Presupuesto_CAPEX_2027[Ejecutor],\n    '
            + ',\n    '.join(f'"M{i:02d}", Presupuesto_CAPEX_2027[Mes_{i:02d}]' for i in range(1, 13)) + ' )\n'
            'VAR cruce = ADDCOLUMNS ( GENERATE ( lineas, meses ), "Monto",\n'
            '    SWITCH ( [Orden_Mes], ' + ', '.join(f'{i}, [M{i:02d}]' for i in range(1, 13)) + ' ) )\n'
            'RETURN\n'
            '    SELECTCOLUMNS ( FILTER ( cruce, [Monto] <> 0 ),\n'
            '        "Clave_Detalle", [Clave_Detalle], "Sede", [Sede], "Unidad", [Unidad], "Tipo_Item", [Tipo_Item],\n'
            '        "Ejecutor", [Ejecutor], "Orden_Mes", [Orden_Mes], "Mes", [Mes], "Monto", [Monto] )\n')
T_PLAN = dict(name='Plan_Mensual_2027', kind='calculated', source=DAX_PLAN, desc='Plan mensual 2027 de la matriz.',
              columns=[('Clave_Detalle', 's', dict(hidden=True)), ('Sede', 's', dict(hidden=True)),
                       ('Unidad', 's', dict(hidden=True)), ('Tipo_Item', 's'), ('Ejecutor', 's'),
                       ('Orden_Mes', 'i', dict(hidden=True)), ('Mes', 's', dict(sortBy='Orden_Mes')),
                       ('Monto', 'd', dict(sum='sum'))])

DAX_CONC = r'''
// Cada cifra "Presupuesto 2027" de las láminas frente al presupuesto final (matriz) en el mismo nivel.
VAR c = FILTER ( Cifras_Presentacion, Cifras_Presentacion[Escenario] = "Presupuesto 2027" )
VAR cv = DIVIDE ( SUMX ( FILTER ( Presupuesto_CAPEX_2027, Presupuesto_CAPEX_2027[Subagrupacion] = "Campus Virtual" ), Presupuesto_CAPEX_2027[Monto] ), 1000000 ) + 0
VAR t1 = ADDCOLUMNS (
    SELECTCOLUMNS ( c,
        "Sociedad", Cifras_Presentacion[Sociedad], "Nivel", Cifras_Presentacion[Nivel],
        "Agrupacion", Cifras_Presentacion[Agrupacion], "Subagrupacion", Cifras_Presentacion[Subagrupacion],
        "Detalle", Cifras_Presentacion[Detalle], "Lamina", Cifras_Presentacion[Lamina],
        "Origen", Cifras_Presentacion[Origen], "Monto_Lamina", Cifras_Presentacion[Monto_MM],
        "K1", Cifras_Presentacion[Clave_Agrupacion], "K2", Cifras_Presentacion[Clave_Subagrupacion],
        "K3", Cifras_Presentacion[Clave_Detalle] ),
    "Monto_BI",
        VAR n = [Nivel] VAR s = [Sociedad] VAR k1 = [K1] VAR k2 = [K2] VAR k3 = [K3]
        RETURN DIVIDE ( SUMX ( FILTER ( Presupuesto_CAPEX_2027,
            SWITCH ( n,
                0, Presupuesto_CAPEX_2027[Sociedad] = s,
                1, Presupuesto_CAPEX_2027[Sociedad] & "|" & Presupuesto_CAPEX_2027[Agrupacion] = k1,
                2, Presupuesto_CAPEX_2027[Sociedad] & "|" & Presupuesto_CAPEX_2027[Agrupacion] & "|" & Presupuesto_CAPEX_2027[Subagrupacion] = k2,
                Presupuesto_CAPEX_2027[Clave_Detalle] = k3 ) ),
            Presupuesto_CAPEX_2027[Monto] ), 1000000 ) + 0
)
VAR t2 = ADDCOLUMNS ( t1,
    "Diferencia", [Monto_BI] - [Monto_Lamina],
    "Orden_Fila",
        VAR s = [Sociedad] VAR a = [Agrupacion] VAR b = [Subagrupacion]
        VAR oe = SWITCH ( s, "IP", 1, "FD", 2, 3 )
        VAR oa = IF ( [Nivel] = 0, 0, COALESCE ( MINX ( FILTER ( Orden_Agrupacion, Orden_Agrupacion[Sociedad] = s && Orden_Agrupacion[Agrupacion] = a ), Orden_Agrupacion[Orden_Agrupacion] ), 98 ) )
        VAR ob = IF ( [Nivel] < 2, 0, COALESCE ( MINX ( FILTER ( Orden_Subagrupacion, Orden_Subagrupacion[Subagrupacion] = b ), Orden_Subagrupacion[Orden_Subagrupacion] ), 98 ) )
        RETURN oe * 1000000 + oa * 10000 + ob * 100 + [Nivel]
)
VAR t3 = ADDCOLUMNS ( t2, "N", RANKX ( t2, [Orden_Fila], , ASC, DENSE ) )
RETURN
    ADDCOLUMNS ( t3,
        "Estado",
            VAR d = [Diferencia]
            VAR explicable = ( [Nivel] = 0 && [Sociedad] = "IP" ) || [K1] = "IP|Inversión Sedes"
            RETURN IF ( ABS ( d ) <= 1, "Igual a la presentación",
                   IF ( explicable && cv > 0 && ABS ( d - cv ) <= 1, "Diferencia explicada", "Cambió en el presupuesto final" ) ),
        "Explicacion",
            VAR d = [Diferencia]
            VAR explicable = ( [Nivel] = 0 && [Sociedad] = "IP" ) || [K1] = "IP|Inversión Sedes"
            RETURN
                IF ( ABS ( d ) <= 1,
                    IF ( d <> 0, "Redondeo de la lámina (lámina en MM$ enteros)", "" ),
                    IF ( explicable && cv > 0 && ABS ( d - cv ) <= 1,
                        "Campus Virtual (MM$ " & FORMAT ( cv, "#,0" ) & ") está en la matriz y no en las láminas",
                        "El presupuesto final difiere de la lámina en MM$ " & FORMAT ( d, "#,0;-#,0" ) ) )
    )
'''
T_CONC = dict(name='Conciliacion_Laminas', kind='calculated', source=DAX_CONC,
              desc='Presupuesto 2027 de cada lámina frente al presupuesto final de la matriz.',
              columns=[('Sociedad', 's'), ('Nivel', 'i'), ('Agrupacion', 's'), ('Subagrupacion', 's'), ('Detalle', 's'),
                       ('Lamina', 's'), ('Origen', 's'), ('Monto_Lamina', 'd', dict(sum='sum')),
                       ('K1', 's', dict(hidden=True)), ('K2', 's', dict(hidden=True)), ('K3', 's', dict(hidden=True)),
                       ('Monto_BI', 'd', dict(sum='sum')), ('Diferencia', 'd', dict(sum='sum', fmt='#,0;-#,0;0')),
                       ('Orden_Fila', 'i', dict(hidden=True)), ('N', 'i'), ('Estado', 's'), ('Explicacion', 's')])

DAX_CASC = r'''
// Pasos de la cascada Post Resolución 2026 -> Presupuesto 2027 (igual que la del BI OPEX).
// Paso = agrupación; se abre a subagrupación y detalle. La barra Total del gráfico es el Presupuesto 2027.
VAR Pasos =
    SELECTCOLUMNS ( Dim_Agrupacion,
        "Tipo", "Paso", "Paso", Dim_Agrupacion[Agrupacion], "Subagrupacion", Dim_Agrupacion[Subagrupacion],
        "Detalle", Dim_Agrupacion[Detalle], "Clave_Detalle", Dim_Agrupacion[Clave_Detalle] )
VAR Inicio =
    DATATABLE ( "Tipo", STRING, "Paso", STRING, "Subagrupacion", STRING, "Detalle", STRING, "Clave_Detalle", STRING,
        { { "Inicio", "Post Resolución 2026", "Post Resolución 2026", "Post Resolución 2026", "" } } )
RETURN UNION ( Inicio, Pasos )
'''
T_CASC = dict(name='Cascada_Pasos', kind='calculated', source=DAX_CASC,
              desc='Pasos del gráfico de cascada del resumen (Post Resolución 2026 -> Presupuesto 2027).',
              columns=[('Tipo', 's', dict(hidden=True)), ('Paso', 's'), ('Subagrupacion', 's'), ('Detalle', 's'),
                       ('Clave_Detalle', 's', dict(hidden=True))])

DAX_CC = r'''
// Chequeos de calidad. Tipo "Control": debe dar 0 filas. Tipo "Informativo": se muestra para saberlo.
VAR f01 = FILTER ( Presupuesto_CAPEX_2027, ABS ( Presupuesto_CAPEX_2027[Diferencia_Meses] ) > 1 )
VAR f02 = FILTER ( Presupuesto_CAPEX_2027, Presupuesto_CAPEX_2027[Sede] <> Presupuesto_CAPEX_2027[Sede_Origen] )
VAR f03 = FILTER ( Presupuesto_CAPEX_2027, CONTAINSSTRING ( Presupuesto_CAPEX_2027[Tipo_Item], "+" ) )
VAR f06 = FILTER ( Presupuesto_CAPEX_2027, Presupuesto_CAPEX_2027[Subagrupacion] = "Campus Virtual" )
VAR f07 = FILTER ( Presupuesto_CAPEX_2027, Presupuesto_CAPEX_2027[Monto] > 0 && ( ISBLANK ( Presupuesto_CAPEX_2027[OCO] ) || Presupuesto_CAPEX_2027[OCO] <= 0 ))
VAR f08 = FILTER ( Base_CAPEX_2026, Base_CAPEX_2026[Agrupacion] = "Sin equivalencia" )
VAR f09 = FILTER ( Base_CAPEX_2026, Base_CAPEX_2026[Lineas_OCO] > 1 )
VAR ocos = DISTINCT ( SELECTCOLUMNS ( Base_CAPEX_2026, "OCO", Base_CAPEX_2026[OCO] ) )
VAR f10 = FILTER ( Ejecucion_SAP_2026, NOT ( Ejecucion_SAP_2026[OCO] IN ocos ) && Ejecucion_SAP_2026[Asignado] <> 0 )
VAR agr = ADDCOLUMNS ( DISTINCT ( SELECTCOLUMNS ( Base_CAPEX_2026, "A", Base_CAPEX_2026[Sociedad] & " · " & Base_CAPEX_2026[Agrupacion] ) ),
    "PR", VAR a = [A] RETURN SUMX ( FILTER ( Base_CAPEX_2026, Base_CAPEX_2026[Sociedad] & " · " & Base_CAPEX_2026[Agrupacion] = a ), Base_CAPEX_2026[Post_Resolucion] ),
    "EJ", VAR a = [A] RETURN SUMX ( FILTER ( Base_CAPEX_2026, Base_CAPEX_2026[Sociedad] & " · " & Base_CAPEX_2026[Agrupacion] = a ), Base_CAPEX_2026[Ejecucion_Asignada] ) )
VAR f11 = FILTER ( agr, [EJ] > [PR] )
VAR f12 = FILTER ( Conciliacion_Laminas, Conciliacion_Laminas[Estado] = "Cambió en el presupuesto final" )
VAR f13 = FILTER ( Presupuesto_CAPEX_2027, Presupuesto_CAPEX_2027[Unidad] <> Presupuesto_CAPEX_2027[Unidad_Origen] )
VAR filas = UNION (
    ROW ( "Codigo", "C01", "Tipo", "Control", "Chequeo", "Matriz 2027: líneas cuyo plan mensual no suma el Post_Resolucion (sin plan, no aparecen en el plan mensual)",
          "Filas", COUNTROWS ( f01 ) + 0, "Monto_MM", DIVIDE ( SUMX ( f01, ABS ( Presupuesto_CAPEX_2027[Diferencia_Meses] ) ), 1000000 ) + 0 ),
    ROW ( "Codigo", "C02", "Tipo", "Informativo", "Chequeo", "Matriz 2027: sedes escritas de otra forma (se homologan, p. ej. Viña Del Mar o San Carlos con espacio)",
          "Filas", COUNTROWS ( f02 ) + 0, "Monto_MM", DIVIDE ( SUMX ( f02, Presupuesto_CAPEX_2027[Monto] ), 1000000 ) + 0 ),
    ROW ( "Codigo", "C03", "Tipo", "Control", "Chequeo", "Matriz 2027: tipo de ítem no válido (contiene una referencia de Excel)",
          "Filas", COUNTROWS ( f03 ) + 0, "Monto_MM", DIVIDE ( SUMX ( f03, Presupuesto_CAPEX_2027[Monto] ), 1000000 ) + 0 ),
    ROW ( "Codigo", "C06", "Tipo", "Informativo", "Chequeo", "Campus Virtual: está en la matriz (IP) y no en las láminas",
          "Filas", COUNTROWS ( f06 ) + 0, "Monto_MM", DIVIDE ( SUMX ( f06, Presupuesto_CAPEX_2027[Monto] ), 1000000 ) + 0 ),
    ROW ( "Codigo", "C07", "Tipo", "Informativo", "Chequeo", "Matriz 2027: líneas con monto y sin OCO",
          "Filas", COUNTROWS ( f07 ) + 0, "Monto_MM", DIVIDE ( SUMX ( f07, Presupuesto_CAPEX_2027[Monto] ), 1000000 ) + 0 ),
    ROW ( "Codigo", "C08", "Tipo", "Control", "Chequeo", "CM 2026: líneas sin equivalencia con las agrupaciones 2027",
          "Filas", COUNTROWS ( f08 ) + 0, "Monto_MM", DIVIDE ( SUMX ( f08, Base_CAPEX_2026[Post_Resolucion] ), 1000000 ) + 0 ),
    ROW ( "Codigo", "C09", "Tipo", "Informativo", "Chequeo", "CM 2026: líneas cuya OCO está en otras líneas (la ejecución se reparte; las del PC CAPE van enteras al PC CAPE)",
          "Filas", COUNTROWS ( f09 ) + 0, "Monto_MM", DIVIDE ( SUMX ( f09, Base_CAPEX_2026[Ejecucion_Asignada] ), 1000000 ) + 0 ),
    ROW ( "Codigo", "C10", "Tipo", "Informativo", "Chequeo", "SAP 2026: órdenes con ejecución que no están en ninguna matriz 2026 (quedan fuera del BI; el Cuadro de Mando las suma en su total)",
          "Filas", COUNTROWS ( f10 ) + 0, "Monto_MM", DIVIDE ( SUMX ( f10, Ejecucion_SAP_2026[Asignado] ), 1000000 ) + 0 ),
    ROW ( "Codigo", "C11", "Tipo", "Informativo", "Chequeo", "CM 2026: agrupaciones con ejecución mayor que su Post Resolución",
          "Filas", COUNTROWS ( f11 ) + 0, "Monto_MM", DIVIDE ( SUMX ( f11, [EJ] - [PR] ), 1000000 ) + 0 ),
    ROW ( "Codigo", "C12", "Tipo", "Informativo", "Chequeo", "Presupuesto final frente a las láminas: cifras que cambiaron",
          "Filas", COUNTROWS ( f12 ) + 0, "Monto_MM", SUMX ( f12, ABS ( Conciliacion_Laminas[Diferencia] ) ) + 0 ),
    ROW ( "Codigo", "C13", "Tipo", "Informativo", "Chequeo", "Escuelas o unidades homologadas entre 2026 y 2027 (matriz 2027)",
          "Filas", COUNTROWS ( f13 ) + 0, "Monto_MM", DIVIDE ( SUMX ( f13, Presupuesto_CAPEX_2027[Monto] ), 1000000 ) + 0 )
)
RETURN
    ADDCOLUMNS ( filas, "Estado",
        IF ( [Tipo] = "Control", IF ( [Filas] = 0, "OK", "Revisar" ), IF ( [Filas] = 0, "Sin casos", "Informativo" ) ) )
'''
T_CC = dict(name='Control_Calidad', kind='calculated', source=DAX_CC, desc='Chequeos de calidad de las fuentes.',
            columns=[('Codigo', 's'), ('Tipo', 's'), ('Chequeo', 's'), ('Filas', 'i'),
                     ('Monto_MM', 'd', dict(sum='sum')), ('Estado', 's')])

# ── Medidas ──────────────────────────────────────────────────────────────────
MM = '#,0;-#,0;0'
PCT = '0.0 %;-0.0 %;0.0 %'
F1, F2, F3, F4, F5, F6 = ('1. Montos MM$', '2. Comparación 2026 - 2027', '3. Láminas', '4. Textos',
                          '5. Detalle', '6. Conciliación')
LAM = r'''
VAR nivelVisual = SWITCH ( TRUE (),
    ISINSCOPE ( Dim_Agrupacion[Detalle] ), 3,
    ISINSCOPE ( Dim_Agrupacion[Subagrupacion] ), 2,
    1 )
VAR nivelFiltro = SWITCH ( TRUE (),
    ISFILTERED ( Dim_Agrupacion[Detalle] ), 3,
    ISFILTERED ( Dim_Agrupacion[Subagrupacion] ) || ISFILTERED ( Dim_Agrupacion[Estado] ), 2,
    1 )
VAR nivel = MAX ( nivelVisual, nivelFiltro )
VAR conCorte = ISFILTERED ( Dim_Sede[Sede] ) || ISFILTERED ( Dim_Unidad[Unidad] ) || ISFILTERED ( Dim_Unidad[Tipo_Unidad] )
RETURN
    IF ( NOT conCorte,
        SWITCH ( nivel,
            1, CALCULATE ( SUM ( Cifras_Presentacion[Monto_MM] ), Cifras_Presentacion[Nivel] = 1,
                   TREATAS ( VALUES ( Dim_Agrupacion[Clave_Agrupacion] ), Cifras_Presentacion[Clave_Agrupacion] ) ),
            2, CALCULATE ( SUM ( Cifras_Presentacion[Monto_MM] ), Cifras_Presentacion[Nivel] = 2,
                   TREATAS ( VALUES ( Dim_Agrupacion[Clave_Subagrupacion] ), Cifras_Presentacion[Clave_Subagrupacion] ) ),
            CALCULATE ( SUM ( Cifras_Presentacion[Monto_MM] ), Cifras_Presentacion[Nivel] = 3,
                TREATAS ( VALUES ( Dim_Agrupacion[Clave_Detalle] ), Cifras_Presentacion[Clave_Detalle] ) ) ) )
'''
FSD_ETIQUETA = '"#,0"" · " & SUBSTITUTE ( FORMAT ( [% del total 2027], "0.0 %" ), ".", "," ) & """"'
HAY = 'NOT ISBLANK ( [Presupuesto 2027] ) || NOT ISBLANK ( [Post Resolución 2026] )'
MEASURES = [
    ('Presupuesto 2027', 'DIVIDE ( SUM ( Presupuesto_CAPEX_2027[Monto] ), 1000000 )', MM, F1,
     'Presupuesto final: Post_Resolucion de la Matriz CAPEX 2027, en MM$.'),
    ('Post Resolución 2026', 'DIVIDE ( SUM ( Base_CAPEX_2026[Post_Resolucion] ), 1000000 )', MM, F1,
     'Post Resolución 2026 del Cuadro de Mando, en MM$.'),
    ('Ejecución 2026', 'DIVIDE ( SUM ( Base_CAPEX_2026[Ejecucion_Asignada] ), 1000000 )', MM, F1,
     'Asignado SAP 2026 (real + comprometido) de las OCO de las matrices, al corte del reporte SAP, en MM$. No incluye las órdenes SAP sin matriz (ver control C10).'),
    ('Ejecución real 2026', 'DIVIDE ( SUM ( Base_CAPEX_2026[Ejecucion_Real] ), 1000000 )', MM, F1,
     'Solo el gasto real SAP 2026, sin comprometido, en MM$.'),
    ('Plan mensual 2027', 'DIVIDE ( SUM ( Plan_Mensual_2027[Monto] ), 1000000 )', MM, F1,
     'Plan de gasto 2027 por mes de la matriz, en MM$. Las líneas sin plan mensual (SIS-ERP) no aparecen.'),
    ('% Ejecución 2026', 'DIVIDE ( [Ejecución 2026], [Post Resolución 2026] )', PCT, F2),
    ('% del total 2027', 'DIVIDE ( [Presupuesto 2027], CALCULATE ( [Presupuesto 2027], ALLSELECTED () ) )', PCT, F2,
     'Participación en el Presupuesto 2027 de lo seleccionado en la página.'),
    ('Var. vs Post Res. 2026', 'VAR b = [Post Resolución 2026]\nRETURN IF ( NOT ISBLANK ( b ) && b <> 0, DIVIDE ( [Presupuesto 2027] - b, b ) )', PCT, F2,
     '(Presupuesto 2027 - Post Resolución 2026) / Post Resolución 2026.'),
    ('Var. vs Ejecución 2026', 'VAR b = [Ejecución 2026]\nRETURN IF ( NOT ISBLANK ( b ) && b <> 0, DIVIDE ( [Presupuesto 2027] - b, b ) )', PCT, F2,
     '(Presupuesto 2027 - Ejecución 2026) / Ejecución 2026.'),
    ('Diferencia vs Post Res. 2026', 'IF ( ' + HAY + ', [Presupuesto 2027] - [Post Resolución 2026] )', MM, F2),
    ('Diferencia vs Ejecución 2026', 'IF ( ' + HAY + ', [Presupuesto 2027] - [Ejecución 2026] )', MM, F2),
    ('Cascada',
     'VAR T = IF ( HASONEVALUE ( Cascada_Pasos[Tipo] ), VALUES ( Cascada_Pasos[Tipo] ) )\nRETURN\n    SWITCH ( T,\n        "Inicio", [Post Resolución 2026],\n        "Paso",\n            VAR H = FILTER ( Cascada_Pasos, Cascada_Pasos[Tipo] = "Paso" )\n            VAR V = CALCULATE ( [Presupuesto 2027] - [Post Resolución 2026],\n                TREATAS ( SELECTCOLUMNS ( H, "K", Cascada_Pasos[Clave_Detalle] ), Dim_Agrupacion[Clave_Detalle] ) )\n            RETURN IF ( V <> 0, V ) )',
     MM, F2, 'Cascada: Post Resolución 2026 en la primera barra y, en cada paso, Presupuesto 2027 - Post Resolución 2026.'),
    ('Cascada Orden',
     'IF ( SELECTEDVALUE ( Cascada_Pasos[Tipo] ) = "Inicio", -1E12, - ABS ( [Cascada] ) )',
     None, F2, 'Orden de las barras: primero Post Resolución 2026, luego los pasos de mayor a menor variación.', True),
    ('Cascada Eje Mínimo',
     'VAR C0 = [Post Resolución 2026]\nVAR C1 = [Presupuesto 2027]\nVAR P = ADDCOLUMNS ( VALUES ( Dim_Agrupacion[Agrupacion] ), "D", [Presupuesto 2027] - [Post Resolución 2026] )\nVAR Acum =\n    ADDCOLUMNS ( P, "Nivel",\n        VAR A0 = ABS ( [D] ) VAR N0 = Dim_Agrupacion[Agrupacion]\n        RETURN C0 + SUMX ( FILTER ( P, ABS ( [D] ) > A0 || ( ABS ( [D] ) = A0 && Dim_Agrupacion[Agrupacion] <= N0 ) ), [D] ) )\nVAR Lo = MIN ( MIN ( C0, C1 ), COALESCE ( MINX ( Acum, [Nivel] ), C0 ) )\nVAR Hi = MAX ( MAX ( C0, C1 ), COALESCE ( MAXX ( Acum, [Nivel] ), C0 ) )\nRETURN IF ( NOT HASONEVALUE ( Cascada_Pasos[Paso] ) && Lo > 0, MAX ( 0, Lo - ( Hi - Lo ) * 0.6 ) )',
     MM, F2, 'Inicio del eje de la cascada, para que las variaciones se vean (como en el BI OPEX).', True),
    ('Título Cascada',
     '"Variación Post Resolución 2026 → Presupuesto 2027 · MM$"\n    & IF ( ISFILTERED ( Dim_Sociedad[Entidad] ) && HASONEVALUE ( Dim_Sociedad[Entidad] ), " · " & VALUES ( Dim_Sociedad[Entidad] ) )',
     None, F4),
    ('Presupuesto 2027 etiqueta', '[Presupuesto 2027]', None, F1,
     'Presupuesto 2027 para las barras: la etiqueta muestra el monto y el % del total de lo que muestra el gráfico.', True,
     FSD_ETIQUETA),
    ('Tooltip Título',
     'VAR t = IF ( ISFILTERED ( Presupuesto_CAPEX_2027[Tipo_Item] ) && HASONEVALUE ( Presupuesto_CAPEX_2027[Tipo_Item] ), VALUES ( Presupuesto_CAPEX_2027[Tipo_Item] ) )\nVAR e = IF ( ISFILTERED ( Presupuesto_CAPEX_2027[Ejecutor] ) && HASONEVALUE ( Presupuesto_CAPEX_2027[Ejecutor] ), "Ejecutor " & VALUES ( Presupuesto_CAPEX_2027[Ejecutor] ) )\nVAR s = IF ( ISFILTERED ( Dim_Sede[Sede] ) && HASONEVALUE ( Dim_Sede[Sede] ), "Sede " & VALUES ( Dim_Sede[Sede] ) )\nVAR u = IF ( ISFILTERED ( Dim_Unidad[Unidad] ) && HASONEVALUE ( Dim_Unidad[Unidad] ), VALUES ( Dim_Unidad[Unidad] ) )\nVAR c = SWITCH ( TRUE (),\n    ISFILTERED ( Cascada_Pasos[Detalle] ) && HASONEVALUE ( Cascada_Pasos[Detalle] ), VALUES ( Cascada_Pasos[Detalle] ),\n    ISFILTERED ( Cascada_Pasos[Subagrupacion] ) && HASONEVALUE ( Cascada_Pasos[Subagrupacion] ), VALUES ( Cascada_Pasos[Subagrupacion] ),\n    ISFILTERED ( Cascada_Pasos[Paso] ) && HASONEVALUE ( Cascada_Pasos[Paso] ), VALUES ( Cascada_Pasos[Paso] ) )\nVAR p = FILTER ( { ( 1, t ), ( 2, e ), ( 3, s ), ( 4, u ), ( 5, c ) }, [Value2] <> "" )\nRETURN IF ( ISEMPTY ( p ), "Total (Presupuesto 2027)", CONCATENATEX ( p, [Value2], " · ", [Value1], ASC ) ) & " · MM$"',
     None, F4, 'Título de los tooltips: lo que está bajo el mouse (tipo de ítem, ejecutor, sede o escuela / unidad).'),
    ('% del total 2027 (tooltip)',
     'DIVIDE ( [Presupuesto 2027], CALCULATE ( [Presupuesto 2027], REMOVEFILTERS ( Presupuesto_CAPEX_2027[Tipo_Item] ), REMOVEFILTERS ( Presupuesto_CAPEX_2027[Ejecutor] ) ) )',
     PCT, F2, 'Para el tooltip de tipo de ítem y ejecutor: participación en el Presupuesto 2027 de lo seleccionado en los segmentadores.', True),
    ('Cascada Post Res. 2026',
     'VAR K = FILTER ( VALUES ( Cascada_Pasos[Clave_Detalle] ), Cascada_Pasos[Clave_Detalle] <> "" )\nRETURN IF ( SELECTEDVALUE ( Cascada_Pasos[Tipo] ) = "Inicio", [Post Resolución 2026],\n    CALCULATE ( [Post Resolución 2026], TREATAS ( K, Dim_Agrupacion[Clave_Detalle] ) ) )',
     MM, F2, 'Tooltip de la cascada: Post Resolución 2026 del paso bajo el mouse.', True),
    ('Cascada Presupuesto 2027',
     'VAR K = FILTER ( VALUES ( Cascada_Pasos[Clave_Detalle] ), Cascada_Pasos[Clave_Detalle] <> "" )\nRETURN IF ( SELECTEDVALUE ( Cascada_Pasos[Tipo] ) = "Inicio", [Presupuesto 2027],\n    CALCULATE ( [Presupuesto 2027], TREATAS ( K, Dim_Agrupacion[Clave_Detalle] ) ) )',
     MM, F2, 'Tooltip de la cascada: Presupuesto 2027 del paso bajo el mouse.', True),
    ('Cascada Variación', '[Cascada Presupuesto 2027] - [Cascada Post Res. 2026]', MM, F2, None, True),
    ('Cascada Var. %', 'VAR b = [Cascada Post Res. 2026]\nRETURN IF ( NOT ISBLANK ( b ) && b <> 0, DIVIDE ( [Cascada Variación], b ) )', PCT, F2, None, True),
    ('Cifra Lámina', LAM, MM, F3,
     'Cifra de la lámina del mismo nivel que la fila (agrupación, subagrupación o detalle). En blanco si se filtra por sede o unidad, que las láminas no traen.', True),
    ('Ejecución 2025 (lámina)', 'CALCULATE ( [Cifra Lámina], Cifras_Presentacion[Escenario] = "Ejecución 2025" )', MM, F3),
    ('Presupuesto 2026 (lámina)', 'CALCULATE ( [Cifra Lámina], Cifras_Presentacion[Escenario] = "Presupuesto 2026" )', MM, F3,
     'Solo el Liceo lo presenta por agrupación.'),
    ('Estimación cierre 2026 (lámina)', 'CALCULATE ( [Cifra Lámina], Cifras_Presentacion[Escenario] = "Estimación cierre 2026" )', MM, F3),
    ('Presupuesto 2027 (lámina)', 'CALCULATE ( [Cifra Lámina], Cifras_Presentacion[Escenario] = "Presupuesto 2027" )', MM, F3),
    ('Diferencia BI - lámina 2027', 'VAR l = [Presupuesto 2027 (lámina)]\nRETURN IF ( NOT ISBLANK ( l ), [Presupuesto 2027] - l )', MM, F3),
    ('Estado de aprobación', 'IF ( ' + HAY + ',\n    IF ( HASONEVALUE ( Dim_Agrupacion[Estado] ), VALUES ( Dim_Agrupacion[Estado] ), "Varios" ) )', None, F4),
    ('Corte SAP', 'VAR f = MAX ( Fecha_SAP[Fecha_SAP] )\nRETURN "Ejecución 2026 · SAP al " & IF ( ISBLANK ( f ), MAX ( Fecha_SAP[Fecha_SAP_Texto] ), FORMAT ( f, "dd-mm-yyyy" ) )', None, F4),
    ('Título Resumen', '"Presupuesto CAPEX 2027 frente a 2026 · MM$ · " & [Corte SAP]', None, F4),
    ('Presupuesto 2027 $', 'SUM ( Presupuesto_CAPEX_2027[Monto] )', '#,0', F5),
    ('Post Resolución 2026 $', 'SUM ( Base_CAPEX_2026[Post_Resolucion] )', '#,0', F5),
    ('Ejecución 2026 $', 'SUM ( Base_CAPEX_2026[Ejecucion_Asignada] )', '#,0', F5),
    ('Líneas 2027', 'COUNTROWS ( Presupuesto_CAPEX_2027 ) + 0', '#,0', F5),
    ('Solicitudes 2027', 'DISTINCTCOUNT ( Presupuesto_CAPEX_2027[Nombre_Solicitud] )', '#,0', F5),
    ('Líneas 2026', 'COUNTROWS ( Base_CAPEX_2026 ) + 0', '#,0', F5),
    ('Presentado 2027 (láminas)', 'CALCULATE ( SUM ( Cifras_Presentacion[Monto_MM] ), Cifras_Presentacion[Nivel] = 0, Cifras_Presentacion[Escenario] = "Presupuesto 2027" )', MM, F6,
     'Total Presupuesto 2027 presentado en las láminas para las entidades seleccionadas (IP con la lámina SIS-ERP de la imagen del 27-11).'),
    ('Diferencia BI - láminas', '[Presupuesto 2027] - [Presentado 2027 (láminas)]', MM, F6),
    ('Cifras que cuadran',
     'VAR t = COUNTROWS ( Conciliacion_Laminas )\nVAR ok = COUNTROWS ( FILTER ( Conciliacion_Laminas, Conciliacion_Laminas[Estado] <> "Cambió en el presupuesto final" ) ) + 0\nRETURN FORMAT ( ok, "0" ) & " de " & FORMAT ( t, "0" )',
     None, F6, 'Cifras de Presupuesto 2027 de las láminas que siguen iguales en el presupuesto final (o cuya diferencia está explicada).'),
    ('Estado del Modelo',
     'VAR n = COUNTROWS ( FILTER ( ALL ( Control_Calidad ), Control_Calidad[Tipo] = "Control" && Control_Calidad[Estado] = "Revisar" ) ) + 0\nRETURN IF ( n = 0, "Sin observaciones", FORMAT ( n, "0" ) & IF ( n = 1, " control por revisar", " controles por revisar" ) )',
     None, F6),
]
T_MED = dict(name='_Medidas', kind='measures', measures=MEASURES, desc='Medidas del BI CAPEX 2027.', columns=[])

TABLES = [T_P27, T_B26, T_SAP, T_FECHA, T_CIF, T_SOC, T_ORD, T_ORDSUB, T_AGR, T_SEDE, T_UNI, T_PLAN, T_CONC, T_CC, T_CASC, T_MED]

RELS = [
    ('Presupuesto_CAPEX_2027.Clave_Detalle', 'Dim_Agrupacion.Clave_Detalle'),
    ('Base_CAPEX_2026.Clave_Detalle', 'Dim_Agrupacion.Clave_Detalle'),
    ('Plan_Mensual_2027.Clave_Detalle', 'Dim_Agrupacion.Clave_Detalle'),
    ('Dim_Agrupacion.Sociedad', 'Dim_Sociedad.Sociedad'),
    ('Cifras_Presentacion.Sociedad', 'Dim_Sociedad.Sociedad'),
    ('Presupuesto_CAPEX_2027.Sede', 'Dim_Sede.Sede'),
    ('Base_CAPEX_2026.Sede', 'Dim_Sede.Sede'),
    ('Plan_Mensual_2027.Sede', 'Dim_Sede.Sede'),
    ('Presupuesto_CAPEX_2027.Unidad', 'Dim_Unidad.Unidad'),
    ('Base_CAPEX_2026.Unidad', 'Dim_Unidad.Unidad'),
    ('Plan_Mensual_2027.Unidad', 'Dim_Unidad.Unidad'),
]

EXPRS = [
    ('Sitio_SharePoint', M.P_SITIO, 'Parámetros', 'Text', 'Sitio de OneDrive donde está la carpeta de fuentes.'),
    ('Ruta_Fuentes', M.P_RUTA, 'Parámetros', 'Text', 'Carpeta de fuentes del BI CAPEX (matriz 2027 y cifras de las láminas).'),
    ('fnArchivoFuentes', M.FN_ARCHIVO, 'Funciones', 'Function', None),
    ('fnTexto', M.FN_TEXTO, 'Funciones', 'Function', None),
    ('fnSede', M.FN_SEDE, 'Funciones', 'Function', None),
    ('fnUnidad', M.FN_UNIDAD, 'Funciones', 'Function', None),
] + [(n, src, 'CM 2026', 'Table', None) for n, src in M.CM_QUERIES]


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)


def main():
    d = os.path.join(OUT, 'definition')
    write(os.path.join(d, 'database.tmdl'), 'database\n\tcompatibilityLevel: 1606\n\n')
    groups = ['Parámetros', 'Funciones', 'CM 2026']
    model = ['model Model', '\tculture: es-MX', '\tdefaultPowerBIDataSourceVersion: powerBI_V3',
             '\tsourceQueryCulture: es-CL', '\tdataAccessOptions', '\t\tlegacyRedirects', '\t\treturnErrorValuesAsNull', '']
    for i, g in enumerate(groups):
        model += [f"queryGroup {q(g)}", '', f"\tannotation PBI_QueryGroupOrder = {i}", '']
    model += ['annotation __PBI_TimeIntelligenceEnabled = 0', '',
              'annotation PBI_QueryOrder = ' + json.dumps(
                  [e[0] for e in EXPRS] + [t['name'] for t in TABLES if t['kind'] in ('m', 'measures')],
                  ensure_ascii=False), '',
              'annotation PBI_ProTooling = ["DevMode"]', '']
    model += [f"ref table {q(t['name'])}" for t in TABLES]
    model += ['']
    write(os.path.join(d, 'model.tmdl'), '\n'.join(model))
    rel = []
    for a, b in RELS:
        rel += [f"relationship {tag('r', a, b)}", f"\tfromColumn: {a}", f"\ttoColumn: {b}", '']
    write(os.path.join(d, 'relationships.tmdl'), '\n'.join(rel))
    ex = []
    for name, src, grp, rtype, desc in EXPRS:
        if desc:
            ex.append(f"/// {desc}")
        if '\n' in src:
            ex.append(f"expression {q(name)} =")
            ex.append(indent(src.strip('\n'), 2))
        else:
            ex.append(f"expression {q(name)} = {src}")
        ex.append(f"\tlineageTag: {tag('e', name)}")
        ex.append(f"\tqueryGroup: {q(grp)}")
        ex.append('')
        if rtype == 'Table':
            ex.append('\tannotation PBI_NavigationStepName = Navegación')
            ex.append('')
        ex.append(f"\tannotation PBI_ResultType = {rtype}")
        ex.append('')
    write(os.path.join(d, 'expressions.tmdl'), '\n'.join(ex))
    for t in TABLES:
        write(os.path.join(d, 'tables', t['name'] + '.tmdl'), table_tmdl(t))
    write(os.path.join(OUT, 'definition.pbism'), json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
        "version": "4.2", "settings": {}}, indent=2))
    write(os.path.join(OUT, '.platform'), json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": "SemanticModel", "displayName": "BI CAPEX 2027"},
        "config": {"version": "2.0", "logicalId": tag('logical', 'semanticmodel')}}, indent=2))
    write(os.path.join(OUT, '.pbi', 'editorSettings.json'), json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/editorSettings/1.0.0/schema.json",
        "autodetectRelationships": False, "parallelQueryLoading": True, "typeDetectionEnabled": True,
        "relationshipImportEnabled": False, "shouldNotifyUserOfNameConflictResolution": True}, indent=2))
    print('ok', len(TABLES), 'tablas', len(MEASURES), 'medidas', len(RELS), 'relaciones', len(EXPRS), 'expresiones')


if __name__ == '__main__':
    main()
