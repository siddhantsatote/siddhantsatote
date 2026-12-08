"""Renders the blueprint-style profile sheets into sheets/. Static: run by hand with `python scripts/generate_blueprint.py`."""
import os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from generate_cards import subset_to_woff_b64, xml_esc

OUT = os.path.join(os.path.dirname(__file__), "..", "sheets")
os.makedirs(OUT, exist_ok=True)

THEMES = {
    "light": dict(ink="#0f1b33", mute="#5d6b83", line="#c9d1de", accent="#d9400f", rule="#0f1b33"),
    "dark":  dict(ink="#e8eefc", mute="#8d9dba", line="#2b3652", accent="#ff7a45", rule="#e8eefc"),
}
MONO = "'Space Mono', ui-monospace, Menlo, monospace"
SERIF = "'Instrument Serif', Georgia, serif"
SERIF_I = "'Instrument Serif Italic', 'Instrument Serif', Georgia, serif"

def wrap(w, h, body, extra_css=""):
    texts = "".join(re.findall(r">([^<>]+)<", body))
    chars = html_unescape(texts) + " ·.,-0123456789"
    css = ""
    for fam, fn, style, probe in (("Space Mono", "SpaceMono-Regular.ttf", "normal", "font-family=\"'Space Mono'"),
                                  ("Instrument Serif", "InstrumentSerif-Regular.ttf", "normal", "font-family=\"'Instrument Serif',"),
                                  ("Instrument Serif Italic", "InstrumentSerif-Italic.ttf", "italic", "font-family=\"'Instrument Serif Italic'")):
        if probe not in body: continue
        css += (f"@font-face{{font-family:'{fam}';font-style:{style};"
                f"src:url('data:font/woff;base64,{subset_to_woff_b64(fn, chars)}') format('woff');}}")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">'
            f'<style>{css}{extra_css}</style>{body}</svg>')

def html_unescape(s):
    import html
    return html.unescape(s)

def save(name, svg):
    import xml.etree.ElementTree as ET
    ET.fromstring(svg)
    open(os.path.join(OUT, name), "w", encoding="utf-8").write(svg)
    print("ok", name, f"{len(svg)/1024:.0f}KB")

def t(x, y, s, size, fill, fam=MONO, anchor="start", ls=0, extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}" letter-spacing="{ls}" {extra}>{xml_esc(s)}</text>')

# ---------------------------------------------------------------- rows
SHEETS = [
    ("01", "Airborne", "EMBEDDED & AEROSPACE", [
        ("AE-01", "Monocopter", "Single-rotor craft with phase-locked cyclic control. Shown at VishwaNova.", "ESP32 · CONTROL", False),
        ("AE-02", "TVC Rocket", "Thrust-vector rocket with PID stabilisation and live telemetry. Hopper next.", "ESP32 · PID · WEBSOCKET", False),
        ("AE-03", "HELIOS-X", "Hybrid-electric UAV propulsion and hydrogen-electric power research.", "AEROTHON 2026 · NEXUS AEROLAB", False),
        ("AE-04", "Drone Detector", "Real-time drone detection from a live camera feed.", "YOLO · WEBRTC", True),
    ]),
    ("02", "Commissioned", "FREELANCE · ACE EVENT MANAGEMENT", [
        ("SW-01", "BioEnergy India Expo", "Exhibitor registration and online payments for a three-day expo.", "REACT · FIREBASE · RAZORPAY", False),
        ("SW-02", "Stall Booking", "Cinema-style stall booking and exhibitor management.", "NEXT.JS · FIREBASE", False),
        ("SW-03", "Aetheron", "Site and registrations for a fest with ideathon, hackathon and eSports.", "NEXT.JS · SUPABASE", True),
    ]),
    ("03", "Self-initiated", "OWN PROJECTS", [
        ("OW-01", "Codebreaker", "Security agent chaining dependency, secret and static scans.", "FASTAPI · SEMGREP · LLM", True),
        ("OW-02", "TruckTalk AI", "Truck dashboard photos turned into structured vehicle data.", "OCR · LLAMA 3.3", True),
        ("OW-03", "EventOS", "Event-management SaaS with a WhatsApp-native assistant.", "NEXT.JS · WHATSAPP API", False),
        ("OW-04", "ReelSave", "Android organiser for screenshots of social media reels.", "KOTLIN · COMPOSE", False),
    ]),
    ("04", "Community", "STUDENT HACKATHONS", [
        ("CM-01", "AtherHacks", "Hackathon community across Alard-affiliated colleges in Pune. I lead it.", "20+ TEAMS · 32 IDEATHON TEAMS", False),
    ]),
]
EXTRA_SHEETS = [("05", "Specifications"), ("06", "Flight log"), ("07", "Interactive")]

def row(th, rid, name, spec, tags, link):
    c = THEMES[th]
    b = t(0, 36, rid, 13, c["accent"], ls=1)
    b += t(92, 42, name, 32, c["ink"], SERIF_I)
    b += t(92, 66, spec, 13, c["mute"])
    b += t(950, 38, tags, 12, c["mute"], anchor="end", ls=.5)
    if link:
        b += (f'<path d="M966 46 L982 30 M970 30 H982 V42" fill="none" stroke="{c["accent"]}" stroke-width="2" stroke-linecap="square"/>')
    b += f'<rect x="0" y="85" width="1000" height="1" fill="{c["line"]}"/>'
    return wrap(1000, 86, b)

def header(th, num, title, note):
    c = THEMES[th]
    b = f'<rect x="0" y="1" width="1000" height="2" fill="{c["rule"]}"/>'
    b += t(0, 42, "SHEET " + num, 13, c["accent"], ls=2)
    b += t(0, 92, title, 46, c["ink"], SERIF)
    b += t(1000, 42, note, 12, c["mute"], anchor="end", ls=1)
    return wrap(1000, 108, b)

def spec(th):
    c = THEMES[th]
    cols = [("SOFTWARE", ["React · Next.js · TypeScript", "Python · FastAPI", "Firebase · Supabase · Vercel", "Kotlin · Jetpack Compose"]),
            ("INTELLIGENCE", ["Groq-hosted LLMs", "OCR · document pipelines", "YOLOv8 · MobileSAM", "OpenCV"]),
            ("HARDWARE", ["ESP32 · PID control", "8051 assembly · Keil", "FPGA · Verilog HDL", "UAV propulsion"])]
    b = ""
    for i, (lab, items) in enumerate(cols):
        x = i * 340
        b += t(x, 24, lab, 12, c["accent"], ls=2)
        for j, it in enumerate(items):
            b += t(x, 56 + j * 28, it, 15, c["ink"])
    b += f'<rect x="0" y="150" width="1000" height="1" fill="{c["line"]}"/>'
    return wrap(1000, 152, b)

def footer(th):
    c = THEMES[th]
    b = f'<rect x="0" y="1" width="1000" height="2" fill="{c["rule"]}"/>'
    b += t(0, 34, "END OF SET", 12, c["accent"], ls=2)
    b += t(1000, 34, "DRAWN BY S. SATOTE · PUNE, IN · REV 2026", 12, c["mute"], anchor="end", ls=1)
    return wrap(1000, 48, b)

# ---------------------------------------------------------------- hero
def hero():
    BG, GRID, LN, TX, MU, AC = "#0a2342", "#16376a", "#9cc4ff", "#eaf2ff", "#6f98d1", "#ff7a45"
    b = f'<rect width="1200" height="600" fill="{BG}"/>'
    # grid
    for x in range(0, 1201, 20):
        b += f'<line x1="{x}" y1="0" x2="{x}" y2="600" stroke="{GRID}" stroke-width="{1 if x % 100 == 0 else .5}" opacity="{.9 if x % 100 == 0 else .55}"/>'
    for y in range(0, 601, 20):
        b += f'<line x1="0" y1="{y}" x2="1200" y2="{y}" stroke="{GRID}" stroke-width="{1 if y % 100 == 0 else .5}" opacity="{.9 if y % 100 == 0 else .55}"/>'
    # frame and zone marks
    b += f'<rect x="16" y="16" width="1168" height="568" fill="none" stroke="{LN}" stroke-width="1.5"/>'
    b += f'<rect x="28" y="28" width="1144" height="544" fill="none" stroke="{LN}" stroke-width=".7" opacity=".7"/>'
    for i in range(6):
        cx = 28 + 1144 / 6 * (i + .5)
        b += t(f"{cx:.0f}", 26, str(i + 1), 10, MU, anchor="middle")
        b += t(f"{cx:.0f}", 581, str(i + 1), 10, MU, anchor="middle")
        if i: b += f'<line x1="{28 + 1144/6*i:.0f}" y1="16" x2="{28 + 1144/6*i:.0f}" y2="28" stroke="{LN}" stroke-width=".7"/>'
    for i, L in enumerate("ABCD"):
        cy = 28 + 544 / 4 * (i + .5)
        b += t(22, f"{cy+3:.0f}", L, 10, MU, anchor="middle")
        b += t(1178, f"{cy+3:.0f}", L, 10, MU, anchor="middle")
    # text block
    b += t(64, 76, "DWG NO. SS-2026 · COVER SHEET", 13, AC, ls=2)
    b += t(60, 226, "Siddhant", 136, TX, SERIF, ls=-2)
    b += t(60, 352, "Satote", 136, TX, SERIF_I, ls=-2)
    b += t(64, 424, "FULL-STACK · AI SYSTEMS · EMBEDDED · UAV", 16, TX, ls=1.5)
    b += t(64, 452, "PUNE, INDIA · ALARD COLLEGE OF ENGINEERING · LEADS ATHERHACKS", 13, MU, ls=.5)
    b += t(64, 522, "NOTES", 12, AC, ls=2)
    b += t(64, 544, "1. TEST BEFORE YOU TRUST.   2. SHIP THE REPO.", 13, MU, ls=.5)
    # drone (isometric 3D, true plane geometry so the props spin correctly)
    import math
    TH, PH, SC = math.radians(35), math.radians(32), 1.25
    OX, OY = 905, 270
    TOP, SD1, SD2 = "#17407a", "#0d2b55", "#0a2346"
    def proj(x, y, z):
        x1 = x * math.cos(TH) - y * math.sin(TH); y1 = x * math.sin(TH) + y * math.cos(TH)
        return x1 * SC, -(z * math.cos(PH) + y1 * math.sin(PH)) * SC, y1 * math.cos(PH) - z * math.sin(PH)
    def plane(ox, oy, z):
        e, f, _ = proj(ox, oy, z); a, c, _ = proj(ox + 1, oy, z); bb, d, _ = proj(ox, oy + 1, z)
        return (a - e, c - f, bb - e, d - f, e, f)
    def mat(m): return "matrix(%.4f %.4f %.4f %.4f %.2f %.2f)" % m
    def vis(nx, ny, nz): return -(nx * math.sin(TH) + ny * math.cos(TH)) * math.cos(PH) + nz * math.sin(PH) > 1e-6
    def pts(ps): return " ".join("%.1f,%.1f" % (q[0], q[1]) for q in ps)
    def box(cx, cy, cz, hx, hy, hz, rot):
        ca, sa = math.cos(rot), math.sin(rot)
        W = lambda lx, ly, lz: proj(cx + lx * ca - ly * sa, cy + lx * sa + ly * ca, cz + lz)
        out = ""
        faces = [((0, 0, 1), TOP, [(-hx, -hy, hz), (hx, -hy, hz), (hx, hy, hz), (-hx, hy, hz)]),
                 ((ca, sa, 0), SD1, [(hx, -hy, -hz), (hx, hy, -hz), (hx, hy, hz), (hx, -hy, hz)]),
                 ((-ca, -sa, 0), SD1, [(-hx, -hy, -hz), (-hx, hy, -hz), (-hx, hy, hz), (-hx, -hy, hz)]),
                 ((-sa, ca, 0), SD2, [(-hx, hy, -hz), (hx, hy, -hz), (hx, hy, hz), (-hx, hy, hz)]),
                 ((sa, -ca, 0), SD2, [(-hx, -hy, -hz), (hx, -hy, -hz), (hx, -hy, hz), (-hx, -hy, hz)])]
        for n, fill, corners in faces:
            if vis(*n): out += f'<polygon points="{pts([W(*q) for q in corners])}" fill="{fill}"/>'
        return out
    def cyl(mx, my, z0, z1, r):
        mt, mb = plane(mx, my, z1), plane(mx, my, z0)
        k = math.hypot(mt[0], mt[2]); du, dv = r * mt[0] / k, r * mt[2] / k
        sp = [proj(mx + du, my + dv, z1), proj(mx - du, my - dv, z1), proj(mx - du, my - dv, z0), proj(mx + du, my + dv, z0)]
        return (f'<g transform="{mat(mb)}"><circle r="{r}" fill="{SD2}" vector-effect="non-scaling-stroke"/></g>'
                f'<polygon points="{pts(sp)}" fill="{SD1}"/>'
                f'<g transform="{mat(mt)}"><circle r="{r}" fill="{TOP}" vector-effect="non-scaling-stroke"/><circle r="{r*.35:.1f}" fill="{LN}" stroke="none"/></g>')
    def prop(mx, my, z, i):
        d = ("0", "360") if i % 2 == 0 else ("360", "0")
        return (f'<g transform="{mat(plane(mx, my, z))}"><circle r="48" fill="{LN}" fill-opacity=".07" stroke-dasharray="5 4" stroke-width="1" vector-effect="non-scaling-stroke" opacity=".9"/>'
                f'<g><animateTransform attributeName="transform" type="rotate" from="{d[0]}" to="{d[1]}" dur=".7s" repeatCount="indefinite"/>'
                f'<ellipse rx="45" ry="4.5" fill="{LN}" fill-opacity=".3" stroke-width="1.2" vector-effect="non-scaling-stroke"/></g>'
                f'<circle r="5" fill="{BG}" stroke-width="1.4" vector-effect="non-scaling-stroke"/></g>')
    M = 78
    items = []
    for i, (sx, sy) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
        mx, my = sx * M, sy * M; ang = math.atan2(sy, sx)
        items.append((proj(mx * .55, my * .55, 0)[2], box(mx * .55 * 1.0, my * .55 * 1.0, 0, 48, 5, 4, ang)))
        lx, ly = sx * 42, sy * 42
        leg = (f'<polyline points="{pts([proj(sx*22, sy*22, -8), proj(lx, ly, -46)])}" fill="none" stroke-width="2.6"/>'
               f'<polyline points="{pts([proj(lx - 8, ly, -46), proj(lx + 8, ly, -46)])}" fill="none" stroke-width="2.6"/>')
        items.append((proj(lx, ly, -30)[2], leg))
        items.append((proj(mx, my, 10)[2] - 0.5, cyl(mx, my, 4, 16, 12) + prop(mx, my, 20, i)))
    items.append((proj(0, 40, -12)[2], box(0, 40, -12, 9, 10, 7, 0)))
    fc = plane(0, 0, 12)
    body = box(0, 0, 2, 28, 28, 10, 0)
    body += (f'<g transform="{mat(fc)}" fill="none" stroke-width="1.4"><rect x="-20" y="2" width="40" height="22" rx="2" fill="{BG}" vector-effect="non-scaling-stroke"/>'
             f'<circle cx="-13" cy="9" r="2.6" fill="{AC}" stroke="none"><animate attributeName="opacity" values="1;.15;1" dur="1.4s" repeatCount="indefinite"/></circle>'
             f'<line x1="-6" y1="9" x2="14" y2="9" stroke-width="1" vector-effect="non-scaling-stroke"/><line x1="-14" y1="17" x2="14" y2="17" stroke-width="1" vector-effect="non-scaling-stroke"/>'
             f'<rect x="-20" y="-24" width="40" height="20" rx="2" fill="{BG}" vector-effect="non-scaling-stroke"/><line x1="-7" y1="-24" x2="-7" y2="-4" stroke-width="1" vector-effect="non-scaling-stroke"/><line x1="7" y1="-24" x2="7" y2="-4" stroke-width="1" vector-effect="non-scaling-stroke"/>'
             f'<path d="M-6 28 L0 36 L6 28 Z" fill="{AC}" stroke="none"/></g>')
    items.append((proj(0, 0, 2)[2], body))
    items.sort(key=lambda it: -it[0])
    shadow = (f'<g transform="{mat(plane(0, 0, -50))}"><circle r="72" fill="{LN}" fill-opacity=".08" stroke-dasharray="5 4" stroke-width="1" vector-effect="non-scaling-stroke" opacity=".8"/></g>'
              f'<polyline points="{pts([proj(0, 0, -8), proj(0, 0, -50)])}" fill="none" stroke-width="1" stroke-dasharray="3 3" opacity=".7"/>')
    D = (f'<g transform="translate({OX} {OY})" stroke="{LN}" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round">{shadow}'
         f'<g><animateTransform attributeName="transform" type="translate" values="0 0;0 -9;0 0" dur="5s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>'
         + "".join(i[1] for i in items) + '</g></g>')
    b += D
    # axis triad
    TX0, TY0 = 1098, 416
    for lab, v in (("X", (1, 0, 0)), ("Y", (0, 1, 0)), ("Z", (0, 0, 1))):
        px, py, _ = proj(*v); n = math.hypot(px, py); px, py = px / n * 34, py / n * 34
        b += f'<line x1="{TX0}" y1="{TY0}" x2="{TX0+px:.1f}" y2="{TY0+py:.1f}" stroke="{LN}" stroke-width="1.4"/>'
        b += t(f"{TX0+px*1.32:.1f}", f"{TY0+py*1.32+4:.1f}", lab, 11, MU, anchor="middle")
    b += f'<circle cx="{TX0}" cy="{TY0}" r="2.5" fill="{AC}"/>'
    # callouts
    def lead(x1, y1, x2, y2): return f'<polyline points="{x1:.0f},{y1:.0f} {x2:.0f},{y2:.0f}" fill="none" stroke="{AC}" stroke-width="1.2"/><circle cx="{x1:.0f}" cy="{y1:.0f}" r="2.5" fill="{AC}"/>'
    fx, fy, _ = proj(0, 14, 12); bx, by, _ = proj(0, -14, 12)
    mxs = max(((proj(sx * M, sy * M, 16), (sx, sy)) for sx in (-1, 1) for sy in (-1, 1)), key=lambda q: q[0][0])
    b += lead(OX + fx, OY + fy, 700, OY + fy) + lead(OX + bx, OY + by, 700, OY + by + 32 if abs(by - fy) < 20 else OY + by)
    b += t(690, OY + fy + 5, "ESP32 CONTROLLER", 15, TX, anchor="end")
    yb = OY + by + 32 if abs(by - fy) < 20 else OY + by
    b += t(690, yb + 5, "BATTERY · POWER", 15, TX, anchor="end")
    mx_, my_ = OX + mxs[0][0], OY + mxs[0][1]
    b += lead(mx_, my_, 1030, 150) + f'<polyline points="1030,150 1042,150" fill="none" stroke="{AC}" stroke-width="1.2"/>'
    b += t(1048, 155, "MOTOR · PROP", 15, TX) + t(1048, 175, "DETAIL A", 11, MU, ls=1)
    # title block
    X, Y = 700, 486
    b += f'<rect x="{X}" y="{Y}" width="460" height="70" fill="{BG}" stroke="{LN}" stroke-width="1.5"/>'
    b += f'<line x1="{X}" y1="{Y+34}" x2="{X+460}" y2="{Y+34}" stroke="{LN}" stroke-width="1"/>'
    for vx in (X + 150, X + 300): b += f'<line x1="{vx}" y1="{Y+34}" x2="{vx}" y2="{Y+70}" stroke="{LN}" stroke-width="1"/>'
    b += t(X + 10, Y + 13, "TITLE", 10, AC, ls=1.5) + t(X + 10, Y + 28, "Full-stack · AI · Embedded", 15, TX)
    for vx, lab, val in ((X, "DRAWN BY", "S. SATOTE"), (X + 150, "LOCATION", "PUNE, IN"), (X + 300, "SHEET", "00 OF 06")):
        b += t(vx + 10, Y + 47, lab, 10, AC, ls=1.5) + t(vx + 10, Y + 63, val, 15, TX)
    return wrap(1200, 600, b)

save("hero.svg", hero())
for th in THEMES:
    for num, title, note, rows in SHEETS:
        save(f"head-{num}-{th}.svg", header(th, num, title, f"{note} · {len(rows)} DRAWING{'S' if len(rows) > 1 else ''}"))
        for rid, name, sp, tags, link in rows:
            save(f"row-{rid.lower()}-{th}.svg", row(th, rid, name, sp, tags, link))
    save(f"head-05-{th}.svg", header(th, "05", "Specifications", "STACK"))
    save(f"head-06-{th}.svg", header(th, "06", "Flight log", "A SNAKE EATS MY COMMITS"))
    save(f"spec-{th}.svg", spec(th))
    save(f"foot-{th}.svg", footer(th))
