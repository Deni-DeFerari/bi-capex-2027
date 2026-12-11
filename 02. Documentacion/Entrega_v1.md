# BI Presupuesto CAPEX 2027 · versión 1

## Cómo abrirlo

1. Abrir `BI CAPEX 2027.pbip` con Power BI Desktop.
2. Ir a Inicio → Actualizar. La primera vez pide credenciales de dos sitios (cuenta organizacional):
   - el OneDrive personal (`duoccl0-my.sharepoint.com`), donde están la matriz 2027 y las cifras de las láminas;
   - el sitio de proyectos (`duoccl0.sharepoint.com/sites/SDPSub-direccindeProyectos`), donde están las matrices 2026, la BBDD CAPE/APCA y el capex.txt. Son los mismos orígenes del Cuadro de Mando.
3. Revisar la página 8, "Conciliación y control". Deben salir 39 de 39 cifras que cuadran o están explicadas. El control de calidad va a mostrar "1 control por revisar" (C03) hasta que se corrija el tipo de ítem de la línea 1160 de la matriz (ver más abajo).
4. Para tener el archivo en un solo paquete: Archivo → Guardar como → .pbix.

## Páginas

| # | Página | Qué muestra |
|---|---|---|
| 1 | Resumen CAPEX 2027 | Entidad > agrupación > subagrupación. Columnas: Ejecución 2025 y Estimación cierre 2026 de la lámina; Post Resolución y Ejecución 2026 del CM; Presupuesto 2027; variación y estado de aprobación |
| 2 | Comparación 2026 - 2027 por agrupación | Gráfico de 2026 frente a 2027. Matriz hasta el detalle, con la cifra de la lámina |
| 3 | Presupuesto por sede | 2026 frente a 2027 por sede, con apertura por agrupación |
| 4 | Presupuesto por escuela y unidad | Escuelas y unidades (los nombres 2026 están homologados a los de 2027) |
| 5 | Tipo de ítem, ejecutor y plan mensual | Solo 2027: tipo de ítem, ejecutor y plan de gasto mensual de la matriz |
| 6 | Detalle de partidas 2027 | Líneas de la matriz (se llega por drill-through desde cualquier página) |
| 7 | Detalle de partidas 2026 | Líneas del CM 2026 con su ejecución SAP (drill-through) |
| 8 | Conciliación y control | Cada cifra de Presupuesto 2027 de las láminas frente al BI, y 13 chequeos de calidad |

Todas las páginas tienen el selector de entidad: Instituto Profesional, Fundación Duoc UC y Liceo Politécnico Andes.

## Fuentes

| Dato | Fuente | Se actualiza |
|---|---|---|
| Presupuesto 2027 | Columna Post_Resolucion de la hoja "Matriz 2027" del archivo `Matriz_CAPEX_2027…xlsx` más reciente de `03. Fuentes` | Basta dejar la versión nueva en la carpeta |
| SIS-ERP 2027 | Carga manual: SIS 2.031 y ERP 3.435 MM$, de la lámina actualizada (imagen del 27-11-2026). La matriz trae SIS-ERP en 0 | A mano, en la tabla `SisErp` de la consulta Presupuesto_CAPEX_2027 |
| Post Resolución y Ejecución 2026 | Las mismas consultas del Cuadro de Mando 2026 (grupo "CM 2026") | Con cada actualización |
| Cifras de las láminas | `Cifras_Presentacion_CAPEX_2027.xlsx`, que genera `04. Formato/extraer_laminas_capex.py` desde las dos presentaciones | Si cambia una presentación, volver a correr el script |

Para volver a generar las cifras de las láminas:

```
python "04. Formato/extraer_laminas_capex.py" "<deck IP>.pptx" "<deck Fundación y Liceo>.pptx" "03. Fuentes/Cifras_Presentacion_CAPEX_2027.xlsx"
```

## Criterios

- **Ejecución 2026:** es el Asignado SAP (real + comprometido), con el mismo criterio que el Cuadro de Mando. Se cruza por OCO. Si una OCO está en varias líneas, su ejecución se reparte según el Post Resolución de cada línea, para no contarla dos veces.
- **Equivalencias 2026 → 2027** (validadas):

  | Cuadro de Mando 2026 | Agrupación 2027 |
  |---|---|
  | SIS-ERP | Continuidad SIS-ERP |
  | RT 2021 | Renovación tecnológica · RT segmentada |
  | ESPECIALES (FDR), CAPE Administración y Negocios | Renovación tecnológica · PC CAPE |
  | ESPECIALES (FDR), switches | Renovación de switches (solo 2026) |
  | CAPE 2024-2025 | CAPE continuidad · CAPE 2024 o CAPE 2025, según el año |
  | CAPE 2026 y APCA | CAPE continuidad · CAPE 2026 o APCA 2026 |
  | CAPEX REGULAR, 03. Infraestructura Crítica | Inversión Sedes · Infraestructura (normalización) |
  | CAPEX REGULAR, DISCIPLINAR | Reposición Equipamiento Escuela |
  | CAPEX REGULAR, OPERACIONAL ejecutado por CC | Inversión Sedes · Centralizado |
  | CAPEX REGULAR, OPERACIONAL (resto) | Inversión Sedes · Directo |
  | CAPEX REGULAR, CORPORATIVO | Inversión Corporativo |
  | INFRAESTRUCTURA, GRANDES OBRAS y ESPECIALES FD | FD · Infraestructura · Cartera FD 2026 |
  | LICEO RENCA | Liceo · Solicitud Liceo o Infraestructura Casa Central |

- **Campus Virtual (304 MM$):** está en la matriz (IP, Inversión Sedes) pero no en las láminas. El BI lo incluye; la conciliación lo marca como diferencia explicada.
- **Columnas de lámina:** muestran la cifra del mismo nivel que la fila. Quedan en blanco si se filtra por sede o unidad, porque las láminas no traen ese corte.
- **Sedes y escuelas:** se homologan entre años, por ejemplo "Viña Del Mar" → "Viña del Mar" o "Escuela de Turismo y Hotelería" → "Escuela de Turismo y Hospitalidad". Las equivalencias están en `fnSede` y `fnUnidad`.

## Cuadratura esperada (Presupuesto 2027, MM$)

| Entidad | Láminas | BI | Diferencia |
|---|---|---|---|
| Instituto Profesional | 21.626 | 21.930 | +304, Campus Virtual (explicada) |
| Fundación | 3.849 | 3.849 | 0 |
| Liceo | 525 | 525 | 0 |

Las 39 cifras de Presupuesto 2027 de las láminas cuadran a ±1 MM$ o tienen la diferencia explicada.

## Lo que avisa el control de calidad

- **Sedes y unidades homologadas.** En la matriz 2027, "Viña Del Mar" y "San Carlos " (con espacio al final) se cargan como "Viña del Mar" y "San Carlos".
- **Tipo de ítem (C03).** La línea ID 1160 de la matriz 2027 ("Habilitación de Biometría Facial - Valparaíso", 168 MM$) trae "Viña del Mar+E8+G13:H17" como tipo de ítem. Hay que corregirla en la matriz; mientras tanto, esos 168 MM$ aparecen con ese rótulo en la página 5.
- **Ejecución SAP que no entra.** Hay unos 694 MM$ de OCOs con ejecución en SAP que no están en ninguna matriz 2026. No entran al BI, igual que en el CM.
- **Inversión Corporativo.** Su ejecución 2026 es mayor que su Post Resolución. Así sale del cruce por OCO del Cuadro de Mando.

## Pendientes

1. Cuando la matriz traiga SIS-ERP, vaciar la carga manual (tabla `SisErp`).
2. Cuando el deck del IP traiga la lámina SIS-ERP nueva, dejar `REEMPLAZOS = []` en el script y volver a correr.
3. Si el Cuadro de Mando cambia sus consultas, copiarlas de nuevo al grupo "CM 2026".

## Generador

`04. Formato/generador/` tiene los scripts que generan este proyecto (modelo, informe y copias de lectura) y su verificación.
