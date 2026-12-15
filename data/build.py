"""Generate the Open Document Hub concentric view as SVG and draw.io.

Rings, inside out: canonical document -> sub-capabilities -> capability
groups -> ECM solution -> consumers. Edit the DATA section and re-run:
    python3 build.py
"""
import math
from html import escape
from pathlib import Path

# ---------------------------------------------------------------- DATA
TITLE = "A modern content platform around one canonical document"
KICKER = "OPEN DOCUMENT HUB  |  CONCENTRIC VIEW"
SUBTITLE = ("Capabilities are grouped and delivered by one ECM solution, "
            "which serves every consuming application.")
FOOTER = ("One source of truth  •  grouped capabilities  •  "
          "one governed ECM layer  •  connected consumers")
# Traits of the canonical document, shown on the ring around it (label, angle).
TRAITS = [("ONE VERSION", 90), ("ONE ID", 30), ("METADATA", 330),
          ("AUDIT TRAIL", 270), ("RETENTION", 210), ("PERMISSIONS", 150)]
ECM_LABEL = "ECM SOLUTION  ·  REPOSITORY  ·  SERVICES  ·  SECURITY"

# Each group: name, colour, angle of its centre (degrees, 0 = right, CCW),
# and its sub-capabilities (title, detail) in clockwise order.
GROUPS = [
    ("Capture & enrich", "#2563EB", 45, [
        ("Capture + ingestion", "Intake • dedupe • split"),
        ("Classify + extract", "Types • key fields"),
        ("Metadata + taxonomy", "Shared terms • tags"),
    ]),
    ("Find & understand", "#0D9488", 315, [
        ("Semantic search", "Meaning • filters • full text"),
        ("Version + link map", "History • account • policy"),
        ("AI assist + summaries", "Grounded insights"),
    ]),
    ("Process & connect", "#7C3AED", 225, [
        ("Workflow + review", "Routing • exceptions"),
        ("APIs + integrations", "Events • app connections"),
        ("Content lifecycle", "Archive • records • expiry"),
    ]),
    ("Govern & protect", "#B45309", 135, [
        ("Retention + legal hold", "Preserve • dispose • prove"),
        ("Audit + lineage", "Views • changes • source"),
        ("Governance + access", "Roles • encryption • PII"),
    ]),
]

# Consumers: title, detail, angle (degrees).
CONSUMERS = [
    ("Pega underwriter", "Workbench", 90),
    ("Email + portal", "Intake • correspondence", 30),
    ("Duck Creek", "Rating • quote • policy", 330),
    ("Analytics", "Search • reports • insights", 270),
    ("AI + automation", "Summaries • extraction", 210),
    ("Operations apps", "Service • case tools", 150),
]

# ---------------------------------------------------------------- LAYOUT
W = 1760
HEADER_H = 170
CX = W / 2
R_DOC = 118          # canonical document circle
R_TRAIT_IN, R_TRAIT_OUT = 138, 176     # traits ring around the document
R_FLOW = 232         # clockwise content-flow loop
R_SUB = 385          # centre of sub-capability cards
SUB_W, SUB_H = 188, 62
R_GRP_IN, R_GRP_OUT = 500, 548     # capability-group arc band
R_ECM_IN, R_ECM_OUT = 578, 622     # ECM band
R_CON = 815          # centre of consumer cards
CON_W, CON_H = 264, 78
GAP_DEG = 2.2        # gap between group arcs
CY = HEADER_H + 30 + R_CON + CON_H / 2
FOOT_Y = CY + R_CON + CON_H / 2 + 34
H = FOOT_Y + 52 + 36

NAVY = "#0F1B2D"
INK = "#1F2937"
MUTED = "#64748B"
FONT = "Inter, 'Segoe UI', Helvetica, Arial, sans-serif"


def pol(r, deg):
    a = math.radians(deg)
    return CX + r * math.cos(a), CY - r * math.sin(a)


def sub_positions():
    out = []
    for gname, colour, gdeg, subs in GROUPS:
        for i, (t, d) in enumerate(subs):
            deg = gdeg + 30 - 30 * i          # clockwise within the group
            x, y = pol(R_SUB, deg)
            out.append(dict(group=gname, colour=colour, deg=deg, title=t,
                            detail=d, x=x - SUB_W / 2, y=y - SUB_H / 2))
    return out


def check_layout(subs):
    """Fail loudly if cards overlap or poke into the group band."""
    def overlap(a, b, w, h, pad=10):
        return not (a["x"] + w + pad <= b["x"] or b["x"] + w + pad <= a["x"]
                    or a["y"] + h + pad <= b["y"] or b["y"] + h + pad <= a["y"])
    for i, a in enumerate(subs):
        for b in subs[i + 1:]:
            assert not overlap(a, b, SUB_W, SUB_H), (a["title"], b["title"])
        corners = [(a["x"], a["y"]), (a["x"] + SUB_W, a["y"]),
                   (a["x"], a["y"] + SUB_H), (a["x"] + SUB_W, a["y"] + SUB_H)]
        far = max(math.hypot(px - CX, py - CY) for px, py in corners)
        near = min(math.hypot(px - CX, py - CY) for px, py in corners)
        assert far < R_GRP_IN - 12, (a["title"], far)
        assert near > R_FLOW + 30, (a["title"], near)
    for _, _, deg in CONSUMERS:
        x, y = pol(R_CON, deg)
        assert CON_W / 2 + 20 <= x <= W - CON_W / 2 - 20, deg
        dist = min(math.hypot(px - CX, py - CY) for px in (x - CON_W / 2, x + CON_W / 2)
                   for py in (y - CON_H / 2, y + CON_H / 2))
        assert dist > R_ECM_OUT + 30, (deg, dist)


def card_edge_point(cx, cy, w, h, deg, outward=True):
    """Where a radial line at `deg` leaves a w x h box centred on (cx, cy)."""
    a = math.radians(deg)
    dx, dy = math.cos(a), -math.sin(a)
    if not outward:
        dx, dy = -dx, -dy
    t = min((w / 2) / abs(dx) if dx else 1e9, (h / 2) / abs(dy) if dy else 1e9)
    return cx + dx * t, cy + dy * t


# ---------------------------------------------------------------- SVG
def arc_path(r, a0, a1):
    """Arc from angle a0 to a1 (degrees). Direction follows the sign."""
    x0, y0 = pol(r, a0)
    x1, y1 = pol(r, a1)
    large = 1 if abs(a1 - a0) > 180 else 0
    sweep = 0 if a1 > a0 else 1          # CCW in maths = sweep 0 in SVG
    return f"M{x0:.1f},{y0:.1f} A{r},{r} 0 {large} {sweep} {x1:.1f},{y1:.1f}"


def band_path(r_in, r_out, a0, a1):
    xo0, yo0 = pol(r_out, a0)
    xo1, yo1 = pol(r_out, a1)
    xi1, yi1 = pol(r_in, a1)
    xi0, yi0 = pol(r_in, a0)
    large = 1 if (a1 - a0) > 180 else 0
    return (f"M{xo0:.1f},{yo0:.1f} A{r_out},{r_out} 0 {large} 0 {xo1:.1f},{yo1:.1f} "
            f"L{xi1:.1f},{yi1:.1f} A{r_in},{r_in} 0 {large} 1 {xi0:.1f},{yi0:.1f} Z")


def svg(subs):
    o = []
    add = o.append
    add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H:.0f}" '
        f'viewBox="0 0 {W} {H:.0f}" font-family="{FONT}">')
    add('<defs>')
    for k, (_, c, gdeg, _) in enumerate(GROUPS):
        a0, a1 = gdeg - 45 + GAP_DEG, gdeg + 45 - GAP_DEG
        rm = (R_GRP_IN + R_GRP_OUT) / 2
        # Text reads left-to-right: upper arcs run CW, lower arcs run CCW.
        d = arc_path(rm, a1, a0) if math.sin(math.radians(gdeg)) > 0 else arc_path(rm, a0, a1)
        add(f'<path id="g{k}" d="{d}" fill="none"/>')
    rm = (R_ECM_IN + R_ECM_OUT) / 2
    add(f'<path id="ecmTop" d="{arc_path(rm, 170, 10)}" fill="none"/>')
    rt = (R_TRAIT_IN + R_TRAIT_OUT) / 2
    for k, (_, tdeg) in enumerate(TRAITS):
        d = (arc_path(rt, tdeg + 25, tdeg - 25) if math.sin(math.radians(tdeg)) > 0.01
             else arc_path(rt, tdeg - 25, tdeg + 25))
        add(f'<path id="tr{k}" d="{d}" fill="none"/>')
    add('<marker id="flow" viewBox="0 0 10 10" refX="6" refY="5" markerWidth="9" '
        'markerHeight="9" orient="auto"><path d="M1,1 L8,5 L1,9 Z" fill="#64748B"/></marker>')
    add(f'<path id="ecmBot" d="{arc_path(rm, 190, 350)}" fill="none"/>')
    add('</defs>')

    add(f'<rect width="{W}" height="{H:.0f}" fill="#FFFFFF"/>')
    # Header
    add(f'<rect width="{W}" height="{HEADER_H}" fill="{NAVY}"/>')
    add(f'<rect width="10" height="{HEADER_H}" fill="#2563EB"/>')
    add(f'<text x="60" y="52" fill="#93B4E8" font-size="17" font-weight="600" '
        f'letter-spacing="3">{escape(KICKER)}</text>')
    add(f'<text x="60" y="104" fill="#FFFFFF" font-size="38" font-weight="700">{escape(TITLE)}</text>')
    add(f'<text x="62" y="142" fill="#CBD5E1" font-size="19">{escape(SUBTITLE)}</text>')

    # Background discs
    add(f'<circle cx="{CX}" cy="{CY:.1f}" r="{R_CON + 8}" fill="#F7F9FC"/>')
    add(f'<circle cx="{CX}" cy="{CY:.1f}" r="{R_CON + 8}" fill="none" stroke="#D6DEE9" '
        f'stroke-width="1.5" stroke-dasharray="6 7"/>')
    add(f'<circle cx="{CX}" cy="{CY:.1f}" r="{R_GRP_IN - 4}" fill="#F1F5FB"/>')
    for _, c, gdeg, _ in GROUPS:
        add(f'<path d="{band_path(R_TRAIT_OUT + 8, R_GRP_IN - 6, gdeg - 45 + GAP_DEG, gdeg + 45 - GAP_DEG)}" '
            f'fill="{c}" fill-opacity="0.07"/>')
    add(f'<circle cx="{CX}" cy="{CY:.1f}" r="{R_FLOW}" fill="none" stroke="#94A3B8" '
        f'stroke-width="1.4" stroke-dasharray="3 6"/>')
    for deg in (90, 0, 270, 180):     # group boundaries, arrows run clockwise
        add(f'<path d="{arc_path(R_FLOW, deg + 7, deg - 7)}" fill="none" stroke="#64748B" '
            f'stroke-width="2" marker-end="url(#flow)"/>')

    # Consumer connectors (drawn first, under everything)
    for t, d, deg in CONSUMERS:
        x, y = pol(R_CON, deg)
        ex, ey = card_edge_point(x, y, CON_W, CON_H, deg, outward=False)
        bx, by = pol(R_ECM_OUT + 4, deg)
        add(f'<line x1="{ex:.1f}" y1="{ey:.1f}" x2="{bx:.1f}" y2="{by:.1f}" '
            f'stroke="#94A3B8" stroke-width="1.6" stroke-dasharray="5 5"/>')
        add(f'<circle cx="{bx:.1f}" cy="{by:.1f}" r="4" fill="{NAVY}"/>')

    # ECM band
    add(f'<circle cx="{CX}" cy="{CY:.1f}" r="{(R_ECM_IN + R_ECM_OUT) / 2}" fill="none" '
        f'stroke="{NAVY}" stroke-width="{R_ECM_OUT - R_ECM_IN}"/>')
    for pid in ("ecmTop", "ecmBot"):
        add(f'<text fill="#FFFFFF" font-size="15" font-weight="700" letter-spacing="3.2" '
            f'dominant-baseline="central"><textPath href="#{pid}" startOffset="50%" '
            f'text-anchor="middle">{escape(ECM_LABEL)}</textPath></text>')

    # Group bands + labels
    for k, (name, c, gdeg, _) in enumerate(GROUPS):
        a0, a1 = gdeg - 45 + GAP_DEG, gdeg + 45 - GAP_DEG
        add(f'<path d="{band_path(R_GRP_IN, R_GRP_OUT, a0, a1)}" fill="{c}"/>')
        add(f'<text fill="#FFFFFF" font-size="15" font-weight="700" letter-spacing="2.4" '
            f'dominant-baseline="central"><textPath href="#g{k}" startOffset="50%" '
            f'text-anchor="middle">{escape(name.upper())}</textPath></text>')

    # Spokes from the document's traits ring to every sub-capability
    for s in subs:
        cx, cy = s["x"] + SUB_W / 2, s["y"] + SUB_H / 2
        ix, iy = card_edge_point(cx, cy, SUB_W, SUB_H, s["deg"], outward=False)
        sx, sy = pol(R_TRAIT_OUT + 2, s["deg"])
        add(f'<line x1="{sx:.1f}" y1="{sy:.1f}" x2="{ix:.1f}" y2="{iy:.1f}" '
            f'stroke="{s["colour"]}" stroke-width="1.5" stroke-opacity="0.55"/>')
        add(f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="3" fill="{s["colour"]}"/>')
        add(f'<circle cx="{ix:.1f}" cy="{iy:.1f}" r="3.5" fill="#FFFFFF" stroke="{s["colour"]}" stroke-width="1.5"/>')

    # Sub-capability connectors + cards
    for s in subs:
        cx, cy = s["x"] + SUB_W / 2, s["y"] + SUB_H / 2
        ex, ey = card_edge_point(cx, cy, SUB_W, SUB_H, s["deg"])
        gx, gy = pol(R_GRP_IN, s["deg"])
        add(f'<line x1="{ex:.1f}" y1="{ey:.1f}" x2="{gx:.1f}" y2="{gy:.1f}" '
            f'stroke="{s["colour"]}" stroke-width="2"/>')
        add(f'<circle cx="{ex:.1f}" cy="{ey:.1f}" r="3.5" fill="{s["colour"]}"/>')
    for s in subs:
        x, y, c = s["x"], s["y"], s["colour"]
        add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{SUB_W}" height="{SUB_H}" rx="10" '
            f'fill="#FFFFFF" stroke="#D5DEEA" stroke-width="1.2"/>')
        add(f'<rect x="{x:.1f}" y="{y + 10:.1f}" width="4" height="{SUB_H - 20}" rx="2" fill="{c}"/>')
        add(f'<text x="{x + SUB_W / 2 + 2:.1f}" y="{y + 26:.1f}" text-anchor="middle" '
            f'fill="{INK}" font-size="14" font-weight="700">{escape(s["title"])}</text>')
        add(f'<text x="{x + SUB_W / 2 + 2:.1f}" y="{y + 45:.1f}" text-anchor="middle" '
            f'fill="{MUTED}" font-size="12">{escape(s["detail"])}</text>')

    # Canonical document
    add(f'<circle cx="{CX}" cy="{CY:.1f}" r="{R_TRAIT_OUT}" fill="#DCE7F8" stroke="#B9CBEA" stroke-width="1"/>')
    add(f'<circle cx="{CX}" cy="{CY:.1f}" r="{R_TRAIT_IN}" fill="#FFFFFF"/>')
    for k, (txt, _) in enumerate(TRAITS):
        pid = f"tr{k}"
        add(f'<text fill="#1E3A6E" font-size="11.5" font-weight="700" letter-spacing="1.4" '
            f'dominant-baseline="central"><textPath href="#{pid}" startOffset="50%" '
            f'text-anchor="middle">{escape(txt)}</textPath></text>')
    add(f'<circle cx="{CX}" cy="{CY:.1f}" r="{R_DOC}" fill="#1E4FA3"/>')
    ix, iy = CX - 22, CY - 78
    add(f'<rect x="{ix}" y="{iy:.1f}" width="44" height="56" rx="5" fill="#FFFFFF"/>')
    for k in range(3):
        add(f'<rect x="{ix + 10}" y="{iy + 14 + k * 11:.1f}" width="{24 - (k == 2) * 8}" '
            f'height="3" rx="1.5" fill="#1E4FA3"/>')
    add(f'<text x="{CX}" y="{CY + 14:.1f}" text-anchor="middle" fill="#FFFFFF" font-size="19" '
        f'font-weight="700" letter-spacing="1.5">CANONICAL</text>')
    add(f'<text x="{CX}" y="{CY + 38:.1f}" text-anchor="middle" fill="#FFFFFF" font-size="19" '
        f'font-weight="700" letter-spacing="1.5">DOCUMENT</text>')
    add(f'<text x="{CX}" y="{CY + 64:.1f}" text-anchor="middle" fill="#C7D7F2" '
        f'font-size="13">Versioned • stored once</text>')

    # Consumers
    for t, d, deg in CONSUMERS:
        x, y = pol(R_CON, deg)
        add(f'<rect x="{x - CON_W / 2:.1f}" y="{y - CON_H / 2:.1f}" width="{CON_W}" '
            f'height="{CON_H}" rx="12" fill="{NAVY}"/>')
        add(f'<circle cx="{x - CON_W / 2 + 26:.1f}" cy="{y:.1f}" r="6" fill="#3B82F6"/>')
        add(f'<text x="{x + 12:.1f}" y="{y - 5:.1f}" text-anchor="middle" fill="#FFFFFF" '
            f'font-size="17" font-weight="700">{escape(t)}</text>')
        add(f'<text x="{x + 12:.1f}" y="{y + 18:.1f}" text-anchor="middle" fill="#CBD5E1" '
            f'font-size="13">{escape(d)}</text>')

    # Legend + footer
    ly = FOOT_Y - 6
    items = [("#1E4FA3", "Source of truth"), ("#DCE7F8", "Document traits"), ("#94A3B8", "Sub-capability"),
             ("#2563EB", "Capability group"), (NAVY, "ECM solution"), ("#3B82F6", "Consumer"), ("#64748B", "Content flow (clockwise)")]
    lx = CX - 600
    for colour, label in items:
        add(f'<rect x="{lx}" y="{ly - 8}" width="14" height="14" rx="3" fill="{colour}"/>')
        add(f'<text x="{lx + 22}" y="{ly + 4}" fill="{MUTED}" font-size="13">{label}</text>')
        lx += 160
    fy = FOOT_Y + 18
    add(f'<rect x="{CX - 620}" y="{fy}" width="1240" height="52" rx="12" fill="#EEF3FA" '
        f'stroke="#D5DEEA"/>')
    add(f'<text x="{CX}" y="{fy + 32}" text-anchor="middle" fill="{INK}" font-size="18" '
        f'font-weight="600">{escape(FOOTER)}</text>')
    add('</svg>')
    return "\n".join(o)


# ---------------------------------------------------------------- DRAW.IO
def drawio(subs):
    cells = []
    nid = [2]

    def cell(value, style, x, y, w, h):
        i = f"c{nid[0]}"
        nid[0] += 1
        cells.append(f'<mxCell id="{i}" value="{escape(value, quote=True)}" style="{style}" '
                     f'vertex="1" parent="1"><mxGeometry x="{x:.1f}" y="{y:.1f}" '
                     f'width="{w:.1f}" height="{h:.1f}" as="geometry"/></mxCell>')
        return i

    def edge(x1, y1, x2, y2, style):
        i = f"c{nid[0]}"
        nid[0] += 1
        cells.append(f'<mxCell id="{i}" style="{style}" edge="1" parent="1">'
                     f'<mxGeometry relative="1" as="geometry">'
                     f'<mxPoint x="{x1:.1f}" y="{y1:.1f}" as="sourcePoint"/>'
                     f'<mxPoint x="{x2:.1f}" y="{y2:.1f}" as="targetPoint"/>'
                     f'</mxGeometry></mxCell>')

    font = "fontFamily=Helvetica;"
    cell("", f"rounded=0;fillColor={NAVY};strokeColor=none;", 0, 0, W, HEADER_H)
    cell("", "rounded=0;fillColor=#2563EB;strokeColor=none;", 0, 0, 10, HEADER_H)
    cell(KICKER, f"text;{font}fontSize=17;fontStyle=1;fontColor=#93B4E8;align=left;", 60, 30, 900, 30)
    cell(TITLE, f"text;{font}fontSize=38;fontStyle=1;fontColor=#FFFFFF;align=left;", 60, 72, 1400, 46)
    cell(SUBTITLE, f"text;{font}fontSize=19;fontColor=#CBD5E1;align=left;", 60, 124, 1400, 30)

    def disc(r, style):
        cell("", "ellipse;aspect=fixed;" + style, CX - r, CY - r, 2 * r, 2 * r)

    disc(R_CON + 8, "fillColor=#F7F9FC;strokeColor=#D6DEE9;strokeWidth=1.5;dashed=1;dashPattern=6 7;")

    for t, d, deg in CONSUMERS:
        x, y = pol(R_CON, deg)
        ex, ey = card_edge_point(x, y, CON_W, CON_H, deg, outward=False)
        bx, by = pol(R_ECM_OUT + 4, deg)
        edge(ex, ey, bx, by, "endArrow=oval;endFill=1;endSize=7;startArrow=none;"
             "strokeColor=#94A3B8;strokeWidth=1.6;dashed=1;html=1;")

    # ECM band: concentric partial ellipse spanning the full circle.
    arc_w_ecm = (R_ECM_OUT - R_ECM_IN) / R_ECM_OUT
    cell("", f"shape=mxgraph.basic.partConcEllipse;startAngle=0;endAngle=0.9999;"
         f"arcWidth={arc_w_ecm:.4f};fillColor={NAVY};strokeColor=none;",
         CX - R_ECM_OUT, CY - R_ECM_OUT, 2 * R_ECM_OUT, 2 * R_ECM_OUT)
    tx, ty = pol((R_ECM_IN + R_ECM_OUT) / 2, 90)
    cell("ECM SOLUTION", f"text;{font}fontSize=15;fontStyle=1;fontColor=#FFFFFF;"
         "align=center;verticalAlign=middle;", tx - 120, ty - 14, 240, 28)
    tx, ty = pol((R_ECM_IN + R_ECM_OUT) / 2, 270)
    cell("REPOSITORY · SERVICES · SECURITY", f"text;{font}fontSize=13;fontStyle=1;"
         "fontColor=#FFFFFF;align=center;verticalAlign=middle;", tx - 170, ty - 14, 340, 28)

    disc(R_GRP_IN - 4, "fillColor=#F1F5FB;strokeColor=none;")
    r_out_w, r_in_w = R_GRP_IN - 6, R_TRAIT_OUT + 8
    for _, c, gdeg, _ in GROUPS:
        a0, a1 = gdeg + 45 - GAP_DEG, gdeg - 45 + GAP_DEG
        cell("", f"shape=mxgraph.basic.partConcEllipse;startAngle={((90 - a0) % 360) / 360:.4f};"
             f"endAngle={((90 - a1) % 360) / 360:.4f};arcWidth={(r_out_w - r_in_w) / r_out_w:.4f};"
             f"fillColor={c};opacity=7;strokeColor=none;",
             CX - r_out_w, CY - r_out_w, 2 * r_out_w, 2 * r_out_w)
    disc(R_FLOW, "fillColor=none;strokeColor=#94A3B8;strokeWidth=1.4;dashed=1;dashPattern=3 6;")
    for deg in (90, 0, 270, 180):
        x1, y1 = pol(R_FLOW, deg + 7)
        x2, y2 = pol(R_FLOW, deg - 7)
        edge(x1, y1, x2, y2, "endArrow=block;endFill=1;endSize=7;strokeColor=#64748B;"
             "strokeWidth=2;curved=1;html=1;")

    # Group arcs. draw.io angles: 0 = top, clockwise, as a fraction of a turn.
    arc_w_grp = (R_GRP_OUT - R_GRP_IN) / R_GRP_OUT
    for name, c, gdeg, _ in GROUPS:
        a0 = gdeg + 45 - GAP_DEG          # maths angles, CCW from east
        a1 = gdeg - 45 + GAP_DEG

        def to_frac(deg):
            return ((90 - deg) % 360) / 360

        cell("", f"shape=mxgraph.basic.partConcEllipse;startAngle={to_frac(a0):.4f};"
             f"endAngle={to_frac(a1):.4f};arcWidth={arc_w_grp:.4f};fillColor={c};strokeColor=none;",
             CX - R_GRP_OUT, CY - R_GRP_OUT, 2 * R_GRP_OUT, 2 * R_GRP_OUT)
        lx, ly = pol((R_GRP_IN + R_GRP_OUT) / 2, gdeg)
        rot = -(gdeg - 90) if math.sin(math.radians(gdeg)) > 0 else -(gdeg + 90)
        cell(name.upper(), f"text;{font}fontSize=14;fontStyle=1;fontColor=#FFFFFF;align=center;"
             f"verticalAlign=middle;rotation={rot:.1f};", lx - 110, ly - 14, 220, 28)

    for s in subs:
        cx, cy = s["x"] + SUB_W / 2, s["y"] + SUB_H / 2
        ix, iy = card_edge_point(cx, cy, SUB_W, SUB_H, s["deg"], outward=False)
        sx, sy = pol(R_TRAIT_OUT + 2, s["deg"])
        edge(sx, sy, ix, iy, f"startArrow=oval;startFill=1;startSize=5;endArrow=oval;"
             f"endFill=0;endSize=6;strokeColor={s['colour']};strokeWidth=1.5;opacity=60;html=1;")
    for s in subs:
        cx, cy = s["x"] + SUB_W / 2, s["y"] + SUB_H / 2
        ex, ey = card_edge_point(cx, cy, SUB_W, SUB_H, s["deg"])
        gx, gy = pol(R_GRP_IN, s["deg"])
        edge(ex, ey, gx, gy, f"endArrow=none;startArrow=oval;startFill=1;startSize=6;"
             f"strokeColor={s['colour']};strokeWidth=2;html=1;")
    for s in subs:
        label = (f'<b style="color:{INK};font-size:14px">{escape(s["title"])}</b><br>'
                 f'<span style="color:{MUTED};font-size:12px">{escape(s["detail"])}</span>')
        cell(label, f"rounded=1;arcSize=16;whiteSpace=wrap;html=1;{font}fillColor=#FFFFFF;"
             f"strokeColor=#D5DEEA;strokeWidth=1.2;", s["x"], s["y"], SUB_W, SUB_H)
        cell("", f"rounded=1;arcSize=50;fillColor={s['colour']};strokeColor=none;",
             s["x"], s["y"] + 10, 4, SUB_H - 20)

    disc(R_TRAIT_OUT, "fillColor=#DCE7F8;strokeColor=#B9CBEA;strokeWidth=1;")
    disc(R_TRAIT_IN, "fillColor=#FFFFFF;strokeColor=none;")
    for txt, tdeg in TRAITS:
        lx, ly = pol((R_TRAIT_IN + R_TRAIT_OUT) / 2, tdeg)
        rot = -(tdeg - 90) if math.sin(math.radians(tdeg)) > 0.01 else -(tdeg + 90)
        cell(txt, f"text;{font}fontSize=11;fontStyle=1;fontColor=#1E3A6E;align=center;"
             f"verticalAlign=middle;rotation={rot:.1f};", lx - 55, ly - 10, 110, 20)
    label = ('<b style="font-size:19px;letter-spacing:1.5px">CANONICAL<br>DOCUMENT</b><br>'
             '<span style="font-size:13px;color:#C7D7F2">Versioned • stored once</span>')
    cell(label, f"ellipse;aspect=fixed;whiteSpace=wrap;html=1;{font}fillColor=#1E4FA3;"
         "strokeColor=none;fontColor=#FFFFFF;spacingTop=62;",
         CX - R_DOC, CY - R_DOC, 2 * R_DOC, 2 * R_DOC)
    ix, iy = CX - 22, CY - 78
    cell("", "rounded=1;arcSize=10;fillColor=#FFFFFF;strokeColor=none;", ix, iy, 44, 56)
    for k in range(3):
        cell("", "rounded=1;arcSize=50;fillColor=#1E4FA3;strokeColor=none;",
             ix + 10, iy + 14 + k * 11, 24 - (k == 2) * 8, 3)

    for t, d, deg in CONSUMERS:
        x, y = pol(R_CON, deg)
        label = (f'<b style="font-size:17px">{escape(t)}</b><br>'
                 f'<span style="font-size:13px;color:#CBD5E1">{escape(d)}</span>')
        cell(label, f"rounded=1;arcSize=14;whiteSpace=wrap;html=1;{font}fillColor={NAVY};"
             "strokeColor=none;fontColor=#FFFFFF;spacingLeft=24;",
             x - CON_W / 2, y - CON_H / 2, CON_W, CON_H)
        cell("", "ellipse;fillColor=#3B82F6;strokeColor=none;",
             x - CON_W / 2 + 20, y - 6, 12, 12)

    fy = FOOT_Y + 18
    cell(FOOTER, f"rounded=1;arcSize=22;whiteSpace=wrap;html=1;{font}fillColor=#EEF3FA;"
         f"strokeColor=#D5DEEA;fontSize=18;fontStyle=1;fontColor={INK};", CX - 620, fy, 1240, 52)

    body = "".join(cells)
    return ('<mxfile host="build.py"><diagram id="hub" name="Concentric view">'
            f'<mxGraphModel dx="{W}" dy="{H:.0f}" grid="0" gridSize="10" guides="1" tooltips="1" '
            f'connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{W}" '
            f'pageHeight="{H:.0f}" background="#FFFFFF" math="0" shadow="0"><root>'
            '<mxCell id="0"/><mxCell id="1" parent="0"/>'
            f'{body}</root></mxGraphModel></diagram></mxfile>')


if __name__ == "__main__":
    here = Path(__file__).parent
    subs = sub_positions()
    check_layout(subs)
    (here / "document-hub-concentric.svg").write_text(svg(subs))
    (here / "document-hub-concentric.drawio").write_text(drawio(subs))
    print(f"ok  canvas {W}x{H:.0f}")
