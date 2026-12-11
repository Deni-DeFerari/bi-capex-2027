# BI CAPEX 2027 · estado del avance (27-11-2026, 17:10)

El BI todavía no está armado. Esta carpeta guarda lo hecho para retomarlo.
La copia del BI OPEX sigue intacta en la carpeta BI CAPEX y está respaldada en
`_respaldo copia OPEX/copia_OPEX_original.tgz`.

## Decisiones tomadas (validadas por Fabio)

| Tema | Decisión |
|---|---|
| Qué es el BI | Presupuesto CAPEX 2027 para el directorio, con la misma lógica del BI OPEX 2027. Se construye reemplazando la copia del OPEX |
| Monto 2027 | Columna Post_Resolucion de `Matriz_CAPEX_2027_v12-Subida_a_Sharepoint.xlsx` (antes Presupuesto_Control). Suma 20.839 MM$ |
| Comparación | Post Resolución 2026 y Ejecución 2026 del Cuadro de Mando contra el Presupuesto 2027. Ejecución = Asignado SAP (real + comprometido) |
| Datos 2026 | Se actualizan en vivo desde las mismas fuentes SharePoint del CM: matrices 2026, BBDD CAPE y capex.txt |
| Entidades | Selector IP · FD · Liceo. Campus Virtual queda dentro del IP |
| SIS-ERP 2027 | Desde la imagen de la lámina actualizada: 5.466 MM$ (SIS 2.031, ERP 3.435) y estimación de cierre 2026 de 3.765 MM$. La matriz lo trae en 0 |
| SIS-ERP 2026 | Desde el CM |
| Columnas de lámina | Ejecución 2025 y Estimación cierre 2026 se leen de la presentación con un script, no se escriben a mano |
| Bitácora | Sin página propia |
| Equivalencias 2026 → 2027 | Validadas. Los switches van como agrupación propia. Centralizado = Inversión Sedes ejecutada por CC |

## Cuadratura de la matriz contra las láminas (Presupuesto 2027, MM$)

Cuadra a ±1 MM$: RT 4.259, CAPE continuidad 1.292, CAPE 2027 686, Reposición 1.061,
Inversión Sedes 6.956, Corporativo 1.906/1.907, IP sin SIS-ERP 16.160, FD 3.849 y Liceo 525.
La única diferencia es Campus Virtual (304), que está en la matriz pero no en las láminas.

## Lo que ya está hecho

- `04. Formato/extraer_laminas_capex.py`: lee las dos presentaciones y genera
  `03. Fuentes/Cifras_Presentacion_CAPEX_2027.xlsx` (81 cifras). Tiene los reemplazos de SIS-ERP.
- `04. Formato/gen_fondos_capex.py`: genera los fondos. Ya están generados en `_en construccion/fondos`.
- `03. Fuentes`: la matriz cuadrada y las dos presentaciones.
- `_en construccion/scripts/`
  - `m_code.py`: todo el M. Incluye las 6 consultas del CM 2026 copiadas, con el estado de proyecto quitado de CAPE & APCA.
  - `build_model.py`: genera el modelo TMDL.
  - `ref.py`: implementación de referencia en Python, sirve para obtener las cifras esperadas.
- `_en construccion/SemanticModel_borrador/`: borrador del modelo, con 14 tablas, 28 medidas y 11 relaciones.
  - Hechos: Presupuesto_CAPEX_2027, Base_CAPEX_2026.
  - Apoyo: Cifras_Presentacion, Ejecucion_SAP_2026, Fecha_SAP.
  - Dimensiones: Dim_Sociedad, Dim_Agrupacion (agrupación > subagrupación > detalle), Dim_Sede, Dim_Unidad.
  - Plan_Mensual_2027, Conciliacion_Laminas y Control_Calidad (13 chequeos).
- `_en construccion/referencia/consultas_M_CM2026.json`: el M del Cuadro de Mando 2026.pbix del 19-11.

## Cifras esperadas del modelo (las calculó ref.py)

- **2027:** IP 21.931 (incluye SIS-ERP 5.466 y Campus Virtual 304) · FD 3.849 · Liceo 526.
- **2026, Post Resolución / Ejecución:** IP 40.093 / 23.851 · FD 3.566 / 2.096 · Liceo 420 / 420.
- **Total 2026:** Post Resolución 44.079 / Ejecución 26.367. La diferencia con la ejecución SAP total (27.061) son 694 MM$ de OCOs que no están en ninguna matriz; lo informa el control C10.

## Pendiente

1. **Revisar el borrador del modelo antes de usarlo:**
   - En `scripts/build_model.py`, las rutas apuntan a la sesión anterior (`/home/claude/...`). Hay que cambiarlas por las de esta carpeta, y `m_code.py` lee `referencia/consultas_M_CM2026.json`.
   - Hay que revisar la sintaxis DAX y M. Nada de esto se ha abierto todavía en Power BI.
2. **Informe:** 8 páginas (los fondos ya están):
   1. Resumen CAPEX 2027
   2. Comparación 2026 - 2027 por agrupación
   3. Presupuesto por sede
   4. Presupuesto por escuela y unidad
   5. Tipo de ítem, ejecutor y plan mensual
   6. Detalle de partidas 2027
   7. Detalle de partidas 2026
   8. Conciliación y control

   Se usan como plantilla los visuales del OPEX (matriz, tarjeta, segmentador, navegador, botón volver).
3. **Reemplazar la copia del OPEX:**
   - Renombrar a BI CAPEX 2027 el .pbip, el .Report y el .SemanticModel.
   - Mover las fuentes del OPEX y la matriz v12 anterior (no cuadrada) a `_respaldo copia OPEX`.
4. **Verificar en Power BI Desktop:**
   - Abrir el modelo y actualizarlo.
   - Revisar el control de calidad y la conciliación.
   - Comparar las cifras con las esperadas de arriba.
5. **Validar con Fabio la homologación de escuelas.** Está en fnUnidad, en m_code.py:
   - las dos variantes de "Escuela de Ingeniería, …" pasan a "Escuela de Ingeniería y Recursos Naturales";
   - "Turismo y Hotelería" pasa a "Turismo y Hospitalidad";
   - "Dirección General de Admisión, Comunicaciones y Extensión" pasa a la forma 2027, sin coma.
6. **Documentación:** escribir `02. Documentacion/Entrega_v1.md`.
