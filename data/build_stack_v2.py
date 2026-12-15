"""Open Document Hub, layered view, v2 theme (navy + teal, line icons).

Same four layers as build_stack.py, styled after the "complex requirements
to clear architecture" reference: off-white canvas, navy headings, teal
line icons in soft squares, outlined panels and a "the result" bar.
Content comes from build.py. Run:
    python3 build_stack_v2.py
"""
from html import escape
from pathlib import Path

from build import CONSUMERS, GROUPS, TITLE, TRAITS

SUBTITLE = "Read top to bottom: who uses it, what serves them, what it can do, and what it all rests on"
ECM_PARTS = [("db", "Repository", "Store • version • render"),
             ("code", "Services", "APIs • events • workflow engine"),
             ("lock", "Security", "Identity • encryption • policy")]
GROUP_ICONS = ["inbox", "search", "flow", "lock"]
# One icon per consumer, matched by name; unknown names fall back to "app".
CONSUMER_ICONS = {"Pega underwriter": "user", "Email + portal": "mail",
                  "Duck Creek": "policy", "Analytics": "chart",
                  "AI + automation": "chip", "Operations apps": "grid"}
RESULTS = ["One source of truth\nacross every application",
           "Reusable services,\nless duplicate effort",
           "Governed content that is\naudit-ready by default"]

# ---------------------------------------------------------------- THEME
BG = "#F3F6F7"
NAVY = "#1C2B4A"
TEAL = "#2F8F95"
TEAL_SOFT = "#E3F1F2"
BORDER = "#A9CFD3"
CONN = "#7DB3B8"
MUTED = "#5B6B7F"
WHITE = "#FFFFFF"
FONT = "'Helvetica Neue', Helvetica, Arial, sans-serif"
HEAD = "'Helvetica Neue', 'Arial Narrow', Arial, sans-serif"   # rendered condensed

# ---------------------------------------------------------------- LAYOUT
W = 1600
RAIL_X = 40
X0, X1 = 290, 1560
CW = X1 - X0
PAD = 22
GAP = 52

TOP = 150
L1_Y, L1_H = TOP, 162
L2_Y, L2_H = L1_Y + L1_H + GAP, 112
L3_Y = L2_Y + L2_H + GAP
HDR_H, SUB_H, SUB_GAP = 50, 70, 12
L3_H = PAD + HDR_H + 14 + 3 * SUB_H + 2 * SUB_GAP + PAD
L4_Y, L4_H = L3_Y + L3_H + GAP, 118
RES_Y, RES_H = L4_Y + L4_H + 36, 96
H = RES_Y + RES_H + 34

# ---------------------------------------------------------------- PRIMITIVES
shapes = []


def rect(x, y, w, h, fill, stroke="none", rx=10, sw=1.5):
    shapes.append(("rect", dict(x=x, y=y, w=w, h=h, fill=fill, stroke=stroke, rx=rx, sw=sw)))


def ellipse(cx, cy, rx, ry, fill="none", stroke=TEAL, sw=2):
    shapes.append(("ellipse", dict(cx=cx, cy=cy, rx=rx, ry=ry, fill=fill, stroke=stroke, sw=sw)))


def circle(cx, cy, r, fill="none", stroke="none", sw=2):
    ellipse(cx, cy, r, r, fill, stroke, sw)


def line(x1, y1, x2, y2, colour=TEAL, sw=2, dash=None, arrow=False):
    shapes.append(("line", dict(x1=x1, y1=y1, x2=x2, y2=y2, colour=colour, sw=sw,
                                dash=dash, arrow=arrow)))


def poly(pts, colour=TEAL, sw=2):
    for (a, b), (c, d) in zip(pts, pts[1:]):
        line(a, b, c, d, colour, sw)


def text(x, y, s, size=14, weight=400, colour=NAVY, anchor="start", ls=0,
         italic=False, head=False):
    shapes.append(("text", dict(x=x, y=y, s=s, size=size, weight=weight, colour=colour,
                                anchor=anchor, ls=ls, italic=italic, head=head)))


# ---------------------------------------------------------------- ICONS
def icon(kind, cx, cy, box=True, colour=TEAL, bg=TEAL_SOFT):
    if box:
        rect(cx - 21, cy - 21, 42, 42, bg, rx=11)
    if kind == "app":
        rect(cx - 12, cy - 9, 24, 18, "none", colour, 3, 2)
        line(cx - 12, cy - 3.5, cx + 12, cy - 3.5, colour)
        circle(cx - 8.5, cy - 6.3, 1.1, colour)
        circle(cx - 5, cy - 6.3, 1.1, colour)
    elif kind == "user":
        circle(cx, cy - 5.5, 5, "none", colour)
        poly([(cx - 10, cy + 11), (cx - 9, cy + 6), (cx - 5, cy + 2.5), (cx + 5, cy + 2.5),
              (cx + 9, cy + 6), (cx + 10, cy + 11)], colour)
    elif kind == "mail":
        rect(cx - 12, cy - 8, 24, 16, "none", colour, 3, 2)
        poly([(cx - 11, cy - 6.5), (cx, cy + 1.5), (cx + 11, cy - 6.5)], colour)
    elif kind == "policy":
        rect(cx - 9, cy - 11, 18, 22, "none", colour, 2.5, 2)
        line(cx - 5, cy - 5, cx + 5, cy - 5, colour)
        poly([(cx - 4.5, cy + 3), (cx - 1.5, cy + 6), (cx + 4.5, cy)], colour, 2.2)
    elif kind == "chart":
        poly([(cx - 11, cy - 10), (cx - 11, cy + 10), (cx + 11, cy + 10)], colour)
        rect(cx - 7, cy + 1, 4, 9, colour, rx=1)
        rect(cx - 1, cy - 6, 4, 16, colour, rx=1)
        rect(cx + 5, cy - 2, 4, 12, colour, rx=1)
    elif kind == "chip":
        rect(cx - 8, cy - 8, 16, 16, "none", colour, 3, 2)
        text(cx, cy + 3.3, "AI", 8.5, 700, colour, "middle")
        for k in (-4, 0, 4):
            line(cx + k, cy - 8, cx + k, cy - 12, colour, 1.6)
            line(cx + k, cy + 8, cx + k, cy + 12, colour, 1.6)
            line(cx - 8, cy + k, cx - 12, cy + k, colour, 1.6)
            line(cx + 8, cy + k, cx + 12, cy + k, colour, 1.6)
    elif kind == "grid":
        for dx in (-11, 2):
            for dy in (-11, 2):
                rect(cx + dx, cy + dy, 9, 9, "none", colour, 2.5, 2)
    elif kind == "building":
        rect(cx - 9, cy - 11, 18, 22, "none", colour, 2, 2)
        for dx in (-4.5, 1.5):
            for dy in (-6, -0.5):
                rect(cx + dx, cy + dy, 3, 3, colour, rx=0.5)
        rect(cx - 2, cy + 5, 4, 6, colour, rx=0.5)
    elif kind == "inbox":
        rect(cx - 11, cy - 1, 22, 11, "none", colour, 3, 2)
        line(cx, cy - 12, cx, cy + 3, colour)
        poly([(cx - 4.5, cy - 1.5), (cx, cy + 3), (cx + 4.5, cy - 1.5)], colour)
    elif kind == "search":
        circle(cx - 2.5, cy - 2.5, 7, "none", colour)
        line(cx + 2.5, cy + 2.5, cx + 9.5, cy + 9.5, colour, 2.4)
    elif kind == "flow":
        rect(cx - 4, cy - 11, 8, 7, "none", colour, 1.5, 2)
        rect(cx - 12, cy + 4, 8, 7, "none", colour, 1.5, 2)
        rect(cx + 4, cy + 4, 8, 7, "none", colour, 1.5, 2)
        line(cx, cy - 4, cx, cy, colour)
        line(cx - 8, cy, cx + 8, cy, colour)
        line(cx - 8, cy, cx - 8, cy + 4, colour)
        line(cx + 8, cy, cx + 8, cy + 4, colour)
    elif kind == "lock":
        circle(cx, cy - 4, 6, "none", colour)
        rect(cx - 9, cy - 2, 18, 13, bg if box else WHITE, colour, 2.5, 2)
        line(cx, cy + 3, cx, cy + 6, colour, 2.4)
    elif kind == "db":
        ellipse(cx, cy - 8, 10, 3.6, "none", colour)
        line(cx - 10, cy - 8, cx - 10, cy + 8, colour)
        line(cx + 10, cy - 8, cx + 10, cy + 8, colour)
        ellipse(cx, cy + 8, 10, 3.6, "none", colour)
    elif kind == "code":
        poly([(cx - 5, cy - 7), (cx - 11, cy), (cx - 5, cy + 7)], colour)
        poly([(cx + 5, cy - 7), (cx + 11, cy), (cx + 5, cy + 7)], colour)
        line(cx + 2, cy - 9, cx - 2, cy + 9, colour)
    elif kind == "doc":
        rect(cx - 9, cy - 11, 18, 22, "none", colour, 2.5, 2)
        for dy in (-4, 0, 4):
            line(cx - 5, cy + dy, cx + 5 - (dy == 4) * 4, cy + dy, colour)
    elif kind == "check":
        circle(cx, cy, 9, "none", colour)
        poly([(cx - 4.5, cy + 0.5), (cx - 1.2, cy + 3.8), (cx + 4.8, cy - 3.2)], colour, 2.2)
    elif kind == "clipboard":
        rect(cx - 11, cy - 9, 22, 24, "none", colour, 3, 2.2)
        rect(cx - 5, cy - 13, 10, 6, colour, rx=2)
        poly([(cx - 5, cy + 3), (cx - 1.5, cy + 6.5), (cx + 5.5, cy - 1)], colour, 2.2)


# ---------------------------------------------------------------- COMPOSE
def rail(y, h, num, name, question):
    cy = y + h / 2
    circle(RAIL_X + 20, cy - 12, 20, NAVY)
    text(RAIL_X + 20, cy - 5, num, 20, 700, WHITE, "middle", head=True)
    text(RAIL_X + 52, cy - 6, name, 20, 700, NAVY, ls=0.6, head=True)
    text(RAIL_X + 52, cy + 18, question, 15, 400, MUTED, italic=True)
    line(X0 - 22, y + 10, X0 - 22, y + h - 10, BORDER, 2, dash="2 6")


def panel(y, h, fill=WHITE):
    rect(X0, y, CW, h, fill, BORDER, 16, 1.5)


def compose():
    rect(0, 0, W, H, BG, rx=0)
    text(W / 2, 70, TITLE.upper(), 42, 700, NAVY, "middle", ls=0.5, head=True)
    text(W / 2, 108, SUBTITLE, 20, 400, MUTED, "middle")

    # 1. Consumers
    rail(L1_Y, L1_H, "1", "CONSUMERS", "Who uses it")
    panel(L1_Y, L1_H)
    n, g = len(CONSUMERS), 14
    cw = (CW - 2 * PAD - (n - 1) * g) / n
    for i, (t, d, _) in enumerate(CONSUMERS):
        x, y = X0 + PAD + i * (cw + g), L1_Y + PAD
        ch = L1_H - 2 * PAD
        line(x + cw / 2, y + ch, x + cw / 2, L2_Y - 3, CONN, 1.8, dash="3 5", arrow=True)
        rect(x, y, cw, ch, WHITE, BORDER, 12, 1.3)
        icon(CONSUMER_ICONS.get(t, "app"), x + cw / 2, y + 36)
        text(x + cw / 2, y + 82, t, 16, 700, NAVY, "middle")
        text(x + cw / 2, y + 103, d, 13, 400, MUTED, "middle")

    # 2. ECM solution
    rail(L2_Y, L2_H, "2", "ECM SOLUTION", "What serves them")
    panel(L2_Y, L2_H)
    rect(X0, L2_Y, 330, L2_H, NAVY, rx=16)
    rect(X0 + 300, L2_Y, 30, L2_H, NAVY, rx=0)
    text(X0 + 32, L2_Y + 52, "ECM SOLUTION", 30, 700, WHITE, ls=0.8, head=True)
    text(X0 + 32, L2_Y + 80, "One governed platform for every app", 14.5, 400, "#C9D6EA", italic=True)
    pw = (CW - 330) / 3
    for i, (ic, t, d) in enumerate(ECM_PARTS):
        x = X0 + 330 + i * pw
        if i:
            line(x, L2_Y + 22, x, L2_Y + L2_H - 22, BORDER, 1.5)
        icon(ic, x + 56, L2_Y + L2_H / 2)
        text(x + 92, L2_Y + L2_H / 2 - 4, t, 19, 700, NAVY, head=True)
        text(x + 92, L2_Y + L2_H / 2 + 19, d, 13.5, 400, MUTED)

    # 3. Capabilities
    rail(L3_Y, L3_H, "3", "CAPABILITIES", "What it can do")
    panel(L3_Y, L3_H)
    ng, gg = len(GROUPS), 18
    gw = (CW - 2 * PAD - (ng - 1) * gg) / ng
    for i, (name, _, _, subs) in enumerate(GROUPS):
        x, y = X0 + PAD + i * (gw + gg), L3_Y + PAD
        line(x + gw / 2, L2_Y + L2_H + 3, x + gw / 2, y - 3, CONN, 1.8, arrow=True)
        line(x + gw / 2, L3_Y + L3_H + 3, x + gw / 2, L4_Y - 3, CONN, 1.8, arrow=True)
        col_h = HDR_H + 14 + 3 * SUB_H + 2 * SUB_GAP
        rect(x, y, gw, col_h, "#F7FAFA", BORDER, 14, 1.2)
        rect(x, y, gw, HDR_H, NAVY, rx=12)
        text(x + gw / 2, y + 33, name.upper(), 20, 700, WHITE, "middle", ls=0.6, head=True)
        for j, (t, d) in enumerate(subs):
            yy = y + HDR_H + 14 + j * (SUB_H + SUB_GAP)
            rect(x + 12, yy, gw - 24, SUB_H, WHITE, BORDER, 11, 1.2)
            icon(GROUP_ICONS[i], x + 46, yy + SUB_H / 2)
            text(x + 80, yy + SUB_H / 2 - 4, t, 15, 700, NAVY)
            text(x + 80, yy + SUB_H / 2 + 16, d, 12.5, 400, MUTED)

    # 4. Foundation
    rail(L4_Y, L4_H, "4", "FOUNDATION", "What it all rests on")
    panel(L4_Y, L4_H, TEAL_SOFT)
    rect(X0 + 26, L4_Y + 25, 68, 68, NAVY, rx=16)
    icon("doc", X0 + 60, L4_Y + L4_H / 2, box=False, colour=WHITE)
    text(X0 + 114, L4_Y + 54, "CANONICAL DOCUMENT", 28, 700, NAVY, ls=0.6, head=True)
    text(X0 + 114, L4_Y + 82, "Versioned • stored once • single source of truth", 14.5, 400, MUTED, italic=True)
    tw, tg = 124, 8
    tx = X1 - 24 - len(TRAITS) * tw - (len(TRAITS) - 1) * tg
    for i, (t, _) in enumerate(TRAITS):
        x = tx + i * (tw + tg)
        rect(x, L4_Y + 38, tw, 42, WHITE, BORDER, 21, 1.3)
        icon("check", x + 22, L4_Y + 59, box=False)
        text(x + 38, L4_Y + 64, t.lower().capitalize().replace(" id", " ID"), 13.5, 600, NAVY)

    # The result
    rect(X0 - 250, RES_Y, CW + 250, RES_H, WHITE, BORDER, 16, 1.5)
    icon("clipboard", X0 - 206, RES_Y + RES_H / 2, box=False, colour=NAVY)
    text(X0 - 176, RES_Y + RES_H / 2 + 11, "THE RESULT", 30, 700, NAVY, ls=0.6, head=True)
    line(X0 + 44, RES_Y + 20, X0 + 44, RES_Y + RES_H - 20, BORDER, 1.5)
    rw = (CW - 60) / len(RESULTS)
    for i, r in enumerate(RESULTS):
        x = X0 + 70 + i * rw
        icon("check", x + 16, RES_Y + RES_H / 2, box=False)
        a, b = r.split("\n")
        text(x + 40, RES_Y + RES_H / 2 - 4, a, 17, 600, NAVY)
        text(x + 40, RES_Y + RES_H / 2 + 19, b, 17, 600, NAVY)


# ---------------------------------------------------------------- SVG
def to_svg():
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H:.0f}" '
         f'viewBox="0 0 {W} {H:.0f}" font-family="{FONT}">',
         f'<defs><marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" '
         f'markerHeight="7" orient="auto"><path d="M1,1 L9,5 L1,9 Z" fill="{TEAL}"/></marker></defs>']
    for kind, a in shapes:
        if kind == "rect":
            o.append(f'<rect x="{a["x"]:.1f}" y="{a["y"]:.1f}" width="{a["w"]:.1f}" '
                     f'height="{a["h"]:.1f}" rx="{a["rx"]}" fill="{a["fill"]}" '
                     f'stroke="{a["stroke"]}" stroke-width="{a["sw"]}"/>')
        elif kind == "ellipse":
            o.append(f'<ellipse cx="{a["cx"]:.1f}" cy="{a["cy"]:.1f}" rx="{a["rx"]}" ry="{a["ry"]}" '
                     f'fill="{a["fill"]}" stroke="{a["stroke"]}" stroke-width="{a["sw"]}"/>')
        elif kind == "line":
            dash = f' stroke-dasharray="{a["dash"]}"' if a["dash"] else ""
            end = ' marker-end="url(#ah)"' if a["arrow"] else ""
            o.append(f'<line x1="{a["x1"]:.1f}" y1="{a["y1"]:.1f}" x2="{a["x2"]:.1f}" '
                     f'y2="{a["y2"]:.1f}" stroke="{a["colour"]}" stroke-width="{a["sw"]}" '
                     f'stroke-linecap="round"{dash}{end}/>')
        elif kind == "text":
            fam = f' font-family="{HEAD}" font-stretch="condensed"' if a["head"] else ""
            it = ' font-style="italic"' if a["italic"] else ""
            o.append(f'<text x="{a["x"]:.1f}" y="{a["y"]:.1f}" font-size="{a["size"]}" '
                     f'font-weight="{a["weight"]}" fill="{a["colour"]}" text-anchor="{a["anchor"]}" '
                     f'letter-spacing="{a["ls"]}"{fam}{it}>{escape(a["s"])}</text>')
    o.append("</svg>")
    return "\n".join(o)


# ---------------------------------------------------------------- DRAW.IO
def to_drawio():
    cells, n = [], [2]

    def nid():
        n[0] += 1
        return f"c{n[0]}"

    def vertex(style, x, y, w, h, value=""):
        cells.append(f'<mxCell id="{nid()}" value="{escape(value, quote=True)}" style="{style}" '
                     f'vertex="1" parent="1"><mxGeometry x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" '
                     f'height="{h:.1f}" as="geometry"/></mxCell>')

    for kind, a in shapes:
        if kind == "rect":
            arc = f"rounded=1;absoluteArcSize=1;arcSize={a['rx'] * 2};" if a["rx"] else "rounded=0;"
            st = (f"strokeColor={a['stroke']};strokeWidth={a['sw']};" if a["stroke"] != "none"
                  else "strokeColor=none;")
            vertex(f"{arc}fillColor={a['fill']};{st}", a["x"], a["y"], a["w"], a["h"])
        elif kind == "ellipse":
            st = (f"strokeColor={a['stroke']};strokeWidth={a['sw']};" if a["stroke"] != "none"
                  else "strokeColor=none;")
            vertex(f"ellipse;fillColor={a['fill']};{st}", a["cx"] - a["rx"], a["cy"] - a["ry"],
                   2 * a["rx"], 2 * a["ry"])
        elif kind == "line":
            end = "endArrow=block;endFill=1;endSize=6;" if a["arrow"] else "endArrow=none;"
            dash = f"dashed=1;dashPattern={a['dash']};" if a["dash"] else ""
            colour = TEAL if a["arrow"] else a["colour"]
            cells.append(f'<mxCell id="{nid()}" style="{end}startArrow=none;{dash}rounded=0;'
                         f'strokeColor={colour};strokeWidth={a["sw"]};html=1;" edge="1" parent="1">'
                         f'<mxGeometry relative="1" as="geometry">'
                         f'<mxPoint x="{a["x1"]:.1f}" y="{a["y1"]:.1f}" as="sourcePoint"/>'
                         f'<mxPoint x="{a["x2"]:.1f}" y="{a["y2"]:.1f}" as="targetPoint"/>'
                         f'</mxGeometry></mxCell>')
        elif kind == "text":
            size = a["size"]
            w = len(a["s"]) * size * (0.55 if a["head"] else 0.6) + a["ls"] * len(a["s"]) + 24
            h = size * 1.6
            x = {"start": a["x"] - 2, "middle": a["x"] - w / 2, "end": a["x"] - w}[a["anchor"]]
            y = a["y"] - size * 0.35 - h / 2
            align = {"start": "left", "middle": "center", "end": "right"}[a["anchor"]]
            style = (1 if a["weight"] >= 600 else 0) + (2 if a["italic"] else 0)
            fam = "Helvetica Neue" if a["head"] else "Helvetica"
            vertex(f"text;html=1;fontFamily={fam};fontSize={size};fontStyle={style};"
                   f"fontColor={a['colour']};align={align};verticalAlign=middle;spacing=0;"
                   f"spacingLeft=2;", x, y, w, h, a["s"])
    return ('<mxfile host="build_stack_v2.py"><diagram id="stack2" name="Layered view">'
            f'<mxGraphModel grid="0" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" '
            f'fold="1" page="1" pageScale="1" pageWidth="{W}" pageHeight="{H:.0f}" '
            f'background="{BG}" math="0" shadow="0"><root><mxCell id="0"/>'
            '<mxCell id="1" parent="0"/>' + "".join(cells) + '</root></mxGraphModel></diagram></mxfile>')


if __name__ == "__main__":
    compose()
    here = Path(__file__).parent
    (here / "document-hub-layered-v2.svg").write_text(to_svg())
    (here / "document-hub-layered-v2.drawio").write_text(to_drawio())
    print(f"ok  canvas {W}x{H:.0f}")
