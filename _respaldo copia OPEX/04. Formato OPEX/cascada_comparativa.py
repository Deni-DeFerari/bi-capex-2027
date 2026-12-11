import matplotlib.pyplot as plt
try:
    # Cascada entre dos unidades (visual de Python): parte en la variacion Cierre 2026 -> Ppto 2027
    # de la primera unidad, explica la diferencia por agrupacion y termina en la segunda.
    # Columnas del dataset, en orden: Codigo agrupacion, Agrupacion, Orden grupo, Grupo de cuenta,
    # Cuenta, Variacion A, Variacion B, Nombre A, Nombre B, Abrir agrupacion, Abrir grupo.
    import textwrap
    import pandas as pd
    import matplotlib.pyplot as plt

    NEGRO, AMARILLO, GRIS, CONECTOR = "#1B1A17", "#F2B300", "#9A9388", "#BDB7AC"

    df = dataset.copy()
    c = list(df.columns)
    df = df.rename(columns={c[0]: "Cod", c[1]: "Agr", c[2]: "OD", c[3]: "Grupo", c[4]: "Cuenta", c[5]: "A",
                            c[6]: "B", c[7]: "NA", c[8]: "NB", c[9]: "AA", c[10]: "AG"})
    for k in ("A", "B", "OD"):
        df[k] = pd.to_numeric(df[k], errors="coerce").fillna(0.0)
    val = lambda k: ("" if df[k].dropna().empty or str(df[k].dropna().iloc[0]) == "nan" else str(df[k].dropna().iloc[0]))
    nombre_a, nombre_b, abrir_agr, abrir_gr = val("NA"), val("NB"), val("AA"), val("AG")
    for k in ("Cod", "Agr", "Grupo", "Cuenta"):
        df[k] = df[k].fillna("(Sin asignar)").astype(str)
    df["D"] = df["B"] - df["A"]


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
        etiquetas = [inicio[0]] + [p[0] for p in pasos] + [fin[0]]
        niveles, bases, alturas, colores, textos = [], [], [], [], []
        acum = inicio[1]
        bases.append(0); alturas.append(inicio[1]); colores.append(NEGRO); textos.append(miles(inicio[1], True))
        niveles.append(acum)
        for _, d in pasos:
            bases.append(acum); alturas.append(d); colores.append(AMARILLO if d >= 0 else GRIS)
            textos.append(miles(d, True)); acum += d; niveles.append(acum)
        bases.append(0); alturas.append(fin[1]); colores.append(NEGRO); textos.append(miles(fin[1], True))
        x = range(len(etiquetas))
        ax.bar(x, alturas, bottom=bases, color=colores, width=0.66, zorder=2)
        for i in range(len(etiquetas) - 1):
            ax.plot([i + 0.33, i + 1 - 0.33], [niveles[i]] * 2 if i < len(niveles) else [fin[1]] * 2,
                    color=CONECTOR, linewidth=1, zorder=1)
        tops = [max(b, b + h) for b, h in zip(bases, alturas)]
        lows = [min(b, b + h) for b, h in zip(bases, alturas)]
        lo, hi = min(lows + [0]), max(tops + [0])
        rango = (hi - lo) or 1
        ax.set_ylim(lo - rango * 0.08, hi + rango * 0.12)
        ax.axhline(0, color=CONECTOR, linewidth=0.8, zorder=0)
        for i, (b, h, t) in enumerate(zip(bases, alturas, textos)):
            arriba = h >= 0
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
    if df.empty or (df["A"] == 0).all() and (df["B"] == 0).all():
        ax.axis("off"); ax.text(0.5, 0.5, "Seleccione dos unidades a comparar", ha="center", va="center", color=NEGRO)
    else:
        pasos = []
        agrs = df.groupby(["Cod", "Agr"])["D"].sum().reset_index().sort_values("Cod")
        for _, r in agrs.iterrows():
            if abrir_agr and r["Agr"] == abrir_agr:
                sub = df[df["Agr"] == r["Agr"]]
                grs = sub.groupby(["OD", "Grupo"])["D"].sum().reset_index().sort_values(["OD", "Grupo"])
                for _, g in grs.iterrows():
                    if abrir_gr and g["Grupo"] == abrir_gr:
                        pasos += recortar(sub[sub["Grupo"] == g["Grupo"]].groupby("Cuenta")["D"].sum(), g["Grupo"])
                    elif round(g["D"]) != 0:
                        pasos.append((g["Grupo"], g["D"]))
            elif round(r["D"]) != 0:
                pasos.append((r["Agr"], r["D"]))
        cascada(ax, (nombre_a, df["A"].sum()), pasos, (nombre_b, df["B"].sum()))
    plt.tight_layout()
    plt.show()

except Exception:
    import traceback
    plt.close("all")
    fig = plt.figure()
    fig.text(0.01, 0.99, "Error en el script de Python:\n\n" + traceback.format_exc()[-1800:], va="top", ha="left", fontsize=7, family="monospace", wrap=True)
    plt.show()
