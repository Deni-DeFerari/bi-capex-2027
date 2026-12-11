// Copia de lectura. La fuente de verdad es la carpeta 'BI OPEX 2027.SemanticModel':
// si se edita algo, se edita allá (archivo por archivo) o en Power BI Desktop.

// ═══════════════════════════════════════════════════════════════════════════════
//  CONSULTA · Presupuesto_OPEX
//
//  Presupuesto operacional del Instituto Profesional, hoja "BBDD VF" del libro
//  "BBDD Directorio - Consejo 2027 Presupuesto IP v.X.xlsx", más las dos
//  provisiones centrales que el directorio aprueba y que no están en el libro.
//
//  QUÉ RESPONDE: qué se le aprobó a cada unidad, en qué cuenta, bajo qué
//  escenario. Es la base de la que salieron las láminas del directorio.
//
//  GRANO: una fila por fila del origen. Fila_Origen es el número de fila de
//  Excel y es la ÚNICA clave: en 2027 hay 38 líneas idénticas en todas las
//  columnas, Entrega incluida, que solo se distinguen por su fila.
//
//  CUADRATURA CONTRA EL DIRECTORIO: 59 de 60 láminas del IP cuadran a ±1 MM$.
//    · Las 8 celdas #REF! de RECTORIA (CeCo 1, Costo Planta 2027) toman el monto
//      que guarda la tabla dinámica TD VR (caché del 11-11-2026), que es el que
//      se presentó: 250.811.599. Quedan marcadas con Es_Corregido = true.
//    · Beca Materiales y Plan Estratégico no están en ninguna hoja del libro:
//      se consolidan fuera. Entran por la tabla ProvisionesCentrales de abajo,
//      como filas propias con Es_Provision = true y su propia "unidad"
//      (PROVISIONES CENTRALES). Así ningún filtro de unidad las arrastra.
//
//  ENTIDADES: el Instituto Profesional sale del libro. Liceo Politécnico Andes,
//  Fundación Duoc UC y P&S salen de las cifras de su presentación ("Presupuesto
//  2027 Fundación y Liceo VF"): el libro no trae su base (la hoja "liceo y PS"
//  está incompleta). Se marcan con Es_Presentado = true.
// ═══════════════════════════════════════════════════════════════════════════════
let
    //═══ 1 · ORIGEN ════════════════════════════════════════════════════════════
    SitioSharePoint = "https://duoccl0-my.sharepoint.com/personal/dsantisd_duoc_cl",
    RutaOPEX        = "Documents/Escritorio/Apoyo compras/01. BI OPEX CAPEX/BI OPEX/03. Fuentes",

    // Se toma el archivo MÁS RECIENTE que coincida. La v.6 reemplaza a la v.5
    // sin tocar la consulta: se deja el archivo en la carpeta y entra solo.
    PatronOPEX      = "Presupuesto_IP",
    HojaDatos       = "BBDD VF",

    // Los cuatro escenarios del directorio, en el orden de las columnas del deck.
    Escenarios = {
        {"2025", "Cierre",      "Ejecución 2025",         1},
        {"2026", "Presupuesto", "Presupuesto 2026",       2},
        {"2026", "Forecast",    "Estimación cierre 2026", 3},
        {"2027", "Presupuesto", "Presupuesto 2027",       4}
    },

    //═══ 2 · PROVISIONES CENTRALES · SE MANTIENEN A MANO ═══════════════════════
    // Las dos partidas que el directorio aprueba y que NO están en el libro.
    // Montos en MM$, de la lámina 6 del deck "Primera discusión".
    // Cuando llegue una versión nueva del presupuesto hay que actualizar estos
    // ocho números; la página de cuadratura avisa si quedaron viejos.
    ProvisionesCentrales = #table(
        type table [Escenario = text, Concepto = text, Monto_MM = number],
        {
            {"Ejecución 2025",         "Beca Materiales",  3438},
            {"Ejecución 2025",         "Plan Estratégico", 4763},
            {"Presupuesto 2026",       "Beca Materiales",  1096},
            {"Presupuesto 2026",       "Plan Estratégico", 5621},
            {"Estimación cierre 2026", "Beca Materiales",  1096},
            {"Estimación cierre 2026", "Plan Estratégico", 2735},
            {"Presupuesto 2027",       "Beca Materiales",  4500},
            {"Presupuesto 2027",       "Plan Estratégico", 6000}
        }
    ),

    //═══ 2b · CORRECCIÓN DE ORIGEN · LAS 8 CELDAS #REF! DE RECTORÍA ═══════════
    // En el libro, estas 8 celdas perdieron la referencia. La tabla dinámica
    // TD VR guardó su valor al actualizarse (caché del 11-11-2026): es el que
    // se presentó al directorio. Se aplica SOLO si la celda sigue con error;
    // cuando el origen se corrija, el libro manda y esta tabla deja de actuar.
    CorreccionesTD = #table(
        type table [Fila_Origen = Int64.Type, Grupo_Cuenta = text, Suma_Monto = number, Monto_IPC = number],
        {
            {29097, "01 - Sueldos",                     219065432.2795716,  228923376.7321523},
            {29579, "03 - Bono",                          1303968.0,          1362646.56},
            {29977, "04 - Aguinaldos",                    9424610.455,        9848717.925475},
            {30369, "05 - Asignaciones",                  1651104.0,          1725403.68},
            {30817, "07 - Aporte de Empresas",            3656544.468678587,  3821088.9697691235},
            {31212, "08 - Aporte Seguro Cesantía",        1917798.6826668372, 2004099.6233868448},
            {31786, "17 - Beneficios Complementarios",     688715.2300000001,   719707.41535},
            {32185, "19 - Beneficio Almuerzo Personal",   2302926.3384,       2406558.0236279997}
        }
    ),
    DicCorr = Record.FromList(Table.ToRecords(CorreccionesTD),
                              List.Transform(CorreccionesTD[Fila_Origen], Text.From)),

    //═══ 2c · LICEO, FUNDACIÓN Y P&S · CIFRAS DE SU PRESENTACIÓN ═══════════════
    // MM$, en positivo (el signo lo pone la agrupación). Liceo: láminas 4 a 7,
    // por cuenta. Fundación (lámina 12) y P&S (lámina 14): por agrupación, sin
    // Ejecución 2025 porque la presentación no la trae.
    Presentado = let
        L = "Liceo Politécnico Andes", FD = "Fundación Duoc UC", PS = "P&S",
        E4 = {"Ejecución 2025", "Presupuesto 2026", "Estimación cierre 2026", "Presupuesto 2027"},
        E3 = {"Presupuesto 2026", "Estimación cierre 2026", "Presupuesto 2027"},
        T = "(Total de la agrupación)",
        // Las cuentas de las láminas 4 a 7 no suman exacto los totales de la
        // lámina 3 por el redondeo de la presentación: esa diferencia queda como
        // una línea visible por agrupación, para que ambos niveles cuadren.
        fil = (ent, esc, agr, cta, vals) => List.Transform(List.Positions(esc),
                  (i) => {ent, esc{i}, agr, cta, vals{i}}),
        filas = List.Combine({
            fil(L, E4, "1-Ingresos", "03 - Subvenciones Estatales", {3243, 3448, 3448, 3525}),
            fil(L, E4, "2-Costo Docente", "01 - Sueldos", {791, 834, 834, 860}),
            fil(L, E4, "2-Costo Docente", "02 - Bono", {515, 567, 567, 646}),
            fil(L, E4, "2-Costo Docente", "03 - Asignación", {9, 0, 7, 11}),
            fil(L, E4, "2-Costo Docente", "04 - Aguinaldos", {15, 21, 21, 24}),
            fil(L, E4, "2-Costo Docente", "10 - Aporte de Empresas", {59, 89, 89, 119}),
            fil(L, E4, "2-Costo Docente", "11 - Aporte Seguro Cesantía", {30, 31, 31, 32}),
            fil(L, E4, "2-Costo Docente", "12 - Sala Cuna", {12, 0, 8, 15}),
            fil(L, E4, "2-Costo Docente", "13 - Finiquitos", {29, 38, 11, 24}),
            fil(L, E4, "2-Costo Docente", "17 - Beneficios Complementarios", {12, 11, 11, 8}),
            fil(L, E4, "2-Costo Docente", "18 - Beneficio Almuerzo Docente", {53, 53, 53, 56}),
            fil(L, E4, "3-Costo Planta", "01 - Sueldos", {763, 686, 722, 689}),
            fil(L, E4, "3-Costo Planta", "02 - Horas Extras", {0, 1, 0, 1}),
            fil(L, E4, "3-Costo Planta", "03 - Bono", {135, 153, 132, 146}),
            fil(L, E4, "3-Costo Planta", "04 - Aguinaldos", {19, 5, 19, 5}),
            fil(L, E4, "3-Costo Planta", "05 - Asignaciones", {42, 42, 43, 42}),
            fil(L, E4, "3-Costo Planta", "06 - Finiquitos", {24, 53, 55, 35}),
            fil(L, E4, "3-Costo Planta", "07 - Aporte de Empresas", {46, 56, 57, 56}),
            fil(L, E4, "3-Costo Planta", "08 - Aporte Seguro Cesantía", {19, 15, 19, 15}),
            fil(L, E4, "3-Costo Planta", "09 - Uniformes", {20, 14, 20, 19}),
            fil(L, E4, "3-Costo Planta", "10 - Sala Cuna", {0, 4, 0, 5}),
            fil(L, E4, "3-Costo Planta", "11 - Costo Empresa Capacitación", {0, 0, 0, 1}),
            fil(L, E4, "3-Costo Planta", "12 - Honorarios", {1, 3, 2, 3}),
            fil(L, E4, "3-Costo Planta", "14 - Clima", {3, 4, 5, 4}),
            fil(L, E4, "3-Costo Planta", "17 - Beneficios Complementarios", {15, 17, 18, 11}),
            fil(L, E4, "3-Costo Planta", "19 - Beneficio Almuerzo Personal", {54, 64, 36, 60}),
            fil(L, E4, "4-Gastos Generales", "01 - Servicios Profesionales", {36, 35, 35, 37}),
            fil(L, E4, "4-Gastos Generales", "02 - Mantenciones", {87, 81, 81, 73}),
            fil(L, E4, "4-Gastos Generales", "03 - Gastos De Oficina", {2, 2, 2, 2}),
            fil(L, E4, "4-Gastos Generales", "04 - Gastos De Enseñanza", {255, 291, 291, 292}),
            fil(L, E4, "4-Gastos Generales", "05 - Seguros Generales", {20, 22, 22, 22}),
            fil(L, E4, "4-Gastos Generales", "06 - Arriendos", {12, 12, 12, 13}),
            fil(L, E4, "4-Gastos Generales", "07 - Gastos De Viaje", {0, 0, 0, 0}),
            fil(L, E4, "4-Gastos Generales", "08 - Consumos Básicos", {65, 74, 74, 78}),
            fil(L, E4, "4-Gastos Generales", "09 - Telecomunicaciones", {2, 2, 2, 2}),
            fil(L, E4, "4-Gastos Generales", "10 - Publicidad Y Promoción", {4, 4, 4, 4}),
            fil(L, E4, "4-Gastos Generales", "11 - Otros Gastos General", {34, 34, 34, 23}),
            fil(L, E4, "4-Gastos Generales", "12 - Reclutamiento y Selección", {0, 0, 0, 0}),
            fil(L, E4, "4-Gastos Generales", "20 - Servicio de Seguridad", {76, 87, 74, 99}),
            fil(L, E4, "2-Costo Docente", "(Redondeo de la lámina)", {0, 1, 0, 0}),
            fil(L, E4, "3-Costo Planta", "(Redondeo de la lámina)", {1, 0, 0, 0}),
            fil(L, E4, "4-Gastos Generales", "(Redondeo de la lámina)", {1, 1, 2, 0}),
            fil(FD, E3, "1-Ingresos", T, {25334, 23981, 25298}),
            fil(FD, E3, "3-Costo Planta", T, {372, 465, 0}),
            fil(FD, E3, "4-Gastos Generales", T, {180, 180, 320}),
            fil(PS, E3, "1-Ingresos", T, {1151, 391, 280}),
            fil(PS, E3, "2-Costos Operacionales", T, {282, 170, 116}),
            fil(PS, E3, "3-Costo Planta", T, {259, 252, 289}),
            fil(PS, E3, "4-Gastos Generales", T, {91, 95, 62})
        })
    in #table(type table [Entidad = text, Escenario = text, Agrupacion = text, Grupo_Cuenta = text, Monto_MM = number], filas),

    //═══ 2d · NOMBRES DE LA PRESENTACIÓN ═══════════════════════════════════════
    // Las láminas 20 a 40 se arman con NUEVA MACRO UNIDAD (y MACRO para las
    // escuelas); las 42 a 60, con Descrip. División. Estos son sus títulos.
    fnDic = (pares as list) as record => Record.FromList(List.Transform(pares, each _{1}), List.Transform(pares, each _{0})),
    NombreVR = fnDic({
        {"VRA", "Vicerrectoría Académica"}, {"VREG", "Vicerrectoría Económica y Gestión"},
        {"VDIE", "Vicerrectoría de Desarrollo Institucional y Estrategia"},
        {"VVCM", "Vicerrectoría de Vinculación con el Medio"},
        {"DGOEE", "Dirección General de Operaciones y Experiencia Estudiantil"},
        {"DGT", "Dirección General de Transformación"}, {"RECTORIA", "Rectoría"},
        {"CAPELLANIA GENERAL", "Capellanía General"}, {"COMUNICACIONES", "Comunicaciones"},
        {"CONTRALORIA", "Contraloría"}, {"JURIDICA", "Dirección Jurídica"},
        {"SECRETARIA GENERAL & CUMPLIMIENTO", "Secretaría General y Cumplimiento"},
        {"SEDE", "Sedes"}, {"DGEO", "Campus Virtual (FOL)"}, {"CONSEJEROS", "Consejeros"}
    }),
    NombreEscuela = fnDic({
        {"ESC_ADM_NEG", "Escuela de Administración y Negocios"}, {"ESC_COMUNIC", "Escuela de Comunicación"},
        {"ESC_CONSTRU", "Escuela de Construcción"}, {"ESC_DISEÑO", "Escuela de Diseño"},
        {"ESC_GASTR", "Escuela de Gastronomía"}, {"ESC_INF_TEL", "Escuela de Informática y Telecomunicaciones"},
        {"ESC_ING_RRNN", "Escuela de Ingeniería y Recursos Naturales"}, {"ESC_SALUD", "Escuela de Salud y Bienestar"},
        {"ESC_TUR_HOTE", "Escuela de Turismo y Hotelería"}
    }),
    NombreSede = fnDic({
        {"ALAMEDA", "Alameda"}, {"ANTONIO VARAS", "Antonio Varas"}, {"CAMPUS ARAUCO", "Campus Arauco"},
        {"CAMPUS NACIMIENTO", "Campus Nacimiento"}, {"CAMPUS VILLARRICA", "Campus Villarrica"},
        {"CONCEPCIÓN", "Concepción"}, {"MAIPÚ", "Maipú"}, {"MELIPILLA", "Melipilla"},
        {"PADRE ALONSO DE OVALLE", "Padre Alonso de Ovalle"}, {"PLAZA NORTE", "Plaza Norte"},
        {"PLAZA OESTE", "Plaza Oeste"}, {"PLAZA VESPUCIO", "Plaza Vespucio"}, {"PUENTE ALTO", "Puente Alto"},
        {"PUERTO MONTT", "Puerto Montt"}, {"SAN BERNARDO", "San Bernardo"},
        {"SAN CARLOS DE APOQUINDO", "San Carlos de Apoquindo"}, {"SAN JOAQUÍN", "San Joaquín"},
        {"VALPARAÍSO", "Valparaíso"}, {"VIÑA DEL MAR", "Viña del Mar"}
    }),
    NombreSegmento = fnDic({
        {"PRESENCIAL", "Presencial Sede"}, {"CASA CENTRAL", "Casa Central"},
        {"FOL", "Educación Online"}, {"EDUCACION CONTINUA", "Educación Continua"}
    }),
    SinNueva = "(Sin asignar en jerarquía nueva)",
    // Orden de la presentación, para que los segmentadores y las matrices no
    // salgan en orden alfabético.
    OrdenEntidad = fnDic({{"Instituto Profesional", 1}, {"Liceo Politécnico Andes", 2}, {"Fundación Duoc UC", 3}, {"P&S", 4}}),
    OrdenSegmento = fnDic({{"Arriendos", 1}, {"Presencial Sede", 2}, {"Casa Central", 3}, {"Educación Online", 4},
                           {"Educación Continua", 5}, {"Provisiones centrales", 6}, {"No aplica", 7}}),
    OrdenVR = fnDic({{"VRA", 1}, {"VREG", 2}, {"VDIE", 3}, {"VVCM", 4}, {"DGOEE", 5}, {"DGT", 6}, {"RECTORIA", 7},
                     {"CAPELLANIA GENERAL", 8}, {"COMUNICACIONES", 9}, {"CONTRALORIA", 10}, {"JURIDICA", 11},
                     {"SECRETARIA GENERAL & CUMPLIMIENTO", 12}, {"SEDE", 30},
                     {"DGEO", 32}, {"CONSEJEROS", 33}}),
    // Escuelas (láminas 32 a 40) y Educación Continua van como filas propias,
    // al mismo nivel que las vicerrectorías, igual que en la presentación.
    OrdenEscuela = fnDic({{"ESC_ADM_NEG", 13}, {"ESC_COMUNIC", 14}, {"ESC_CONSTRU", 15}, {"ESC_DISEÑO", 16},
                          {"ESC_GASTR", 17}, {"ESC_INF_TEL", 18}, {"ESC_ING_RRNN", 19}, {"ESC_SALUD", 20},
                          {"ESC_TUR_HOTE", 21}}),

    // Columnas con el lenguaje de la presentación, iguales para las tres
    // procedencias (libro, provisión central, lámina de Liceo y Fundación).
    fnPresentacion = (r as record) as record =>
        let
            libro = r[Es_Linea_Libro],
            nmu   = r[Nueva_Macro_Unidad],
            seg   = Record.FieldOrDefault(NombreSegmento, r[Segmento], r[Segmento]),
            sede  = Record.FieldOrDefault(NombreSede, Text.Upper(r[Division_Desc]), null),
            esEsc = libro and nmu = "VRA" and Text.StartsWith(r[Macro], "ESC_"),
            esEC  = libro and nmu = "VRA" and not esEsc and r[Segmento] = "EDUCACION CONTINUA",
            vr    =
                if not libro then (if r[Es_Provision] then "Provisiones centrales" else r[Entidad])
                else if esEsc then Record.FieldOrDefault(NombreEscuela, r[Macro], r[Macro])
                else if esEC then "Educación Continua"
                else Record.FieldOrDefault(NombreVR, nmu, nmu),
            unid  =
                if not libro then (if r[Es_Provision] then r[Grupo_Cuenta] else r[Entidad])
                else if nmu = "SEDE" then (sede ?? Text.Proper(r[Division_Desc]))
                else if r[Nueva_Unidad] = SinNueva then "Sin unidad asignada"
                else r[Nueva_Unidad],
            segP  = if not libro then (if r[Es_Provision] then "Provisiones centrales" else "No aplica")
                    else if not r[Es_Egreso] and r[Unidad] = "VREG_PS" then "Arriendos"
                    else seg
        in [
            Tipo_Partida            = if r[Es_Egreso] then "Egreso" else "Ingreso",
            Tipo_Costo              = if r[Tipo_CeCo] = "DIRECTO" then "Directo"
                                      else if r[Tipo_CeCo] = "DISTRIBUIDO" then "Distribuido" else "No aplica",
            Segmento_Presentacion   = segP,
            Vicerrectoria_Direccion = vr,
            Unidad_Presentacion     = unid,
            Sede                    = if libro and sede <> null then sede else "(No corresponde a una sede)",
            // Las láminas de sede excluyen el cargo distribuido de RFID de
            // bibliotecas (sub unidad DDA_SDAD_BIBLIO_RFID): sin él cuadran exacto.
            Incluido_Lamina_Sede    = r[Sub_Unidad] <> "DDA_SDAD_BIBLIO_RFID",
            Orden_Entidad           = Record.FieldOrDefault(OrdenEntidad, r[Entidad], 9),
            Orden_Segmento          = Record.FieldOrDefault(OrdenSegmento, segP, 9),
            Orden_VR                = if not libro then (if r[Es_Provision] then 50 else 60)
                                      else if esEsc then Record.FieldOrDefault(OrdenEscuela, r[Macro], 22)
                                      else if esEC then 31
                                      else Record.FieldOrDefault(OrdenVR, nmu, 40)
        ],

    //═══ 3 · FUNCIONES AUXILIARES ══════════════════════════════════════════════
    fnTextoId = (v as any) as nullable text =>
        if v = null then null
        else
            let
                t  = Text.Trim(Text.From(v)),
                t1 = if Text.EndsWith(t, ".0") then Text.Start(t, Text.Length(t) - 2) else t,
                d  = Text.Select(t1, {"0" .. "9"}),
                s  = Text.TrimStart(d, "0")
            in
                if d = "" then null else (if s = "" then "0" else s),

    fnNumero = (v as any) as nullable number =>
        if v = null then null
        else if Value.Is(v, type number) then v
        else
            let
                t   = Text.Trim(Text.From(v)),
                neg = Text.EndsWith(t, "-"),
                b   = if neg then "-" & Text.Start(t, Text.Length(t) - 1) else t,
                c   = Text.Remove(b, {" ", Character.FromNumber(160)})
            in
                if t = "" or t = "-" then null
                else
                    try Number.FromText(c, "es-CL")
                    otherwise try Number.FromText(c, "en-US")
                    otherwise try Number.From(c)
                    otherwise null,

    // Los errores de Excel llegan de dos formas: como TEXTO ("#N/D" escrito en
    // la celda, 295 filas de Sub Unidad) o como CELDA DE ERROR (los 8 #REF! de
    // Rectoría y 399 #N/A de NUEVA UNIDAD). Power Query entrega las segundas
    // como un error de M, no como texto: hay que atraparlas con try o rompen
    // cualquier paso que las toque. Campo() las convierte en su texto.
    ErroresExcel = {"#REF!", "#N/D", "#N/A", "#¡VALOR!", "#VALUE!", "#DIV/0!",
                    "#¡DIV/0!", "#NOMBRE?", "#NAME?", "#NULO!", "#NULL!", "#NUM!",
                    "#¡NUM!", "#¡REF!", "#ERROR"},

    fnTextoDeError = (e as record) as text =>
        let
            m   = Text.Upper(Text.From(e[Message]? ?? "") & " " & Text.From(e[Reason]? ?? "")),
            hit = List.First(List.Select(ErroresExcel, each Text.Contains(m, _)), null)
        in
            hit ?? "#ERROR",

    Campo = (f as record, n as text) as any =>
        if not Record.HasFields(f, n) then null
        else
            let r = try Record.Field(f, n)
            in if r[HasError] then fnTextoDeError(r[Error]) else r[Value],

    fnEsError = (v as any) as logical =>
        v <> null and Value.Is(v, type text) and List.Contains(ErroresExcel, Text.Upper(Text.Trim(v))),

    // Texto de dimensión: limpia, y convierte vacío o error en la etiqueta que
    // corresponda. Nunca devuelve null, para que los segmentadores no muestren
    // un elemento en blanco sin nombre.
    fnDim = (v as any, etiqueta as text) as text =>
        if v = null then etiqueta
        else if fnEsError(v) then etiqueta
        else
            let t = Text.Trim(Text.From(v))
            // "(en blanco)" es la etiqueta que deja Excel al copiar desde una
            // tabla dinámica: 805 filas de Macro Unidad la traen como texto.
            in if t = "" or Text.Lower(t) = "(en blanco)" then etiqueta else t,

    // "Forecast" y "FORECAST" conviven en 2026. Se unifican.
    fnVersion = (v as any) as text =>
        let t = Text.Proper(Text.Trim(Text.From(v ?? "")))
        in if t = "" then "(Sin versión)" else t,

    //═══ 4 · LOCALIZAR EL LIBRO ════════════════════════════════════════════════
    Segs = List.Select(List.Transform(Text.Split(RutaOPEX, "/"), Text.Trim), each _ <> ""),
    Raiz = SharePoint.Contents(SitioSharePoint, [ApiVersion = 15]),
    Carpeta = List.Accumulate(
        Segs, Raiz,
        (nivel, seg) =>
            let hit = Table.SelectRows(nivel, each Comparer.OrdinalIgnoreCase([Name], seg) = 0) in
            if Table.RowCount(hit) = 0 then
                error Error.Record(
                    "Carpeta no encontrada",
                    "No existe '" & seg & "' en la ruta configurada (RutaOPEX).",
                    "Disponibles en este nivel: " & Text.Combine(
                        List.Transform(List.FirstN(nivel[Name], 30), Text.From), "  |  ")
                )
            else hit{0}[Content]
    ),

    Candidatos = Table.SelectRows(Carpeta, each
        Text.Contains(Text.Upper([Name]), Text.Upper(PatronOPEX))
        and (Text.EndsWith(Text.Lower([Name]), ".xlsx") or Text.EndsWith(Text.Lower([Name]), ".xlsb"))
        and not Text.StartsWith([Name], "~$")),

    Elegido = if Table.RowCount(Candidatos) = 0 then
            error Error.Record(
                "No se encontró el libro del presupuesto",
                "Ningún .xlsx de la carpeta contiene '" & PatronOPEX & "'.",
                "Hay aquí: " & Text.Combine(
                    List.Transform(List.FirstN(Carpeta[Name], 30), Text.From), "  |  ")
            )
        else Table.Sort(Candidatos, {{"Date modified", Order.Descending}}){0},

    //═══ 5 · LEER LA HOJA ══════════════════════════════════════════════════════
    Libro = Excel.Workbook(Elegido[Content], false, true),

    Hoja = let h = Table.SelectRows(Libro, each
                       [Kind] = "Sheet"
                       and Comparer.OrdinalIgnoreCase([Name], HojaDatos) = 0)
           in if Table.RowCount(h) = 0 then
                   error Error.Record(
                       "No está la hoja de datos",
                       "El libro '" & Elegido[Name] & "' no tiene una hoja '" & HojaDatos & "'.",
                       "Hojas del libro: " & Text.Combine(
                           List.Transform(Table.SelectRows(Libro, each [Kind] = "Sheet")[Name], Text.From), "  |  ")
                   )
              else h{0}[Data],

    // Número de fila de Excel ANTES de promover encabezados: la fila 1 es el
    // encabezado, así que la primera fila de datos es la 2.
    ConFila = Table.AddIndexColumn(Hoja, "Fila_Origen", 1, 1, Int64.Type),
    Promovida = Table.PromoteHeaders(ConFila, [PromoteAllScalars = true]),

    // ⚠️ El origen trae encabezados con un espacio al final ("Agrupación 2 ",
    //    "MONTO + IPC ", "Version 2 ", "GRUPO DE CUENTA 2 ", "MACRO OK "). Sin
    //    este paso la guardia de columnas detiene el refresh y tres columnas
    //    opcionales se pierden sin aviso.
    Encabezados0 = Table.TransformColumnNames(Promovida, Text.Trim),
    // PromoteHeaders renombra la columna del índice con el valor de la fila 1
    // de esa columna (el número 1). Se le devuelve su nombre por posición.
    Encabezados = Table.RenameColumns(Encabezados0,
        {{List.Last(Table.ColumnNames(Encabezados0)), "Fila_Origen"}}),

    //═══ 6 · GUARDIA DE COLUMNAS ═══════════════════════════════════════════════
    // Se mapea POR NOMBRE: si alguien renombra una columna el refresh se detiene
    // en vez de cargar nulos silenciosos. "FACTOR IPC AJUSSTE" va con la errata
    // del origen, a propósito.
    Requeridas = {
        "Año", "Version", "Agrupacion", "Agrupación 2", "Grupo Cuenta",
        "Esquema", "Segmento", "Centro de Costo", "Macro Unidad", "Unidad",
        "Sub Unidad", "Tipo Ceco", "División", "Suma de Monto",
        "FACTOR IPC AJUSSTE", "MONTO + IPC", "Entrega"
    },

    Presentes = Table.ColumnNames(Encabezados),
    Faltan    = List.Select(Requeridas, each not List.Contains(Presentes, _)),

    Chequeo = if List.Count(Faltan) > 0 then
            error Error.Record(
                "Cambiaron las columnas de la hoja " & HojaDatos,
                "No están: " & Text.Combine(Faltan, " · "),
                "Columnas que sí trae el archivo: " & Text.Combine(
                    List.Transform(List.FirstN(Presentes, 40), each Text.From(_ ?? "(sin nombre)")), "  |  ")
            )
        else Encabezados,

    // Las últimas 5 columnas del origen son restos pegados fuera del rango de la
    // tabla. Se descartan tomando solo las columnas que se usan.
    Opcionales = {"Version 2", "GRUPO DE CUENTA 2", "Sociedad", "Descrip. División",
                  "Vers Entrega", "NUEVA MACRO UNIDAD", "NUEVA UNIDAD", "MACRO",
                  "SEGMENTO DIPRES", "MACRO OK"},
    AUsar = List.Select(Requeridas & Opcionales, each List.Contains(Presentes, _)) & {"Fila_Origen"},
    Recortada = Table.SelectColumns(Chequeo, AUsar),

    //═══ 7 · FILAS REALES ══════════════════════════════════════════════════════
    // El año tiene que tener 4 dígitos: así se caen los totales, las vacías y
    // los restos pegados al final de la hoja.
    SoloDatos = Table.SelectRows(Recortada, each
        let a = Campo(_, "Año") in
        a <> null and Text.Length(Text.Select(Text.From(a), {"0" .. "9"})) = 4),

    EscBuf = List.Buffer(Escenarios),

    fnEscenario = (anio as text, ver as text) as nullable list =>
        List.First(List.Select(EscBuf, each _{0} = anio and _{1} = ver), null),

    //═══ 8 · ARMAR LAS FILAS ═══════════════════════════════════════════════════
    Filas = List.Buffer(Table.TransformRows(SoloDatos, (f) =>
        let
            anio    = Text.Select(Text.From(Campo(f, "Año")), {"0" .. "9"}),
            ver     = fnVersion(Campo(f, "Version")),
            esc     = fnEscenario(anio, ver),

            montoCr = Campo(f, "Suma de Monto"),
            ipcCr   = Campo(f, "MONTO + IPC"),
            esErr   = fnEsError(montoCr) or fnEsError(ipcCr),

            fila    = Record.Field(f, "Fila_Origen"),
            corr    = if esErr then Record.FieldOrDefault(DicCorr, Text.From(fila), null) else null,
            monto   = if corr <> null then corr[Suma_Monto] else if esErr then null else fnNumero(montoCr),
            ipc     = if corr <> null then corr[Monto_IPC] else if esErr then null else fnNumero(ipcCr),
            factor  = fnNumero(Campo(f, "FACTOR IPC AJUSSTE")) ?? 0,

            // Recálculo propio: la página de control demuestra que la columna del
            // archivo está bien, en vez de creerle.
            ipcCalc = if monto = null then null else monto * (1 + factor / 100),

            // 63 FILAS CON EL SIGNO INVERTIDO, todas de "17 - Prov. Estimación
            // Deudores Incobrables" en 2025 y 2026. MONTO + IPC trae el signo
            // correcto y es la columna que cuadra con el deck.
            signoInv = monto <> null and ipc <> null and monto <> 0
                       and Number.Abs(ipc - ipcCalc) > 1
                       and Number.Abs(ipc + ipcCalc) <= 1,

            ceco    = fnTextoId(Campo(f, "Centro de Costo")),
            cecoTxt = Text.Trim(Text.From(Campo(f, "Centro de Costo") ?? "")),
            agr2    = fnDim(Campo(f, "Agrupación 2"), "(Sin agrupación)"),
            agr     = fnDim(Campo(f, "Agrupacion"), "(Sin agrupación)"),
            gcta    = fnDim(Campo(f, "Grupo Cuenta"), "(Sin grupo de cuenta)"),
            egreso  = not Text.StartsWith(Text.Upper(agr2), "INGRE")
        in
        [
            //── Escenario ───────────────────────────────────────────────────────
            Anio              = Number.FromText(anio),
            Version           = ver,
            Escenario         = if esc = null then "Otro · " & anio & " " & ver else esc{2},
            Orden_Escenario   = if esc = null then 99 else esc{3},
            Es_Escenario_Deck = esc <> null,

            //── Cuenta ──────────────────────────────────────────────────────────
            Agrupacion_2      = agr2,
            Es_Egreso         = egreso,
            Agrupacion        = agr,
            Grupo_Cuenta      = gcta,
            Grupo_Cuenta_2    = fnDim(Campo(f, "GRUPO DE CUENTA 2"), "(Sin grupo de cuenta)"),
            // Clave del agrupado del directorio: "01 - Sueldos" existe en Costo
            // Docente y en Costo Planta, así que la cuenta sola no basta.
            Clave_Cuenta      = agr & " | " & gcta,

            //── Unidad · jerarquía vigente, la del deck ─────────────────────────
            Segmento          = fnDim(Campo(f, "Segmento"), "(Sin segmento)"),
            Segmento_Dipres   = fnDim(Campo(f, "SEGMENTO DIPRES"), "(Sin segmento DIPRES)"),
            Esquema           = fnDim(Campo(f, "Esquema"), "(Sin esquema)"),
            Macro_Unidad      = fnDim(Campo(f, "Macro Unidad"), "(Sin macro unidad)"),
            Unidad            = fnDim(Campo(f, "Unidad"), "(Sin unidad)"),
            Sub_Unidad        = fnDim(Campo(f, "Sub Unidad"), "(Sin sub unidad)"),

            //── Unidad · jerarquía nueva, incompleta ────────────────────────────
            Nueva_Macro_Unidad = fnDim(Campo(f, "NUEVA MACRO UNIDAD"), "(Sin asignar en jerarquía nueva)"),
            Nueva_Unidad       = fnDim(Campo(f, "NUEVA UNIDAD"),       "(Sin asignar en jerarquía nueva)"),
            Macro              = fnDim(Campo(f, "MACRO"),              "(Sin asignar en jerarquía nueva)"),

            //── Centro de costo y sede ──────────────────────────────────────────
            CeCo              = ceco ?? "(SIN CECO)",
            CeCo_Crudo        = if cecoTxt = "" then "(vacío)" else cecoTxt,
            CeCo_Por_Definir  = Text.Contains(Text.Lower(cecoTxt), "por definir"),
            Tipo_CeCo         = fnDim(Campo(f, "Tipo Ceco"), "(Sin tipo)"),
            Division          = fnDim(Campo(f, "División"), "(Sin división)"),
            Division_Desc     = fnDim(Campo(f, "Descrip. División"), "(Sin división)"),
            Sociedad          = fnDim(Campo(f, "Sociedad"), "(Sin sociedad)"),

            //── Responsable · quién pidió la línea ──────────────────────────────
            Entrega           = fnDim(Campo(f, "Entrega"), "(Sin entrega)"),
            Vers_Entrega      = fnDim(Campo(f, "Vers Entrega"), "(Sin versión de entrega)"),

            //── Montos ──────────────────────────────────────────────────────────
            // Monto_IPC es la que mide el BI: es la que cuadra con el directorio.
            // Monto_Resultado lleva el signo del deck: ingresos +, egresos −.
            Monto             = monto,
            Monto_Corregido   = if monto = null then null else (if signoInv then -monto else monto),
            Factor_IPC        = factor,
            Monto_IPC         = ipc,
            Monto_IPC_Calc    = ipcCalc,
            Monto_Resultado   = if ipc = null then null else (if egreso then -ipc else ipc),

            //── Trazabilidad ────────────────────────────────────────────────────
            Signo_Invertido   = signoInv,
            Es_Error          = esErr,
            Error_Texto       = if not esErr then null
                                else Text.From(if fnEsError(montoCr) then montoCr else ipcCr),
            Es_Provision      = false,
            Es_Corregido      = corr <> null,
            Es_Presentado     = false,
            Es_Linea_Libro    = true,
            Entidad           = "Instituto Profesional",
            Origen_Dato       = if corr <> null then "Libro · monto de la tabla dinámica TD VR" else "Libro BBDD VF",
            Fila_Origen       = fila,
            Archivo_Origen    = Elegido[Name]
        ]
    )),

    //═══ 9 · LAS PROVISIONES COMO FILAS ════════════════════════════════════════
    // Mismas columnas que una línea del libro. Su "unidad" es PROVISIONES
    // CENTRALES: filtrar por cualquier unidad real las deja fuera, que es lo
    // correcto, y a nivel institucional suman como en la lámina 6.
    FilasProvision = List.Transform(Table.ToRecords(ProvisionesCentrales), (p) =>
        let
            esc   = List.First(List.Select(EscBuf, each _{2} = p[Escenario]), null),
            pesos = p[Monto_MM] * 1000000,
            et    = "PROVISIONES CENTRALES"
        in
        [
            Anio = Number.FromText(esc{0}), Version = esc{1}, Escenario = esc{2},
            Orden_Escenario = esc{3}, Es_Escenario_Deck = true,
            Agrupacion_2 = "Egresos", Es_Egreso = true,
            Agrupacion = "5-Provisiones Centrales", Grupo_Cuenta = p[Concepto],
            Grupo_Cuenta_2 = p[Concepto],
            Clave_Cuenta = "5-Provisiones Centrales | " & p[Concepto],
            Segmento = et, Segmento_Dipres = et, Esquema = et,
            Macro_Unidad = et, Unidad = et, Sub_Unidad = p[Concepto],
            Nueva_Macro_Unidad = et, Nueva_Unidad = et, Macro = et,
            CeCo = "(PROVISIÓN CENTRAL)", CeCo_Crudo = "(provisión central)",
            CeCo_Por_Definir = false, Tipo_CeCo = et, Division = et,
            Division_Desc = et, Sociedad = et,
            Entrega = "Consolidación central", Vers_Entrega = "(Carga manual)",
            Monto = pesos, Monto_Corregido = pesos, Factor_IPC = 0,
            Monto_IPC = pesos, Monto_IPC_Calc = pesos, Monto_Resultado = -pesos,
            Signo_Invertido = false, Es_Error = false, Error_Texto = null,
            Es_Provision = true, Es_Corregido = false, Es_Presentado = false,
            Es_Linea_Libro = false, Entidad = "Instituto Profesional",
            Origen_Dato = "Provisión central · lámina 6", Fila_Origen = null,
            Archivo_Origen = "Provisiones centrales · carga manual · lámina 6"
        ]
    ),

    //═══ 9b · LICEO, FUNDACIÓN Y P&S COMO FILAS ════════════════════════════════
    FilasPresentadas = List.Transform(Table.ToRecords(Presentado), (p) =>
        let
            esc   = List.First(List.Select(EscBuf, each _{2} = p[Escenario]), null),
            pesos = p[Monto_MM] * 1000000,
            egr   = p[Agrupacion] <> "1-Ingresos",
            et    = p[Entidad]
        in
        [
            Anio = Number.FromText(esc{0}), Version = esc{1}, Escenario = esc{2},
            Orden_Escenario = esc{3}, Es_Escenario_Deck = true,
            Agrupacion_2 = if egr then "Egresos" else "Ingresos", Es_Egreso = egr,
            Agrupacion = p[Agrupacion], Grupo_Cuenta = p[Grupo_Cuenta],
            Grupo_Cuenta_2 = p[Grupo_Cuenta],
            Clave_Cuenta = p[Agrupacion] & " | " & p[Grupo_Cuenta],
            Segmento = et, Segmento_Dipres = et, Esquema = et,
            Macro_Unidad = et, Unidad = et, Sub_Unidad = et,
            Nueva_Macro_Unidad = et, Nueva_Unidad = et, Macro = et,
            CeCo = "(CIFRA DE LÁMINA)", CeCo_Crudo = "(cifra de lámina)",
            CeCo_Por_Definir = false, Tipo_CeCo = "No aplica", Division = et,
            Division_Desc = et, Sociedad = "FD04",
            Entrega = "Presentación Liceo y Fundación", Vers_Entrega = "(Carga manual)",
            Monto = pesos, Monto_Corregido = pesos, Factor_IPC = 0,
            Monto_IPC = pesos, Monto_IPC_Calc = pesos, Monto_Resultado = if egr then -pesos else pesos,
            Signo_Invertido = false, Es_Error = false, Error_Texto = null,
            Es_Provision = false, Es_Corregido = false, Es_Presentado = true,
            Es_Linea_Libro = false, Entidad = et,
            Origen_Dato = "Presentación Liceo y Fundación", Fila_Origen = null,
            Archivo_Origen = "Presupuesto 2027 Fundación y Liceo VF.pptx"
        ]
    ),

    Base = Table.FromRecords(Filas & FilasProvision & FilasPresentadas),
    Tabla = Table.FromRecords(List.Transform(Table.ToRecords(Base), each _ & fnPresentacion(_))),

    //═══ 10 · TIPOS ════════════════════════════════════════════════════════════
    Tipada = Value.ReplaceType(Tabla, Value.Type(Table.FromRecords({}, type table [
        Anio = Int64.Type, Version = text, Escenario = text,
        Orden_Escenario = Int64.Type, Es_Escenario_Deck = logical,
        Agrupacion_2 = text, Es_Egreso = logical, Agrupacion = text,
        Grupo_Cuenta = text, Grupo_Cuenta_2 = text, Clave_Cuenta = text,
        Segmento = text, Segmento_Dipres = text, Esquema = text,
        Macro_Unidad = text, Unidad = text, Sub_Unidad = text,
        Nueva_Macro_Unidad = text, Nueva_Unidad = text, Macro = text,
        CeCo = text, CeCo_Crudo = text, CeCo_Por_Definir = logical,
        Tipo_CeCo = text, Division = text, Division_Desc = text, Sociedad = text,
        Entrega = text, Vers_Entrega = text,
        Monto = number, Monto_Corregido = number, Factor_IPC = number,
        Monto_IPC = number, Monto_IPC_Calc = number, Monto_Resultado = number,
        Signo_Invertido = logical, Es_Error = logical, Error_Texto = text,
        Es_Provision = logical, Es_Corregido = logical, Es_Presentado = logical,
        Es_Linea_Libro = logical, Entidad = text, Origen_Dato = text,
        Fila_Origen = Int64.Type, Archivo_Origen = text,
        Tipo_Partida = text, Tipo_Costo = text, Segmento_Presentacion = text,
        Vicerrectoria_Direccion = text, Unidad_Presentacion = text, Sede = text,
        Incluido_Lamina_Sede = logical, Orden_Entidad = Int64.Type, Orden_Segmento = Int64.Type,
        Orden_VR = Int64.Type
    ]))),

    //═══ 11 · GUARDIAS DE SALIDA ═══════════════════════════════════════════════
    // Cualquiera que falle detiene el refresh: es preferible a publicar un
    // informe que suma mal.
    NFilas = Table.RowCount(Table.SelectRows(Tipada, each [Es_Linea_Libro])),

    GuardiaFilas = if NFilas < 20000 then
            error Error.Record(
                "El presupuesto trae muy pocas filas",
                "Se leyeron " & Text.From(NFilas) & " y se esperaban más de 20.000 "
                    & "(el archivo v.5 tiene 41.318).",
                "Revisa que '" & Elegido[Name] & "' sea el libro completo y que la hoja "
                    & "'" & HojaDatos & "' no esté filtrada."
            )
        else Tipada,

    EscPresentes = List.Distinct(
        Table.SelectRows(GuardiaFilas, each [Es_Escenario_Deck] and [Es_Linea_Libro])[Escenario]),

    GuardiaEsc = if List.Count(EscPresentes) < 4 then
            error Error.Record(
                "Falta uno de los cuatro escenarios del directorio",
                "Se encontraron: " & Text.Combine(EscPresentes, " · "),
                "El informe compara Ejecución 2025, Presupuesto 2026, Estimación cierre 2026 "
                    & "y Presupuesto 2027. Revisa los valores de Año y Version en el origen."
            )
        else GuardiaFilas,

    // El recálculo del IPC contra la columna del archivo, con 1 peso de
    // tolerancia. Las inversiones de signo no cuentan: están identificadas.
    Descuadres = Table.RowCount(Table.SelectRows(GuardiaEsc, each
        not [Es_Error] and [Es_Linea_Libro]
        and [Monto_IPC] <> null and [Monto_IPC_Calc] <> null
        and Number.Abs([Monto_IPC] - [Monto_IPC_Calc]) > 1
        and Number.Abs([Monto_IPC] + [Monto_IPC_Calc]) > 1)),

    Final = if Descuadres > 0 then
            error Error.Record(
                "El ajuste por IPC no calza con la columna del archivo",
                Text.From(Descuadres) & " filas donde MONTO + IPC no es "
                    & "Suma de Monto × (1 + FACTOR IPC AJUSSTE / 100) ni su inverso.",
                "En la v.5 las únicas excepciones eran 63 inversiones de signo en la "
                    & "cuenta 17 - Prov. Estimación Deudores Incobrables. Si aparecen "
                    & "otras, cambió la regla del ajuste y hay que revisarla antes de publicar."
            )
        else GuardiaEsc
in
    Final
