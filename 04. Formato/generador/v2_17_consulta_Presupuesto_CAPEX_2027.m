// ═══════════════════════════════════════════════════════════════════════════════
//  CONSULTA · Presupuesto_CAPEX_2027
//
//  Presupuesto final CAPEX 2027: hoja "Matriz 2027" del archivo "Matriz_CAPEX_2027 ... .xlsx"
//  más reciente de la carpeta de fuentes. Una fila por línea de la matriz.
//
//  MONTO: columna Post_Resolucion (incluye los movimientos de la bitácora).
//  NIVELES: Agrupación = Cartera · Subagrupación = Subcartera · Detalle = Detalle_Subcartera,
//  tal como vienen en la matriz (categorías definitivas del 30-11-2026).
//  v2_17: se agregan Tipo_Item_Criterio (texto tal cual viene en la matriz, con «ODV_») e
//  ID_Proyecto. Si el Excel no trae ID_Proyecto, se toma de la lista SharePoint
//  Matriz_CAPEX_2027 (sitio SDP Subdirección de Proyectos) cruzando por IDMatriz.
// ═══════════════════════════════════════════════════════════════════════════════
let
    Archivo = fnArchivoFuentes("MATRIZ_CAPEX_2027"),
    Libro   = Excel.Workbook(Archivo[Contenido], true, true),
    Hoja    = let h = Table.SelectRows(Libro, each [Kind] = "Sheet" and Comparer.OrdinalIgnoreCase([Name], "Matriz 2027") = 0)
              in if Table.RowCount(h) = 0 then error Error.Record("Falta la hoja 'Matriz 2027'", Archivo[Nombre]) else h{0}[Data],
    // Nombres actuales de la matriz: Tipo_Item_Criterio y Presupuesto_Control; se aceptan también los antiguos
    Nombres    = Table.ColumnNames(Hoja),
    Renombrada = Table.RenameColumns(Hoja, List.Select({{"Tipo_Item", "Tipo_Item_Criterio"}, {"Presupuesto_Control", "Post_Resolucion"}},
                     each List.Contains(Nombres, _{0}) and not List.Contains(Nombres, _{1}))),
    Requeridas = {"IDMatriz", "Sociedad", "Cartera", "Subcartera", "Division", "Unidad_Escuela", "Nombre_Solicitud",
                  "Detalle_Subcartera", "Ejecutor", "Tipo_Item_Criterio", "Item", "OCO", "Monto_Resolucion", "Post_Resolucion"},
    Faltan     = List.Difference(Requeridas, Table.ColumnNames(Renombrada)),
    Validada   = if List.IsEmpty(Faltan) then Renombrada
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
            nom   = fnTexto([Nombre_Solicitud]),
            crit  = fnTexto([Tipo_Item_Criterio])
        in
            [
                Sociedad          = soc,
                Agrupacion        = cart,
                Subagrupacion     = sub,
                Detalle           = det,
                ID_Matriz         = Int64.From(id),
                ID_Proyecto       = fnTexto(Record.FieldOrDefault(_, "ID_Proyecto", null)),
                Sede_Origen       = fnTexto([Division]),
                Sede              = fnSede([Division]),
                Unidad_Origen     = fnTexto([Unidad_Escuela]),
                Unidad            = fnUnidad([Unidad_Escuela]),
                Carreras_Destino  = fnTexto(Record.FieldOrDefault(_, "Carreras_Destino", null)),
                Nombre_Solicitud  = nom ?? "(Sin nombre)",
                Descripcion       = fnTexto(Record.FieldOrDefault(_, "Descripcion_Solicitud", null)),
                Ejecutor          = fnTexto([Ejecutor]) ?? "(Sin ejecutor)",
                // Tipo_Item_Criterio: tal cual la matriz (las Obras de Verano traen el prefijo "ODV_")
                Tipo_Item_Criterio = crit ?? "(Sin tipo)",
                // Tipo_Item: el mismo criterio sin el prefijo "ODV_"
                Tipo_Item         = (if crit <> null and Text.StartsWith(crit, "ODV_") then Text.Middle(crit, 4) else crit) ?? "(Sin tipo)",
                Es_ODV            = crit <> null and Text.StartsWith(crit, "ODV_"),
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

    // ID_Proyecto: si el Excel no lo trae, se completa desde la lista SharePoint Matriz_CAPEX_2027 (por IDMatriz)
    ExcelTraeProyecto = List.Contains(Nombres, "ID_Proyecto"),
    ListaSP = let
                  Sitio = SharePoint.Tables("https://duoccl0.sharepoint.com/sites/SDPSub-direccindeProyectos", [Implementation = "2.0", ViewMode = "All"]),
                  L     = Table.SelectRows(Sitio, each (Record.FieldOrDefault(_, "Title", null) ?? Record.FieldOrDefault(_, "Name", null)) = "Matriz_CAPEX_2027")
              in  if Table.RowCount(L) = 0 then error Error.Record("No se encontró la lista SharePoint 'Matriz_CAPEX_2027'") else L{0}[Items],
    ProyectosSP = Table.Buffer(Table.Distinct(
                      Table.SelectRows(
                          Table.FromRecords(List.Transform(Table.ToRecords(Table.SelectColumns(ListaSP, {"IDMatriz", "ID_Proyecto"})),
                              (r) => [ID_Matriz_SP = try Int64.From(r[IDMatriz]) otherwise null, ID_Proyecto_SP = fnTexto(r[ID_Proyecto])])),
                          each [ID_Matriz_SP] <> null),
                      {"ID_Matriz_SP"})),
    ConProyecto = if ExcelTraeProyecto then Tabla
                  else let
                           Cruce  = Table.NestedJoin(Tabla, {"ID_Matriz"}, ProyectosSP, {"ID_Matriz_SP"}, "SP", JoinKind.LeftOuter),
                           SinCol = Table.RemoveColumns(Cruce, {"ID_Proyecto"})
                       in  Table.ExpandTableColumn(SinCol, "SP", {"ID_Proyecto_SP"}, {"ID_Proyecto"}),

    ConClaves = Table.AddColumn(ConProyecto, "Clave_Detalle", each
                    Text.Combine({[Sociedad], [Agrupacion], [Subagrupacion], [Detalle]}, "|"), type text),
    Tipos = Table.TransformColumnTypes(ConClaves, {
        {"Sociedad", type text}, {"Agrupacion", type text}, {"Subagrupacion", type text}, {"Detalle", type text},
        {"ID_Matriz", Int64.Type}, {"ID_Proyecto", type text}, {"Sede_Origen", type text}, {"Sede", type text}, {"Unidad_Origen", type text},
        {"Unidad", type text}, {"Carreras_Destino", type text}, {"Nombre_Solicitud", type text}, {"Descripcion", type text},
        {"Ejecutor", type text}, {"Tipo_Item_Criterio", type text}, {"Tipo_Item", type text}, {"Es_ODV", type logical}, {"Item", type text},
        {"Cantidad", type number}, {"OCO", Int64.Type}, {"CECO", type text}, {"Cuenta", type text}, {"Monto_Resolucion", type number},
        {"Monto", type number}, {"Mes_01", type number}, {"Mes_02", type number}, {"Mes_03", type number},
        {"Mes_04", type number}, {"Mes_05", type number}, {"Mes_06", type number}, {"Mes_07", type number},
        {"Mes_08", type number}, {"Mes_09", type number}, {"Mes_10", type number}, {"Mes_11", type number},
        {"Mes_12", type number}, {"Diferencia_Meses", type number}, {"Es_Disponible", type logical},
        {"Archivo_Origen", type text}, {"Fila_Origen", Int64.Type}})
in
    Tipos
