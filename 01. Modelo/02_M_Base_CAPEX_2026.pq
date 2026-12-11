// Copia de lectura generada por exportar_lectura.py desde los TMDL de 'BI CAPEX 2027.SemanticModel'.
// Si se edita algo, se edita allá o en Power BI Desktop, y se vuelve a exportar.

// ── Base_CAPEX_2026 ──
// ═══════════════════════════════════════════════════════════════════════════════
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
    //═══ 5 · EJECUCIÓN EN PESOS ENTEROS (v2_9, 02-12-2026) ═══════════════════════
    // Por OCO se trunca cada línea y el residuo se entrega de a 1 peso a las líneas mayores:
    // cada línea queda en pesos enteros y cada OCO sigue sumando exacto lo que informa SAP.
    Enteros = (t as table, col as text) as table =>
        let
            Idx    = Table.AddIndexColumn(t, "__i", 0, 1, Int64.Type),
            Grupos = Table.Group(Idx, {"OCO"}, {{"g", (g) =>
                let
                    Vals = List.Transform(Table.Column(g, col), each Number.Round(Num(_), 6)),
                    Tot  = Number.Round(List.Sum(Vals)),
                    Ord  = Table.Sort(Table.AddColumn(g, "__v", each Number.Round(Num(Record.Field(_, col)), 6)), {{"__v", Order.Descending}, {"__i", Order.Ascending}}),
                    Bas  = List.Transform(Ord[__v], each Number.RoundDown(_)),
                    Res  = Tot - List.Sum(Bas),
                    Val  = List.Transform(List.Positions(Bas), (k) => Bas{k} + (if k < Res then 1 else 0)),
                    Sin  = Table.RemoveColumns(Ord, {col, "__v"})
                in
                    Table.FromColumns(Table.ToColumns(Sin) & {Val}, Table.ColumnNames(Sin) & {col}), type table}}),
            Unido  = Table.Sort(Table.Combine(Grupos[g]), {{"__i", Order.Ascending}})
        in
            Table.RemoveColumns(Unido, {"__i"}),
    TablaEnt = Enteros(Enteros(Tabla, "Ejecucion_Asignada"), "Ejecucion_Real"),
    ConClave = Table.AddColumn(TablaEnt, "Clave_Detalle", each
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
    Tipos
