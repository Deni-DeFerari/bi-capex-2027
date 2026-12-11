# Generador del BI CAPEX 2027

Scripts que generaron el modelo y el informe. Solo hacen falta si se quiere regenerar todo; los cambios chicos se hacen directo en Power BI Desktop.

    python build_model.py  "<salida>/BI CAPEX 2027.SemanticModel"
    python build_report.py "<carpeta BI OPEX 2027.Report del respaldo>" "<carpeta con fondo_01..08.png>" "<salida>/BI CAPEX 2027.Report"
    python lectura.py      "<salida>/01. Modelo"
    python verify.py       "<modelo>" "<informe>"     # revisa que cada campo del informe exista en el modelo

- m_code.py: todo el M (lee consultas_M_CM2026.json, el M del Cuadro de Mando 2026 del 19-11-2026).
- Si se regenera, se pisan los cambios hechos a mano en Power BI Desktop.
