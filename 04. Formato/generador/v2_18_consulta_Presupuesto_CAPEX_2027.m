// ═══════════════════════════════════════════════════════════════════════════════
//  CONSULTA · Presupuesto_CAPEX_2027
//
//  v2_18: presupuesto final CAPEX 2027 leído DIRECTO de la lista SharePoint de la matriz
//  (sitio SDP Subdirección de Proyectos, lista /Lists/Matriz_CAPEX_2027, título actual
//  «Matriz_CAPEX_27»). Se ubica por su Id, así un cambio de título no la rompe.
//  Una fila por elemento de la lista. Lo que se corrige en la lista aparece al actualizar.
//
//  MONTO: columna Presupuesto_Control (incluye los movimientos de la bitácora).
//  NIVELES: Agrupación = Cartera · Subagrupación = Subcartera · Detalle = Detalle_Subcartera.
//  Tipo_Item_Criterio: tal cual la lista (Obras de Verano con prefijo «ODV_»);
//  Tipo_Item: el mismo criterio sin el prefijo. Fila_Origen = ID del elemento en la lista.
// ═══════════════════════════════════════════════════════════════════════════════
let
    Sitio   = "https://duoccl0.sharepoint.com/sites/SDPSub-direccindeProyectos",
    ListaId = "f37e72e4-6930-43a5-9c5b-45c2876d5212",
    Origen  = "Lista SharePoint Matriz_CAPEX_2027",
    Tablas  = SharePoint.Tables(Sitio, [Implementation = "2.0", ViewMode = "All"]),
    Hallada = Table.SelectRows(Tablas, each Text.Lower(Text.From([Id])) = ListaId),
    Lista   = if Table.RowCount(Hallada) = 0 then error Error.Record("No se encontró la lista de la matriz", Sitio & "/Lists/Matriz_CAPEX_2027") else Hallada{0}[Items],
    // Si el conector entrega nombres internos (field_N), se pasan a los nombres visibles
    Internos = {{"field_1", "IDMatriz"}, {"field_2", "Sociedad"}, {"field_3", "Cartera"}, {"field_4", "Subcartera"}, {"field_5", "Division"},
                {"field_6", "Unidad_Escuela"}, {"field_7", "Carreras_Destino"}, {"field_8", "Nombre_Solicitud"}, {"field_9", "Descripcion_Solicitud"},
                {"field_10", "Detalle_Subcartera"}, {"field_11", "Ejecutor"}, {"field_12", "Tipo_Item_Criterio"}, {"field_13", "Item"},
                {"field_14", "Cantidad"}, {"field_15", "OCO"}, {"field_16", "CECO"}, {"field_17", "Cuenta"}, {"field_18", "Monto_Resolucion"},
                {"field_19", "Presupuesto_Control"}, {"field_20", "01_Enero"}, {"field_21", "02_Febrero"}, {"field_22", "03_Marzo"},
                {"field_23", "04_Abril"}, {"field_24", "05_Mayo"}, {"field_25", "06_Junio"}, {"field_26", "07_Julio"}, {"field_27", "08_Agosto"},
                {"field_28", "09_Septiembre"}, {"field_29", "10_Octubre"}, {"field_30", "11_Noviembre"}, {"field_31", "12_Diciembre"}},
    Nombres    = Table.ColumnNames(Lista),
    Renombrada = Table.RenameColumns(Lista, List.Select(Internos & {{"Presupuesto_Control", "Post_Resolucion"}},
                     each List.Contains(Nombres, _{0}) and not List.Contains(Nombres, _{1}))),
    Requeridas = {"IDMatriz", "Sociedad", "Cartera", "Subcartera", "Division", "Unidad_Escuela", "Nombre_Solicitud",
                  "Detalle_Subcartera", "Ejecutor", "Tipo_Item_Criterio", "Item", "OCO", "Monto_Resolucion", "Post_Resolucion"},
    Faltan     = List.Difference(Requeridas, Table.ColumnNames(Renombrada)),
    Validada   = if List.IsEmpty(Faltan) then Renombrada
                 else error Error.Record("Faltan columnas en la lista de la matriz", Text.Combine(Faltan, ", "), Origen),
    ConFila    = Table.AddColumn(Validada, "Fila_Origen", each
                     try Int64.From(Record.FieldOrDefault(_, "ID", Record.FieldOrDefault(_, "Id", null))) otherwise null, Int64.Type),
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
                Estado_Linea      = fnTexto(Record.FieldOrDefault(_, "Estado_Linea", null)),
                Sede_Origen       = fnTexto([Division]),
                Sede              = fnSede([Division]),
                Unidad_Origen     = fnTexto([Unidad_Escuela]),
                Unidad            = fnUnidad([Unidad_Escuela]),
                Carreras_Destino  = fnTexto(Record.FieldOrDefault(_, "Carreras_Destino", null)),
                Nombre_Solicitud  = nom ?? "(Sin nombre)",
                Descripcion       = fnTexto(Record.FieldOrDefault(_, "Descripcion_Solicitud", null)),
                Ejecutor          = fnTexto([Ejecutor]) ?? "(Sin ejecutor)",
                // Tipo_Item_Criterio: tal cual la lista (las Obras de Verano traen el prefijo "ODV_")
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
                Archivo_Origen    = Origen,
                Fila_Origen       = [Fila_Origen]
            ]),
    Tabla = Table.FromRecords(Filas[R]),

    ConClaves = Table.AddColumn(Tabla, "Clave_Detalle", each
                    Text.Combine({[Sociedad], [Agrupacion], [Subagrupacion], [Detalle]}, "|"), type text),
    Tipos = Table.TransformColumnTypes(ConClaves, {
        {"Sociedad", type text}, {"Agrupacion", type text}, {"Subagrupacion", type text}, {"Detalle", type text},
        {"ID_Matriz", Int64.Type}, {"ID_Proyecto", type text}, {"Estado_Linea", type text}, {"Sede_Origen", type text}, {"Sede", type text}, {"Unidad_Origen", type text},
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
