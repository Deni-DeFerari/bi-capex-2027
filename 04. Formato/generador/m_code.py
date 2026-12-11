# -*- coding: utf-8 -*-
"""Código M del BI CAPEX 2027 (se incrusta en el TMDL)."""
import json

CM = json.load(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), 'consultas_M_CM2026.json'), encoding='utf-8'))

# ─────────────────────────────────────────────────────────────────────────────
# Parámetros y funciones
# ─────────────────────────────────────────────────────────────────────────────
P_SITIO = '"https://duoccl0-my.sharepoint.com/personal/dsantisd_duoc_cl" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]'
P_RUTA = '"Documents/Escritorio/Apoyo compras/01. BI OPEX CAPEX/BI CAPEX/03. Fuentes" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]'

FN_ARCHIVO = r'''// Devuelve el archivo MÁS RECIENTE de la carpeta de fuentes (Ruta_Fuentes) cuyo nombre
// contiene el patrón. Así una versión nueva de la matriz reemplaza a la anterior sin
// tocar la consulta: se deja el archivo en la carpeta y entra solo.
(Patron as text) as record =>
let
    Segs = List.Select(List.Transform(Text.Split(Ruta_Fuentes, "/"), Text.Trim), each _ <> ""),
    Raiz = SharePoint.Contents(Sitio_SharePoint, [ApiVersion = 15]),
    Carpeta = List.Accumulate(
        Segs, Raiz,
        (nivel, seg) =>
            let hit = Table.SelectRows(nivel, each Comparer.OrdinalIgnoreCase([Name], seg) = 0) in
            if Table.RowCount(hit) = 0 then
                error Error.Record(
                    "Carpeta no encontrada",
                    "No existe '" & seg & "' en la ruta configurada (Ruta_Fuentes).",
                    "Disponibles en este nivel: " & Text.Combine(
                        List.Transform(List.FirstN(nivel[Name], 30), Text.From), "  |  ")
                )
            else hit{0}[Content]
    ),
    Candidatos = Table.SelectRows(Carpeta, each
        Text.Contains(Text.Upper([Name]), Text.Upper(Patron))
        and Text.EndsWith(Text.Lower([Name]), ".xlsx")
        and not Text.StartsWith([Name], "~$")),
    Elegido = if Table.RowCount(Candidatos) = 0 then
            error Error.Record(
                "No se encontró el archivo",
                "Ningún .xlsx de la carpeta contiene '" & Patron & "'.",
                "Hay aquí: " & Text.Combine(List.Transform(List.FirstN(Carpeta[Name], 30), Text.From), "  |  ")
            )
        else Table.Sort(Candidatos, {{"Date modified", Order.Descending}}){0}
in
    [Nombre = Elegido[Name], Contenido = Elegido[Content], Modificado = Elegido[Date modified]]'''

FN_TEXTO = r'''// Texto limpio: sin saltos de línea, sin espacios dobles ni al borde. Vacío -> null.
(v as any) as nullable text =>
let
    t = if v = null then "" else Text.From(v),
    u = Text.Combine(List.Select(Text.SplitAny(Text.Clean(t), " #(tab)#(00A0)"), each _ <> ""), " ")
in
    if u = "" then null else u'''

FN_SEDE = r'''// Sede común a 2026 y 2027 (las matrices escriben algunas sedes de dos formas).
(v as any) as text =>
let
    Mapa = [
        #"Viña Del Mar"          = "Viña del Mar",
        #"Valparaíso - Quillota" = "Valparaíso"
    ],
    t = fnTexto(v)
in
    if t = null then "(Sin sede)" else Record.FieldOrDefault(Mapa, t, t)'''

FN_UNIDAD = r'''// Escuela / unidad común a 2026 y 2027. Se usa el nombre de la matriz 2027.
// Para agregar una equivalencia: una línea más en Mapa.
(v as any) as text =>
let
    Mapa = [
        #"Escuela de Ingeniería, Recursos Naturales y Medio Ambiente" = "Escuela de Ingeniería y Recursos Naturales",
        #"Escuela de Ingeniería, Medio Ambiente y Recursos Naturales" = "Escuela de Ingeniería y Recursos Naturales",
        #"Escuela de Turismo y Hotelería"                             = "Escuela de Turismo y Hospitalidad",
        #"Escuela de Turismo y Hospitalidad y Hospitalidad"           = "Escuela de Turismo y Hospitalidad",
        #"Dirección General de Admisión, Comunicaciones y Extensión"  = "Dirección General de Admisión Comunicación y Extensión",
        #"Escuela Diseño"                                             = "Escuela de Diseño"
    ],
    t = fnTexto(v)
in
    if t = null then "(Sin unidad)" else Record.FieldOrDefault(Mapa, t, t)'''

# ─────────────────────────────────────────────────────────────────────────────
# Consultas del Cuadro de Mando 2026 (copiadas del pbix del 19-11-2026)
# ─────────────────────────────────────────────────────────────────────────────
CM_HEADER = ('// Copia de la consulta "{n}" del Cuadro de Mando 2026 (pbix del 19-11-2026).\n'
             '// Si cambia en el Cuadro de Mando, se copia de nuevo aquí.\n')


def cm(n):
    return CM_HEADER.format(n=n) + CM[n].strip()


# En CAPE & APCA CONSOLIDADO se quita el cálculo del estado de proyecto (cruce con la
# ejecución fila por fila): el BI CAPEX no lo usa y es la parte lenta de la consulta.
_cape = CM['CAPE & APCA CONSOLIDADO']
_ini = _cape.index('    // 🔗 Merge con Ejecución 2026')
CAPE_SIN_ESTADO = (CM_HEADER.format(n='CAPE & APCA CONSOLIDADO')
                   + '// Diferencia con el original: se quitan los pasos "Merge Ejecucion" y "Estado Proyecto"\n'
                   + '// (el BI CAPEX no usa el estado de proyecto y era la parte lenta).\n'
                   + _cape[:_ini].rstrip().rstrip(',') + '\nin\n    #"Tipo cambiado1"')
assert '#"Tipo cambiado1" = Table.TransformColumnTypes(#"Personalizada agregada", {{"Año", Int64.Type}})' in CAPE_SIN_ESTADO

CM_QUERIES = [
    ('CapexRegular26 FD', cm('CapexRegular26 FD')),
    ('CapexRegular26 IP y FD', cm('CapexRegular26 IP y FD')),
    ('CapexRegular26 IP Especiales', cm('CapexRegular26 IP Especiales')),
    ('CapexRegular26 IP +esp y FD', cm('CapexRegular26 IP +esp y FD')),
    ('Ejecución 2026', cm('Ejecución 2026')),
    ('CAPE & APCA CONSOLIDADO', CAPE_SIN_ESTADO),
]

# ─────────────────────────────────────────────────────────────────────────────
# Presupuesto_CAPEX_2027
# ─────────────────────────────────────────────────────────────────────────────
M_P27 = r'''// ═══════════════════════════════════════════════════════════════════════════════
//  CONSULTA · Presupuesto_CAPEX_2027
//
//  Presupuesto final CAPEX 2027: hoja "Matriz 2027" del archivo "Matriz_CAPEX_2027 ... .xlsx"
//  más reciente de la carpeta de fuentes. Una fila por línea de la matriz.
//
//  MONTO: columna Post_Resolucion (incluye los movimientos de la bitácora).
//  NIVELES: Agrupación = Cartera · Subagrupación = Subcartera · Detalle = Detalle_Subcartera,
//  tal como vienen en la matriz (categorías definitivas del 30-11-2026).
// ═══════════════════════════════════════════════════════════════════════════════
let
    Archivo = fnArchivoFuentes("MATRIZ_CAPEX_2027"),
    Libro   = Excel.Workbook(Archivo[Contenido], true, true),
    Hoja    = let h = Table.SelectRows(Libro, each [Kind] = "Sheet" and Comparer.OrdinalIgnoreCase([Name], "Matriz 2027") = 0)
              in if Table.RowCount(h) = 0 then error Error.Record("Falta la hoja 'Matriz 2027'", Archivo[Nombre]) else h{0}[Data],
    Requeridas = {"IDMatriz", "Sociedad", "Cartera", "Subcartera", "Division", "Unidad_Escuela", "Nombre_Solicitud",
                  "Detalle_Subcartera", "Ejecutor", "Tipo_Item", "Item", "OCO", "Monto_Resolucion", "Post_Resolucion"},
    Faltan     = List.Difference(Requeridas, Table.ColumnNames(Hoja)),
    Validada   = if List.IsEmpty(Faltan) then Hoja
                 else error Error.Record("Faltan columnas en la matriz", Text.Combine(Faltan, ", "), Archivo[Nombre]),
    ConFila    = Table.AddIndexColumn(Validada, "Fila_Origen", 2, 1, Int64.Type),
    Lineas     = Table.SelectRows(ConFila, each [IDMatriz] <> null and fnTexto([Sociedad]) <> null),

    Meses = {"01_Enero", "02_Febrero", "03_Marzo", "04_Abril", "05_Mayo", "06_Junio",
             "07_Julio", "08_Agosto", "09_Septiembre", "10_Octubre", "11_Noviembre", "12_Diciembre"},
    Num = (v) => if v = null then 0 else try Number.From(v) otherwise 0,

    Filas = Table.AddColumn(Lineas, "R", each
        let
            soc   = fnTexto([Sociedad]),
            cart  = fnTexto([Cartera]) ?? "(Sin cartera)",
            sub   = fnTexto([Subcartera]) ?? "(Sin subcartera)",
            det   = fnTexto([Detalle_Subcartera]) ?? sub,
            mes   = List.Transform(Meses, (c) => Num(Record.FieldOrDefault(_, c, 0))),
            monto = Num([Post_Resolucion]),
            id    = Num([IDMatriz]),
            nom   = fnTexto([Nombre_Solicitud])
        in
            [
                Sociedad          = soc,
                Agrupacion        = cart,
                Subagrupacion     = sub,
                Detalle           = det,
                ID_Matriz         = Int64.From(id),
                Sede_Origen       = fnTexto([Division]),
                Sede              = fnSede([Division]),
                Unidad_Origen     = fnTexto([Unidad_Escuela]),
                Unidad            = fnUnidad([Unidad_Escuela]),
                Carreras_Destino  = fnTexto(Record.FieldOrDefault(_, "Carreras_Destino", null)),
                Nombre_Solicitud  = nom ?? "(Sin nombre)",
                Descripcion       = fnTexto(Record.FieldOrDefault(_, "Descripcion_Solicitud", null)),
                Ejecutor          = fnTexto([Ejecutor]) ?? "(Sin ejecutor)",
                Tipo_Item         = fnTexto([Tipo_Item]) ?? "(Sin tipo)",
                Item              = fnTexto([Item]),
                Cantidad          = Num(Record.FieldOrDefault(_, "Cantidad", null)),
                OCO               = try Int64.From([OCO]) otherwise null,
                CECO              = fnTexto(Record.FieldOrDefault(_, "CECO", null)),
                Cuenta            = fnTexto(Record.FieldOrDefault(_, "Cuenta", null)),
                Monto_Resolucion  = Num([Monto_Resolucion]),
                Monto             = monto,
                Mes_01 = mes{0}, Mes_02 = mes{1}, Mes_03 = mes{2}, Mes_04 = mes{3}, Mes_05 = mes{4}, Mes_06 = mes{5},
                Mes_07 = mes{6}, Mes_08 = mes{7}, Mes_09 = mes{8}, Mes_10 = mes{9}, Mes_11 = mes{10}, Mes_12 = mes{11},
                Diferencia_Meses  = List.Sum(mes) - monto,
                Es_Disponible     = id < 0 and nom <> null and Text.StartsWith(nom, "Disponible"),
                Archivo_Origen    = Archivo[Nombre],
                Fila_Origen       = [Fila_Origen]
            ]),
    Tabla = Table.FromRecords(Filas[R]),
    ConClaves = Table.AddColumn(Tabla, "Clave_Detalle", each
                    Text.Combine({[Sociedad], [Agrupacion], [Subagrupacion], [Detalle]}, "|"), type text),
    Tipos = Table.TransformColumnTypes(ConClaves, {
        {"Sociedad", type text}, {"Agrupacion", type text}, {"Subagrupacion", type text}, {"Detalle", type text},
        {"ID_Matriz", Int64.Type}, {"Sede_Origen", type text}, {"Sede", type text}, {"Unidad_Origen", type text},
        {"Unidad", type text}, {"Carreras_Destino", type text}, {"Nombre_Solicitud", type text}, {"Descripcion", type text},
        {"Ejecutor", type text}, {"Tipo_Item", type text}, {"Item", type text}, {"Cantidad", type number},
        {"OCO", Int64.Type}, {"CECO", type text}, {"Cuenta", type text}, {"Monto_Resolucion", type number},
        {"Monto", type number}, {"Mes_01", type number}, {"Mes_02", type number}, {"Mes_03", type number},
        {"Mes_04", type number}, {"Mes_05", type number}, {"Mes_06", type number}, {"Mes_07", type number},
        {"Mes_08", type number}, {"Mes_09", type number}, {"Mes_10", type number}, {"Mes_11", type number},
        {"Mes_12", type number}, {"Diferencia_Meses", type number}, {"Es_Disponible", type logical},
        {"Archivo_Origen", type text}, {"Fila_Origen", Int64.Type}})
in
    Tipos'''

# ─────────────────────────────────────────────────────────────────────────────
# Base_CAPEX_2026
# ─────────────────────────────────────────────────────────────────────────────
M_B26 = r'''// ═══════════════════════════════════════════════════════════════════════════════
//  CONSULTA · Base_CAPEX_2026
//
//  Post Resolución y ejecución 2026 del Cuadro de Mando 2026: las mismas matrices 2026
//  (IP, FD, Especiales y BBDD CAPE/APCA) y el mismo reporte SAP (capex.txt) que el CM,
//  con sus consultas copiadas (grupo "CM 2026"). Se actualiza junto con el BI.
//
//  EJECUCIÓN = Asignado de SAP (real + comprometido), igual que el Cuadro de Mando.
//  Se cruza por OCO. Si una OCO está en varias líneas, su ejecución se reparte según el
//  Post Resolución de cada línea (en partes iguales si todas están en 0), salvo las OCO del
//  PC CAPE (A&N 2024 y Diseño 2026), que van enteras al PC CAPE. Así la suma no se duplica.
//  Las órdenes SAP que no están en ninguna matriz quedan fuera (se informan en el control).
//  Las líneas del IP con Trimestre "NO T1" quedan fuera, como en el panel IP del Cuadro de Mando.
//
//  EQUIVALENCIAS 2026 -> 2027 (validadas por F. el 27-11-2026):
//    SIS-ERP                               -> SIS-ERP · SIS / ERP. "Servicios complementarios SIS-ERP" (una línea en
//                                             2026) se reparte 50 % SIS y 50 % ERP, como se separa en 2027
//    RT 2021                               -> Renovación tecnológica · RT segmentada
//    ESPECIALES (FDR) · CAPE Adm. y Negocios -> Renovación tecnológica · PC CAPE
//    ESPECIALES (FDR) · Switches           -> Renovación de switches (agrupación propia, solo 2026)
//    CAPE 2024-2025 · año 2024 / 2025      -> CAPE continuidad · CAPE 2024 / CAPE 2025
//    CAPE 2026 y APCA · CAPE / APCA        -> CAPE continuidad · CAPE 2026 / APCA 2026
//    CAPEX REGULAR · 03. Infraestructura Crítica -> Inversión Sedes · Infraestructura (normalización)
//    CAPEX REGULAR · DISCIPLINAR           -> Reposición Equipamiento Escuela
//    CAPEX REGULAR · OPERACIONAL · ejecutor CC -> Inversión Sedes · Centralizado
//    CAPEX REGULAR · OPERACIONAL (resto)   -> Inversión Sedes · Directo
//    CAPEX REGULAR · CORPORATIVO           -> Inversión Corporativo
//    INFRAESTRUCTURA, GRANDES OBRAS, ESPECIALES FD -> FD · Infraestructura · Cartera FD 2026 (el CM no separa
//                                             Continuidad / Directo / Infraestructura (normalización))
//    LICEO RENCA · Operacional / Corporativo -> Liceo Renca · Directo / Infraestructura (normalización)
//  Lo que no calce queda como "Sin equivalencia" y lo avisa la página de control.
// ═══════════════════════════════════════════════════════════════════════════════
let
    //═══ 1 · MISMA BASE QUE EL CUADRO DE MANDO ═════════════════════════════════
    // Pasos de "CapexRegular26 IP +esp y FD, CAPE y APCA" del CM, sin el estado de proyecto.
    Origen = Table.Combine({#"CapexRegular26 IP +esp y FD", #"CAPE & APCA CONSOLIDADO"}),
    #"Filas en blanco eliminadas" = Table.SelectRows(Origen, each not List.IsEmpty(List.RemoveMatchingItems(Record.FieldValues(_), {"", null}))),
    #"Errores quitados" = Table.RemoveRowsWithErrors(#"Filas en blanco eliminadas", {"OCO"}),
    #"Tipo cambiado" = Table.TransformColumnTypes(#"Errores quitados", {{"Resolución", Int64.Type}}),
    #"Valor reemplazado" = Table.ReplaceValue(#"Tipo cambiado", "GGOO", "Grandes Obras*", Replacer.ReplaceText, {"Cartera"}),
    #"Valor reemplazado1" = Table.ReplaceValue(#"Valor reemplazado", -8572026, 59500000, Replacer.ReplaceValue, {"Resolución"}),

    Columnas = {"ID", "ID Solicitud", "División", "Unidad o Escuela", "Nombre solicitud", "Empresa", "Cartera",
                "Subcartera", "Detalle Subcartera", "Tipo de ítem", "Item", "OCO", "Ejecutor", "Trimestre",
                "Tipo Matriz origen", "Año", "Resolución", "Post Resolución"},
    Base = Table.SelectColumns(#"Valor reemplazado1", Columnas, MissingField.UseNull),
    ConFila = Table.AddIndexColumn(Base, "Fila_2026", 1, 1, Int64.Type),
    Num = (v) => if v = null then 0 else try Number.From(v) otherwise 0,

    //═══ 2 · EJECUCIÓN SAP POR OCO, REPARTIDA ENTRE SUS LÍNEAS ═════════════════
    EjecOCO = Table.Buffer(Table.Group(#"Ejecución 2026", {"Órdenes.1"}, {
                  {"Real_OCO", each List.Sum(List.Transform([Real], Num)), type number},
                  {"Asignado_OCO", each List.Sum(List.Transform([Asignado], Num)), type number}})),
    // Regla validada (01-12-2026): si una OCO está en una línea de PC CAPE (A&N 2024 y Diseño 2026)
    // y también en otra cartera (CAPE 2024-2025 / 2026), toda su ejecución va al PC CAPE.
    ConOCO0 = Table.AddColumn(ConFila, "OCO_Num", each try Int64.From([OCO]) otherwise null, Int64.Type),
    ConEq   = Table.AddColumn(ConOCO0, "Eq", each Equivalencia(_)),
    ConOCO  = Table.AddColumn(ConEq, "Es_PC_CAPE", each [Eq][Subagrupacion] = "PC CAPE (A&N 2024 y Diseño 2026)", type logical),
    // Regla validada (01-12-2026): en el IP se excluyen las líneas con Trimestre "NO T1", igual que
    // el panel IP del Cuadro de Mando (filtra Trimestre = T1, P2 o vacío). En la FD se mantienen,
    // porque el panel de la Fundación del CM no filtra por trimestre.
    Vigentes = Table.SelectRows(ConOCO, each not ([Eq][Sociedad] = "IP" and Up([Trimestre]) = "NO T1")),
    PorOCO = Table.Buffer(Table.Group(Table.SelectRows(Vigentes, each [OCO_Num] <> null), {"OCO_Num"}, {
                  {"PR_OCO", each List.Sum(List.Transform([Post Resolución], Num)), type number},
                  {"N_OCO", each Table.RowCount(_), Int64.Type},
                  {"PR_PC", each List.Sum(List.Transform(Table.SelectRows(_, each [Es_PC_CAPE])[Post Resolución], Num)), type number},
                  {"N_PC", each Table.RowCount(Table.SelectRows(_, each [Es_PC_CAPE])), Int64.Type}})),
    J1 = Table.ExpandTableColumn(Table.NestedJoin(Vigentes, {"OCO_Num"}, PorOCO, {"OCO_Num"}, "p", JoinKind.LeftOuter),
             "p", {"PR_OCO", "N_OCO", "PR_PC", "N_PC"}),
    J2 = Table.ExpandTableColumn(Table.NestedJoin(J1, {"OCO_Num"}, EjecOCO, {"Órdenes.1"}, "e", JoinKind.LeftOuter),
             "e", {"Real_OCO", "Asignado_OCO"}),

    //═══ 3 · EQUIVALENCIA CON LAS AGRUPACIONES 2027 ════════════════════════════
    Up = (v) => Text.Upper(fnTexto(v) ?? ""),
    Equivalencia = (r as record) as record =>
        let
            c   = Up(r[Cartera]),
            s   = Up(r[Subcartera]),
            d   = fnTexto(r[#"Detalle Subcartera"]),
            e   = fnTexto(r[Empresa]),
            n   = Up(r[#"Nombre solicitud"]),
            ej  = Up(r[Ejecutor]),
            reg = "CM 2026 · " & (fnTexto(r[Cartera]) ?? "(sin cartera)")
                  & (if fnTexto(r[Subcartera]) <> null then " · " & fnTexto(r[Subcartera]) else ""),
            ip  = (a, b) => [Sociedad = "IP", Agrupacion = a, Subagrupacion = b, Detalle = reg]
        in
            if c = "SIS-ERP" then
                ip("SIS-ERP",
                   if Text.Contains(n, "SIS") and Text.Contains(n, "ERP") then "Servicios complementarios SIS-ERP"
                   else if Text.Contains(n, "SIS") then "SIS"
                   else if Text.Contains(n, "ERP") then "ERP"
                   else "Servicios complementarios SIS-ERP")
            else if Text.StartsWith(c, "RT 2021") then ip("Renovación tecnológica (RT)", "Renovación tecnológica segmentada")
            else if c = "CAPE 2024-2025" then ip("CAPE continuidad", "CAPE " & Text.From(r[Año]))
            else if c = "CAPE 2026 Y APCA" then ip("CAPE continuidad", if fnTexto(r[Tipo Matriz origen]) = "APCA" then "APCA 2026" else "CAPE 2026")
            else if Text.StartsWith(c, "CAPEX REGULAR") then
                (if d = "03. Infraestructura Crítica" then ip("Inversión Sedes", "Infraestructura (normalización)")
                 else if s = "DISCIPLINAR" then ip("Reposición Equipamiento Escuela", "Reposición Equipamiento Escuela")
                 else if s = "OPERACIONAL" and ej = "CC" then ip("Inversión Sedes", "Centralizado")
                 else if s = "OPERACIONAL" then ip("Inversión Sedes", "Directo")
                 else if s = "CORPORATIVO" then ip("Inversión Corporativo", "Inversión Corporativo")
                 else ip("Sin equivalencia", fnTexto(r[Cartera]) ?? "(sin cartera)"))
            else if c = "ESPECIALES (FDR)" then
                (if e = "FD" then [Sociedad = "FD", Agrupacion = "Infraestructura", Subagrupacion = "Cartera FD 2026", Detalle = reg]
                 else if Text.Contains(n, "SWITCH") then ip("Renovación de switches", "Renovación de switches")
                 else if Text.Contains(n, "CAPE") then ip("Renovación tecnológica (RT)", "PC CAPE (A&N 2024 y Diseño 2026)")
                 else ip("Sin equivalencia", fnTexto(r[Cartera])))
            else if c = "INFRAESTRUCTURA" or Text.StartsWith(c, "GRANDES OBRAS") then
                [Sociedad = "FD", Agrupacion = "Infraestructura", Subagrupacion = "Cartera FD 2026", Detalle = reg]
            else if c = "LICEO RENCA" then
                [Sociedad = "Liceo", Agrupacion = "Liceo Renca",
                 Subagrupacion = if d = "Corporativo" then "Infraestructura (normalización)" else "Directo",
                 Detalle = reg]
            else [Sociedad = e ?? "IP", Agrupacion = "Sin equivalencia", Subagrupacion = fnTexto(r[Cartera]) ?? "(sin cartera)", Detalle = reg],

    Filas = Table.AddColumn(J2, "R", each
        let
            pr   = Num([#"Post Resolución"]),
            peso = if [OCO_Num] = null then 0
                   else if ([N_PC] ?? 0) > 0 then
                       (if not [Es_PC_CAPE] then 0
                        else if ([PR_PC] ?? 0) > 0 then pr / [PR_PC]
                        else 1 / [N_PC])
                   else if ([PR_OCO] ?? 0) > 0 then pr / [PR_OCO]
                   else 1 / ([N_OCO] ?? 1)
        in
            [Eq] & [
                Fila_2026          = [Fila_2026],
                ID_Solicitud       = fnTexto([ID Solicitud]),
                Empresa_CM         = fnTexto([Empresa]),
                Cartera_CM         = fnTexto([Cartera]),
                Subcartera_CM      = fnTexto([Subcartera]),
                Detalle_CM         = fnTexto([#"Detalle Subcartera"]),
                Sede_Origen        = fnTexto([División]),
                Sede               = fnSede([División]),
                Unidad_Origen      = fnTexto([Unidad o Escuela]),
                Unidad             = fnUnidad([Unidad o Escuela]),
                Nombre_Solicitud   = fnTexto([Nombre solicitud]) ?? "(Sin nombre)",
                Tipo_Item          = fnTexto([Tipo de ítem]),
                Item               = fnTexto([Item]),
                Ejecutor           = fnTexto([Ejecutor]),
                Trimestre          = fnTexto([Trimestre]),
                OCO                = [OCO_Num],
                Resolucion         = Num([Resolución]),
                Post_Resolucion    = pr,
                Peso_OCO           = peso,
                Lineas_OCO         = [N_OCO] ?? 0,
                Ejecucion_Real     = Num([Real_OCO]) * peso,
                Ejecucion_Asignada = Num([Asignado_OCO]) * peso
            ]),
    Tabla0 = Table.FromRecords(Filas[R]),

    //═══ 4 · SERVICIOS COMPLEMENTARIOS SIS-ERP: 50 % SIS Y 50 % ERP ═══════════
    Partes = Table.AddColumn(Tabla0, "Partes", each
                 if [Subagrupacion] = "Servicios complementarios SIS-ERP"
                 then {[Sub = "SIS", F = 0.5], [Sub = "ERP", F = 0.5]}
                 else {[Sub = [Subagrupacion], F = 1]}),
    Abiertas = Table.ExpandListColumn(Partes, "Partes"),
    Tabla = Table.FromRecords(Table.TransformRows(Abiertas, (r) =>
                let p = r[Partes], f = p[F] in
                Record.RemoveFields(r, {"Partes"}) & [
                    Subagrupacion      = p[Sub],
                    Detalle            = if f = 1 then r[Detalle] else r[Detalle] & " (50 %)",
                    Resolucion         = r[Resolucion] * f,
                    Post_Resolucion    = r[Post_Resolucion] * f,
                    Peso_OCO           = r[Peso_OCO] * f,
                    Ejecucion_Real     = r[Ejecucion_Real] * f,
                    Ejecucion_Asignada = r[Ejecucion_Asignada] * f])),
    ConClave = Table.AddColumn(Tabla, "Clave_Detalle", each
                   Text.Combine({[Sociedad], [Agrupacion], [Subagrupacion], [Detalle]}, "|"), type text),
    Tipos = Table.TransformColumnTypes(ConClave, {
        {"Sociedad", type text}, {"Agrupacion", type text}, {"Subagrupacion", type text}, {"Detalle", type text},
        {"Fila_2026", Int64.Type}, {"ID_Solicitud", type text}, {"Empresa_CM", type text}, {"Cartera_CM", type text},
        {"Subcartera_CM", type text}, {"Detalle_CM", type text}, {"Sede_Origen", type text}, {"Sede", type text},
        {"Unidad_Origen", type text}, {"Unidad", type text}, {"Nombre_Solicitud", type text}, {"Tipo_Item", type text},
        {"Item", type text}, {"Ejecutor", type text}, {"Trimestre", type text}, {"OCO", Int64.Type},
        {"Resolucion", type number}, {"Post_Resolucion", type number}, {"Peso_OCO", type number},
        {"Lineas_OCO", Int64.Type}, {"Ejecucion_Real", type number}, {"Ejecucion_Asignada", type number}})
in
    Tipos'''

M_SAP = r'''// Reporte SAP 2026 (capex.txt) por OCO, tal como lo lee el Cuadro de Mando.
// Se carga para la página de control (ejecución SAP que no está en las matrices).
let
    Origen = #"Ejecución 2026",
    Sel = Table.SelectColumns(Origen, {"Órdenes.1", "Órdenes.2", "Real", "Asignado"}),
    Ren = Table.RenameColumns(Sel, {{"Órdenes.1", "OCO"}, {"Órdenes.2", "Descripcion_OCO"}, {"Real", "Real"}, {"Asignado", "Asignado"}}),
    Tipos = Table.TransformColumnTypes(Ren, {{"OCO", Int64.Type}, {"Descripcion_OCO", type text}, {"Real", type number}, {"Asignado", type number}})
in
    Tipos'''

M_FECHA = r'''// Fecha del reporte SAP 2026 (capex.txt): misma lectura que "fecha SAP" del Cuadro de Mando.
let
    Origen = Csv.Document(Web.Contents("https://duoccl0.sharepoint.com/sites/SDPSub-direccindeProyectos/Documentos%20compartidos/Otros/Automatizaci%C3%B3n%20BI/Archivo%20base%20ERP%20Capex%202026/capex.txt"), [Delimiter = "	", Columns = 19, Encoding = 1252, QuoteStyle = QuoteStyle.None]),
    Fila   = Table.FirstN(Table.Skip(Table.SelectColumns(Origen, {"Column4"}), 5), 1),
    Texto  = Text.Trim(Text.From(Fila{0}[Column4] ?? "")),
    Fecha  = try Date.FromText(Text.Replace(Texto, ".", "-"), [Format = "dd-MM-yyyy"]) otherwise null,
    Tabla  = #table(type table [Fecha_SAP = nullable date, Fecha_SAP_Texto = text], {{Fecha, Texto}})
in
    Tabla'''

M_CIFRAS = r'''// ═══════════════════════════════════════════════════════════════════════════════
//  CONSULTA · Cifras_Presentacion
//
//  Cifras de las láminas del directorio, leídas por "04. Formato/extraer_laminas_capex.py"
//  desde las dos presentaciones y guardadas en "Cifras_Presentacion_CAPEX_2027.xlsx", con
//  las agrupaciones renombradas a las categorías de la matriz final. Dan Ejecución 2025 y
//  Estimación cierre 2026, y permiten ver qué cambió entre lo presentado y el presupuesto final.
//  Si cambia una presentación: volver a correr el script y actualizar el BI.
//  Nivel 0 = total de la entidad · 1 = agrupación · 2 = subagrupación · 3 = detalle (FD).
// ═══════════════════════════════════════════════════════════════════════════════
let
    Archivo = fnArchivoFuentes("CIFRAS_PRESENTACION_CAPEX_2027"),
    Libro   = Excel.Workbook(Archivo[Contenido], true, true),
    Hoja    = Libro{[Item = "Laminas", Kind = "Sheet"]}[Data],
    Tipos0  = Table.TransformColumnTypes(Hoja, {
        {"Sociedad", type text}, {"Agrupacion", type text}, {"Subagrupacion", type text}, {"Detalle", type text},
        {"Nivel", Int64.Type}, {"Escenario", type text}, {"Monto_MM", type number}, {"Lamina", type text},
        {"Archivo", type text}, {"Origen", type text}}),
    Filas   = Table.SelectRows(Tipos0, each [Sociedad] <> null and [Monto_MM] <> null),
    Clave   = (r, n) => Text.Combine(List.FirstN({r[Sociedad], r[Agrupacion], r[Subagrupacion], r[Detalle]}, n + 1), "|"),
    C1 = Table.AddColumn(Filas, "Clave_Agrupacion",    each if [Nivel] >= 1 then Clave(_, 1) else null, type text),
    C2 = Table.AddColumn(C1,    "Clave_Subagrupacion", each if [Nivel] >= 2 then Clave(_, 2) else null, type text),
    C3 = Table.AddColumn(C2,    "Clave_Detalle",       each if [Nivel] >= 3 then Clave(_, 3) else null, type text),
    Orden = Table.AddColumn(C3, "Orden_Escenario", each
                if [Escenario] = "Ejecución 2025" then 1 else if [Escenario] = "Presupuesto 2026" then 2
                else if [Escenario] = "Estimación cierre 2026" then 3 else 4, Int64.Type)
in
    Orden'''

M_SOC = r'''// Entidades del selector. Sociedad = código de la matriz.
#table(
    type table [Sociedad = text, Entidad = text, Orden_Entidad = Int64.Type],
    {
        {"IP",    "Instituto Profesional",   1},
        {"FD",    "Fundación Duoc UC",       2},
        {"Liceo", "Liceo Politécnico Andes", 3}
    }
)'''

M_ORDEN = r'''// Orden de las agrupaciones (carteras) como en la matriz. Una nueva queda al final (99).
#table(
    type table [Sociedad = text, Agrupacion = text, Orden_Agrupacion = Int64.Type],
    {
        {"IP", "SIS-ERP",                         1},
        {"IP", "Renovación tecnológica (RT)",     2},
        {"IP", "CAPE continuidad",                3},
        {"IP", "CAPE y APCA",                     4},
        {"IP", "Reposición Equipamiento Escuela", 5},
        {"IP", "Inversión Sedes",                 6},
        {"IP", "Inversión Corporativo",           7},
        {"IP", "Renovación de switches",          8},
        {"FD", "Infraestructura",                 1},
        {"Liceo", "Liceo Renca",                  1}
    }
)'''

M_ORDEN_SUB = r'''// Orden de las subagrupaciones (subcarteras). Es uno solo para todas las entidades,
// porque Directo e Infraestructura (normalización) se repiten en IP, FD y Liceo.
let
    Lista = {"SIS", "ERP", "Renovación tecnológica segmentada", "PC CAPE (A&N 2024 y Diseño 2026)",
             "CAPE 2024", "CAPE 2025", "CAPE 2026", "APCA 2026", "CAPE 2027", "APCA 2027",
             "Reposición Equipamiento Escuela", "Continuidad", "Directo", "Centralizado",
             "Infraestructura (normalización)", "Campus Virtual", "Inversión Corporativo",
             "Renovación de switches", "Cartera FD 2026"}
in
    #table(type table [Subagrupacion = text, Orden_Subagrupacion = Int64.Type],
           List.Transform(List.Positions(Lista), (i) => {Lista{i}, i + 1}))'''
