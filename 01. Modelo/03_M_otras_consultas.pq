// Copia de lectura generada por exportar_lectura.py desde los TMDL de 'BI CAPEX 2027.SemanticModel'.
// Si se edita algo, se edita allá o en Power BI Desktop, y se vuelve a exportar.

// ═══ Parámetros, funciones y consultas sin carga (expressions.tmdl) ═══

// Sitio de OneDrive donde está la carpeta de fuentes.
// ── Sitio_SharePoint ──
Sitio_SharePoint = "https://duoccl0-my.sharepoint.com/personal/dsantisd_duoc_cl" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]

// Carpeta de fuentes del BI CAPEX (matriz 2027 y cifras de las láminas).
// ── Ruta_Fuentes ──
Ruta_Fuentes = "Documents/Escritorio/Apoyo compras/01. BI OPEX CAPEX/BI CAPEX/03. Fuentes" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]

// ── fnArchivoFuentes ──
fnArchivoFuentes = // Devuelve el archivo MÁS RECIENTE de la carpeta de fuentes (Ruta_Fuentes) cuyo nombre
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
    [Nombre = Elegido[Name], Contenido = Elegido[Content], Modificado = Elegido[Date modified]]

// ── fnTexto ──
fnTexto = // Texto limpio: sin saltos de línea, sin espacios dobles ni al borde. Vacío -> null.
(v as any) as nullable text =>
let
    t = if v = null then "" else Text.From(v),
    u = Text.Combine(List.Select(Text.SplitAny(Text.Clean(t), " #(tab)#(00A0)"), each _ <> ""), " ")
in
    if u = "" then null else u

// ── fnSede ──
fnSede = // Sede común a 2026 y 2027 (las matrices escriben algunas sedes de dos formas).
(v as any) as text =>
let
    Mapa = [
        #"Viña Del Mar"          = "Viña del Mar",
        #"Valparaíso - Quillota" = "Valparaíso"
    ],
    t = fnTexto(v)
in
    if t = null then "(Sin sede)" else Record.FieldOrDefault(Mapa, t, t)

// ── fnUnidad ──
fnUnidad = // Escuela / unidad común a 2026 y 2027. Se usa el nombre de la matriz 2027.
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
    if t = null then "(Sin unidad)" else Record.FieldOrDefault(Mapa, t, t)

// ── CapexRegular26 FD ──
CapexRegular26 FD = // Copia de la consulta "CapexRegular26 FD" del Cuadro de Mando 2026 (pbix del 19-11-2026).
// Si cambia en el Cuadro de Mando, se copia de nuevo aquí.
let
    Origen = Excel.Workbook(Web.Contents("https://duoccl0.sharepoint.com/sites/SDPSub-direccindeProyectos/Documentos%20compartidos/CAPEX%202026/5-%20Matriz de Inversiones/Matriz%20FD%20CAPEX%20Regular%202026.xlsx"), null, true),
    #"Matriz 2026_Sheet" = Origen{[Item="Matriz 2026",Kind="Sheet"]}[Data],
    #"Encabezados promovidos" = Table.PromoteHeaders(#"Matriz 2026_Sheet", [PromoteAllScalars=true]),
    #"Tipo cambiado" = Table.TransformColumnTypes(#"Encabezados promovidos",{{"Matriz de seguimiento Inversiones 2026 FD", type any}, {"Column2", type text}, {"Column3", type text}, {"Column4", type text}, {"Column5", type text}, {"Column6", type text}, {"Column7", type text}, {"Column8", type text}, {"Column9", type text}, {"Column10", type text}, {"Column11", type text}, {"Column12", type text}, {"Column13", type text}}),
    #"Filas superiores quitadas" = Table.Skip(#"Tipo cambiado",4),
    #"Encabezados promovidos1" = Table.PromoteHeaders(#"Filas superiores quitadas", [PromoteAllScalars=true]),
    #"Tipo cambiado1" = Table.TransformColumnTypes(#"Encabezados promovidos1",{{"ID", Int64.Type}, {"ID Solicitud", type text}, {"División", type text}, {"Unidad o Escuela", type text}, {"Carreras de destino", type text}, {"Nombre solicitud", type text}, {"Descripción de la solicitud", type text}, {"Empresa", type text}, {"Subcartera", type text}, {"Detalle Subcartera", type text}, {"Justificación de la Solicitud", type text}, {"Tipo de ítem", type text}, {"Item", type text}, {"Cantidad Aprobada", Int64.Type}, {"OCO", Int64.Type}, {"CECO", Int64.Type}, {"Cuenta", Int64.Type}, {"Monto Resolución", type number}, {"Ejecutor", type text}, {"Trimestre", type text}, {"Instancia de aprobación", type text}, {"1. Enero", Int64.Type}, {"2. Febrero", Int64.Type}, {"3. Marzo", type number}, {"4. Abril", Int64.Type}, {"5. Mayo", Int64.Type}, {"6. Junio", Int64.Type}, {"7. Julio", Int64.Type}, {"8. Agosto", Int64.Type}, {"9. Septiembre", Int64.Type}, {"10. Octubre", Int64.Type}, {"11. Noviembre", Int64.Type}, {"12. Diciembre", Int64.Type}, {"Plan 2026 OCO", type number}, {"Reducción", Int64.Type}, {"Incremento", Int64.Type}, {"Historial de cambios", Int64.Type}, {"Post Resolución", type number}}),
    #"Filas filtradas" = Table.SelectRows(#"Tipo cambiado1", each ([Post Resolución] <> null) and ([ID] <> 1457))
in
    #"Filas filtradas"

// ── CapexRegular26 IP y FD ──
CapexRegular26 IP y FD = // Copia de la consulta "CapexRegular26 IP y FD" del Cuadro de Mando 2026 (pbix del 19-11-2026).
// Si cambia en el Cuadro de Mando, se copia de nuevo aquí.
let
    //==============================
    // ORIGEN IP
    //==============================
    Origen =
        Excel.Workbook(
            Web.Contents(
                "https://duoccl0.sharepoint.com/sites/SDPSub-direccindeProyectos/Documentos%20compartidos/CAPEX%202026/5-%20Matriz de Inversiones/Matriz%20IP%20CAPEX%20Regular%202026.xlsx"
            ),
            null,
            true
        ),

    #"Matriz 2026_Sheet" =
        Origen{[Item="Matriz 2026", Kind="Sheet"]}[Data],

    #"Encabezados promovidos" =
        Table.PromoteHeaders(#"Matriz 2026_Sheet",[PromoteAllScalars = true]),

    #"Tipo cambiado" =
        Table.TransformColumnTypes(
            #"Encabezados promovidos",
            {
                {"Matriz de seguimiento Inversiones 2026 IP", type any},
                {"Column2", type text},{"Column3", type text},{"Column4", type text},
                {"Column5", type text},{"Column6", type text},{"Column7", type text},
                {"Column8", type text},{"Column9", type text},{"Column10", type text},
                {"Column11", type text},{"Column12", type text},{"Column13", type text}
            }
        ),

    #"Filas superiores quitadas" = Table.Skip(#"Tipo cambiado", 4),

    #"Encabezados promovidos1" =
        Table.PromoteHeaders(#"Filas superiores quitadas",[PromoteAllScalars = true]),
    #"Personalizada agregada" = Table.AddColumn(#"Encabezados promovidos1", "Empresa", each "IP"),

    #"Tipo cambiado1" =
        Table.TransformColumnTypes(
            #"Personalizada agregada",
            {
                {"ID", Int64.Type},{"ID Solicitud", type text},{"División", type text},
                {"Unidad o Escuela", type text},{"Carreras de destino", type text},
                {"Nombre solicitud", type text},{"Descripción de la solicitud", type text},
                {"Empresa", type text},{"Subcartera", type text},{"Detalle Subcartera", type text},
                {"Nueva Categoria", type text},{"Tipo de ítem", type text},
                {"Item", type text},{"Cantidad Aprobada", Int64.Type},{"OCO", Int64.Type},
                {"CECO", Int64.Type},{"Cuenta", Int64.Type},{"Monto Resolución", type number},
                {"Ejecutor", type text},{"Trimestre", type text},{"1. Enero", type number},
                {"2. Febrero", type number},{"3. Marzo", type number},
                {"4. Abril", type number},{"5. Mayo", type number},{"6. Junio", type number},
                {"7. Julio", type number},{"8. Agosto", type number},{"9. Septiembre", type number},
                {"10. Octubre", type number},{"11. Noviembre", type number},{"12. Diciembre", type number},
                {"Plan 2026 OCO", type number},{"Reducción", Int64.Type},{"Incremento", Int64.Type},
                {"Historial de cambios", Int64.Type},{"Post Resolución", type number}
            }
        ),

    //==============================
    // MARCA ORIGEN IP
    //==============================
    #"IP con Origen" =
        Table.AddColumn(#"Tipo cambiado1","Matriz_origen", each "IP", type text),

    //==============================
    // ORIGEN FD
    //==============================
    #"FD con Origen" =
        Table.AddColumn(#"CapexRegular26 FD","Matriz_origen", each "FD", type text),
    #"Columnas con nombre cambiado1" = Table.RenameColumns(#"FD con Origen",{{"Justificación de la Solicitud", "Nueva Categoria"}}),

    //==============================
    // UNION IP + FD
    //==============================
    #"IP + FD" =
        Table.Combine({#"IP con Origen",#"Columnas con nombre cambiado1"}),

    //==============================
    // 🔥 AJUSTE OCO
    //==============================
    #"OCO ajustado" =
        Table.AddColumn(
            #"IP + FD",
            "OCO_tmp",
            each if [ID] < 0 then [ID] else [OCO],
            Int64.Type
        ),

    #"Eliminar OCO original" =
        Table.RemoveColumns(#"OCO ajustado", {"OCO"}),

    #"Renombrar OCO" =
        Table.RenameColumns(#"Eliminar OCO original", {{"OCO_tmp", "OCO"}}),

    //==============================
    // LIMPIEZA GLOBAL
    //==============================
    #"Trimestre nulo corregido" =
        Table.ReplaceValue(#"Renombrar OCO", null, "NO T1", Replacer.ReplaceValue, {"Trimestre"}),

    #"Subcartera normalizada" =
        Table.ReplaceValue(#"Trimestre nulo corregido","Operacional","OPERACIONAL",Replacer.ReplaceText,{"Subcartera"}),

    #"Subcartera normalizada2" =
        Table.ReplaceValue(#"Subcartera normalizada","Corporativo","CORPORATIVO",Replacer.ReplaceText,{"Subcartera"}),

    #"Subcartera normalizada3" =
        Table.ReplaceValue(#"Subcartera normalizada2","Disciplinar","DISCIPLINAR",Replacer.ReplaceText,{"Subcartera"}),

    #"Unidad corregida1" =
        Table.ReplaceValue(#"Subcartera normalizada3","Escuela Diseño","Escuela de Diseño",Replacer.ReplaceText,{"Unidad o Escuela"}),

    #"Unidad corregida2" =
        Table.ReplaceValue(#"Unidad corregida1","Escuela de Ingeniería, Medio Ambiente y Recursos Naturales","Escuela de Ingeniería, Recursos Naturales y Medio Ambiente",Replacer.ReplaceText,{"Unidad o Escuela"}),

    #"Meses sin nulos" =
        Table.ReplaceValue(
            #"Unidad corregida2",
            null,
            0,
            Replacer.ReplaceValue,
            {
                "1. Enero","2. Febrero","3. Marzo","4. Abril",
                "5. Mayo","6. Junio","7. Julio","8. Agosto",
                "9. Septiembre","10. Octubre",
                "11. Noviembre","12. Diciembre"
            }
        ),

    #"Valor reemplazado" =
        Table.ReplaceValue(#"Meses sin nulos","GGOO","GRANDES OBRAS",Replacer.ReplaceText,{"Cartera"}),

    #"Columnas con nombre cambiado" =
        Table.RenameColumns(#"Valor reemplazado",{{"2. Febrero", "2. Febrero"}})

in
    #"Columnas con nombre cambiado"

// ── CapexRegular26 IP Especiales ──
CapexRegular26 IP Especiales = // Copia de la consulta "CapexRegular26 IP Especiales" del Cuadro de Mando 2026 (pbix del 19-11-2026).
// Si cambia en el Cuadro de Mando, se copia de nuevo aquí.
let
    //==============================
    // ORIGEN ARCHIVO
    //==============================
    Origen =
        Excel.Workbook(
            Web.Contents(
                "https://duoccl0.sharepoint.com/sites/SDPSub-direccindeProyectos/Documentos%20compartidos/CAPEX%202026/5-%20Matriz de Inversiones/Matriz%20IP%20CAPEX%20Regular%202026.xlsx"
            ),
            null,
            true
        ),

    //==============================
    // HOJA ESP
    //==============================
    HojaESP =
        Origen{[Item="Matriz 2026 ESP IP", Kind="Sheet"]}[Data],

    // Quitar basura superior
    #"Filas superiores quitadas" =
        Table.Skip(HojaESP, 4),

    // Promover encabezados reales
    #"Encabezados promovidos" =
        Table.PromoteHeaders(
            #"Filas superiores quitadas",
            [PromoteAllScalars = true]
        ),

    // Eliminar columna innecesaria (ajuste si cambia)
    #"Columnas quitadas" =
        Table.RemoveColumns(
            #"Encabezados promovidos",
            {"Column23"}
        ),
    #"Encabezados promovidos1" = Table.PromoteHeaders(#"Columnas quitadas", [PromoteAllScalars=true]),

    // Filtrar filas válidas
    #"Filas filtradas" =
        Table.SelectRows(
            #"Encabezados promovidos1",
            each [Nombre solicitud] <> null and [Nombre solicitud] <> ""
        ),

    // Renombrar columnas de fecha a formato mensual estándar
    #"Columnas renombradas" =
        Table.RenameColumns(
            #"Filas filtradas",
            {
                {"01-01-2026", "01. Enero"},
                {"01-02-2026", "02. Febrero"},
                {"01-03-2026", "03. Marzo"},
                {"01-04-2026", "04. Abril"},
                {"01-05-2026", "05. Mayo"},
                {"01-06-2026", "06. Junio"},
                {"01-07-2026", "07. Julio"},
                {"01-08-2026", "08. Agosto"},
                {"01-09-2026", "09. Septiembre"},
                {"01-10-2026", "10. Octubre"},
                {"01-11-2026", "11. Noviembre"},
                {"01-12-2026", "12. Diciembre"}
            },
            MissingField.Ignore
        ),
    #"Tipo cambiado" = Table.TransformColumnTypes(#"Columnas renombradas",{
    {"ID Solicitud", type text},   // 🔥 ESTA ES LA CLAVE
    {"OCO", Int64.Type},           // recomendable también
    {"12. Diciembre", Int64.Type},
    {"11. Noviembre", Int64.Type},
    {"10. Octubre", Int64.Type},
    {"9. Septiembre", Int64.Type},
    {"8. Agosto", Int64.Type},
    {"7. Julio", Int64.Type},
    {"6. Junio", Int64.Type},
    {"5. Mayo", Int64.Type},
    {"4. Abril", Int64.Type},
    {"3. Marzo", Int64.Type},
    {"2. Febrero", Int64.Type},
    {"1. Enero", Int64.Type},
    {"Post Resolución", Int64.Type}
}),
    #"Valor reemplazado" = Table.ReplaceValue(#"Tipo cambiado","Valparaíso - Quillota","Valparaíso",Replacer.ReplaceText,{"División"}),
    #"Filas filtradas1" = Table.SelectRows(#"Valor reemplazado", each ([detalle Subcartera] <> "CAPE 2024 A&N (REG)"))
in
    #"Filas filtradas1"

// ── CapexRegular26 IP +esp y FD ──
CapexRegular26 IP +esp y FD = // Copia de la consulta "CapexRegular26 IP +esp y FD" del Cuadro de Mando 2026 (pbix del 19-11-2026).
// Si cambia en el Cuadro de Mando, se copia de nuevo aquí.
let
    Origen = Table.Combine({#"CapexRegular26 IP y FD", #"CapexRegular26 IP Especiales"}),
    #"Valor reemplazado" = Table.ReplaceValue(Origen,null,0,Replacer.ReplaceValue,{"1. Enero", "2. Febrero", "3. Marzo", "4. Abril", "5. Mayo", "6. Junio", "7. Julio", "8. Agosto", "9. Septiembre", "10. Octubre", "11. Noviembre", "12. Diciembre"}),
    #"Tipo cambiado" = Table.TransformColumnTypes(#"Valor reemplazado",{{"12. Diciembre", Int64.Type}, {"11. Noviembre", Int64.Type}, {"10. Octubre", Int64.Type}, {"9. Septiembre", Int64.Type}, {"8. Agosto", Int64.Type}, {"7. Julio", Int64.Type}, {"6. Junio", Int64.Type}, {"5. Mayo", Int64.Type}, {"4. Abril", Int64.Type}, {"3. Marzo", Int64.Type}, {"2. Febrero", Int64.Type}, {"1. Enero", Int64.Type}, {"Post Resolución", Int64.Type}, {"OCO", Int64.Type}}),
    #"Valor reemplazado1" = Table.ReplaceValue(#"Tipo cambiado","GRANDES OBRAS","GRANDES OBRAS*",Replacer.ReplaceText,{"Cartera"}),
    #"Columnas con nombre cambiado" = Table.RenameColumns(#"Valor reemplazado1",{{"Monto Resolución", "Resolución"}}),
    #"Tipo cambiado1" = Table.TransformColumnTypes(#"Columnas con nombre cambiado",{{"Resolución", Int64.Type}})
in
    #"Tipo cambiado1"

// ── Ejecución 2026 ──
Ejecución 2026 = // Copia de la consulta "Ejecución 2026" del Cuadro de Mando 2026 (pbix del 19-11-2026).
// Si cambia en el Cuadro de Mando, se copia de nuevo aquí.
let
    Origen = Csv.Document(Web.Contents("https://duoccl0.sharepoint.com/sites/SDPSub-direccindeProyectos/Documentos%20compartidos/Otros/Automatizaci%C3%B3n%20BI/Archivo%20base%20ERP%20Capex%202026/capex.txt"),[Delimiter="	", Columns=19, Encoding=1252, QuoteStyle=QuoteStyle.None]),
    #"Filas superiores quitadas" = Table.Skip(Origen,24),
    #"Encabezados promovidos" = Table.PromoteHeaders(#"Filas superiores quitadas", [PromoteAllScalars=true]),
    #"Tipo cambiado" = Table.TransformColumnTypes(#"Encabezados promovidos",{{"", type text}, {"Órdenes", type text}, {"_1", type text}, {"_2", type text}, {"_3", type text}, {"_4", type text}, {"    Presup.", Int64.Type}, {"_5", type text}, {"_6", type text}, {"_7", type text}, {"     Real", Int64.Type}, {"_8", type text}, {"_9", type text}, {"  Compromet.", Int64.Type}, {"   Asignado", Int64.Type}, {"  Disponible", Int64.Type}, {"_10", type text}, {"_11", type text}, {"_12", type text}}),
    #"Filas superiores quitadas1" = Table.Skip(#"Tipo cambiado",1),
    #"Columnas quitadas" = Table.RemoveColumns(#"Filas superiores quitadas1",{"_1", "_2", "_3", "_4", "", "_5", "_6", "_7", "_8", "_9", "_10", "_11", "_12"}),
    #"Dividir columna por posición" = Table.SplitColumn(#"Columnas quitadas", "Órdenes", Splitter.SplitTextByPositions({0, 11}, false), {"Órdenes.1", "Órdenes.2"}),
    #"Tipo cambiado1" = Table.TransformColumnTypes(#"Dividir columna por posición",{{"Órdenes.1", Int64.Type}, {"Órdenes.2", type text}}),
    #"Tipo cambiado2" = Table.TransformColumnTypes(#"Tipo cambiado1",{{"Órdenes.1", type text}}),
    #"Filas inferiores quitadas" = Table.RemoveLastN(#"Tipo cambiado2",1),
    #"Columnas con nombre cambiado" = Table.RenameColumns(#"Filas inferiores quitadas",{{"   Asignado", "Asignado"}}),
    #"Columna duplicada" = Table.DuplicateColumn(#"Columnas con nombre cambiado", "Órdenes.1", "Órdenes.1 - Copia"),
    #"Columnas con nombre cambiado1" = Table.RenameColumns(#"Columna duplicada",{{"Órdenes.1 - Copia", "OCO NUMERO"}}),
    #"Tipo cambiado3" = Table.TransformColumnTypes(#"Columnas con nombre cambiado1",{{"OCO NUMERO", Int64.Type}, {"Órdenes.1", Int64.Type}}),
    #"Personalizada agregada" = Table.AddColumn(#"Tipo cambiado3", "año", each "2026"),
    #"Personalizada agregada1" = Table.AddColumn(#"Personalizada agregada", "año.1", each "2026"),
    #"Columnas quitadas1" = Table.RemoveColumns(#"Personalizada agregada1",{"año.1"}),
    #"Columnas con nombre cambiado2" = Table.RenameColumns(#"Columnas quitadas1",{{"     Real", "Real"}})
in
    #"Columnas con nombre cambiado2"

// ── CAPE & APCA CONSOLIDADO ──
CAPE & APCA CONSOLIDADO = // Copia de la consulta "CAPE & APCA CONSOLIDADO" del Cuadro de Mando 2026 (pbix del 19-11-2026).
// Si cambia en el Cuadro de Mando, se copia de nuevo aquí.
// Diferencia con el original: se quitan los pasos "Merge Ejecucion" y "Estado Proyecto"
// (el BI CAPEX no usa el estado de proyecto y era la parte lenta).
let
    Origen = Excel.Workbook(
        Web.Contents("https://duoccl0.sharepoint.com/sites/SDPSub-direccindeProyectos/Documentos%20compartidos/CAPE/BBDD.xlsx"),
        null,
        true
    ),

    MapeoEscuelas = [
        #"Escuela de Ingeniería, Recursos Naturales y Medio Ambiente" = "Escuela de Ingeniería, Medio Ambiente y Recursos Naturales",
        #"Escuela de Turismo y Hotelería"                             = "Escuela de Turismo y Hospitalidad",
        #"Escuela de Turismo y Hospitalidad y Hospitalidad"           = "Escuela de Turismo y Hospitalidad"
    ],
    Limpiar = (t) => if t = null then null
                     else Text.Trim(Text.Clean(Text.Replace(Text.From(t), "#(lf)", " "))),

    // ==== Importar, Limpiar y Combinar Tablas ====
    Procesar = (NombreHoja as text, Año as text) as table =>
    let
        Hoja = Origen{[Item = NombreHoja, Kind = "Sheet"]}[Data],
        #"Encabezados promovidos" = Table.PromoteHeaders(Hoja, [PromoteAllScalars = true]),
        // quita columnas vacías tipo Column25 / Column26
        #"Sin columnas vacías" = Table.SelectColumns(#"Encabezados promovidos",
            List.Select(Table.ColumnNames(#"Encabezados promovidos"), each not Text.StartsWith(_, "Column"))),
        // limpia espacios y saltos de línea en columnas de texto
        ColsTexto = {"ID solicitud", "División", "Unidad o Escuela", "Carreras de destino", "Nombre solicitud",
                     "Descripción de la solicitud", "Tipo Matriz origen", "Tipo de ítem", "Item",
                     "Tipo de inversión", "Ejecutor", "Para Cuadro de Mando",
                     "Para Cuadro de Mando 2025", "Para Cuadro de Mando 2026"},
        #"Texto limpio" = Table.TransformColumns(#"Sin columnas vacías",
            List.Transform(ColsTexto, each {_, Limpiar, type nullable text}), null, MissingField.Ignore),
        #"Escuelas normalizadas" = Table.TransformColumns(#"Texto limpio", {
            {"Unidad o Escuela", each if _ = null then null else Record.FieldOrDefault(MapeoEscuelas, _, _), type text}}),
        #"Tipo cambiado" = Table.TransformColumnTypes(#"Escuelas normalizadas", {
            {"ID", Int64.Type}, {"Cantidad Aprobada", Int64.Type},
            {"OCO", Int64.Type}, {"CECO", Int64.Type}, {"Cuenta", Int64.Type},
            {"Monto Resolución 2024", Int64.Type}, {"Monto Resolución 2025", Int64.Type},
            {"Monto Resolución 2026", Int64.Type}, {"Presupuesto Control", Int64.Type},
            {"Año Origen OCO", type text}
        }),
        #"Columnas quitadas" = Table.RemoveColumns(#"Tipo cambiado", {"Monto Resolución 2024", "Monto Resolución 2025"}),
        // ✅ ya no se filtra: se marca la fuente de financiamiento
        #"Financiamiento" = Table.AddColumn(#"Columnas quitadas", "Financiamiento",
            each if [Para Cuadro de Mando 2026] = null then "REG" else [Para Cuadro de Mando 2026], type text),
        #"Renombrar Columnas" = Table.RenameColumns(#"Financiamiento", {
            {"Año Origen OCO", "Origen CAPE"}, {"Monto Resolución 2026", "Resolución"},
            {"Presupuesto Control", "Post Resolución"} }),
        #"Año" = Table.AddColumn(#"Renombrar Columnas", "Año", each Año, type text)
    in
        #"Año",

    CAPE2024 = Procesar("CAPE 2024", "2024"),
    CAPE2025 = Procesar("CAPE 2025", "2025"),
    CAPE2026 = Procesar("CAPE 2026", "2026"),
    APCA2026 = Table.RenameColumns(
                   Table.RemoveColumns(Procesar("APERTURA 2026", "2026"), {"Año"}),
                   {{"Origen CAPE", "Año"}}),

    #"Combinar Tablas" = Table.Combine({CAPE2024, CAPE2025, CAPE2026, APCA2026}),
    #"Filas filtradas" = Table.SelectRows(#"Combinar Tablas", each [ID] <> null),

    // === Cartera (APCA primero, para que no dependa del tipo de Año) ===
    #"Columna Cartera" = Table.AddColumn(#"Filas filtradas", "Cartera",
        each if [Tipo Matriz origen] = "APCA" then "CAPE 2026 y APCA"
             else if [Año] = "2024" or [Año] = "2025" then "CAPE 2024-2025"
             else if [Año] = "2026" then "CAPE 2026 y APCA"
             else null,
        type text),
    #"Columnas con nombre cambiado" = Table.RenameColumns(#"Columna Cartera", {{"ID solicitud", "ID Solicitud"}}),
    #"Personalizada agregada" = Table.AddColumn(#"Columnas con nombre cambiado", "Trimestre", each "T1", type text),
    #"Tipo cambiado1" = Table.TransformColumnTypes(#"Personalizada agregada", {{"Año", Int64.Type}})
in
    #"Tipo cambiado1"

// ═══ Particiones M del resto de las tablas ═══

// ── Cifras_Presentacion ──
// ═══════════════════════════════════════════════════════════════════════════════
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
    Orden

// ── Dim_Sociedad ──
// Entidades del selector. Sociedad = código de la matriz.
#table(
    type table [Sociedad = text, Entidad = text, Orden_Entidad = Int64.Type],
    {
        {"IP",    "Instituto Profesional",   1},
        {"FD",    "Fundación Duoc UC",       2},
        {"Liceo", "Liceo Politécnico Andes", 3}
    }
)

// ── Ejecucion_SAP_2026 ──
// Reporte SAP 2026 (capex.txt) por OCO, tal como lo lee el Cuadro de Mando.
// Se carga para la página de control (ejecución SAP que no está en las matrices).
let
    Origen = #"Ejecución 2026",
    Sel = Table.SelectColumns(Origen, {"Órdenes.1", "Órdenes.2", "Real", "Asignado"}),
    Ren = Table.RenameColumns(Sel, {{"Órdenes.1", "OCO"}, {"Órdenes.2", "Descripcion_OCO"}, {"Real", "Real"}, {"Asignado", "Asignado"}}),
    Tipos = Table.TransformColumnTypes(Ren, {{"OCO", Int64.Type}, {"Descripcion_OCO", type text}, {"Real", type number}, {"Asignado", type number}}),
    // v2_9: OCO que en la matriz CM 2026 están en líneas IP «NO T1» (ejecución anticipada del Presupuesto 2027)
    Up = (v) => Text.Upper(Text.Trim(if v = null then "" else Text.From(v))),
    NoT1 = List.Buffer(List.Distinct(List.RemoveNulls(List.Transform(Table.SelectRows(Table.RemoveRowsWithErrors(#"CapexRegular26 IP +esp y FD", {"OCO", "Empresa", "Trimestre"}),
               each (try (Up([Empresa]) = "IP" and Up([Trimestre]) = "NO T1") otherwise false) = true)[OCO], each try Int64.From(_) otherwise null)))),
    Marca = Table.AddColumn(Tipos, "En_IP_NO_T1", each (try List.Contains(NoT1, [OCO]) otherwise false) = true, type logical)
in
    Marca

// ── Fecha_SAP ──
// Fecha del reporte SAP 2026 (capex.txt): misma lectura que "fecha SAP" del Cuadro de Mando.
let
    Origen = Csv.Document(Web.Contents("https://duoccl0.sharepoint.com/sites/SDPSub-direccindeProyectos/Documentos%20compartidos/Otros/Automatizaci%C3%B3n%20BI/Archivo%20base%20ERP%20Capex%202026/capex.txt"), [Delimiter = "	", Columns = 19, Encoding = 1252, QuoteStyle = QuoteStyle.None]),
    Fila   = Table.FirstN(Table.Skip(Table.SelectColumns(Origen, {"Column4"}), 5), 1),
    Texto  = Text.Trim(Text.From(Fila{0}[Column4] ?? "")),
    Fecha  = try Date.FromText(Text.Replace(Texto, ".", "-"), [Format = "dd-MM-yyyy"]) otherwise null,
    Tabla  = #table(type table [Fecha_SAP = nullable date, Fecha_SAP_Texto = text], {{Fecha, Texto}})
in
    Tabla

// ── Orden_Agrupacion ──
// Orden de las agrupaciones (carteras) como en la matriz. Una nueva queda al final (99).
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
)

// ── Orden_Subagrupacion ──
// Orden de las subagrupaciones (subcarteras). Es uno solo para todas las entidades,
// porque Directo e Infraestructura (normalización) se repiten en IP, FD y Liceo.
let
    Lista = {"SIS", "ERP", "Renovación tecnológica segmentada", "PC CAPE (A&N 2024 y Diseño 2026)",
             "CAPE 2024", "CAPE 2025", "CAPE 2026", "APCA 2026", "CAPE 2027", "APCA 2027",
             "Reposición Equipamiento Escuela", "Continuidad", "Directo", "Centralizado",
             "Infraestructura (normalización)", "Campus Virtual", "Inversión Corporativo",
             "Renovación de switches", "Cartera FD 2026"}
in
    #table(type table [Subagrupacion = text, Orden_Subagrupacion = Int64.Type],
           List.Transform(List.Positions(Lista), (i) => {Lista{i}, i + 1}))

// ── _Medidas ──
let
    Origen = Table.FromRows(Json.Document(Binary.Decompress(Binary.FromText("i44FAA==", BinaryEncoding.Base64), Compression.Deflate)), let _t = ((type nullable text) meta [Serialized.Text = true]) in type table [_Medidas = _t]),
    #"Tipo cambiado" = Table.TransformColumnTypes(Origen,{{"_Medidas", type text}}),
    #"Columnas quitadas" = Table.RemoveColumns(#"Tipo cambiado",{"_Medidas"})
in
    #"Columnas quitadas"
