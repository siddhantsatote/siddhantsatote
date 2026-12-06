"""Renders the compact project cards in cards/projects/. Static, run by hand: python scripts/generate_projects.py"""
import os, sys, textwrap
import xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(__file__))
from generate_cards import subset_to_woff_b64, xml_esc, ensure_master_fonts

OUT = os.path.join(os.path.dirname(__file__), "..", "cards", "projects")
BLUE = "#2b5cff"

# (file, category, name, description, tags)
PROJECTS = [
    ("monocopter", "EMBEDDED · AERIAL", "Monocopter",
     "Single-rotor craft on an ESP32 with phase-locked cyclic control. Shown at VishwaNova, MIT-WPU.",
     ["ESP32", "Control", "Embedded"]),
    ("tvc-rocket", "EMBEDDED · ROCKETRY", "TVC Rocket",
     "Thrust-vector-controlled rocket with PID stabilisation and live WebSocket telemetry.",
     ["ESP32", "PID", "WebSocket"]),
    ("helios-x", "AEROSPACE · AEROTHON 2026", "HELIOS-X",
     "Hybrid-electric UAV propulsion and hydrogen-electric power research with team Nexus AeroLab.",
     ["UAV", "Propulsion", "Hydrogen"]),
    ("drone-detector", "COMPUTER VISION", "Drone Detector",
     "Real-time drone detection from a live phone or webcam feed using YOLO and WebRTC.",
     ["YOLO", "Roboflow", "WebRTC"]),
    ("bioenergy-expo", "FREELANCE · ACE EVENT MGMT", "BioEnergy India Expo",
     "Exhibitor registration and online payments for a three-day industry expo.",
     ["React", "Firebase", "Razorpay"]),
    ("stall-booking", "FREELANCE · ACE EVENT MGMT", "Stall Booking App",
     "Cinema-style stall booking and exhibitor management for a business expo.",
     ["Next.js", "Firebase"]),
    ("aetheron", "FREELANCE · TECH FEST", "Aetheron",
     "Website and registrations for a 3-day fest with ideathon, hackathon and eSports.",
     ["Next.js", "Supabase", "Vercel"]),
    ("codebreaker", "OWN PROJECT · SECURITY", "Codebreaker",
     "Security agent that runs dependency, secret and static scans and links related findings.",
     ["FastAPI", "Semgrep", "LLM"]),
    ("trucktalk", "OWN PROJECT · AI", "TruckTalk AI",
     "Turns truck dashboard photos into structured vehicle information using OCR and an LLM.",
     ["OCR", "Llama 3.3", "Groq"]),
    ("eventos", "OWN PROJECT · SAAS", "EventOS",
     "AI event-management SaaS with a WhatsApp-native assistant for organisers.",
     ["Next.js", "WhatsApp API", "Groq"]),
]

def card(cat, name, desc, tags):
    lines = textwrap.wrap(desc, 52)[:3]
    sample = f"{cat} {name} {desc} {' '.join(tags)} ↗"
    mono = subset_to_woff_b64("SpaceMono-Regular.ttf", sample)
    ital = subset_to_woff_b64("InstrumentSerif-Italic.ttf", sample)
    d = "".join(f'<text x="28" y="{98 + i*20}" font-family="-apple-system,BlinkMacSystemFont,\'Segoe UI\',Roboto,sans-serif" font-size="13.5" fill="#4b5563">{xml_esc(l)}</text>' for i, l in enumerate(lines))
    x, pills = 28, ""
    for t in tags:
        w = len(t) * 7.2 + 18
        pills += (f'<rect x="{x}" y="158" width="{w:.1f}" height="24" rx="6" fill="#ebebe8" stroke="#deded9"/>'
                  f'<text x="{x + w/2:.1f}" y="174" font-family="\'Space Mono\',monospace" font-size="10.5" fill="#4b5563" text-anchor="middle">{xml_esc(t)}</text>')
        x += w + 8
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 450 200" width="450" height="200">
<defs><style>
@font-face{{font-family:'Space Mono';src:url('data:font/woff;charset=utf-8;base64,{mono}') format('woff');}}
@font-face{{font-family:'Instrument Serif Italic';font-style:italic;src:url('data:font/woff;charset=utf-8;base64,{ital}') format('woff');}}
</style></defs>
<rect x="1" y="1" width="448" height="198" rx="18" fill="#f6f6f4" stroke="#e3e3de" stroke-width="1.5"/>
<rect x="28" y="26" width="8" height="8" rx="2" fill="{BLUE}"/>
<text x="44" y="34" font-family="'Space Mono',monospace" font-size="10.5" font-weight="700" letter-spacing="1.4" fill="#6b7280">{xml_esc(cat)}</text>
<text x="422" y="36" font-family="'Space Mono',monospace" font-size="18" fill="{BLUE}" text-anchor="end">&#x2197;</text>
<text x="28" y="76" font-family="'Instrument Serif Italic','Instrument Serif',serif" font-style="italic" font-size="32" fill="#111110">{xml_esc(name)}</text>
{d}{pills}
</svg>'''

ensure_master_fonts()
os.makedirs(OUT, exist_ok=True)
for f, cat, name, desc, tags in PROJECTS:
    svg = card(cat, name, desc, tags)
    ET.fromstring(svg)
    open(os.path.join(OUT, f + ".svg"), "w", encoding="utf-8").write(svg)
    print("ok", f, f"{len(svg)/1024:.0f}KB")
