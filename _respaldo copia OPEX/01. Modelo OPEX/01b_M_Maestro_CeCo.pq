// Copia de lectura. La fuente de verdad es la carpeta 'BI OPEX 2027.SemanticModel':
// si se edita algo, se edita allá (archivo por archivo) o en Power BI Desktop.

// ═══════════════════════════════════════════════════════════════════════════════
//  CONSULTA · Maestro_CeCo
//  Descripción de cada centro de costo, tomada del mismo maestro SAP que usa el
//  BI de compras (misma ruta, mismo patrón de archivo, misma normalización).
//
//  SOLO APORTA EL NOMBRE DEL CeCo. La unidad del presupuesto NO se toma de aquí:
//  viaja en la tabla de hechos, porque el mismo CeCo puede estar en dos unidades
//  (el CeCo 1 en RECTORIA y en DGT en 2027). Por eso esta tabla trae solo dos
//  columnas y no Macro_Unidad, Unidad ni Segmento.
//
//  Vive en OTRO sitio de SharePoint (vreg-daff). La primera vez Power BI pide
//  autenticarse también para ese sitio.
//
//  SI EL MAESTRO NO SE PUEDE LEER, NO SE DETIENE EL REFRESH: la tabla queda
//  vacía, los CeCo se muestran solo con su número y el chequeo 49 de
//  Control_Calidad_OPEX lo avisa. El presupuesto no depende de este archivo.
//
//  ⚠️ DOS RAREZAS DEL ARCHIVO, resueltas abajo igual que en compras:
//     1. El encabezado está en la FILA 2 — la fila 1 son números de columna.
//     2. La columna "CECO" aparece DOS VECES. Se usa la primera.
// ═══════════════════════════════════════════════════════════════════════════════
let
    SitioCeCo = "https://duoccl0.sharepoint.com/sites/vreg-daff",
    RutaCeCo  = "DOCUMENTOS VREG/DIRECCION DE FINANZAS FIN EST Y SEG INTEGRAL/SUB DIRECCION DE FINANZAS/PRESUPUESTOS/Centros de Costos SAP DUOC",
    PatronArchivoCeCo = "MAESTRO CECOS_2026",
    HojaCeCo          = "CECOS VIGENTES",

    Vacia = #table(type table [CeCo = text, CeCo_Desc = text], {}),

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

    fnTexto = (v as any) as text =>
        if v = null then "" else Text.Combine(List.Select(Text.Split(Text.Trim(Text.From(v)), " "), each _ <> ""), " "),

    Leer = () =>
        let
            Segs = List.Select(List.Transform(Text.Split(RutaCeCo, "/"), Text.Trim), each _ <> ""),
            Raiz = SharePoint.Contents(SitioCeCo, [ApiVersion = 15]),
            Carpeta = List.Accumulate(
                Segs, Raiz,
                (nivel, seg) =>
                    let hit = Table.SelectRows(nivel, each Comparer.OrdinalIgnoreCase([Name], seg) = 0) in
                    if Table.RowCount(hit) = 0 then error "No existe '" & seg & "' en RutaCeCo."
                    else hit{0}[Content]
            ),
            Candidatos = Table.SelectRows(Carpeta, each
                Text.StartsWith(Text.Upper([Name]), Text.Upper(PatronArchivoCeCo))
                and Text.EndsWith(Text.Lower([Name]), ".xlsx")
                and not Text.StartsWith([Name], "~$")),
            Binario = Table.Sort(Candidatos, {{"Date modified", Order.Descending}}){0}[Content],

            Libro = Excel.Workbook(Binario, false, true),
            Datos = Table.SelectRows(Libro, each [Kind] = "Sheet"
                        and Comparer.OrdinalIgnoreCase([Name], HojaCeCo) = 0){0}[Data],

            SinFilaNumeros = Table.Skip(Datos, 1),
            FilaEncabezado = Record.ToList(SinFilaNumeros{0}),
            Pos = List.PositionOf(List.Transform(FilaEncabezado, each Text.Upper(fnTexto(_))), "CECO"),
            PosDesc = List.PositionOf(List.Transform(FilaEncabezado, each Text.Upper(fnTexto(_))), "DESCRIPCIÓN"),
            Cuerpo = Table.Skip(SinFilaNumeros, 1),
            Cols = Table.ColumnNames(Cuerpo),
            Dos = Table.SelectColumns(Cuerpo, {Cols{Pos}, Cols{PosDesc}}),
            Renom = Table.RenameColumns(Dos, {{Cols{Pos}, "CeCo_Bruto"}, {Cols{PosDesc}, "Desc_Bruta"}}),
            Norm = Table.FromRecords(Table.TransformRows(Renom, (f) => [
                CeCo      = fnTextoId(f[CeCo_Bruto]),
                CeCo_Desc = Text.Proper(fnTexto(f[Desc_Bruta]))
            ])),
            Ok = Table.SelectRows(Norm, each [CeCo] <> null and [CeCo_Desc] <> ""),
            // Un CeCo, una descripción: la relación con Presupuesto_OPEX lo exige.
            Unicos = Table.Distinct(Ok, {"CeCo"})
        in
            Table.Buffer(Unicos),

    Resultado = try Leer() otherwise Vacia,
    Tipada = Value.ReplaceType(Resultado, type table [CeCo = text, CeCo_Desc = text])
in
    Tipada
