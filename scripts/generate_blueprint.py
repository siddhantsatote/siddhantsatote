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
    # rocket
    R = f'<g id="rocket" stroke="{LN}" stroke-width="2" fill="none" stroke-linejoin="round">'
    R += '<animateTransform attributeName="transform" type="translate" values="0 0;0 -7;0 0" dur="6s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>'
    R += f'<path d="M860 205 C860 150 885 105 900 82 C915 105 940 150 940 205 Z" fill="{BG}"/>'
    R += f'<rect x="860" y="205" width="80" height="150" fill="{BG}"/>'
    R += f'<line x1="860" y1="226" x2="940" y2="226" stroke-width="1"/>'
    R += f'<rect x="874" y="238" width="52" height="34" rx="2" stroke-width="1.4"/><circle cx="884" cy="248" r="3" fill="{AC}" stroke="none"><animate attributeName="opacity" values="1;.15;1" dur="1.4s" repeatCount="indefinite"/></circle>'
    R += f'<line x1="892" y1="248" x2="918" y2="248" stroke-width="1"/><line x1="880" y1="258" x2="918" y2="258" stroke-width="1"/>'
    R += f'<rect x="874" y="282" width="52" height="58" rx="2" stroke-width="1.4"/><line x1="874" y1="301" x2="926" y2="301" stroke-width="1"/><line x1="874" y1="320" x2="926" y2="320" stroke-width="1"/>'
    R += f'<rect x="886" y="355" width="28" height="10" stroke-width="1.6"/>'
    R += f'<path d="M862 330 L826 408 M818 408 H834 M938 330 L974 408 M966 408 H982" stroke-width="2"/>'
    R += (f'<g><animateTransform attributeName="transform" type="rotate" values="-9 900 365;9 900 365;-9 900 365" dur="3.2s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1"/>'
          f'<path d="M888 365 L912 365 L922 408 L878 408 Z" fill="{BG}"/>'
          f'<path d="M882 408 L900 452 L918 408 Z" fill="{AC}" stroke="none"><animate attributeName="opacity" values=".95;.6;.95" dur=".35s" repeatCount="indefinite"/></path>'
          f'<path d="M892 408 L900 434 L908 408 Z" fill="#ffd9c4" stroke="none"/></g>')
    R += f'<circle cx="900" cy="388" r="40" stroke-dasharray="5 4" stroke-width="1" opacity=".8"/>'
    R += '</g>'
    b += f'<line x1="900" y1="58" x2="900" y2="490" stroke="{LN}" stroke-width="1" stroke-dasharray="16 4 3 4" opacity=".7"/>'
    b += R
    # callouts
    def lead(x1, y1, x2, y2): return f'<polyline points="{x1},{y1} {x2},{y2}" fill="none" stroke="{AC}" stroke-width="1.2"/><circle cx="{x1}" cy="{y1}" r="2.5" fill="{AC}"/>'
    b += lead(874, 255, 818, 255) + lead(874, 311, 818, 311)
    b += t(808, 260, "FLIGHT COMPUTER · ESP32", 15, TX, anchor="end")
    b += t(808, 316, "PID LOOP · LIVE TELEMETRY", 15, TX, anchor="end")
    b += lead(940, 388, 1000, 388)
    b += t(1008, 393, "TVC GIMBAL", 15, TX)
    b += t(1008, 413, "DETAIL A", 11, MU, ls=1)
    # dimension
    b += (f'<g stroke="{LN}" stroke-width="1" fill="none"><line x1="950" y1="82" x2="1138" y2="82" stroke-dasharray="3 3" opacity=".6"/>'
          f'<line x1="990" y1="452" x2="1138" y2="452" stroke-dasharray="3 3" opacity=".6"/>'
          f'<line x1="1130" y1="82" x2="1130" y2="452"/><path d="M1126 94 L1130 82 L1134 94 M1126 440 L1130 452 L1134 440" fill="{LN}" stroke="none"/></g>')
    b += f'<text transform="translate(1152 267) rotate(-90)" font-family="{MONO}" font-size="12" fill="{MU}" text-anchor="middle" letter-spacing="3">AIRFRAME</text>'
    # title block
    X, Y = 700, 486
    b += f'<rect x="{X}" y="{Y}" width="460" height="70" fill="{BG}" stroke="{LN}" stroke-width="1.5"/>'
    b += f'<line x1="{X}" y1="{Y+34}" x2="{X+460}" y2="{Y+34}" stroke="{LN}" stroke-width="1"/>'
    for vx in (X + 150, X + 300): b += f'<line x1="{vx}" y1="{Y+34}" x2="{vx}" y2="{Y+70}" stroke="{LN}" stroke-width="1"/>'
    b += t(X + 10, Y + 13, "TITLE", 10, AC, ls=1.5) + t(X + 10, Y + 28, "Full-stack · AI · Embedded", 15, TX)
    for vx, lab, val in ((X, "DRAWN BY", "S. SATOTE"), (X + 150, "LOCATION", "PUNE, IN"), (X + 300, "SHEET", "00 OF 07")):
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
    save(f"head-07-{th}.svg", header(th, "07", "Interactive", "WALK THE TOWN"))
    save(f"spec-{th}.svg", spec(th))
    save(f"foot-{th}.svg", footer(th))
