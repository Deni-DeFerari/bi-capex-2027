import matplotlib.pyplot as plt
try:
    # Cascada Cierre 2026 -> Ppto 2027 por Vicerrectoria / Direccion (visual de Python).
    # Columnas del dataset, en orden: Vicerrectoria/Direccion, Unidad, Grupo de cuenta,
    # Cierre 2026, Ppto 2027, Abrir paso, Abrir detalle.
    import textwrap
    import pandas as pd
    import matplotlib.pyplot as plt

    NEGRO, AMARILLO, GRIS, CONECTOR = "#1B1A17", "#F2B300", "#9A9388", "#BDB7AC"
    OTRAS = "Otras unidades"

    df = dataset.copy()
    c = list(df.columns)
    df = df.rename(columns={c[0]: "VR", c[1]: "Unidad", c[2]: "Grupo", c[3]: "C", c[4]: "P", c[5]: "AP", c[6]: "AD"})
    for k in ("C", "P"):
        df[k] = pd.to_numeric(df[k], errors="coerce").fillna(0.0)
    abrir_paso = str(df["AP"].dropna().iloc[0]) if df["AP"].notna().any() else ""
    abrir_det = str(df["AD"].dropna().iloc[0]) if df["AD"].notna().any() else ""
    abrir_paso = "" if abrir_paso == "nan" else abrir_paso
    abrir_det = "" if abrir_det == "nan" else abrir_det
    for k in ("VR", "Unidad", "Grupo"):
        df[k] = df[k].fillna("(Sin asignar)").astype(str)
    df["D"] = df["P"] - df["C"]


    def miles(v, signo=False):
        t = f"{abs(v):,.0f}".replace(",", ".")
        if signo:
            return ("+" if v > 0 else "-" if v < 0 else "") + t
        return ("-" if v < 0 else "") + t


    def recortar(serie, padre, maximo=8):
        """Pasos propios para lo que suma el 80 % de la variaci\u00f3n absoluta (m\u00e1ximo 8); el resto en un paso."""
        serie = serie[serie.round(0) != 0]
        orden = serie.abs().sort_values(ascending=False)
        total = orden.sum(); acum = 0; propios = []
        for k, a in orden.items():
            if acum < 0.8 * total and len(propios) < maximo:
                propios.append(k); acum += a
        pasos = [(k, serie[k]) for k in propios]
        resto = serie.drop(propios).sum() if len(propios) < len(serie) else 0
        if round(resto) != 0:
            pasos.append((f"Resto de {padre}", resto))
        return pasos


    def cascada(ax, inicio, pasos, fin):
        """inicio, fin: (etiqueta, valor). pasos: lista de (etiqueta, variaci\u00f3n)."""
        etiquetas = [inicio[0]] + [p[0] for p in pasos] + [fin[0]]
        niveles, bases, alturas, colores, textos = [], [], [], [], []
        acum = inicio[1]
        bases.append(0); alturas.append(inicio[1]); colores.append(NEGRO); textos.append(miles(inicio[1]))
        niveles.append(acum)
        for _, d in pasos:
            bases.append(acum); alturas.append(d); colores.append(AMARILLO if d >= 0 else GRIS)
            textos.append(miles(d, True)); acum += d; niveles.append(acum)
        bases.append(0); alturas.append(fin[1]); colores.append(NEGRO); textos.append(miles(fin[1]))
        x = range(len(etiquetas))
        ax.bar(x, alturas, bottom=bases, color=colores, width=0.66, zorder=2)
        # conectores horizontales entre el final de una barra y el inicio de la siguiente
        for i in range(len(etiquetas) - 1):
            y = niveles[i] if i < len(niveles) else fin[1]
            ax.plot([i + 0.33, i + 1 - 0.33], [y, y], color=CONECTOR, linewidth=1, zorder=1)
        tops = [max(b, b + h) for b, h in zip(bases, alturas)]
        lows = [min(b, b + h) for b, h in zip(bases, alturas)]
        lo, hi = min(lows + [0]), max(tops + [0])
        todo_pos = min(lows) > 0
        if todo_pos:   # no a escala, como en las laminas 8 y 9
            lo = max(0, min(lows) - (max(tops) - min(lows)) * 0.6)
        rango = (hi - lo) or 1
        ax.set_ylim(lo, hi + rango * 0.12)
        for i, (b, h, t) in enumerate(zip(bases, alturas, textos)):
            arriba = (b + h) >= b if i not in (0, len(etiquetas) - 1) else h >= 0
            y = max(b, b + h) if arriba else min(b, b + h)
            ax.text(i, y + (rango * 0.015 if arriba else -rango * 0.015), t, ha="center",
                    va="bottom" if arriba else "top", fontsize=9 if len(etiquetas) <= 14 else 7.5, color=NEGRO)
        ax.set_xticks(list(x))
        n = len(etiquetas)
        ancho = 16 if n <= 12 else 12 if n <= 18 else 9
        ax.set_xticklabels(["\n".join(textwrap.wrap(e, ancho, break_long_words=False)) for e in etiquetas], fontsize=8 if n <= 14 else 7, color="#4A4740")
        for s in ax.spines.values():
            s.set_visible(False)
        ax.yaxis.set_visible(False)
        ax.tick_params(axis="x", length=0)


    fig, ax = plt.subplots()
    fig.patch.set_facecolor("white")
    if df.empty or (df["C"] == 0).all() and (df["P"] == 0).all():
        ax.axis("off"); ax.text(0.5, 0.5, "Sin datos para la selecci\u00f3n", ha="center", va="center", color=NEGRO)
    else:
        inicio = df["C"].sum(); fin = df["P"].sum()
        # Regla 80/20 con el valor elegido y los filtros
        por_vr = df.groupby("VR")["D"].sum()
        por_vr = por_vr[por_vr != 0]
        orden = por_vr.abs().sort_values(ascending=False)
        total = orden.sum(); acum = 0; propias = []
        for vr, a in orden.items():
            if acum < 0.8 * total:
                propias.append(vr); acum += a
        otras = [v for v in orden.index if v not in propias]
        # Pasos de primer nivel
        if abrir_paso and abrir_paso not in propias and abrir_paso != OTRAS and abrir_paso in otras:
            abrir_det, abrir_paso = abrir_paso, OTRAS     # se eligio una unidad que esta dentro de Otras
        pasos = []

        def abrir(sub, nivel_hijo, nombre_abierto, nivel_nieto, padre):
            """Pasos de los hijos de un paso abierto; el hijo elegido se abre en sus nietos."""
            out = []
            for h, v in recortar(sub.groupby(nivel_hijo)["D"].sum(), padre):
                if nombre_abierto and h == nombre_abierto and nivel_nieto:
                    out += recortar(sub[sub[nivel_hijo] == h].groupby(nivel_nieto)["D"].sum(), h)
                else:
                    out.append((h, v))
            return out

        for vr in propias:
            if vr == abrir_paso:
                pasos += abrir(df[df["VR"] == vr], "Unidad", abrir_det, "Grupo", vr)
            else:
                pasos.append((vr, por_vr[vr]))
        if otras:
            if abrir_paso == OTRAS:
                pasos += abrir(df[df["VR"].isin(otras)], "VR", abrir_det, "Grupo", OTRAS.lower())
            else:
                pasos.append((OTRAS, por_vr[otras].sum()))
        cascada(ax, ("Cierre 2026", inicio), pasos, ("Ppto 2027", fin))
    plt.tight_layout()
    plt.show()

except Exception:
    import traceback
    plt.close("all")
    fig = plt.figure()
    fig.text(0.01, 0.99, "Error en el script de Python:\n\n" + traceback.format_exc()[-1800:], va="top", ha="left", fontsize=7, family="monospace", wrap=True)
    plt.show()
