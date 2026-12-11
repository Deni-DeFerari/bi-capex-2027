"""Extrae de las presentaciones al directorio las cifras CAPEX 2027 que el BI
muestra como "lámina" y con las que se concilia la matriz.

Uso:
    python extraer_laminas_capex.py <deck_IP.pptx> <deck_Fundacion_y_Liceo.pptx> <salida.xlsx>

Requiere: python-pptx, openpyxl  (pip install python-pptx openpyxl)

Qué lee (se ubica cada lámina por su título, no por su número):
  · IP      "PRESUPUESTO 2027 _ RESUMEN FINAL"      Ejecución 2025, Estimación cierre 2026 y
                                                    Presupuesto 2027 por agrupación y subagrupación.
  · IP      "Inversiones Pre Aprobadas"             solo las subagrupaciones que no están en el
                                                    resumen final (APCA 2026).
  · Liceo   "LICEO RENCA · POR APROBAR"             Presupuesto 2027.
  · Liceo   "PRESUPUESTO 2026 · LICEO RENCA"        Presupuesto 2026 y Cierre 2026.
  · FD      "FD · POR APROBAR"                      Presupuesto 2027 por agrupación (tablas).

SIS-ERP: la lámina SIS-ERP vigente es la imagen enviada el 27-11-2026, que todavía no está en
el deck. Sus cifras van en REEMPLAZOS y pisan las del deck. Cuando el deck traiga la lámina
nueva, dejar REEMPLAZOS = [] y volver a correr el script.

Salida: hoja "Laminas" con una fila por cifra (Sociedad, Agrupacion, Subagrupacion, Detalle,
Nivel, Escenario, Monto_MM, Lamina, Archivo, Origen) y hoja "Registro" con lo que se leyó.
Nivel 0 = total de la entidad, 1 = agrupación, 2 = subagrupación, 3 = detalle.
"""
import re
import sys
from pathlib import Path

from openpyxl import Workbook
from pptx import Presentation

# ─── Cifras que reemplazan al deck (MM$) ─────────────────────────────────────
REEMPLAZOS = [
    # (Sociedad, Agrupacion, Subagrupacion, Escenario, Monto_MM)
    ("IP", "Continuidad SIS-ERP", None, "Ejecución 2025", None),
    ("IP", "Continuidad SIS-ERP", None, "Estimación cierre 2026", 3765),
    ("IP", "Continuidad SIS-ERP", None, "Presupuesto 2027", 5466),
    ("IP", "Continuidad SIS-ERP", "SIS", "Estimación cierre 2026", 1293),
    ("IP", "Continuidad SIS-ERP", "SIS", "Presupuesto 2027", 2031),
    ("IP", "Continuidad SIS-ERP", "ERP", "Estimación cierre 2026", 2472),
    ("IP", "Continuidad SIS-ERP", "ERP", "Presupuesto 2027", 3435),
]
ORIGEN_REEMPLAZO = "Lámina SIS-ERP actualizada (imagen 27-11-2026)"

# Rótulos del deck que en el BI tienen otro nombre
RENOMBRAR = {
    "SIS (probable continuidad 2028)": "SIS",
    "Continuidad CAPE y APCA": "CAPE continuidad",
}

# Categorías de la matriz final (30-11-2026): (Sociedad, Agrupación, Subagrupación) de la
# lámina -> (Agrupación, Subagrupación) de la matriz. None en la subagrupación = la fila se
# deja solo al nivel de agrupación; "QUITAR" = la lámina no se puede llevar a la matriz final.
CATEGORIAS_FINALES = {
    ("IP", "Continuidad SIS-ERP", None): ("SIS-ERP", None),
    ("IP", "Continuidad SIS-ERP", "SIS"): ("SIS-ERP", "SIS"),
    ("IP", "Continuidad SIS-ERP", "ERP"): ("SIS-ERP", "ERP"),
    ("IP", "CAPE 2027", None): ("CAPE y APCA", None),
    ("IP", "CAPE 2027", "CAPE y APCA 2027"): "QUITAR",   # la matriz separa CAPE 2027 y APCA 2027
    ("Liceo", "Liceo Renca", "Solicitud Liceo"): ("Liceo Renca", "Directo"),
    ("Liceo", "Liceo Renca", "Infraestructura Casa Central (normalización)"): ("Liceo Renca", "Infraestructura (normalización)"),
    ("FD", "Infraestructura", "Continuidad proyectos 2026"): ("Infraestructura", "Continuidad"),
    ("FD", "Infraestructura", "Proyectos nuevos 2027"): "QUITAR",  # la matriz la abre en Directo e Infraestructura (normalización)
}

# Subagrupación que la lámina rotula igual que su agrupación
SUB_IGUAL = {"CAPE 2027": "CAPE y APCA 2027"}

IP, FD, LICEO = "IP", "FD", "Liceo"


# ─── utilidades ──────────────────────────────────────────────────────────────
def numero(txt):
    """'1.234' -> 1234 · '—' -> None · '1.292*' -> 1292."""
    t = (txt or "").strip().replace("*", "").replace(" ", "")
    if t in ("", "—", "–", "-"):
        return None
    if re.fullmatch(r"-?\d{1,3}(\.\d{3})*(,\d+)?", t):
        return float(t.replace(".", "").replace(",", "."))
    return "NO_NUM"


def formas(shapes):
    for sh in shapes:
        if sh.shape_type == 6:  # grupo
            yield from formas(sh.shapes)
        else:
            yield sh


def textos(slide):
    """[(top_pt, left_pt, texto)] de los cuadros de texto de la lámina."""
    out = []
    for sh in formas(slide.shapes):
        if sh.has_text_frame and sh.text_frame.text.strip() and sh.top is not None:
            out.append((sh.top / 12700, sh.left / 12700, sh.text_frame.text.strip().replace("\n", " ")))
    return out


def buscar(prs, *claves):
    for i, s in enumerate(prs.slides, 1):
        txt = " ".join(t for _, _, t in textos(s)).upper()
        if all(c.upper() in txt for c in claves):
            return i, s
    raise SystemExit(f"No se encontró la lámina con: {claves}")


def filas_por_posicion(slide, encabezados):
    """Arma filas con los cuadros que comparten la misma altura.

    encabezados: {texto del encabezado: escenario}. Devuelve [(nivel_x, rotulo, {escenario: valor})].
    """
    tx = textos(slide)
    cols = {}
    for top, left, t in tx:
        for h, esc in encabezados.items():
            if t.upper().startswith(h.upper()):
                cols[esc] = (top, left)
    if len(cols) != len(encabezados):
        raise SystemExit(f"Encabezados no encontrados: {set(encabezados.values()) - set(cols)}")
    y_head = min(v[0] for v in cols.values())
    x_min = min(v[1] for v in cols.values())
    filas = {}
    for top, left, t in tx:
        if top <= y_head + 2:
            continue
        clave = round(top / 4)
        filas.setdefault(clave, []).append((top, left, t))
    out = []
    for clave in sorted(filas):
        celdas = filas[clave]
        rot = [c for c in celdas if c[1] < x_min - 20]
        if not rot:
            continue
        rot = min(rot, key=lambda c: c[1])
        vals = {}
        for top, left, t in celdas:
            for esc, (_, lx) in cols.items():
                if abs(left - lx) < 25:
                    vals[esc] = numero(t)
        if vals:
            out.append((rot[1], rot[2], vals))
    return out


def tablas(slide):
    for sh in formas(slide.shapes):
        if sh.has_table:
            yield [[c.text.strip() for c in r.cells] for r in sh.table.rows]


# ─── lectura ─────────────────────────────────────────────────────────────────
def leer(deck_ip, deck_fl):
    filas, registro = [], []
    p_ip, p_fl = Presentation(deck_ip), Presentation(deck_fl)
    n_ip, n_fl = Path(deck_ip).name, Path(deck_fl).name

    def agregar(soc, agr, sub, det, niv, esc, monto, lam, arch, origen="Lámina"):
        filas.append([soc, agr, sub, det, niv, esc, monto, lam, arch, origen])

    # IP · resumen final
    lam, s = buscar(p_ip, "RESUMEN FINAL", "Ejecución 2025")
    enc = {"Ejecución 2025": "Ejecución 2025", "Estimación cierre 2026": "Estimación cierre 2026",
           "Presupuesto 2027": "Presupuesto 2027"}
    x1 = None
    agr = None
    for x, rot, vals in filas_por_posicion(s, enc):
        rot = RENOMBRAR.get(rot, rot)
        x1 = x if x1 is None else min(x1, x)
        registro.append([n_ip, lam, rot, str(vals)])
        if rot.upper().startswith("TOTAL"):
            for esc, v in vals.items():
                if v is not None:
                    agregar(IP, "Total", None, None, 0, esc, v, lam, n_ip, "Total de la lámina")
            continue
        nivel = 1 if x - x1 < 10 else 2
        if nivel == 1:
            agr = rot
            sub = None
        else:
            sub = rot
            if sub == agr:  # "CAPE 2027" dentro de "CAPE 2027": en el BI es "CAPE y APCA 2027"
                sub = SUB_IGUAL.get(agr, sub)
        for esc, v in vals.items():
            if v is not None:
                agregar(IP, agr, sub, None, nivel, esc, v, lam, n_ip)
    resumen = {(r[1], r[2]) for r in filas if r[0] == IP}

    # IP · pre aprobadas: solo lo que no esté en el resumen final
    lam, s = buscar(p_ip, "Inversiones Pre Aprobadas")
    enc = {"Estimación cierre 2026": "Estimación cierre 2026", "Presupuesto 2027": "Presupuesto 2027"}
    agr = None
    for x, rot, vals in filas_por_posicion(s, enc):
        rot = RENOMBRAR.get(rot, rot)
        registro.append([n_ip, lam, rot, str(vals)])
        if rot.upper().startswith("TOTAL"):
            continue
        if x < 90:
            agr = rot
            continue
        if (agr, rot) in resumen:
            continue
        for esc, v in vals.items():
            if v is not None:
                agregar(IP, agr, rot, None, 2, esc, v, lam, n_ip)

    # IP · agrupaciones sin subagrupación en la lámina: la subagrupación es la misma
    con_sub = {r[1] for r in filas if r[0] == IP and r[4] == 2}
    for r in [r for r in filas if r[0] == IP and r[4] == 1]:
        if r[1] not in con_sub and r[1] != "Continuidad SIS-ERP":
            agregar(IP, r[1], r[1], None, 2, r[5], r[6], r[7], r[8], "Igual a la agrupación")

    # Liceo · 2027
    lam, s = buscar(p_fl, "LICEO RENCA", "POR APROBAR")
    for x, rot, vals in filas_por_posicion(s, {"Presupuesto 2027": "Presupuesto 2027"}):
        registro.append([n_fl, lam, rot, str(vals)])
        if rot.upper().startswith("TOTAL"):
            agregar(LICEO, "Total", None, None, 0, "Presupuesto 2027", vals["Presupuesto 2027"], lam, n_fl, "Total de la lámina")
        elif rot != "Agrupación":
            agregar(LICEO, "Liceo Renca", rot, None, 2, "Presupuesto 2027", vals["Presupuesto 2027"], lam, n_fl)

    # Liceo · 2026
    lam, s = buscar(p_fl, "PRESUPUESTO 2026", "LICEO RENCA", "Cierre 2026")
    for x, rot, vals in filas_por_posicion(s, {"Presupuesto 2026": "Presupuesto 2026", "Cierre 2026 MM": "Estimación cierre 2026"}):
        registro.append([n_fl, lam, rot, str(vals)])
        for esc, v in vals.items():
            if v is None:
                continue
            if rot.upper().startswith("TOTAL"):
                agregar(LICEO, "Total", None, None, 0, esc, v, lam, n_fl, "Total de la lámina")
            else:
                agregar(LICEO, "Liceo Renca", rot, None, 2, esc, v, lam, n_fl)

    # FD · tablas de la lámina "POR APROBAR"
    lam, s = buscar(p_fl, "FD", "POR APROBAR")
    for t in tablas(s):
        for fila in t[1:]:
            rot, monto = fila[1], numero(fila[-1])
            registro.append([n_fl, lam, rot, str(monto)])
            if rot.upper().startswith("TOTAL"):
                agregar(FD, "Infraestructura", "Proyectos nuevos 2027", None, 2, "Presupuesto 2027", monto, lam, n_fl, "Total de la tabla")
            elif "Continuidad" in rot:
                agregar(FD, "Infraestructura", "Continuidad proyectos 2026", "Continuidad", 3, "Presupuesto 2027", monto, lam, n_fl)
                agregar(FD, "Infraestructura", "Continuidad proyectos 2026", None, 2, "Presupuesto 2027", monto, lam, n_fl)
            else:
                agregar(FD, "Infraestructura", "Proyectos nuevos 2027", rot, 3, "Presupuesto 2027", monto, lam, n_fl)

    # SIS-ERP: reemplazos de la lámina actualizada
    for soc, agr, sub, esc, v in REEMPLAZOS:
        niv = 1 if sub is None else 2
        filas[:] = [r for r in filas if not (r[0] == soc and r[1] == agr and r[2] == sub and r[5] == esc)]
        if v is not None:
            agregar(soc, agr, sub, None, niv, esc, v, None, "Imagen", ORIGEN_REEMPLAZO)

    # Niveles que faltan: se suman desde abajo (Liceo y FD no traen fila de agrupación)
    for soc, agr in {(r[0], r[1]) for r in filas if r[4] == 2 and r[0] in (LICEO, FD)}:
        for esc in {r[5] for r in filas if r[0] == soc and r[1] == agr and r[4] == 2}:
            if not any(r[0] == soc and r[1] == agr and r[4] == 1 and r[5] == esc for r in filas):
                tot = sum(r[6] for r in filas if r[0] == soc and r[1] == agr and r[4] == 2 and r[5] == esc)
                agregar(soc, agr, None, None, 1, esc, tot, None, None, "Suma de la lámina")

    # Totales: el IP se recalcula con SIS-ERP actualizado; FD no trae total en la lámina
    for soc in (IP, FD, LICEO):
        for esc in {r[5] for r in filas if r[0] == soc and r[4] == 1}:
            suma = sum(r[6] for r in filas if r[0] == soc and r[4] == 1 and r[5] == esc)
            prev = [r for r in filas if r[0] == soc and r[4] == 0 and r[5] == esc]
            if prev:
                registro.append([soc, esc, "total de la lámina", f"{prev[0][6]:.0f} · suma de agrupaciones {suma:.0f}"])
            filas[:] = [r for r in filas if not (r[0] == soc and r[4] == 0 and r[5] == esc)]
            origen = "Total de la lámina" if prev and abs(prev[0][6] - suma) <= 1 else "Suma de agrupaciones"
            agregar(soc, "Total", None, None, 0, esc, suma, prev[0][7] if prev else None,
                    prev[0][8] if prev else None, origen)
    # Categorías de la matriz final
    finales = []
    for f in filas:
        clave = (f[0], f[1], f[2])
        destino = CATEGORIAS_FINALES.get(clave, (f[1], f[2]))
        if destino == "QUITAR":
            registro.append([f[0], f[5], f"{f[1]} · {f[2]} · {f[3]}", "no se lleva a la matriz final"])
            continue
        finales.append([f[0], destino[0], destino[1]] + f[3:])
    return finales, registro


def main():
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    filas, registro = leer(sys.argv[1], sys.argv[2])
    wb = Workbook()
    ws = wb.active
    ws.title = "Laminas"
    ws.append(["Sociedad", "Agrupacion", "Subagrupacion", "Detalle", "Nivel", "Escenario",
               "Monto_MM", "Lamina", "Archivo", "Origen"])
    for f in sorted(filas, key=lambda r: (r[0], r[4], str(r[1]), str(r[2]), str(r[3]), r[5])):
        ws.append(f)
    wr = wb.create_sheet("Registro")
    wr.append(["Archivo", "Lámina", "Rótulo", "Valores leídos"])
    for r in registro:
        wr.append(r)
    wb.save(sys.argv[3])
    print(f"{len(filas)} cifras -> {sys.argv[3]}")


if __name__ == "__main__":
    main()
