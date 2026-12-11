# BI Presupuesto Operacional 2027 · versión 5

## Cómo abrirlo

1. Descomprimir en una carpeta nueva (`BI OPEX v5`), sin mezclar con la versión anterior.
2. Abrir `BI OPEX 2027.pbip`.
3. Inicio → Actualizar. Pide credenciales del OneDrive (libro del presupuesto) y del sitio `vreg-daff` (maestro de CeCo).
4. Archivo → Guardar como → .pbix.

## Páginas

| # | Página | Láminas |
|---|---|---|
| 1 | Resultado consolidado: Instituto Profesional, Liceo, Fundación y P&S por separado | 5 y 6 · Liceo 3 · Fundación 12 · P&S 14 |
| 2 | Resultado IP por vicerrectoría, unidad, grupo de cuenta y cuenta | 6 a 18 |
| 3 | Margen por vicerrectoría, dirección y escuela, y por sede, con la lámina de la selección | 20 a 40 y 42 a 60 |
| 4 | Liceo, Fundación y P&S, con detalle por cuenta | Liceo 3 a 7 · Fundación 12 · P&S 14 |
| 5 | Detalle de partidas (drill-through) | — |
| 6 | Conciliación con la lámina 6 y control de calidad | — |

## Cuadratura

Se verificaron 153 comparaciones contra ambas presentaciones: 151 cuadran a ±1 MM$.

- **Láminas 5 y 6:** cuadran en los 4 escenarios.
- **Láminas 7 a 16:** cuadran.
- **Láminas 20 a 40:** cuadran, salvo la 21.
- **Láminas 42 a 60:** cuadran en resultado operacional, margen y resultado tras distribuidos.
- **Liceo, Fundación y P&S:** cuadran.

Las 2 que no cuadran son de la lámina 21 (VREG). Queda en revisión y el BI usa la base.

## Fuentes y criterios

- **Rectoría:** las 8 celdas #REF! del libro (Costo Planta 2027, CeCo 1) toman el monto de la tabla dinámica TD VR: 250.811.599. Quedan marcadas como corregidas y dejan de aplicarse cuando se repare el libro.
- **Provisiones centrales:** Beca Materiales y Plan Estratégico se cargan a mano con los montos de la lámina 6.
- **Liceo, Fundación y P&S:** cifras de su presentación, porque el libro no trae su base. Las diferencias de redondeo entre las láminas 4 a 7 y la lámina 3 quedan como "Redondeo de la lámina".
- **Láminas de sede:** excluyen el cargo distribuido de RFID de bibliotecas (sub unidad DDA_SDAD_BIBLIO_RFID), igual que la presentación.
- **Vicerrectoría / Dirección:** una fila por lámina, al mismo nivel: vicerrectorías y direcciones (láminas 20 a 31, desde NUEVA MACRO UNIDAD), escuelas (láminas 32 a 40, desde MACRO) y Sedes (láminas 42 a 60). Vicerrectoría Académica es solo la lámina 20 (−13.039 en 2027), sin escuelas ni Educación Continua.
- **Filas sin lámina, aparte:** Educación Continua (unidad de la VRA en el segmento Educación Continua), Campus Virtual (FOL; NUEVA MACRO UNIDAD DGEO) y Consejeros. Provisiones centrales sigue como fila propia.

## Diferencias con lo presentado

| Lámina | Diferencia | Criterio |
|---|---|---|
| 10 | Ingresos, Estimación cierre 2026: la lámina dice 306.610 y la base 308.613 | Error de la lámina; el BI sigue la tabla dinámica |
| 12 | Costo Docente 2027: la lámina dice 94.035 y la base 94.034 | Error de la lámina (su detalle suma 94.032) |
| 21 | VREG: el resultado de la lámina no suma su Costo Planta ni todo su Gasto General | En revisión; el BI usa la base |

## Pendientes en el origen

1. Reparar las 8 celdas #REF! de Rectoría en el libro.
2. Incorporar al libro la base de Liceo, Fundación y P&S.
3. Confirmar si Beca Materiales y Plan Estratégico entran al libro.
4. Aclarar la regla de la lámina 21 (VREG).
5. Completar NUEVA UNIDAD (5.004 líneas 2027 sin asignar) y Macro Unidad en Estimación cierre 2026 (925 líneas).
