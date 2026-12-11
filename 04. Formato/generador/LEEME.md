# Generador y parches del BI CAPEX 2027

Desde la v2_7 el informe y el modelo se editan con **parches** y en Power BI Desktop. No regenerar con `build_model.py` / `build_report.py`, porque pisan todo lo editado a mano.

## Uso habitual

    python patch_v2xx.py "<BI CAPEX 2027.Report>" "<BI CAPEX 2027.SemanticModel>"   # un cambio puntual
    python repdiff.py <informe antes> <informe después>                              # qué cambió en el informe
    python semdiff.py <modelo antes> <modelo después>                                # qué cambió en medidas, tablas y M
    python exportar_lectura.py "<BI CAPEX 2027.SemanticModel>" "<01. Modelo>"       # copia de lectura de M y DAX desde los TMDL
    python verify.py "<modelo>" "<informe>"                                          # cada campo del informe existe en el modelo

## Parches por versión

| Script | Versión | Qué hace |
|---|---|---|
| patch_formato.py | v2_3 | Colores y etiquetas de los gráficos de barras |
| patch_cascada.py | v2_4 | Cascada del Resumen y gráficos de tipo de ítem y ejecutor |
| patch_tooltips.py | v2_5 | Colores del deck, etiqueta «monto · %» y tooltips de página |
| patch_v26.py | v2_6 | Tooltip tipo 'Canvas', tooltip de la cascada y página de sede |
| patch_v215.py | v2_15 | Filtro ODV, Maestro sin filtros y ejes legibles |
| patch_v216.py | v2_16 | Franja de filtros más baja y arriba, título de sociedad centrado, Aprobado / Por aprobar tenues, filtro Escuela / Unidad en el Resumen, tooltip en las tablas de sede y escuela y medida N° de proyectos |
| patch_v216b.py | v2_16b | Hoja Sede: todas las sedes visibles (en 0 con filtros) y cada una en su fila |

Los fondos se regeneran con `../gen_fondos_capex.py` (v2_16: franja y86–158 y título centrado en x=1056).

## Generador original (histórico, hasta v2_6)

    python build_model.py  "<salida>/BI CAPEX 2027.SemanticModel"
    python build_report.py "<carpeta BI OPEX 2027.Report del respaldo>" "<carpeta con fondo_01..08.png>" "<salida>/BI CAPEX 2027.Report"
    python lectura.py      "<salida>/01. Modelo"          # reemplazado por exportar_lectura.py

- `m_code.py` tiene todo el M de esa época. Lee `consultas_M_CM2026.json`, que es el M del Cuadro de Mando 2026 del 19-11-2026.
