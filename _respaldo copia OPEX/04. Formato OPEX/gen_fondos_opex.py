"""Genera fondo_01..06 del BI OPEX sobre la base Duoc del BI de compras.

Reemplaza en la imagen base: el título de la página, los rótulos de los
segmentadores, el texto de la barra lateral y el número de página. Todo lo
demás (barra lateral, logo, cabecera, filete amarillo) queda idéntico.

Uso: python gen_fondos_opex.py <fondo_base.png> <carpeta_salida>
"""
import sys
from PIL import Image, ImageDraw, ImageFont

BASE, OUT = sys.argv[1], sys.argv[2]
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
NAVY = (29, 41, 53)
YEL = (255, 184, 0)
WHITE = (255, 255, 255)
GREY = (70, 84, 98)

base = Image.open(BASE).convert("RGB")


def tamano_para(texto, ancho):
    """Tamaño de DejaVu Sans Bold cuyo texto mide `ancho` px (calibración)."""
    mejor = None
    for s in range(8, 60):
        w = ImageFont.truetype(BOLD, s).getlength(texto)
        if mejor is None or abs(w - ancho) < abs(mejor[1] - ancho):
            mejor = (s, w)
    return mejor[0]


# Calibración contra el original (anchos medidos al pixel en fondo_01)
S_LABEL = tamano_para("Familia de gasto", 121)
S_TITLE = tamano_para("Resumen ejecutivo", 255)
S_SIDE = tamano_para("OPEX / CAPEX", 115)


def caja_titulo(im):
    """Interior oscuro de la caja del título."""
    # Se mide desde un punto interior hacia afuera hasta tocar el marco blanco,
    # en una columna y una fila sin texto.
    dark = lambda p: sum(im.getpixel(p)) < 200
    xc, yc = 530, 45
    x0 = xc
    while dark((x0 - 1, yc)):
        x0 -= 1
    x1 = 1080
    while dark((x1 + 1, yc)):
        x1 += 1
    y0 = yc
    while dark((xc, y0 - 1)):
        y0 -= 1
    y1 = yc
    while dark((xc, y1 + 1)):
        y1 += 1
    return x0 - 2, y0 - 2, x1 + 2, y1 + 2


def fondo(titulo, rotulos, numero, ruta, nota_banda=None):
    im = base.copy()
    d = ImageDraw.Draw(im)

    # 1 · título
    x0, y0, x1, y1 = caja_titulo(im)
    d.rectangle((x0 + 2, y0 + 2, x1 - 2, y1 - 2), fill=NAVY)
    f = ImageFont.truetype(BOLD, S_TITLE)
    w = f.getlength(titulo)
    asc, desc = f.getmetrics()
    d.text(((x0 + x1) / 2 - w / 2, (y0 + y1) / 2 - (asc + desc) / 2 + 2), titulo, font=f, fill=WHITE)

    # 2 · rótulos de segmentadores: (x, texto)
    d.rectangle((230, 101, 1895, 130), fill=NAVY)
    f = ImageFont.truetype(BOLD, S_LABEL)
    for x, t in rotulos:
        d.text((x, 106), t, font=f, fill=YEL)
        w = f.getlength(t)
        d.rectangle((x, 123, x + w, 124), fill=YEL)
    if nota_banda:
        d.text((272, 138), nota_banda, font=ImageFont.truetype(BOLD, S_SIDE), fill=WHITE)

    # 3 · barra lateral
    d.rectangle((20, 88, 182, 160), fill=NAVY)
    f = ImageFont.truetype(BOLD, S_SIDE)
    d.text((27, 94), "PRESUPUESTO", font=f, fill=WHITE)
    d.text((27, 114), "OPERACIONAL", font=f, fill=YEL)
    d.text((27, 134), "2027", font=f, fill=YEL)

    # 4 · número de página
    d.rectangle((20, 1000, 182, 1076), fill=NAVY)
    f = ImageFont.truetype(BOLD, 34)
    d.text((26, 1020), numero, font=f, fill=GREY)

    im.save(ruta, optimize=True)


# Rótulos a la izquierda de cada segmentador (x del segmentador + 2)
S = [270, 598, 926, 1254, 1582]          # segmentadores de 320 px
SD = [306, 626, 946, 1266, 1586]         # página de detalle: 312 px, tras el botón volver

PAGINAS = [
    ("Resultado consolidado", list(zip(S, ["Agrupación", "Segmento"])), "01", None),
    ("Resultado IP por unidad y cuenta", list(zip(S, ["Tipo de partida (Ingreso / Egreso)", "Vicerrectoría / Dirección", "Agrupación", "Segmento", "Sede"])), "02", None),
    ("Margen por unidad y sede", list(zip(S, ["Vicerrectoría / Dirección", "Unidad", "Sede", "Segmento", "Tipo de partida (Ingreso / Egreso)"])), "03", None),
    ("Liceo, Fundación y P&S", list(zip(S, ["Entidad", "Agrupación"])), "04", None),
    ("Detalle de partidas", list(zip(SD, ["Escenario", "Tipo de partida (Ingreso / Egreso)", "Vicerrectoría / Dirección", "Sede", "Área responsable"])), "05", None),
    ("Conciliación y control", [], "06", "Instituto Profesional · Presupuesto 2027 frente a lo presentado al directorio"),
]

for i, (t, r, n, nota) in enumerate(PAGINAS, 1):
    fondo(t, r, n, f"{OUT}/fondo_{i:02d}.png", nota)
print("tamaños", S_LABEL, S_TITLE, S_SIDE)
