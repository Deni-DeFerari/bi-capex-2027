"""Genera fondo_01..08 del BI CAPEX sobre la base Duoc del BI OPEX.

Reemplaza en la imagen base: el título de la página, los rótulos de los
segmentadores, el texto de la barra lateral y el número de página. Todo lo
demás (barra lateral, logo, cabecera, filete amarillo, banda) queda idéntico.

v2_16: franja de filtros más baja y más arriba (y 86-158; segmentadores en y=114, alto 38)
y título centrado en el área de contenido (centro x = 1056).

Uso: python gen_fondos_capex.py <fondo_base_con_banda.png> <carpeta_salida>
     (la base es cualquier fondo con la banda de segmentadores, por ejemplo
      el fondo_02.png del respaldo OPEX o el fondo_01.png vigente; v2_7: rótulo Sociedad)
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
    """Tamaño de DejaVu Sans Bold cuyo texto mide `ancho` px (calibración del OPEX)."""
    mejor = None
    for s in range(8, 60):
        w = ImageFont.truetype(BOLD, s).getlength(texto)
        if mejor is None or abs(w - ancho) < abs(mejor[1] - ancho):
            mejor = (s, w)
    return mejor[0]


S_LABEL = tamano_para("Familia de gasto", 121)
S_TITLE = tamano_para("Resumen ejecutivo", 255)
S_SIDE = tamano_para("OPEX / CAPEX", 115)


def caja_titulo(im):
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


# Geometría v2_16
BG = (238, 240, 248)
CAJA_VIEJA = (519, 10, 1092, 79)        # título en la base (borde negro 2 px, blanco 4 px, azul)
BANDA_VIEJA = (192, 100, 1912, 188)
BANDA = (192, 86, 1912, 158)            # franja nueva, radio 10
Y_ROTULO, Y_LINEA = 91, 108             # rótulos de segmentadores (texto y subrayado)
CENTRO = 1056                           # centro del área de contenido (192-1920)


def caja_titulo_nueva(d):
    w = CAJA_VIEJA[2] - CAJA_VIEJA[0]
    x0 = CENTRO - w // 2
    x1 = x0 + w
    y0, y1 = CAJA_VIEJA[1], CAJA_VIEJA[3]
    d.rectangle((x0, y0, x1, y1), fill=(0, 0, 0))
    d.rectangle((x0 + 2, y0 + 2, x1 - 2, y1 - 2), fill=WHITE)
    d.rectangle((x0 + 6, y0 + 6, x1 - 6, y1 - 6), fill=NAVY)
    return x0, y0, x1, y1


def fondo(titulo, rotulos, numero, ruta, nota_banda=None):
    im = base.copy()
    d = ImageDraw.Draw(im)

    # 0 · se borran el título y la franja de la base
    d.rectangle(CAJA_VIEJA, fill=WHITE)
    d.rectangle(BANDA_VIEJA, fill=BG)
    d.rounded_rectangle(BANDA, radius=10, fill=NAVY)

    # 1 · título centrado (se achica si no cabe en la caja)
    x0, y0, x1, y1 = caja_titulo_nueva(d)
    s = S_TITLE
    while ImageFont.truetype(BOLD, s).getlength(titulo) > (x1 - x0) - 40:
        s -= 1
    f = ImageFont.truetype(BOLD, s)
    w = f.getlength(titulo)
    asc, desc = f.getmetrics()
    d.text(((x0 + x1) / 2 - w / 2, (y0 + y1) / 2 - (asc + desc) / 2 + 2), titulo, font=f, fill=WHITE)

    # 2 · rótulos de segmentadores
    f = ImageFont.truetype(BOLD, S_LABEL)
    for x, t in rotulos:
        d.text((x, Y_ROTULO), t, font=f, fill=YEL)
        w = f.getlength(t)
        d.rectangle((x, Y_LINEA, x + w, Y_LINEA + 1), fill=YEL)
    if nota_banda:
        d.text((272, 112), nota_banda, font=ImageFont.truetype(BOLD, S_SIDE), fill=WHITE)

    # 3 · barra lateral
    d.rectangle((20, 88, 182, 160), fill=NAVY)
    f = ImageFont.truetype(BOLD, S_SIDE)
    d.text((27, 94), "PRESUPUESTO", font=f, fill=WHITE)
    d.text((27, 114), "INVERSIONES", font=f, fill=YEL)
    d.text((27, 134), "CAPEX 2027", font=f, fill=YEL)

    # 4 · número de página
    d.rectangle((20, 1000, 182, 1076), fill=NAVY)
    f = ImageFont.truetype(BOLD, 34)
    d.text((26, 1020), numero, font=f, fill=GREY)

    im.save(ruta)


S = [270, 598, 926, 1254, 1582]          # segmentadores de 320 px
SD = [306, 626, 946, 1266, 1586]         # páginas de detalle: 312 px, tras el botón volver
SM = [270 + 232 * i for i in range(7)]   # maestro: 7 segmentadores de 226 px

# (archivo, título, rótulos, número de página, nota de la banda)
PAGINAS = [
    ("fondo_01.png", "Resumen CAPEX 2027", list(zip(S, ["Sociedad", "Agrupación", "Sede", "Escuela / Unidad", "Obra de verano"])), "01", None),
    ("fondo_03.png", "Presupuesto por sede", list(zip(S, ["Sociedad", "Escuela", "Agrupación", "Subagrupación", "Obra de verano"])), "03", None),
    ("fondo_04.png", "Presupuesto por escuela y unidad", list(zip(S, ["Sociedad", "Sede", "Agrupación", "Subagrupación", "Obra de verano"])), "04", None),
    ("fondo_05.png", "Tipo de ítem y ejecutor", list(zip(S, ["Sociedad", "Agrupación", "Sede", "Escuela / Unidad", "Obra de verano"])), "05", None),
    ("fondo_02.png", "Maestro presupuesto 2027", list(zip(SM, ["Sociedad", "Sede", "Escuela", "Unidad", "Agrupación", "Proyecto", "Obra de verano"])), "02", None),
    ("fondo_06.png", "Detalle de proyectos 2027", list(zip(SD, ["Sociedad", "Agrupación", "Sede", "Escuela / Unidad", "Ejecutor"])), "06", None),
    ("fondo_07.png", "Detalle de partidas 2026", list(zip(SD, ["Sociedad", "Agrupación", "Sede", "Escuela / Unidad", "Cartera en el CM 2026"])), "07", None),
    ("fondo_08.png", "Conciliación y control", [], "08", "Presupuesto final CAPEX 2027 frente a lo presentado al directorio"),
]

for archivo, t, r, n, nota in PAGINAS:
    fondo(t, r, n, f"{OUT}/{archivo}", nota)
print("tamaños", S_LABEL, S_TITLE, S_SIDE)
