"""Underwriting submission workflow through the ECM capabilities (swimlanes).

Same theme and icons as build_stack_v2.py. Each step that uses the ECM
shows a teal tag naming the capability from the layered view. Run:
    python3 build_workflow.py
"""
from html import escape
from pathlib import Path

import build_stack_v2 as b2
from build_stack_v2 import (BG, BORDER, CONN, MUTED, NAVY, TEAL, TEAL_SOFT, WHITE,
                            FONT, HEAD, icon, rect, text, line, circle)

shapes = b2.shapes          # icon() and the primitives append here

TITLE = "UNDERWRITING SUBMISSION: HOW DOCUMENTS FLOW THROUGH THE ECM"
SUBTITLE = ("From broker package to bound policy: every document captured once, "
            "understood, linked to the case and governed")
ARRIVES = ["ACORD 125 application", "ACORD 126 / 140 sections", "Loss runs (3–5 yrs)",
           "Statement of values", "Financial statements", "Supplemental apps",
           "Broker cover email"]
GOVERN = [("lock", "Role-based access", "Underwriting team only; PII masked"),
          ("search", "Audit trail", "Every view, change and download logged"),
          ("policy", "Retention", "Schedule set by outcome: bound or declined"),
          ("lock", "Legal hold", "Freezes the file if a claim or dispute arises")]
RESULTS = ["Underwriter gets a complete,\nsummarised file in one case",
           "No re-keying between email,\nPega and Duck Creek",
           "Every document traceable\nfrom submission to policy"]

# ---------------------------------------------------------------- LAYOUT
W = 2100
LX, LW = 40, 204                     # lane label block
BX0, BX1 = LX + LW, W - 40           # lane body
NCOL = 11
COLW = (BX1 - BX0 - 16) / NCOL
BOXW = 148

LANES = [  # key, label, sub, icon, height, highlight
    ("broker", "Broker / agent", "Sends the submission", "building", 132, False),
    ("intake", "Email + portal", "Intake channel", "mail", 152, False),
    ("ecm", "ECM solution", "Capabilities at work", "db", 164, True),
    ("pega", "Pega underwriter", "Workbench", "user", 152, False),
    ("dc", "Duck Creek", "Rating • quote • policy", "policy", 132, False),
]
STRIP_Y, STRIP_H = 128, 64
LANE_Y0 = STRIP_Y + STRIP_H + 26
lane_y = {}
y = LANE_Y0
for k, *_rest in LANES:
    lane_y[k] = y
    y += _rest[3]
LANES_END = y
lane_h = {k: r[3] for k, *r in LANES}
GOV_Y, GOV_H = LANES_END + 26, 104
LEG_Y = GOV_Y + GOV_H + 30
RES_Y, RES_H = LEG_Y + 30, 92
H = RES_Y + RES_H + 32


def col_cx(c):
    return BX0 + 8 + COLW * (c + 0.5)


# ---------------------------------------------------------------- EXTRA PRIMITIVES
def path(pts, colour=TEAL, sw=1.8, dash=None, arrow_end=True, arrow_start=False):
    shapes.append(("path", dict(pts=pts, colour=colour, sw=sw, dash=dash,
                                end=arrow_end, start=arrow_start)))


def diamond(cx, cy, w, h, fill=WHITE, stroke=NAVY, sw=1.8):
    shapes.append(("diamond", dict(cx=cx, cy=cy, w=w, h=h, fill=fill, stroke=stroke, sw=sw)))


# ---------------------------------------------------------------- BLOCKS
boxes = {}


def badge(x, y, num):
    circle(x, y, 13, NAVY)
    text(x, y + 4.5, num, 12.5 if len(num) < 3 else 11, 700, WHITE, "middle")


def step(key, col, lane, num, title, lines, chip=None, external=False):
    h = 120 if chip else 98
    x = col_cx(col) - BOXW / 2
    yy = lane_y[lane] + (lane_h[lane] - h) / 2
    rect(x, yy, BOXW, h, WHITE, NAVY if not external else BORDER, 12, 1.6 if not external else 1.4)
    text(x + BOXW / 2, yy + 27, title, 13.5, 700, NAVY, "middle")
    for i, ln in enumerate(lines):
        text(x + BOXW / 2, yy + 46 + i * 15, ln, 11.5, 400, MUTED, "middle")
    if chip:
        rect(x + 8, yy + h - 28, BOXW - 16, 20, TEAL_SOFT, rx=10)
        text(x + BOXW / 2, yy + h - 14, chip, 10.5, 700, TEAL, "middle")
    badge(x + 3, yy + 3, num)
    boxes[key] = dict(l=x, r=x + BOXW, t=yy, b=yy + h, cx=x + BOXW / 2, cy=yy + h / 2)


def decision(key, col, lane, num, l1, l2):
    w, h = 124, 104
    cx, cy = col_cx(col), lane_y[lane] + lane_h[lane] / 2
    diamond(cx, cy, w, h)
    text(cx, cy - 2, l1, 12.5, 700, NAVY, "middle")
    text(cx, cy + 14, l2, 12.5, 700, NAVY, "middle")
    badge(cx - w / 2 + 20, cy - h / 2 + 18, num)
    boxes[key] = dict(l=cx - w / 2, r=cx + w / 2, t=cy - h / 2, b=cy + h / 2, cx=cx, cy=cy)


def label(x, y, s, anchor="start", colour=TEAL):
    text(x, y, s, 11.5, 700, colour, anchor, italic=True)


# ---------------------------------------------------------------- COMPOSE
def compose():
    rect(0, 0, W, H, BG, rx=0)
    text(W / 2, 62, TITLE, 40, 700, NAVY, "middle", ls=0.5, head=True)
    text(W / 2, 98, SUBTITLE, 18, 400, MUTED, "middle")

    # What arrives
    rect(LX, STRIP_Y, W - 2 * LX, STRIP_H, WHITE, BORDER, 14)
    rect(LX, STRIP_Y, LW - 10, STRIP_H, NAVY, rx=14)
    rect(LX + LW - 30, STRIP_Y, 20, STRIP_H, NAVY, rx=0)
    text(LX + 20, STRIP_Y + 30, "WHAT ARRIVES", 18, 700, WHITE, ls=0.6, head=True)
    text(LX + 20, STRIP_Y + 49, "A typical package", 12.5, 400, "#C9D6EA", italic=True)
    widths = [len(s) * 7.0 + 52 for s in ARRIVES]
    gap = (BX1 - BX0 - 20 - sum(widths)) / (len(ARRIVES) - 1)
    x = BX0 + 10
    for s, w in zip(ARRIVES, widths):
        rect(x, STRIP_Y + 14, w, 36, WHITE, BORDER, 18, 1.3)
        icon("doc", x + 20, STRIP_Y + 32, box=False)
        text(x + 38, STRIP_Y + 37, s, 12.5, 600, NAVY)
        x += w + gap

    # Lanes
    for k, name, sub, ic, h, hi in LANES:
        y0 = lane_y[k]
        rect(BX0, y0, BX1 - BX0, h, TEAL_SOFT if hi else WHITE, BORDER, 0, 1.2)
        rect(LX, y0, LW, h, NAVY if hi else WHITE, BORDER, 0, 1.2)
        icon(ic, LX + 34, y0 + h / 2, bg=TEAL_SOFT if not hi else "#2A3C60",
             colour=TEAL if not hi else WHITE)
        text(LX + 64, y0 + h / 2 - 3, name, 14.5, 700, WHITE if hi else NAVY)
        text(LX + 64, y0 + h / 2 + 16, sub, 11.5, 400, "#C9D6EA" if hi else MUTED, italic=True)

    # Steps
    step("s1", 0, "broker", "1", "Submit package", ["ACORD apps, loss", "runs, SOV, financials"], external=True)
    step("s2", 1, "intake", "2", "Receive + reply", ["Email or portal", "upload; auto-reply", "with reference no."])
    step("s3", 2, "ecm", "3", "Capture", ["Split attachments,", "remove duplicates,", "new submission ID"], "Capture + ingestion")
    step("s4", 3, "ecm", "4", "Classify + extract", ["Label each doc; pull", "insured, FEIN, dates,", "limits, losses"], "Classify + extract")
    decision("d5", 4, "ecm", "5", "Complete and", "confident?")
    step("s5a", 4, "intake", "5a", "Fix or request", ["Ops fixes low-", "confidence fields or", "asks broker for gaps"], "Workflow + review")
    step("s5b", 4, "broker", "5b", "Send missing docs", ["Same reference no.;", "re-enters at step 2"], external=True)
    step("s6", 5, "ecm", "6", "Tag + link", ["Tag insured, broker,", "line of business;", "link to account"], "Metadata + taxonomy")
    step("s7", 6, "pega", "7", "Open UW case", ["Event creates case", "with fields + links", "(no re-keying)"], "APIs + integrations")
    step("s8e", 7, "ecm", "8b", "Search + summarize", ["AI summary of loss", "runs; finds prior", "submissions"], "AI assist + summaries")
    step("s8", 7, "pega", "8", "Assess risk", ["Underwriter reviews", "one complete file;", "docs open in place"])
    decision("d9", 8, "pega", "9", "Quote or", "decline?")
    step("s10", 9, "dc", "10", "Rate, quote, bind", ["Rating + quote;", "on bind, policy", "number issued"], external=True)
    step("s11", 10, "ecm", "11", "File outcome", ["Store quote, binder,", "policy or decline;", "link to policy no."], "Version + link map")

    B = boxes
    # 1 -> 2 -> 3
    path([(B["s1"]["r"], B["s1"]["cy"]), (B["s2"]["cx"], B["s1"]["cy"]), (B["s2"]["cx"], B["s2"]["t"] - 2)])
    path([(B["s2"]["r"], B["s2"]["cy"]), (B["s3"]["cx"], B["s2"]["cy"]), (B["s3"]["cx"], B["s3"]["t"] - 2)])
    path([(B["s3"]["r"], B["s3"]["cy"]), (B["s4"]["l"] - 2, B["s4"]["cy"])])
    path([(B["s4"]["r"], B["s4"]["cy"]), (B["d5"]["l"] - 2, B["d5"]["cy"])])
    # 5: yes / no
    path([(B["d5"]["r"], B["d5"]["cy"]), (B["s6"]["l"] - 2, B["s6"]["cy"])])
    label((B["d5"]["r"] + B["s6"]["l"]) / 2, B["d5"]["cy"] - 9, "Yes", "middle")
    path([(B["d5"]["cx"], B["d5"]["t"]), (B["s5a"]["cx"], B["s5a"]["b"] + 2)])
    label(B["d5"]["cx"] + 8, B["s5a"]["b"] + 20, "No")
    path([(B["s5a"]["cx"], B["s5a"]["t"]), (B["s5b"]["cx"], B["s5b"]["b"] + 2)], dash="5 5")
    ytop = lane_y["broker"] + 12
    path([(B["s5b"]["l"], B["s5b"]["cy"]), (B["s5b"]["l"] - 24, B["s5b"]["cy"]),
          (B["s5b"]["l"] - 24, ytop), (B["s2"]["cx"] + 30, ytop),
          (B["s2"]["cx"] + 30, B["s2"]["t"] - 2)], dash="5 5")
    label(B["s2"]["cx"] + 40, ytop + 16, "Resubmit")
    # 6 -> 7 -> 8
    path([(B["s6"]["r"], B["s6"]["cy"]), (B["s7"]["cx"], B["s6"]["cy"]), (B["s7"]["cx"], B["s7"]["t"] - 2)])
    label(B["s7"]["cx"] - 8, B["s6"]["cy"] + 40, "Event: ready", "end")
    path([(B["s7"]["r"], B["s7"]["cy"]), (B["s8"]["l"] - 2, B["s8"]["cy"])])
    path([(B["s8"]["cx"], B["s8"]["t"]), (B["s8e"]["cx"], B["s8e"]["b"] + 2)], dash="5 5", arrow_start=True)
    label(B["s8"]["cx"] + 8, (B["s8"]["t"] + B["s8e"]["b"]) / 2 + 4, "Lookup")
    path([(B["s8"]["r"], B["s8"]["cy"]), (B["d9"]["l"] - 2, B["d9"]["cy"])])
    # 9: quote / decline
    path([(B["d9"]["cx"], B["d9"]["b"]), (B["d9"]["cx"], B["s10"]["cy"]), (B["s10"]["l"] - 2, B["s10"]["cy"])])
    label(B["d9"]["cx"] + 8, B["d9"]["b"] + 18, "Quote")
    path([(B["d9"]["cx"], B["d9"]["t"]), (B["d9"]["cx"], B["s11"]["cy"]), (B["s11"]["l"] - 2, B["s11"]["cy"])])
    label(B["d9"]["cx"] + 8, B["s11"]["cy"] - 8, "Decline letter")
    path([(B["s10"]["r"], B["s10"]["cy"]), (B["s11"]["cx"], B["s10"]["cy"]), (B["s11"]["cx"], B["s11"]["b"] + 2)])
    label(B["s11"]["cx"] - 8, B["s10"]["cy"] - 90, "Binder + policy", "end")

    # Govern & protect band
    rect(LX, GOV_Y, W - 2 * LX, GOV_H, WHITE, BORDER, 14)
    rect(LX, GOV_Y, LW + 70, GOV_H, NAVY, rx=14)
    rect(LX + LW + 50, GOV_Y, 20, GOV_H, NAVY, rx=0)
    text(LX + 22, GOV_Y + 46, "GOVERN & PROTECT", 22, 700, WHITE, ls=0.6, head=True)
    text(LX + 22, GOV_Y + 70, "Always on, at every step", 13, 400, "#C9D6EA", italic=True)
    gx0 = LX + LW + 90
    gw = (W - LX - 20 - gx0) / len(GOVERN)
    for i, (ic, t, d) in enumerate(GOVERN):
        x = gx0 + i * gw
        if i:
            line(x - 10, GOV_Y + 22, x - 10, GOV_Y + GOV_H - 22, BORDER, 1.5)
        icon(ic, x + 26, GOV_Y + GOV_H / 2)
        text(x + 60, GOV_Y + GOV_H / 2 - 4, t, 16, 700, NAVY, head=True)
        text(x + 60, GOV_Y + GOV_H / 2 + 17, d, 12.5, 400, MUTED)

    # Legend
    lx = LX
    badge(lx + 13, LEG_Y, "1")
    text(lx + 32, LEG_Y + 4.5, "Step", 12.5, 400, MUTED)
    lx += 90
    diamond(lx + 14, LEG_Y, 26, 22)
    text(lx + 34, LEG_Y + 4.5, "Decision", 12.5, 400, MUTED)
    lx += 120
    rect(lx, LEG_Y - 10, 120, 20, TEAL_SOFT, rx=10)
    text(lx + 60, LEG_Y + 4, "Capability", 10.5, 700, TEAL, "middle")
    text(lx + 130, LEG_Y + 4.5, "ECM capability used (from the layered view)", 12.5, 400, MUTED)
    lx += 440
    path([(lx, LEG_Y), (lx + 40, LEG_Y)])
    text(lx + 50, LEG_Y + 4.5, "Main flow", 12.5, 400, MUTED)
    lx += 150
    path([(lx, LEG_Y), (lx + 40, LEG_Y)], dash="5 5")
    text(lx + 50, LEG_Y + 4.5, "Request, reply or lookup", 12.5, 400, MUTED)
    lx += 240
    rect(lx, LEG_Y - 10, 30, 20, WHITE, BORDER, 5, 1.4)
    text(lx + 40, LEG_Y + 4.5, "Outside the ECM", 12.5, 400, MUTED)

    # The result
    rect(LX, RES_Y, W - 2 * LX, RES_H, WHITE, BORDER, 16, 1.5)
    icon("clipboard", LX + 44, RES_Y + RES_H / 2, box=False, colour=NAVY)
    text(LX + 74, RES_Y + RES_H / 2 + 11, "THE RESULT", 30, 700, NAVY, ls=0.6, head=True)
    line(LX + 270, RES_Y + 20, LX + 270, RES_Y + RES_H - 20, BORDER, 1.5)
    rw = (W - 2 * LX - 300) / len(RESULTS)
    for i, r in enumerate(RESULTS):
        x = LX + 300 + i * rw
        icon("check", x + 16, RES_Y + RES_H / 2, box=False)
        a, b = r.split("\n")
        text(x + 40, RES_Y + RES_H / 2 - 4, a, 16.5, 600, NAVY)
        text(x + 40, RES_Y + RES_H / 2 + 18, b, 16.5, 600, NAVY)


# ---------------------------------------------------------------- SVG
def to_svg():
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H:.0f}" '
         f'viewBox="0 0 {W} {H:.0f}" font-family="{FONT}">',
         f'<defs><marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" '
         f'markerHeight="7" orient="auto-start-reverse"><path d="M1,1 L9,5 L1,9 Z" fill="{TEAL}"/>'
         f'</marker></defs>']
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
            o.append(f'<line x1="{a["x1"]:.1f}" y1="{a["y1"]:.1f}" x2="{a["x2"]:.1f}" '
                     f'y2="{a["y2"]:.1f}" stroke="{a["colour"]}" stroke-width="{a["sw"]}" '
                     f'stroke-linecap="round"{dash}/>')
        elif kind == "path":
            d = " ".join(f"{'M' if i == 0 else 'L'}{x:.1f},{y:.1f}" for i, (x, y) in enumerate(a["pts"]))
            dash = f' stroke-dasharray="{a["dash"]}"' if a["dash"] else ""
            end = ' marker-end="url(#ah)"' if a["end"] else ""
            start = ' marker-start="url(#ah)"' if a["start"] else ""
            o.append(f'<path d="{d}" fill="none" stroke="{a["colour"]}" stroke-width="{a["sw"]}" '
                     f'stroke-linejoin="round"{dash}{end}{start}/>')
        elif kind == "diamond":
            cx, cy, w, h = a["cx"], a["cy"], a["w"], a["h"]
            pts = f"{cx},{cy - h / 2} {cx + w / 2},{cy} {cx},{cy + h / 2} {cx - w / 2},{cy}"
            o.append(f'<polygon points="{pts}" fill="{a["fill"]}" stroke="{a["stroke"]}" '
                     f'stroke-width="{a["sw"]}" stroke-linejoin="round"/>')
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

    def edge(pts, style):
        (x1, y1), (x2, y2) = pts[0], pts[-1]
        mids = "".join(f'<mxPoint x="{x:.1f}" y="{y:.1f}"/>' for x, y in pts[1:-1])
        arr = f'<Array as="points">{mids}</Array>' if mids else ""
        cells.append(f'<mxCell id="{nid()}" style="{style}" edge="1" parent="1">'
                     f'<mxGeometry relative="1" as="geometry">'
                     f'<mxPoint x="{x1:.1f}" y="{y1:.1f}" as="sourcePoint"/>'
                     f'<mxPoint x="{x2:.1f}" y="{y2:.1f}" as="targetPoint"/>{arr}'
                     f'</mxGeometry></mxCell>')

    def stroke(a):
        return (f"strokeColor={a['stroke']};strokeWidth={a['sw']};" if a["stroke"] != "none"
                else "strokeColor=none;")

    for kind, a in shapes:
        if kind == "rect":
            arc = f"rounded=1;absoluteArcSize=1;arcSize={a['rx'] * 2};" if a["rx"] else "rounded=0;"
            vertex(f"{arc}fillColor={a['fill']};{stroke(a)}", a["x"], a["y"], a["w"], a["h"])
        elif kind == "ellipse":
            vertex(f"ellipse;fillColor={a['fill']};{stroke(a)}", a["cx"] - a["rx"], a["cy"] - a["ry"],
                   2 * a["rx"], 2 * a["ry"])
        elif kind == "diamond":
            vertex(f"rhombus;fillColor={a['fill']};{stroke(a)}", a["cx"] - a["w"] / 2,
                   a["cy"] - a["h"] / 2, a["w"], a["h"])
        elif kind == "line":
            dash = f"dashed=1;dashPattern={a['dash']};" if a["dash"] else ""
            edge([(a["x1"], a["y1"]), (a["x2"], a["y2"])],
                 f"endArrow=none;startArrow=none;{dash}rounded=0;strokeColor={a['colour']};"
                 f"strokeWidth={a['sw']};html=1;")
        elif kind == "path":
            dash = "dashed=1;dashPattern=5 5;" if a["dash"] else ""
            end = "endArrow=block;endFill=1;endSize=6;" if a["end"] else "endArrow=none;"
            start = "startArrow=block;startFill=1;startSize=6;" if a["start"] else "startArrow=none;"
            edge(a["pts"], f"{end}{start}{dash}rounded=1;edgeStyle=none;strokeColor={a['colour']};"
                           f"strokeWidth={a['sw']};html=1;")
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
    return ('<mxfile host="build_workflow.py"><diagram id="uwflow" name="UW submission workflow">'
            f'<mxGraphModel grid="0" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" '
            f'fold="1" page="1" pageScale="1" pageWidth="{W}" pageHeight="{H:.0f}" '
            f'background="{BG}" math="0" shadow="0"><root><mxCell id="0"/>'
            '<mxCell id="1" parent="0"/>' + "".join(cells) + '</root></mxGraphModel></diagram></mxfile>')


if __name__ == "__main__":
    compose()
    here = Path(__file__).parent
    (here / "uw-submission-workflow.svg").write_text(to_svg())
    (here / "uw-submission-workflow.drawio").write_text(to_drawio())
    print(f"ok  canvas {W}x{H:.0f}")
