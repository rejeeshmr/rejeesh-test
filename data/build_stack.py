"""Generate the Open Document Hub LAYERED view as SVG and draw.io.

Reads top to bottom: consumers -> ECM solution -> capabilities -> canonical
document. Content (groups, sub-capabilities, consumers, traits) comes from
build.py so both views stay in step. Run:
    python3 build_stack.py
"""
from html import escape
from pathlib import Path

from build import CONSUMERS, GROUPS, TITLE, TRAITS

KICKER = "OPEN DOCUMENT HUB  |  LAYERED VIEW"
SUBTITLE = ("Read top to bottom: who uses it, what serves them, "
            "what it can do, and what it all rests on.")
FOOTER = ("One source of truth  •  grouped capabilities  •  "
          "one governed ECM layer  •  connected consumers")
ECM_PARTS = [("Repository", "Store • version • render"),
             ("Services", "APIs • events • workflow engine"),
             ("Security", "Identity • encryption • policy")]

# ---------------------------------------------------------------- PALETTE
# Blue and its neighbours: cyan -> sky -> blue -> indigo, on navy.
NAVY = "#0B2545"
ECM = "#1E3A8A"
INK = "#0F172A"
MUTED = "#475569"
LINE = "#93B4E0"
GROUP_COLOURS = ["#0891B2", "#0284C7", "#2563EB", "#4F46E5"]   # capture, find, process, govern
GROUP_TINTS = ["#ECFEFF", "#F0F9FF", "#EFF6FF", "#EEF2FF"]
CONSUMER_ACCENT = "#0EA5E9"
LAYER_BG = "#F5F8FD"
LAYER_STROKE = "#DCE5F2"
FONT = "Inter, 'Segoe UI', Helvetica, Arial, sans-serif"

# ---------------------------------------------------------------- LAYOUT
W = 1600
HEADER_H = 150
RAIL_X, RAIL_W = 40, 236
X0, X1 = 300, 1560
CW = X1 - X0
PAD = 22

L1_Y, CON_H = 186, 76                      # consumers
L1_H = CON_H + 2 * PAD
L2_Y, L2_H = L1_Y + L1_H + 44, 96          # ECM
L3_Y = L2_Y + L2_H + 44                    # capabilities
HDR_H, SUB_H, SUB_GAP = 58, 70, 12
L3_H = PAD + HDR_H + 14 + 3 * SUB_H + 2 * SUB_GAP + PAD
L4_Y, L4_H = L3_Y + L3_H + 44, 112         # canonical document
FOOT_Y = L4_Y + L4_H + 36
H = FOOT_Y + 54 + 30

# ---------------------------------------------------------------- PRIMITIVES
shapes = []


def rect(x, y, w, h, fill, stroke="none", rx=10, sw=1):
    shapes.append(("rect", dict(x=x, y=y, w=w, h=h, fill=fill, stroke=stroke, rx=rx, sw=sw)))


def text(x, y, s, size=14, weight=400, colour=INK, anchor="start", ls=0, w=None):
    shapes.append(("text", dict(x=x, y=y, s=s, size=size, weight=weight, colour=colour,
                                anchor=anchor, ls=ls, w=w)))


def line(x1, y1, x2, y2, colour=LINE, sw=1.6, dash=None, end=None, start=None):
    shapes.append(("line", dict(x1=x1, y1=y1, x2=x2, y2=y2, colour=colour, sw=sw,
                                dash=dash, end=end, start=start)))


def dot(cx, cy, r, fill, stroke="none"):
    shapes.append(("circle", dict(cx=cx, cy=cy, r=r, fill=fill, stroke=stroke)))


# ---------------------------------------------------------------- COMPOSE
def rail(y, h, num, name, question, colour):
    cy = y + h / 2
    dot(RAIL_X + 18, cy - 14, 18, colour)
    text(RAIL_X + 18, cy - 9, num, 14, 700, "#FFFFFF", "middle")
    text(RAIL_X + 46, cy - 9, name, 13, 700, colour, ls=1.6)
    text(RAIL_X + 46, cy + 14, question, 14, 400, MUTED)
    line(RAIL_X + RAIL_W - 4, y + 8, RAIL_X + RAIL_W - 4, y + h - 8, LAYER_STROKE, 2)


def compose():
    # Header
    rect(0, 0, W, HEADER_H, NAVY, rx=0)
    rect(0, 0, 10, HEADER_H, "#3B82F6", rx=0)
    text(60, 48, KICKER, 16, 600, "#93C5FD", ls=3)
    text(60, 96, TITLE, 36, 700, "#FFFFFF")
    text(62, 130, SUBTITLE, 18, 400, "#CBD5E1")

    # 1. Consumers
    rail(L1_Y, L1_H, "1", "CONSUMERS", "Who uses it", CONSUMER_ACCENT)
    rect(X0, L1_Y, CW, L1_H, LAYER_BG, LAYER_STROKE, 16)
    n = len(CONSUMERS)
    gap = 16
    cw = (CW - 2 * PAD - (n - 1) * gap) / n
    for i, (t, d, _) in enumerate(CONSUMERS):
        x = X0 + PAD + i * (cw + gap)
        y = L1_Y + PAD
        line(x + cw / 2, y + CON_H, x + cw / 2, L2_Y - 2, LINE, 1.6, dash="5 5", end="arrow")
        rect(x, y, cw, CON_H, "#FFFFFF", "#CFDCEE", 12)
        rect(x, y, cw, 5, CONSUMER_ACCENT, rx=2)
        text(x + cw / 2, y + 36, t, 16, 700, INK, "middle")
        text(x + cw / 2, y + 58, d, 13, 400, MUTED, "middle")

    # 2. ECM solution
    rail(L2_Y, L2_H, "2", "ECM SOLUTION", "What serves them", ECM)
    rect(X0, L2_Y, CW, L2_H, ECM, rx=16)
    text(X0 + 32, L2_Y + 44, "ECM solution", 22, 700, "#FFFFFF")
    text(X0 + 32, L2_Y + 70, "One governed platform for every app", 14, 400, "#BFD3F5")
    pw, pg = 260, 18
    px = X1 - 24 - 3 * pw - 2 * pg
    for i, (t, d) in enumerate(ECM_PARTS):
        x = px + i * (pw + pg)
        rect(x, L2_Y + 18, pw, L2_H - 36, "#2B4BA6", "#4C6BC4", 12)
        text(x + pw / 2, L2_Y + 44, t, 16, 700, "#FFFFFF", "middle")
        text(x + pw / 2, L2_Y + 64, d, 12.5, 400, "#C7D7F5", "middle")

    # 3. Capabilities
    rail(L3_Y, L3_H, "3", "CAPABILITIES", "What it can do", GROUP_COLOURS[2])
    rect(X0, L3_Y, CW, L3_H, LAYER_BG, LAYER_STROKE, 16)
    ng = len(GROUPS)
    gg = 20
    gw = (CW - 2 * PAD - (ng - 1) * gg) / ng
    for i, (name, _, _, subs) in enumerate(GROUPS):
        c, tint = GROUP_COLOURS[i], GROUP_TINTS[i]
        x = X0 + PAD + i * (gw + gg)
        y = L3_Y + PAD
        line(x + gw / 2, L2_Y + L2_H + 2, x + gw / 2, y - 2, LINE, 1.6, end="arrow")
        line(x + gw / 2, L3_Y + L3_H + 2, x + gw / 2, L4_Y - 2, LINE, 1.6, end="arrow")
        col_h = HDR_H + 14 + 3 * SUB_H + 2 * SUB_GAP
        rect(x, y, gw, col_h, tint, "#D6E2F3", 14)
        rect(x, y, gw, HDR_H, c, rx=14)
        text(x + gw / 2, y + 26, name, 18, 700, "#FFFFFF", "middle")
        text(x + gw / 2, y + 46, f"{len(subs)} capabilities", 12.5, 400, "#E0ECFF", "middle")
        sy = y + HDR_H + 14
        for j, (t, d) in enumerate(subs):
            yy = sy + j * (SUB_H + SUB_GAP)
            rect(x + 12, yy, gw - 24, SUB_H, "#FFFFFF", "#D6E2F3", 10)
            rect(x + 12, yy + 12, 4, SUB_H - 24, c, rx=2)
            text(x + gw / 2 + 2, yy + 31, t, 15, 700, INK, "middle")
            text(x + gw / 2 + 2, yy + 52, d, 13, 400, MUTED, "middle")

    # 4. Canonical document
    rail(L4_Y, L4_H, "4", "FOUNDATION", "What it all rests on", NAVY)
    rect(X0, L4_Y, CW, L4_H, NAVY, rx=16)
    ix, iy = X0 + 32, L4_Y + 28
    rect(ix, iy, 44, 56, "#FFFFFF", rx=6)
    for k in range(3):
        rect(ix + 10, iy + 14 + k * 11, 24 - (k == 2) * 8, 3, NAVY, rx=1.5)
    text(ix + 66, L4_Y + 52, "Canonical document", 22, 700, "#FFFFFF")
    text(ix + 66, L4_Y + 78, "Versioned • stored once • the single source of truth", 14, 400, "#BFD3F5")
    tw, tg = 112, 10
    tx = X1 - 24 - len(TRAITS) * tw - (len(TRAITS) - 1) * tg
    for i, (t, _) in enumerate(TRAITS):
        x = tx + i * (tw + tg)
        rect(x, L4_Y + 36, tw, 40, "#16325C", "#2F5A94", 20)
        text(x + tw / 2, L4_Y + 61, t.lower().capitalize().replace(" id", " ID"), 13, 600, "#E0ECFF", "middle")

    # Footer
    rect(X0, FOOT_Y, CW, 54, "#EEF4FC", LAYER_STROKE, 12)
    text(X0 + CW / 2, FOOT_Y + 34, FOOTER, 17, 600, INK, "middle")


# ---------------------------------------------------------------- SVG
def to_svg():
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H:.0f}" '
         f'viewBox="0 0 {W} {H:.0f}" font-family="{FONT}">',
         '<defs><marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" '
         'markerHeight="7" orient="auto"><path d="M1,1 L9,5 L1,9 Z" fill="#7FA3D6"/></marker></defs>',
         f'<rect width="{W}" height="{H:.0f}" fill="#FFFFFF"/>']
    for kind, a in shapes:
        if kind == "rect":
            o.append(f'<rect x="{a["x"]:.1f}" y="{a["y"]:.1f}" width="{a["w"]:.1f}" '
                     f'height="{a["h"]:.1f}" rx="{a["rx"]}" fill="{a["fill"]}" '
                     f'stroke="{a["stroke"]}" stroke-width="{a["sw"]}"/>')
        elif kind == "text":
            anchor = {"start": "start", "middle": "middle", "end": "end"}[a["anchor"]]
            o.append(f'<text x="{a["x"]:.1f}" y="{a["y"]:.1f}" font-size="{a["size"]}" '
                     f'font-weight="{a["weight"]}" fill="{a["colour"]}" text-anchor="{anchor}" '
                     f'letter-spacing="{a["ls"]}">{escape(a["s"])}</text>')
        elif kind == "line":
            dash = f' stroke-dasharray="{a["dash"]}"' if a["dash"] else ""
            end = ' marker-end="url(#ah)"' if a["end"] == "arrow" else ""
            o.append(f'<line x1="{a["x1"]:.1f}" y1="{a["y1"]:.1f}" x2="{a["x2"]:.1f}" '
                     f'y2="{a["y2"]:.1f}" stroke="{a["colour"]}" stroke-width="{a["sw"]}"{dash}{end}/>')
        elif kind == "circle":
            o.append(f'<circle cx="{a["cx"]:.1f}" cy="{a["cy"]:.1f}" r="{a["r"]}" fill="{a["fill"]}"/>')
    o.append("</svg>")
    return "\n".join(o)


# ---------------------------------------------------------------- DRAW.IO
def to_drawio():
    cells, n = [], [2]

    def nid():
        n[0] += 1
        return f"c{n[0]}"

    font = "fontFamily=Helvetica;"
    for kind, a in shapes:
        if kind == "rect":
            arc = f"rounded=1;absoluteArcSize=1;arcSize={a['rx'] * 2};" if a["rx"] else "rounded=0;"
            stroke = f"strokeColor={a['stroke']};strokeWidth={a['sw']};" if a["stroke"] != "none" else "strokeColor=none;"
            cells.append(f'<mxCell id="{nid()}" value="" style="{arc}fillColor={a["fill"]};{stroke}" '
                         f'vertex="1" parent="1"><mxGeometry x="{a["x"]:.1f}" y="{a["y"]:.1f}" '
                         f'width="{a["w"]:.1f}" height="{a["h"]:.1f}" as="geometry"/></mxCell>')
        elif kind == "text":
            size = a["size"]
            w = a["w"] or max(40, len(a["s"]) * size * 0.62 + a["ls"] * len(a["s"]) + 16)
            h = size * 1.6
            x = {"start": a["x"] - 2, "middle": a["x"] - w / 2, "end": a["x"] - w}[a["anchor"]]
            y = a["y"] - size * 0.35 - h / 2
            align = {"start": "left", "middle": "center", "end": "right"}[a["anchor"]]
            bold = 1 if a["weight"] >= 600 else 0
            cells.append(f'<mxCell id="{nid()}" value="{escape(a["s"], quote=True)}" '
                         f'style="text;html=1;{font}fontSize={size};fontStyle={bold};'
                         f'fontColor={a["colour"]};align={align};verticalAlign=middle;'
                         f'spacing=0;spacingLeft=2;" vertex="1" parent="1">'
                         f'<mxGeometry x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" '
                         f'as="geometry"/></mxCell>')
        elif kind == "line":
            end = "endArrow=block;endFill=1;endSize=6;" if a["end"] == "arrow" else "endArrow=none;"
            dash = "dashed=1;dashPattern=5 5;" if a["dash"] else ""
            colour = "#7FA3D6" if a["end"] == "arrow" else a["colour"]
            cells.append(f'<mxCell id="{nid()}" style="{end}startArrow=none;{dash}'
                         f'strokeColor={colour};strokeWidth={a["sw"]};html=1;" edge="1" parent="1">'
                         f'<mxGeometry relative="1" as="geometry">'
                         f'<mxPoint x="{a["x1"]:.1f}" y="{a["y1"]:.1f}" as="sourcePoint"/>'
                         f'<mxPoint x="{a["x2"]:.1f}" y="{a["y2"]:.1f}" as="targetPoint"/>'
                         f'</mxGeometry></mxCell>')
        elif kind == "circle":
            r = a["r"]
            cells.append(f'<mxCell id="{nid()}" value="" style="ellipse;fillColor={a["fill"]};'
                         f'strokeColor=none;" vertex="1" parent="1"><mxGeometry x="{a["cx"] - r:.1f}" '
                         f'y="{a["cy"] - r:.1f}" width="{2 * r}" height="{2 * r}" as="geometry"/></mxCell>')
    return ('<mxfile host="build_stack.py"><diagram id="stack" name="Layered view">'
            f'<mxGraphModel grid="0" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" '
            f'fold="1" page="1" pageScale="1" pageWidth="{W}" pageHeight="{H:.0f}" '
            'background="#FFFFFF" math="0" shadow="0"><root><mxCell id="0"/>'
            '<mxCell id="1" parent="0"/>' + "".join(cells) + '</root></mxGraphModel></diagram></mxfile>')


if __name__ == "__main__":
    compose()
    here = Path(__file__).parent
    (here / "document-hub-layered.svg").write_text(to_svg())
    (here / "document-hub-layered.drawio").write_text(to_drawio())
    print(f"ok  canvas {W}x{H:.0f}")
