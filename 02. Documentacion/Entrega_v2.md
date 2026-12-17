# BI Presupuesto CAPEX 2027 · versión 2 (presupuesto final)

## Qué cambió respecto de la v1 (30-11-2026)

- **Fuente 2027:** la matriz final `Matriz_CAPEX_2027 final.xlsx`, con las categorías definitivas. Las matrices anteriores quedaron en `_respaldo copia OPEX/03. Fuentes anteriores`.
- **Categorías:** el BI usa tal cual las de la matriz: Agrupación = Cartera, Subagrupación = Subcartera y Detalle = Detalle_Subcartera.
  - FD: Continuidad, Directo e Infraestructura (normalización).
  - Liceo: Directo e Infraestructura (normalización).
  - SIS-ERP: SIS y ERP.
- **SIS-ERP:** sale de la matriz (9.820 MM$: SIS 6.374 y ERP 3.445). Se eliminó la carga manual de 5.466 MM$.
- **Vigencia:** reemplaza al estado de aprobación. Toma dos valores:
  - "Presupuesto 2027": la subagrupación está en la matriz final.
  - "Solo 2026": viene solo del Cuadro de Mando, por ejemplo APCA 2026 o la renovación de switches.
- **Conciliación:** ahora compara el presupuesto final con lo presentado al directorio y muestra qué cambió. Ya no es un control de error.
- **Servicios complementarios SIS-ERP 2026:** en 2026 es una sola línea del Cuadro de Mando. Se reparte 50 % SIS y 50 % ERP, porque la matriz 2027 la separa así.
- **Cambios tuyos que se mantienen:**
  - página de comparación por agrupación eliminada;
  - "Detalle de proyectos 2027";
  - "Ppto Control 2026";
  - columna Estado fuera del resumen;
  - filtros y expansiones guardados.
- **Fondos:** se rehicieron con la numeración de 7 páginas.

## Cifras esperadas

**Presupuesto final 2027 (MM$)**

| Entidad | 2027 |
|---|---|
| Instituto Profesional | 26.284 |
| Fundación Duoc UC | 3.849 |
| Liceo Politécnico Andes | 525 |
| **Total** | **30.659** |

**2026 desde el Cuadro de Mando, al corte SAP (MM$)**

| Entidad | Ppto Control 2026 | Ejecución 2026 |
|---|---|---|
| Instituto Profesional | 40.095 | según corte SAP |
| Fundación Duoc UC | 3.566 | según corte SAP |
| Liceo Politécnico Andes | 420 | según corte SAP |

**Frente a lo presentado.** De las 28 cifras de Presupuesto 2027 que traen las láminas, 23 siguen iguales y 1 tiene la diferencia explicada (Campus Virtual, 304, que no está en las láminas). Las 4 que cambiaron son de SIS-ERP:

| Cifra | Presentado | Presupuesto final |
|---|---|---|
| Total IP | 21.626 | 26.284 |
| SIS-ERP | 5.466 | 9.820 |
| SIS | 2.031 | 6.374 |
| ERP | 3.435 | 3.445 |

## Control de calidad

- **C01 · Control:** 6 líneas de SIS-ERP (9.820 MM$) no tienen plan mensual en la matriz, por eso no aparecen en el gráfico mensual. Cuando se cargue su plan, el control queda en OK.
- **C02 · Informativo:** quedan 18 líneas con "San Carlos " (con espacio al final). El BI las junta con San Carlos.
- **C03:** ya no tiene casos, porque la matriz final corrige "Viña Del Mar" y el tipo de ítem de la línea 1160.

## Cómo abrirlo

Igual que la v1: abrir `BI CAPEX 2027.pbip` → Actualizar.

La primera vez Power BI rehace el archivo de idioma (`cultures`). El anterior se movió al respaldo porque nombraba columnas que ya no existen.

## Fuentes, criterios y equivalencias 2026 → 2027

Las mismas de `Entrega_v1.md`, con estos nombres nuevos:

- "Continuidad SIS-ERP" ahora es "SIS-ERP".
- "CAPE 2027" ahora es "CAPE y APCA".
- En el Liceo, "Solicitud Liceo" ahora es "Directo" e "Infraestructura Casa Central" ahora es "Infraestructura (normalización)".
- En la FD, 2026 sigue como "Cartera FD 2026", porque el Cuadro de Mando no separa Continuidad, Directo e Infraestructura (normalización).

## Actualización 01-12-2026 · contraste con el Cuadro de Mando 2026

Se comparó con el Cuadro de Mando 2026, con SAP al 30-11.

- **Post Resolución 2026:** cuadra exacto. Son 44.080,9 MM$ en total, y coincide por cartera y por entidad.
- **Ejecución 2026:** el BI suma 27.641,2 MM$ y el CM 28.436,7.
  - La diferencia (795,6) son 208 órdenes SAP que no están en ninguna matriz 2026, como Búsqueda de ejecutivos, Juicios 2024, los estudios VRA y los proyectos de consejeros.
  - Por decisión de Fabio quedan fuera del BI y solo se informan en el control C10.
- **OCO del PC CAPE (A&N 2024 y Diseño 2026):** son 14 OCO que también están en CAPE 2024, 2025 o 2026.
  - Por decisión de Fabio, ahora su ejecución completa (873,5) va al PC CAPE.
  - Así ESPECIALES (FDR) queda en 2.645,4, igual que el CM.
  - CAPE 2024-2025 queda en 926,9. El CM muestra 1.800,4 porque cuenta esa ejecución también ahí.
  - En el BI: PC CAPE pasa de 436,8 a 873,5 y CAPE 2024 de 1.244,2 a 807,4. Los totales no cambian.
- **Otros OCO repetidos:** las otras 7 OCO que se repiten entre carteras son líneas "Disponible" (OCO negativo) y no tienen ejecución.

## Actualización 01-12-2026 · líneas "NO T1"

- **Por qué no cuadraba:** el panel IP del Cuadro de Mando filtra las líneas con Trimestre = T1, P2 o vacío, así que deja fuera las "NO T1". El BI las incluía, y esa era toda la diferencia de ejecución 2026 del IP (4.510 MM$). Son dos líneas con ejecución:
  - ID 2006 "Renovación tecnológica 2022" (OCO 121002400): 4.481,2 MM$. Es un adelanto de compra de la RT para 2027.
  - ID 2000 "Mejoramiento Pisos Casa Central" (OCO 105300): 28,5 MM$.
- **Qué cambió:** por decisión de Fabio, el BI ahora excluye del 2026 las líneas "NO T1" del IP.
  - Con el SAP del pbix del 30-11, el IP queda en Ppto Control 2026 de 32.414,8 y ejecución 2026 de 20.504,7.
  - El cambio pega en Inversión Corporativo, que baja a 777 / 626, y en Inversión Sedes.
- **FD sin cambios:** en la FD las líneas "NO T1" (1.025 de Post Resolución) se mantienen, porque el panel de la Fundación del CM no filtra por trimestre. Así la FD sigue cuadrando con el CM.

## Actualización 01-12-2026 · formato de gráficos

- **Gráficos con el formato del BI OPEX y de las láminas:**
  - colores: Presupuesto 2027 en amarillo #F2B300, Post Resolución 2026 en gris #9A9388 y Ejecución 2026 en negro #1B1A17;
  - etiquetas sin decimales, en tamaño 10;
  - sin eje de valores;
  - leyenda solo cuando hay más de una serie.
- **Gráfico de escuela / unidad:** muestra solo las unidades con Presupuesto 2027 y deja más espacio para los nombres. Se mantiene tu filtro que excluye "Operación Sede".
- **Plan mensual 2027:** se reemplazó por la matriz "Presupuesto 2027 por tipo de ítem y agrupación".
  - La matriz final no trae un plan mensual real: 20.826 MM$ quedan en marzo y 12,6 en diciembre.
  - La tabla Plan_Mensual_2027 sigue en el modelo para cuando la matriz traiga el plan.
  - La página pasa a llamarse "Tipo de ítem y ejecutor".
- **Nueva medida "% del total 2027":** es la participación en el Presupuesto 2027 dentro de lo seleccionado.

## Actualización 01-12-2026 · cascada en el resumen

- **Cascada en el resumen:** bajo la matriz se agregó el gráfico "Variación Post Resolución 2026 → Presupuesto 2027 · MM$", igual que la cascada del BI OPEX.
  - Primera barra: Post Resolución 2026.
  - Un paso por agrupación, de mayor a menor variación: amarillo si sube y gris si baja.
  - Barra Total: Presupuesto 2027.
  - Se abre a subagrupación y detalle con las flechas de drill.
  - Sigue los segmentadores de entidad.
- **Modelo:**
  - tabla calculada Cascada_Pasos;
  - medidas Cascada, Cascada Orden y Cascada Eje Mínimo (para que el eje no parta en 0 y se vean las variaciones);
  - medida Título Cascada.
- **Página "Tipo de ítem y ejecutor":** se quitó la tabla tipo de ítem × agrupación. Los dos gráficos ahora usan todo el alto de la página.
  - El de tipo de ítem se abre por agrupación (drill).
  - En el tooltip de ambos se ven el % del total y las líneas.

## Actualización 01-12-2026 · barras con monto y %, y tooltips

- **Colores de los gráficos de barras:** se aplican a sede, escuela / unidad, tipo de ítem y ejecutor. Presupuesto 2027 va en amarillo #F2B300 y Post Resolución 2026 en gris #9A9388. Antes salían en el azul por defecto del tema.
- **Etiqueta de la barra Presupuesto 2027:** muestra el monto y el % del total del gráfico, por ejemplo "10.645 · 34,7 %". El % se calcula sobre lo que muestra el gráfico. En sede no incluye Casa Central, porque el gráfico la excluye. Para esto se usa la medida oculta "Presupuesto 2027 etiqueta", que tiene una cadena de formato dinámica.
- **Tooltips de página** (páginas ocultas):
  - "Tooltip 2026-2027", para sede y escuela / unidad. Muestra Presupuesto 2027, Post Resolución 2026, la variación %, el % de ejecución 2026 y un gráfico por agrupación (2026 frente a 2027).
  - "Tooltip 2027", para tipo de ítem y ejecutor. Muestra Presupuesto 2027, el % del total, las solicitudes, las líneas y un gráfico por agrupación. No trae 2026 porque el CM 2026 no tiene tipo de ítem ni ejecutor.
- **Medidas nuevas:**
  - Presupuesto 2027 etiqueta;
  - Tooltip Título: nombre de lo que está bajo el mouse;
  - % del total 2027 (tooltip).

## Actualización 01-12-2026 · ajustes de tooltips y página de sede

- **Tooltips de página:** se corrigió el tipo de tooltip en los gráficos. Antes Power BI mostraba el tooltip estándar.
- **Cascada:** tiene su propio tooltip ("Tooltip cascada"), con Post Resolución 2026, Presupuesto 2027 y la variación en MM$ y en % del paso bajo el mouse. Ya no aparece el campo técnico "Orden".
- **Etiquetas:** sin decimales (el tema traía 1 decimal). El % usa coma decimal.
- **Presupuesto por sede:**
  - la tabla va a la izquierda y el gráfico a la derecha, como en escuela y unidad;
  - el gráfico tiene un alto mínimo por sede: si no caben todas, se desplaza.
  - El gráfico de escuela / unidad tiene el mismo ajuste.

## v2_7 · 02-dic-2026
- Hoja 1: se quitó el filtro Vigencia; filtros Sociedad, Agrupación y Sede.
- Todas las hojas: filtros y tablas usan Sociedad (IP / FD / Liceo) en vez de Entidad; IP por defecto. Modelo: Dim_Agrupacion[Sociedad] visible; Sociedad ordenada por Orden_Entidad en Dim_Agrupacion y Dim_Sociedad.
- Hoja 2 (sede): Escuela en 2.º lugar; el filtro muestra solo Tipo_Unidad = «Escuela» (sin unidades de Casa Central).
- Hoja 3 (escuela y unidad): Sede en 2.º lugar.
- Matrices de sede y de escuela/unidad: las 4 columnas del Resumen (Ejecución 2026, % ejec. 2026, Presupuesto 2027, Var. vs Post Res. 2026).
- Gráficos de barras: subtítulo que explica el rótulo «MM$ · % sobre el total 2027 del gráfico».
- Detalle de proyectos 2027: sin tarjetas; la tabla sube a y=196.
- Fondos 01 y 03–07 regenerados (gen_fondos_capex.py actualizado). Visuales retirados en _respaldo copia OPEX/quitado_v2_7. Respaldo previo: proyecto_dispositivo_02Dec_1827.tgz.

## v2_8 · 02-dic-2026
- Nueva hoja 05 «Maestra del presupuesto 2027» (a5e7e2027f0e1b2c3d05, fondo_02): una sola tabla a nivel de línea con Proyecto, Total del proyecto $, Sociedad, Sede, Escuela / unidad, Agrupación, Subagrupación, Ítem, Tipo de ítem, Cantidad, Ejecutor, Cuenta, OCO, ID y Monto de la línea $; ordenada por total del proyecto (desc.) y proyecto.
- Filtros: Sociedad (IP por defecto, sincronizado), Sede, Escuela (Tipo_Unidad = Escuela), Unidad (Tipo_Unidad = Unidad / dirección), Agrupación y Proyecto (con búsqueda).
- Medida nueva: Total del proyecto 2027 $ = CALCULATE([Presupuesto 2027 $], ALLSELECTED(), VALUES(Presupuesto_CAPEX_2027[Nombre_Solicitud])).
- Fondos renumerados: Detalle 2027 = 06, Detalle 2026 = 07, Conciliación = 08.

## v2_9 · 02-dic-2026 · auditoría Ejecución 2026 frente al Cuadro de Mando (SAP 02-12-2026)
- Resultado: las 1.823 OCO con ejecución en el BI cuadran al peso con el SAP del CM (Asignado y Real). Total SAP 28.943.309.728 = BI 23.594.158.936 + IP «NO T1» 4.509.680.371 (2 OCO) + sin matriz 839.470.421 (62 OCO).
- Decisión: las líneas IP «NO T1» (RT comprada en 2026 con Presupuesto 2027) siguen fuera de la Ejecución 2026 y se informan como ejecución anticipada del Presupuesto 2027. Las órdenes sin matriz quedan fuera (no sirven para comparar con 2027).
- Base_CAPEX_2026 (M, paso 5 «Enteros»): la ejecución (Asignado y Real) se reparte en pesos enteros; por OCO se trunca cada línea y el residuo va de a 1 peso a las líneas mayores. Cada OCO suma exacto el SAP.
- Ejecucion_SAP_2026: nueva columna En_IP_NO_T1 (OCO en líneas IP «NO T1» de CapexRegular26 IP +esp y FD).
- Control_Calidad: C10 se separa en C10a (ejecución anticipada del Presupuesto 2027, IP «NO T1») y C10b (órdenes sin matriz 2026).
- Respaldo previo: proyecto_dispositivo_02Dec_1851.tgz.

## v2_10 · 02-dic-2026
- Den movió la hoja Maestro a la posición 02 y la renombró «Maestro presupuesto 2027»; fondos 02–05 renumerados y con el título nuevo.
- La comparación es siempre contra la Ejecución 2026: matrices (Resumen, sede, escuela/unidad) usan «Var. vs Ejecución 2026»; gráficos de sede y escuela/unidad muestran Ejecución 2026 frente a Presupuesto 2027; tooltip 2026-2027 y cascada (Inicio = Ejecución 2026; pasos = P27 − Ejec. 2026).
- Filas sin presupuesto 2027: en las matrices de sede y escuela/unidad se agrupan en «Sin presupuesto 2027» (columnas calculadas Dim_Sede[Sede_2027] y Dim_Unidad[Unidad_2027], ordenadas al final); no se filtran, así que los totales no cambian. En los gráficos (sin total) se muestran solo categorías con presupuesto 2027.
- Subtítulos: textos cortos y en blanco sobre la franja oscura.
- Respaldo previo: proyecto_dispositivo_02Dec_1925.tgz.

## v2_11 · 02-dic-2026 · Resumen con formato de lámina, Radar incorporado y Maestro como página de detalle
- Resumen: matriz Agrupación → Subagrupación (abierta) con colores de la lámina «Resumen final» por medida (Resumen Fondo / Texto / Texto P27); título dinámico por sociedad (Resumen Entidad); rótulos Aprobado / Por aprobar; Titular 2027; mapa de árbol; cascada a la derecha; botón «Ver la selección en el Maestro».
- Dim_Agrupacion[Estado_Aprobacion]: regla de la lámina para el IP (Aprobado = SIS-ERP, RT, CAPE continuidad, CAPE y APCA; resto Por aprobar). FD y Liceo: «Sin clasificar» (por confirmar).
- Maestro: página de detalle (drillthrough) por Sociedad, Agrupación, Subagrupación, Sede, Unidad, Sede_2027 y Unidad_2027; botón volver.
- Sede: tabla + mapa de crecimiento (dispersión, sin Casa Central) + ranking de diferencias. Escuela: tabla + ranking. Tipo de ítem: barras a la izquierda + árbol de descomposición. Gráficos Ejec./P27 de sede y escuela retirados a _respaldo copia OPEX/quitado_v2_11.
- Medidas nuevas (carpeta 9. Interactivo): Dif. 2027 vs Ejec. 2026, Color dif. 2027, Titular 2027 y las del Resumen.
- Respaldo previo: proyecto_dispositivo_02Dec_2015.tgz.

## v2_12 · 02-dic-2026 · Aprobado / Por aprobar con Obras de Verano
- Regla (Den): Aprobado = IP SIS-ERP + RT + CAPE continuidad + Obras de Verano IP (4.482 MM$) y FD (611 MM$); todo lo demás Por aprobar (incluye CAPE y APCA salvo su ODV, y Liceo).
- Nueva tabla ODV_2027 (94 líneas por ID_Matriz), cruce de las láminas ODV con la Matriz 2027; detalle en 02. Documentacion/Cruce_ODV_2027.csv. Cuadre: FD 611,2; IP 4.461,1 (−20,9: Viña «Sillas CTA / Estudio de Sonido» 5,8 vs 15 y «Puntos eléctricos lockers» 0 vs 13 en la matriz).
- Presupuesto_CAPEX_2027: columnas Categoria_ODV y Aprobacion_2027. Rótulos Aprobado / Por aprobar del Resumen usan Aprobacion_2027. Dim_Agrupacion[Estado_Aprobacion] solo da el color de fila.
- Maestro: columnas Aprobación y Obra de verano.

## v2_13 · 02-dic-2026 · Marca ODV desde la matriz
- Den marcó las Obras de Verano en la matriz con el prefijo «ODV_» en Tipo_Item (94 líneas: IP 4.469,8; FD 611,2). Coincide con el cruce v2_12 en 93 líneas; difiere en Viña: entra la 1154 (instalación eléctrica set de TV, 8,7) y sale la 1126 (lockers, 0). IP −12,2 vs lámina = «Puntos eléctricos lockers» (13 en la lámina, 0 en la matriz).
- Presupuesto_CAPEX_2027 (M): Es_ODV = Tipo_Item empieza con «ODV_»; el prefijo se quita de Tipo_Item. Aprobacion_2027 usa Es_ODV. Categoria_ODV toma la categoría de lámina de ODV_2027 (si falta: «Sin categoría de lámina»).
- Respaldo previo: proyecto_dispositivo_02Dec_2118.tgz.

## v2_14 · 02-dic-2026 · Ajustes revisados en Power BI Desktop (control del equipo)
- Resumen: título, titular y rótulos Aprobado / Por aprobar como botones de texto dinámico (colores con literal entre comillas); botón negro al Maestro (Ctrl+clic en Desktop, clic normal en el servicio); mapa de árbol retirado; cascada a toda la columna derecha; tabla a 10 pt.
- Maestro: página de detalle solo por Agrupación y Subagrupación (Power BI exige que el visual de origen tenga todos los campos de detalle). Probado: Inversión Sedes → Directo llega filtrado.
- Sede: tabla + mapa de crecimiento + gráfico Ejecución 2026 vs Presupuesto 2027 (ranking retirado). Escuela: tabla a 910 px (cabe completa) + gráfico. Maestro: sin columnas Aprobación / Obra de verano (la tabla cabe con los anchos de Den).

## v2_15 · 02-dic-2026 · Filtro ODV, Maestro sin filtros, ejes legibles (revisado en Power BI Desktop)
- Filtro «Obra de verano» en Resumen, Maestro, Sede, Escuela y Tipo de ítem (sincronizado). Dim_ODV común a 2026 y 2027: 2027 = prefijo ODV_ en la matriz; 2026 = listas de ID Solicitud del Cuadro de Mando (47 solicitudes, 179 líneas). Probado: ODV IP 2027 = 4.470 MM$, Ejecución 2026 ODV = 3.764 MM$.
- Maestro: el botón de la izquierda aplica el marcador «Maestro sin filtros» (quita los filtros que deja el detalle). Probado.
- Botón al Maestro: negro con letra amarilla (sin selección) y amarillo con letra negra (con selección).
- Cascada: eje X a 8 pt; «Reposición Equip. Escuela» en los pasos; tabla del Resumen 940 px (Agrupación 330 px) y cascada 748 px.
- Sede: sin filas en cero (medida «Fila con datos»); totales sin cambio.
- Escuela: nombre a 200 px con ajuste de texto en la tabla; en el gráfico, nombre abreviado (Dim_Unidad[Unidad_Corta]) porque el eje de barras no ajusta texto.
- Rótulos Aprobado / Por aprobar muestran 0 cuando no hay monto. Script: 04. Formato/generador/patch_v215.py. Respaldo previo: proyecto_dispositivo_02Dec_2205.tgz.

## v2_16 · 11-dic-2026 · Franja de filtros, títulos centrados y tooltips en las tablas
- Todas las hojas:
  - la franja de filtros es más baja (y 86–158) y está más arriba;
  - los segmentadores quedan en y=114 con alto 38;
  - el contenido sube 26 px y gana ese alto abajo.
- Títulos: centrados en el área de contenido (centro x=1056). Fondos 01–08 regenerados con gen_fondos_capex.py (v2_16).
- Resumen:
  - la sociedad (Resumen Entidad) va centrada bajo el título;
  - Aprobado y Por aprobar usan colores tenues (#E8EDF2 / #FFF6DB);
  - filtro nuevo «Escuela / Unidad» (Dim_Unidad[Unidad], con búsqueda) después de Sede;
  - Obra de verano se corrió a x=1580.
- Sede y Escuela:
  - el tooltip de página pasa del gráfico de barras a la tabla;
  - el gráfico vuelve al tooltip normal;
  - en Sede se quitó el subtítulo del gráfico.
- Fichas de tooltip:
  - medida nueva «N° de proyectos 2027», que cuenta cada combinación nombre de solicitud + sede con monto;
  - en «Tooltip 2027» reemplaza a Solicitudes;
  - Tooltip Título reconoce Sede_2027 y Unidad_2027.
- Respaldo previo: proyecto_dispositivo_11dic_1210.tgz. Script: 04. Formato/generador/patch_v216.py.
- v2_16b · Hoja Sede: todas las sedes de la sociedad siempre visibles, cada una en su propia fila (fila por Dim_Sede[Sede], sin «Sin presupuesto 2027»).
  - Si un filtro de Agrupación, Subagrupación, Escuela u Obra de verano las deja sin monto, aparecen en 0.
  - Medidas nuevas: Sede visible (oculta), Ejecución 2026 (sede), Presupuesto 2027 (sede) y Presupuesto 2027 etiqueta (sede).
  - El filtro «Fila con datos» de la tabla se reemplazó por «Presupuesto 2027 (sede) no en blanco».
  - Casa Central sigue fuera, porque no es sede. Script: patch_v216b.py.

## v2_17 (11-dic-2026)

- Presupuesto_CAPEX_2027: nuevas columnas **Tipo_Item_Criterio** (texto tal cual la matriz, con prefijo ODV_) e **ID_Proyecto**. Tipo_Item se mantiene (sin prefijo ODV_).
- ID_Proyecto se lee del Excel si trae la columna; si no, se cruza por IDMatriz con la lista SharePoint Matriz_CAPEX_2027 (sitio SDPSub-direccindeProyectos). Script: 04. Formato/generador/patch_v217.py; respaldo previo en _respaldo copia OPEX/antes_v2_17_Presupuesto_CAPEX_2027.tmdl.

## v2_18 (11-dic-2026)

- Presupuesto_CAPEX_2027 deja de leer el Excel de 03. Fuentes y lee directo la lista SharePoint de la matriz (sitio SDPSub-direccindeProyectos, /Lists/Matriz_CAPEX_2027, Id f37e72e4-6930-43a5-9c5b-45c2876d5212; título actual «Matriz_CAPEX_27»). Reemplaza el cruce de v2_17.
- Nueva columna Estado_Linea. Fila_Origen = ID del elemento en la lista; Archivo_Origen = «Lista SharePoint Matriz_CAPEX_2027».
- Script: 04. Formato/generador/patch_v218.py; respaldo en _respaldo copia OPEX/antes_v2_18_Presupuesto_CAPEX_2027.tmdl.

## v2_19 (11-dic-2026)

- Hoja 2 (Maestro presupuesto 2027): la tabla pasa a matriz en formato tabular, sin subtotales y abierta en todos sus niveles; cada proyecto (y sede, escuela, subagrupación) aparece una sola vez. Se quita «Total del proyecto», se agregan «ID proyecto» y «Tipo de ítem» (Tipo_Item_Criterio) antes de Ítem; el monto de la línea queda en la última columna. Anchos ajustados para que quepa sin scroll horizontal (letra igual: 12 encabezados / 11 valores).
- Recuadro amarillo a la izquierda (c0a2d7e1f2027b0de019): al hacer clic en un proyecto muestra su total. Medidas nuevas «Tarjeta proyecto $» y «Tarjeta proyecto título».
- Hoja 5: el árbol abre por Ejecutor (nivel 1) y Tipo de ítem criterio (nivel 2, rama CC); Tipo_Item reemplazado por Tipo_Item_Criterio.
- ID_Proyecto vacío se muestra como «(sin ID)».
- Script: 04. Formato/generador/patch_v219.py; respaldo en _respaldo copia OPEX/proyecto_dispositivo_11dic_1710.tgz.
- Ajustes 14-dic (revisión en pantalla): matriz en presentación «Tabular» (objects.general.layout), título del recuadro en blanco y «$» sin espacio en «Tarjeta proyecto $». Guardado desde Power BI.
