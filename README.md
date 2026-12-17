# BI CAPEX 2027 · Presupuesto de inversiones Duoc UC

Informe Power BI, en formato proyecto `.pbip` (informe PBIR y modelo TMDL), con el **Presupuesto CAPEX 2027 final** frente a la **Ejecución 2026**. Abarca el Instituto Profesional (IP), la Fundación Duoc UC (FD) y el Liceo Politécnico Andes. Lo prepara la Subdirección de Presupuesto para el directorio. Se construyó a partir del BI OPEX 2027 y usa su diseño y su tema Duoc.

- **Versión vigente:** v2_19, del 14-dic-2026. El detalle de cada versión está en [`02. Documentacion/Entrega_v2.md`](02.%20Documentacion/Entrega_v2.md).
- **Fuente de verdad:** las carpetas `BI CAPEX 2027.Report` y `BI CAPEX 2027.SemanticModel`. Lo demás es apoyo: copias de lectura, scripts y respaldos.

---

## Contenido del repositorio

```
BI CAPEX 2027.pbip                  ← abrir este archivo en Power BI Desktop
BI CAPEX 2027.Report/               informe (PBIR): páginas, visuales, fondos, tema Duoc
BI CAPEX 2027.SemanticModel/        modelo (TMDL): tablas, M, DAX, relaciones
01. Modelo/                         copia de LECTURA del M y del DAX (se genera, no se edita)
02. Documentacion/                  Entrega_v1.md, Entrega_v2.md (bitácora), Cruce_ODV_2027.csv
03. Fuentes/                        matriz final 2027, cifras de las láminas, presentaciones al directorio
04. Formato/                        gen_fondos_capex.py (fondos), extraer_laminas_capex.py (cifras de las láminas)
04. Formato/generador/              generador original y parches por versión (patch_v2xx.py), utilidades
Radar CAPEX 2027/                   prototipo aparte (ya incorporado al BI en v2_11)
_respaldo copia OPEX/               respaldos .tgz antes de cada cambio, paquetes por versión, visuales retirados
```

## Páginas

| N° | Página | Contenido |
|---|---|---|
| 01 | Resumen CAPEX 2027 | Matriz Agrupación → Subagrupación con formato de lámina, rótulos Aprobado / Por aprobar, cascada Ejecución 2026 → Presupuesto 2027 y botón al Maestro. Filtros: Sociedad, Agrupación, Sede, Escuela / Unidad (con búsqueda) y Obra de verano |
| 02 | Maestro presupuesto 2027 | Matriz tabular a nivel de línea: Sede, Escuela / unidad, Subagrupación, ID proyecto, Proyecto, Tipo de ítem (criterio), Ítem, Ejecutor, Cantidad, OCO, Cuenta y Monto. Cada proyecto aparece una sola vez; al hacer clic en uno, el recuadro amarillo de la izquierda muestra su total. Página de detalle desde el Resumen (por Agrupación y Subagrupación) y marcador «Maestro sin filtros» |
| 03 | Presupuesto por sede | Tabla con tooltip de página y N° de proyectos, más el gráfico Ejecución 2026 frente a Presupuesto 2027. Aparecen todas las sedes de la sociedad, en 0 si un filtro las deja sin monto. Casa Central no es sede y queda fuera |
| 04 | Presupuesto por escuela y unidad | Tabla con tooltip de página, más el gráfico con nombre abreviado |
| 05 | Tipo de ítem y ejecutor | Barras por tipo de ítem (se abren por agrupación) y por ejecutor, más un árbol de descomposición que parte abierto en Ejecutor → Tipo de ítem (criterio) |
| 06–08 | Detalle de proyectos 2027 · Detalle de partidas 2026 · Conciliación y control | Páginas ocultas de consulta y control (cuadre con las láminas, controles C01–C13) |
| — | Tooltip 2026-2027 · Tooltip 2027 · Tooltip cascada | Páginas de tooltip (ocultas) |

## Modelo y fuentes

| Tabla | Origen |
|---|---|
| `Presupuesto_CAPEX_2027` | Matriz CAPEX 2027 final leída **directo de la lista SharePoint** de la matriz (sitio SDP Subdirección de Proyectos, `/Lists/Matriz_CAPEX_2027`, ubicada por su Id; columna `Presupuesto_Control`). Lo que se corrige en la lista entra al actualizar. Trae `ID_Proyecto`, `Estado_Linea` y `Tipo_Item_Criterio` (tal cual, con `ODV_`); `Tipo_Item` es el mismo criterio sin `ODV_` y `Es_ODV` marca las Obras de Verano (v2_18) |
| `Base_CAPEX_2026`, `Ejecucion_SAP_2026` | Consultas M del Cuadro de Mando 2026 (matrices CAPEX regular, especiales y CAPE/APCA) más el reporte SAP `capex.txt` |
| `Dim_Agrupacion`, `Dim_Sede`, `Dim_Unidad`, `Dim_Sociedad`, `Dim_ODV` | Dimensiones comunes a 2026 y 2027 (algunas calculadas) |
| `Cascada_Pasos`, `Escenario_Cascada`, `Conciliacion_Laminas`, `Control_Calidad`, `Plan_Mensual_2027`, `ODV_2027` | Tablas calculadas de apoyo |
| `Cifras_Presentacion` | Cifras de las láminas del directorio, extraídas por script desde los pptx |

Parámetros (en `expressions.tmdl`):
- `Sitio_SharePoint` = `https://duoccl0-my.sharepoint.com/personal/dsantisd_duoc_cl`
- `Ruta_Fuentes` = `Documents/Escritorio/Apoyo compras/01. BI OPEX CAPEX/BI CAPEX/03. Fuentes`

Cifras de control 2027 (MM$): IP 26.284 · FD 3.849 · Liceo 525 · **Total 30.659**.

### Reglas de negocio vigentes

- **Agrupación, subagrupación y detalle:** son la Cartera, la Subcartera y el Detalle_Subcartera de la matriz final, tal cual vienen.
- **Equivalencias 2026 → 2027:**
  - SIS-ERP se reparte 50/50 entre SIS y ERP.
  - Infraestructura crítica pasa a Infraestructura (normalización).
  - Disciplinar pasa a Reposición.
  - Operacional ejecutado por CC pasa a Centralizado; el resto de Operacional pasa a Directo.
  - Corporativo pasa a Inversión Corporativo.
  - Switch pasa a «Renovación de switches».
  - CAPE pasa a PC CAPE.
- **Ejecución 2026 por OCO:** se reparte entre las líneas de la OCO en pesos enteros, con prioridad a PC CAPE, y cuadra al peso con el SAP del Cuadro de Mando. Hay dos exclusiones:
  - las líneas IP «NO T1», que se informan como ejecución anticipada del Presupuesto 2027 (control C10a);
  - las órdenes SAP sin matriz (control C10b).
- **Aprobado:** SIS-ERP, RT y CAPE continuidad del IP, más todas las Obras de Verano (IP y FD). Todo lo demás queda **Por aprobar**.
- **Comparación:** siempre contra la **Ejecución 2026**, en las matrices, los gráficos, la cascada y los tooltips.
- **N° de proyectos:** cada combinación de nombre de solicitud + sede con monto 2027 es un proyecto.

## Cómo abrir y actualizar

1. Abrir `BI CAPEX 2027.pbip` en Power BI Desktop (versión noviembre 2026 o posterior) y pulsar **Actualizar**. La primera vez pide credenciales de SharePoint / OneDrive (cuenta Duoc).
2. La matriz se lee de la lista SharePoint: los cambios hechos en la lista aparecen al actualizar el BI (desde v2_18 ya no se usa el Excel de `03. Fuentes` para la matriz).

## Cómo hacer cambios (flujo usado hasta ahora)

1. **Respaldar** el proyecto antes de tocarlo: `tar czf "_respaldo copia OPEX/proyecto_dispositivo_<fecha>.tgz" "BI CAPEX 2027.Report" "BI CAPEX 2027.SemanticModel" "BI CAPEX 2027.pbip"`.
2. **Hacer el cambio:**
   - si es chico, en Power BI Desktop;
   - si es estructural, con un parche en `04. Formato/generador/patch_v2xx.py`, que lee y escribe el JSON y el TMDL vigentes.
   - No regenerar con `build_model.py` ni `build_report.py`: pisan todo lo que se editó a mano después de la v2_6.
3. **Revisar el parche** con `repdiff.py` (informe) y `semdiff.py` (modelo) contra el respaldo.
4. **Aplicar el parche** sobre los archivos y luego, en Power BI, **cerrar sin guardar y volver a abrir**. Si se guarda desde una sesión abierta, Power BI pisa los archivos nuevos.
5. **Regenerar la copia de lectura:** `python "04. Formato/generador/exportar_lectura.py" "BI CAPEX 2027.SemanticModel" "01. Modelo"`.
6. **Si cambian títulos o filtros**, regenerar los fondos: `python "04. Formato/gen_fondos_capex.py" <fondo_base.png> <carpeta_salida>`.
7. **Anotar la versión** en `02. Documentacion/Entrega_v2.md`.

## Restricciones técnicas conocidas

- **TMDL:**
  - `formatStringDefinition` es un objeto hijo y va **al final** de la medida, después de `lineageTag`. Si va antes, Power BI no abre el proyecto («UnknownKeyword isHidden»).
- **Power BI:**
  - El tema Duoc pone 1 decimal en las etiquetas: los gráficos fijan `labelPrecision 0`.
  - `FORMAT` usa la cultura del modelo (es-MX, punto decimal); el % con coma se arma con `SUBSTITUTE`.
  - Los colores de las barras llevan una entrada `dataPoint` sin selector (color por defecto) además de la entrada por serie.
  - Los tooltips de página van en `visualContainerObjects.visualTooltip` con `type 'Canvas'`. En una tabla aparecen sobre cualquier celda; no se pueden limitar a una columna.
  - El navegador de páginas muestra las páginas ocultas por defecto: hay que poner `showHiddenPages false`.
  - En PBIR, `syncGroup` de un segmentador va dentro de `visual`, no en la raíz del visual.json; si no, Power BI no abre el proyecto.
- **Diseño del modelo:**
  - `Dim_Agrupacion` no debe referenciar `Dim_Sociedad`, para no crear una dependencia circular.
  - Las subagrupaciones se repiten entre sociedades, por eso `Orden_Subagrupacion` es global.
  - No mezclar en una misma consulta M una referencia a otra consulta con un acceso directo a otra fuente (Formula.Firewall).
- **Datos:** en la matriz 2027 las OCO menores a 1000 son correlativos, no OCO de SAP.

## Pendientes

- Confirmar la regla Aprobado / Por aprobar para FD y Liceo, fuera de las Obras de Verano.
- Viña del Mar: el ODV del IP da 12,2 MM$ menos que la lámina, por «Puntos eléctricos lockers» (13 en la lámina, 0 en la matriz).
- Plan mensual real 2027: la matriz trae casi todo en marzo. Cuando se cargue, se puede volver a mostrar el plan.
- OCO reales en la matriz 2027, para cruzar la ejecución 2027 cuando exista el SAP 2027.

## Proyectos relacionados

- **BI público de sedes «Inversiones CAPEX 2027»** (`…/01. BI OPEX CAPEX/BI CAPEX SEDES`):
  - copia del BI sedes 2026 pasada a 2027, solo IP;
  - lee la misma matriz y el SAP 2027 (vacío mientras no exista);
  - se genera con `_generador/build_sedes27.py`.
  - Pendiente: aplicar ahí la limpieza del prefijo `ODV_` de `Tipo_Item` que ya tiene este BI.
- **Cuadro de Mando 2026** (`…/Mejora CM 2026`): fuente de las consultas M de 2026.
- **BI OPEX 2027:** base del diseño (fondos, tema, estilo de matrices y cascada).
