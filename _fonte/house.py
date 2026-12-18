"""Gera a casa conceitual em perspectiva isométrica, em camadas (SVG).
Grupos data-s: 0 locação · 1 fundação · 2 estrutura · 3 paredes · 4 cobertura · 5 acabamento · g = fantasma.
Toda a geometria vem do mesmo modelo 3D, então escala e perspectiva são idênticas em todas as etapas."""
import math

S = 21.0
C30 = math.cos(math.radians(30)); S30 = 0.5


def P(x, y, z=0.0):
    return ((x - y) * C30 * S, (x + y) * S30 * S - z * S)


def pts(*ps):
    return " ".join(f"{a:.1f},{b:.1f}" for a, b in (P(*p) for p in ps))


def poly(ps, fill, extra=""):
    return f'<polygon points="{pts(*ps)}" fill="{fill}"{extra}/>'


def box(x0, x1, y0, y1, z0, z1, pal, extra="", i=None):
    t, l, r = pal
    st = f' style="--i:{i}"' if i is not None else ""
    return (f'<g class="el"{st}{extra}>'
            + poly([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], l)
            + poly([(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], r)
            + poly([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], t)
            + "</g>")


def line(a, b, cls, extra=""):
    (x1, y1), (x2, y2) = P(*a), P(*b)
    return f'<line class="{cls}" x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" pathLength="1"{extra}/>'


CONC = ("#d8d5cf", "#a9a59e", "#c2beb7")
CONC_D = ("#bdb9b1", "#8f8b84", "#a6a29a")
WALL = ("#f4f2ee", "#d9d5cd", "#e8e5df")
WOOD = ("#9a6438", "#6f4424", "#84532d")
DECK = ("#b98552", "#80552e", "#9c6b3d")
STEEL = "#c96a2b"

# modelo
X0, X1, Y0, Y1 = 0.0, 8.0, 0.0, 13.0
H_FLOOR, H_WALL, H_BEAM, H_SLAB = 0.3, 3.6, 3.95, 4.15
COLS = [(x, y) for x in (X0, X1) for y in (0.0, 4.33, 8.67, 13.0)]
COLS.sort(key=lambda c: (c[0] + c[1], c[0]))


def ground():
    g = ['<g class="ground">']
    g.append(poly([(-4, -4, 0), (19, -4, 0), (19, 18, 0), (-4, 18, 0)], "url(#gEarth)"))
    # grade de projeto no terreno
    for k in range(-4, 20, 2):
        g.append(line((k, -4, 0), (k, 18, 0), "grid"))
    for k in range(-4, 19, 2):
        g.append(line((-4, k, 0), (19, k, 0), "grid"))
    g.append("</g>")
    return "".join(g)


def locacao():
    o = ['<g data-s="0" class="stage st-loc">']
    # gabarito (cavaletes contínuos) afastado 1,5 m
    gx0, gx1, gy0, gy1 = X0 - 1.5, X1 + 1.5, Y0 - 1.5, Y1 + 1.5
    for a, b in [((gx0, gy0), (gx1, gy0)), ((gx1, gy0), (gx1, gy1)), ((gx1, gy1), (gx0, gy1)), ((gx0, gy1), (gx0, gy0))]:
        o.append(line((*a, 0.6), (*b, 0.6), "loc gab"))
    for (x, y) in [(gx0, gy0), (gx1, gy0), (gx1, gy1), (gx0, gy1), (gx0, (gy0+gy1)/2), (gx1, (gy0+gy1)/2), ((gx0+gx1)/2, gy1), ((gx0+gx1)/2, gy0)]:
        o.append(line((x, y, 0), (x, y, 0.6), "loc stake"))
    # eixos (linhas de nylon) estendidos até o gabarito
    for x in (X0, X1):
        o.append(line((x, gy0, 0.6), (x, gy1, 0.6), "loc axis"))
    for y in (0.0, 4.33, 8.67, 13.0):
        o.append(line((gx0, y, 0.6), (gx1, y, 0.6), "loc axis"))
    # contorno da edificação e da piscina no chão
    o.append(f'<polygon class="loc foot" pathLength="1" points="{pts((X0,Y0,0),(X1,Y0,0),(X1,Y1,0),(X0,Y1,0))}"/>')
    o.append(f'<polygon class="loc foot" pathLength="1" points="{pts((11,1,0),(14.8,1,0),(14.8,12,0),(11,12,0))}"/>')
    # marcações dos eixos
    for k, y in enumerate((0.0, 4.33, 8.67, 13.0)):
        cx, cy = P(gx1 + 0.9, y, 0.6)
        o.append(f'<g class="axlbl"><circle cx="{cx:.1f}" cy="{cy:.1f}" r="7"/><text x="{cx:.1f}" y="{cy+3:.1f}">{k+1}</text></g>')
    for k, x in enumerate((X0, X1)):
        cx, cy = P(x, gy1 + 0.9, 0.6)
        o.append(f'<g class="axlbl"><circle cx="{cx:.1f}" cy="{cy:.1f}" r="7"/><text x="{cx:.1f}" y="{cy+3:.1f}">{"AB"[k]}</text></g>')
    o.append("</g>")
    return "".join(o)


def fundacao():
    o = ['<g data-s="1" class="stage">']
    i = 0
    for (x, y) in COLS:
        o.append(poly([(x-0.85, y-0.85, 0), (x+0.85, y-0.85, 0), (x+0.85, y+0.85, 0), (x-0.85, y+0.85, 0)], "#3a2f25", ' class="pit"'))
    for (x, y) in COLS:
        o.append(box(x-0.6, x+0.6, y-0.6, y+0.6, 0, 0.32, CONC_D, i=i)); i += 1
        # arranques (barras de espera)
        bars = "".join(line((x+dx, y+dy, 0.32), (x+dx, y+dy, 1.25), "rebar") for dx in (-0.12, 0.12) for dy in (-0.12, 0.12))
        o.append(f'<g class="el" style="--i:{i}">{bars}</g>'); i += 1
    # vigas baldrame
    o.append(box(X0-0.15, X0+0.15, Y0, Y1, 0, 0.3, CONC_D, i=i)); i += 1
    o.append(box(X0, X1, Y0-0.15, Y0+0.15, 0, 0.3, CONC_D, i=i)); i += 1
    for y in (4.33, 8.67):
        o.append(box(X0, X1, y-0.12, y+0.12, 0, 0.3, CONC_D, i=i)); i += 1
    o.append(box(X1-0.15, X1+0.15, Y0, Y1, 0, 0.3, CONC_D, i=i)); i += 1
    o.append(box(X0, X1, Y1-0.15, Y1+0.15, 0, 0.3, CONC_D, i=i)); i += 1
    o.append("</g>")
    return "".join(o)


def estrutura():
    o = ['<g data-s="2" class="stage">']
    o.append(box(X0, X1, Y0, Y1, 0.0, H_FLOOR, CONC, i=0))  # contrapiso
    i = 1
    o.append(box(X0-0.15, X0+0.15, Y0, Y1, H_WALL, H_BEAM, CONC, i=9))
    o.append(box(X0, X1, Y0-0.15, Y0+0.15, H_WALL, H_BEAM, CONC, i=9))
    for (x, y) in COLS:
        o.append(box(x-0.17, x+0.17, y-0.17, y+0.17, H_FLOOR, H_BEAM, CONC, i=i)); i += 1
    i += 1
    o.append(box(X1-0.15, X1+0.15, Y0, Y1, H_WALL, H_BEAM, CONC, i=i)); i += 1
    o.append(box(X0, X1, Y1-0.15, Y1+0.15, H_WALL, H_BEAM, CONC, i=i)); i += 1
    o.append(box(X0-0.1, X1+0.1, Y0-0.1, Y1+0.1, H_BEAM, H_SLAB, CONC, i=i)); i += 1  # laje
    o.append("</g>")
    return "".join(o)


def paredes():
    o = ['<g data-s="3" class="stage">']
    # paredes posteriores (vistas pela face interna) e fachadas
    o.append(box(X0-0.15, X0+0.15, Y0+0.17, Y1-0.17, H_FLOOR, H_WALL, WALL, i=0))
    o.append(box(X0+0.17, X1-0.17, Y0-0.15, Y0+0.15, H_FLOOR, H_WALL, WALL, i=1))
    o.append(box(X1-0.12, X1+0.12, Y0+0.17, 4.16, H_FLOOR, H_WALL, WALL, i=2))   # trecho cego da fachada
    o.append(box(X0+0.17, X1-0.17, Y1-0.15, Y1+0.15, H_FLOOR, H_WALL, WALL, i=3))  # empena (receberá pedra)
    o.append(box(3.6, 3.85, Y0+0.15, 6.5, H_FLOOR, H_WALL, WALL, i=4))  # divisória interna
    o.append("</g>")
    return "".join(o)


def cobertura():
    o = ['<g data-s="4" class="stage">']
    rx0, rx1, ry0, ry1 = X0-0.6, X1+1.3, Y0-0.6, Y1+0.9
    for y in (ry0+0.6, 4.33, 8.67, ry1-0.6):
        o.append(box(rx1-0.5, rx1-0.38, y-0.06, y+0.06, H_FLOOR, H_SLAB, ("#3b3b3d", "#2a2a2c", "#333335"), i=0))
    o.append(box(rx0, rx1, ry0, ry1, H_SLAB, H_SLAB+0.28, WOOD, i=1))
    # ripas da cobertura em madeira
    sl = []
    k = ry0 + 0.6
    while k < ry1:
        sl.append(line((rx0+0.2, k, H_SLAB+0.28), (rx1-0.2, k, H_SLAB+0.28), "slat"))
        k += 0.75
    o.append(f'<g class="el" style="--i:2">{"".join(sl)}</g>')
    o.append("</g>")
    return "".join(o)


def palm(x, y, h, i):
    bx, by = P(x, y, 0)
    tx, ty = P(x, y, h)
    tx += 6
    fr = []
    for a in range(0, 360, 45):
        r = math.radians(a)
        ex, ey = tx + math.cos(r) * 26, ty + math.sin(r) * 11 + 8
        mx, my = tx + math.cos(r) * 14, ty + math.sin(r) * 6 - 9
        fr.append(f'<path d="M{tx:.1f},{ty:.1f} Q{mx:.1f},{my:.1f} {ex:.1f},{ey:.1f}" class="frond"/>')
    return (f'<g class="el" style="--i:{i}"><ellipse cx="{bx:.1f}" cy="{by:.1f}" rx="14" ry="5" fill="#2c3a22" opacity=".45"/>'
            f'<path d="M{bx:.1f},{by:.1f} Q{bx+2:.1f},{(by+ty)/2:.1f} {tx:.1f},{ty:.1f}" class="trunk"/>' + "".join(fr) + "</g>")


def bush(x, y, r, i, c="#5f8f45"):
    cx, cy = P(x, y, 0)
    return (f'<g class="el" style="--i:{i}"><ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{r*1.25:.1f}" ry="{r*.45:.1f}" fill="#2c3a22" opacity=".4"/>'
            f'<circle cx="{cx-r*.45:.1f}" cy="{cy-r*.55:.1f}" r="{r*.7:.1f}" fill="{c}"/><circle cx="{cx+r*.4:.1f}" cy="{cy-r*.7:.1f}" r="{r*.8:.1f}" fill="#77a957"/>'
            f'<circle cx="{cx:.1f}" cy="{cy-r*1.1:.1f}" r="{r*.6:.1f}" fill="#8cbc68"/></g>')


def acab_back():
    o = ['<g data-s="5" class="stage">']
    o.append('<g class="el" style="--i:0">' + poly([(-4, -4, 0), (19, -4, 0), (19, 18, 0), (-4, 18, 0)], "url(#gGrass)") + "</g>")
    o.append(bush(-2.6, 3.0, 12, 1))
    o.append(bush(2.0, -2.8, 11, 2))
    o.append("</g>")
    return "".join(o)


def acab_wall():
    o = ['<g data-s="5" class="stage">']
    i = 4
    stone = poly([(X0+0.17, Y1+0.16, H_FLOOR), (X1-0.17, Y1+0.16, H_FLOOR), (X1-0.17, Y1+0.16, H_WALL), (X0+0.17, Y1+0.16, H_WALL)], "url(#pStone)")
    o.append(f'<g class="el" style="--i:{i}">{stone}</g>'); i += 1
    gl = [poly([(X1+0.13, 4.33, H_FLOOR), (X1+0.13, Y1-0.17, H_FLOOR), (X1+0.13, Y1-0.17, H_WALL), (X1+0.13, 4.33, H_WALL)], "url(#gGlass)", ' class="glass"')]
    yy = 4.33
    while yy <= Y1 - 0.1:
        gl.append(line((X1+0.14, yy, H_FLOOR), (X1+0.14, yy, H_WALL), "mull"))
        yy += 1.45
    gl.append(line((X1+0.14, 4.33, H_WALL-0.05), (X1+0.14, Y1-0.17, H_WALL-0.05), "mull"))
    o.append(f'<g class="el" style="--i:{i}">{"".join(gl)}</g>'); i += 1
    o.append(f'<g class="el" style="--i:{i}">' + poly([(X1+0.13, 1.0, 1.1), (X1+0.13, 3.2, 1.1), (X1+0.13, 3.2, 2.5), (X1+0.13, 1.0, 2.5)], "url(#gGlass)", ' class="glass"') + "</g>"); i += 1
    for y in (6.0, 9.5, 12.0):
        cx, cy = P(X1 + 0.2, y, H_WALL - 1.0)
        o.append(f'<circle class="el glow" style="--i:{i}" cx="{cx:.1f}" cy="{cy:.1f}" r="30" fill="url(#gLamp)"/>'); i += 1
    o.append("</g>")
    return "".join(o)


def acab_front():
    o = ['<g data-s="5" class="stage">']
    i = 10
    o.append(box(X1, 15.4, -1.0, 14.2, 0, H_FLOOR, DECK, i=i)); i += 1
    dk = []
    k = X1 + 0.5
    while k < 15.4:
        dk.append(line((k, -1.0, H_FLOOR), (k, 14.2, H_FLOOR), "board"))
        k += 0.5
    o.append(f'<g class="el" style="--i:{i}">{"".join(dk)}</g>'); i += 1
    z = H_FLOOR
    pool = (poly([(11, 1, z), (15.4, 1, z), (15.4, 12, z), (11, 12, z)], "#1f6f8f")
            + poly([(11, 1, z), (11, 12, z), (11, 12, z-0.9), (11, 1, z-0.9)], "#2b86a8")
            + poly([(11, 1, z), (15.4, 1, z), (15.4, 1, z-0.9), (11, 1, z-0.9)], "#1d6683")
            + poly([(11, 1, z-0.05), (15.4, 1, z-0.05), (15.4, 12, z-0.05), (11, 12, z-0.05)], "url(#gWater)"))
    o.append(f'<g class="el" style="--i:{i}">{pool}</g>'); i += 1
    st = "".join(poly([(sx, 14.6, 0.02), (sx+0.8, 14.6, 0.02), (sx+0.8, 15.3, 0.02), (sx, 15.3, 0.02)], "#d9d2c3") for sx in (2.2, 3.6, 5.0))
    o.append(f'<g class="el" style="--i:{i}">{st}</g>'); i += 1
    for (x, y, r) in [(12.0, 16.0, 13), (8.6, 16.4, 11), (-0.5, 16.0, 12), (-2.0, 10.5, 10), (17.4, 7.0, 11)]:
        o.append(bush(x, y, r, i)); i += 1
    o.append(palm(18.0, 14.2, 6.2, i)); i += 1
    o.append(palm(-2.6, 14.6, 5.2, i)); i += 1
    o.append(palm(17.6, 0.6, 5.6, i)); i += 1
    o.append("</g>")
    return "".join(o)


def fantasma():
    rx0, rx1, ry0, ry1 = X0-0.6, X1+1.3, Y0-0.6, Y1+0.9
    def outline(ps):
        return f'<polygon class="ghost" points="{pts(*ps)}"/>'
    z = H_SLAB + 0.28
    g = [outline([(rx0, ry0, z), (rx1, ry0, z), (rx1, ry1, z), (rx0, ry1, z)]),
         outline([(X1, Y0, H_FLOOR), (X1, Y1, H_FLOOR), (X1, Y1, H_WALL), (X1, Y0, H_WALL)]),
         outline([(X0, Y1, H_FLOOR), (X1, Y1, H_FLOOR), (X1, Y1, H_WALL), (X0, Y1, H_WALL)]),
         outline([(11, 1, H_FLOOR), (15.4, 1, H_FLOOR), (15.4, 12, H_FLOOR), (11, 12, H_FLOOR)])]
    return '<g data-s="g" class="ghostg" aria-hidden="true">' + "".join(g) + "</g>"


DEFS = """<defs>
<linearGradient id="gEarth" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3a3128"/><stop offset="1" stop-color="#2a241e"/></linearGradient>
<linearGradient id="gGrass" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#4f7a3a"/><stop offset=".6" stop-color="#5f8c45"/><stop offset="1" stop-color="#3f6630"/></linearGradient>
<linearGradient id="gWater" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7fd3ea" stop-opacity=".9"/><stop offset="1" stop-color="#2a9cc4" stop-opacity=".85"/></linearGradient>
<linearGradient id="gGlass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffd9a3" stop-opacity=".95"/><stop offset=".55" stop-color="#f6b56b" stop-opacity=".85"/><stop offset="1" stop-color="#9c6a3e" stop-opacity=".9"/></linearGradient>
<radialGradient id="gLamp"><stop offset="0" stop-color="#ffe3b0" stop-opacity=".75"/><stop offset="1" stop-color="#ffb35c" stop-opacity="0"/></radialGradient>
<pattern id="pStone" width="22" height="14" patternUnits="userSpaceOnUse" patternTransform="skewY(30)"><rect width="22" height="14" fill="#b7a487"/><path d="M0 7H22M11 0V7M4 7V14M17 7V14" stroke="#8f7c62" stroke-width="1"/><rect x="1" y="1" width="8" height="5" fill="#c6b497"/><rect x="12" y="8" width="8" height="5" fill="#a89276"/></pattern>
</defs>"""


def house_svg(uid="h", label="Visualização conceitual de uma casa sendo construída em etapas: locação, fundação, estrutura, paredes, cobertura e acabamento."):
    body = ground() + acab_back() + locacao() + fundacao() + estrutura() + paredes() + acab_wall() + cobertura() + acab_front() + fantasma()
    defs = DEFS.replace('id="', f'id="{uid}').replace("url(#", f"url(#{uid}")
    body = body.replace("url(#", f"url(#{uid}")
    # limites
    xs, ys = [], []
    for (x, y, z) in [(-4, -4, 0), (19, -4, 0), (19, 18, 0), (-4, 18, 0), (18.0, 14.2, 7.6), (-2.6, 14.6, 6.6), (17.6, 0.6, 7), (X0-0.6, Y0-0.6, 4.6)]:
        a, b = P(x, y, z); xs.append(a); ys.append(b)
    pad = 14
    vb = f"{min(xs)-pad:.0f} {min(ys)-pad-10:.0f} {max(xs)-min(xs)+2*pad:.0f} {max(ys)-min(ys)+2*pad+10:.0f}"
    return (f'<svg class="house" id="{uid}" viewBox="{vb}" role="img" aria-label="{label}" xmlns="http://www.w3.org/2000/svg">'
            f'{defs}{body}</svg>')


if __name__ == "__main__":
    open("/home/claude/house_test.svg", "w").write(house_svg())
