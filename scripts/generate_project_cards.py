import base64
import html
import io
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PREVIEWS = ROOT / "assets" / "previews"
CARDS = ROOT / "assets" / "cards"
CARDS.mkdir(parents=True, exist_ok=True)


def crop_preview_b64(filename: str) -> str:
    src = PREVIEWS / filename
    im = Image.open(src).convert("RGB")
    # Crop inner viewport (remove outer 660x432 bezel: 10, 30, 650, 422) -> 640x392
    inner = im.crop((10, 30, 650, 422))
    # Resize and center-crop to 412x156 (2.64:1)
    target_w, target_h = 412, 156
    scale = max(target_w / inner.width, target_h / inner.height)
    resized = inner.resize((int(inner.width * scale), int(inner.height * scale)), Image.Resampling.LANCZOS)
    left = (resized.width - target_w) // 2
    top = max(0, (resized.height - target_h) // 3)
    cropped = resized.crop((left, top, left + target_w, top + target_h))
    buf = io.BytesIO()
    cropped.save(buf, format="JPEG", quality=86, optimize=True)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def piggy_schematic_svg() -> str:
    return '''    <!-- Custom Vector Schematic for Piggy Neuro-Symbolic Architecture -->
    <rect x="14" y="14" width="412" height="156" rx="8" fill="#132338" />
    <line x1="14" y1="54" x2="426" y2="54" stroke="#203b5b" stroke-width="0.6" stroke-dasharray="3 3" />
    <line x1="14" y1="128" x2="426" y2="128" stroke="#203b5b" stroke-width="0.6" stroke-dasharray="3 3" />

    <!-- Layer 1 Nodes -->
    <rect x="30" y="50" width="104" height="58" rx="7" fill="#0c1726" stroke="#235f61" stroke-width="1.2" />
    <circle cx="44" cy="66" r="3.5" fill="#439f50" />
    <text x="54" y="69" class="sch-tag">INGEST</text>
    <text x="42" y="86" class="sch-title">Cashflow</text>
    <text x="42" y="99" class="sch-sub">VND Profiler</text>

    <path d="M138 79 L164 79" stroke="#f4ac3e" stroke-width="1.5" stroke-dasharray="3 2" />
    <polygon points="164,75 170,79 164,83" fill="#f4ac3e" />

    <!-- Center Orchestrator -->
    <rect x="172" y="42" width="112" height="74" rx="8" fill="#0c1726" stroke="#f4ac3e" stroke-width="1.4" />
    <circle cx="186" cy="58" r="3.5" fill="#f4ac3e" />
    <text x="196" y="61" class="sch-tag">SOLVER</text>
    <text x="184" y="80" class="sch-title">Portfolio &amp;</text>
    <text x="184" y="94" class="sch-title">Grounding</text>
    <text x="184" y="108" class="sch-sub">0 Hallucinated #</text>

    <path d="M288 79 L314 79" stroke="#439f50" stroke-width="1.5" stroke-dasharray="3 2" />
    <polygon points="314,75 320,79 314,83" fill="#439f50" />

    <!-- Layer 3 Ledger -->
    <rect x="322" y="50" width="90" height="58" rx="7" fill="#0c1726" stroke="#bf553f" stroke-width="1.2" />
    <circle cx="336" cy="66" r="3.5" fill="#bf553f" />
    <text x="346" y="69" class="sch-tag">LEDGER</text>
    <text x="334" y="86" class="sch-title">Sandbox</text>
    <text x="334" y="99" class="sch-sub">Double-Entry</text>'''


PROJECTS = [
    {
        "filename": "project-01-fieldmate.svg",
        "num": "PROJECT / 01",
        "title": "FieldMate",
        "subtitle": "NASA SPACE APPS HCMC 2026 · TOP 12 LOCAL",
        "sub_color": "#439f50",
        "desc1": "Climate-adaptive cropping assistant synthesizing NASA",
        "desc2": "Earthdata with local station bulletins for Mekong farmers.",
        "tags": ["FLUTTER", "PYTHON", "NASA DATA"],
        "status": "LIVE DEMO",
        "status_color": "#439f50",
        "preview": "fieldmate-card.png",
    },
    {
        "filename": "project-02-optipack.svg",
        "num": "PROJECT / 02",
        "title": "OptiPack",
        "subtitle": "3D CARTONIZATION & OR-TOOLS CP-SAT",
        "sub_color": "#f4ac3e",
        "desc1": "End-to-end 3D packing assistant with ArUco CV metrology,",
        "desc2": "CP-SAT optimization, geometry validator & Three.js UI.",
        "tags": ["PYTHON", "OR-TOOLS", "THREE.JS"],
        "status": "LIVE DEMO",
        "status_color": "#439f50",
        "preview": "optipack-card.png",
    },
    {
        "filename": "project-03-imove.svg",
        "num": "PROJECT / 03",
        "title": "IMOVE",
        "subtitle": "MULTI-AGENT TRANSIT PLANNER · 706 TESTS",
        "sub_color": "#f4ac3e",
        "desc1": "4-agent Singapore transit planner with rule-based vs. LLM",
        "desc2": "routing over OneMap, LTA DataMall, OpenWeather & PostGIS.",
        "tags": ["FASTAPI", "REACT", "SUPABASE"],
        "status": "LIVE DEMO",
        "status_color": "#439f50",
        "preview": "imove-card.png",
    },
    {
        "filename": "project-04-piggy.svg",
        "num": "PROJECT / 04",
        "title": "Piggy (MOMO_Piggy)",
        "subtitle": "MOMO TECH CONTEST 2026 · NEURO-SYMBOLIC AI",
        "sub_color": "#bf553f",
        "desc1": "Personal finance AI copilot pairing cashflow diagnostics",
        "desc2": "with quantitative solver, numeric grounding & ledger.",
        "tags": ["FASTAPI", "POSTGRESQL", "DOCKER"],
        "status": "BACKEND CORE",
        "status_color": "#f4ac3e",
        "preview": None,
    },
]


def render_card(p: dict) -> str:
    if p["preview"]:
        b64 = crop_preview_b64(p["preview"])
        visual_block = f'''    <clipPath id="well-clip">
      <rect x="14" y="14" width="412" height="156" rx="8" />
    </clipPath>
    <g clip-path="url(#well-clip)">
      <image href="data:image/jpeg;base64,{b64}" x="14" y="14" width="412" height="156" preserveAspectRatio="xMidYMid slice" />
      <rect x="14" y="14" width="412" height="156" fill="url(#well-fade)" />
    </g>
    <rect x="14" y="14" width="412" height="156" rx="8" fill="none" stroke="#203b5b" stroke-width="1" />'''
    else:
        visual_block = piggy_schematic_svg()

    # Render tech tags
    tags_svg = []
    tx = 18
    for tag in p["tags"]:
        tw = max(56, len(tag) * 7 + 18)
        tags_svg.append(
            f'    <rect x="{tx}" y="266" width="{tw}" height="20" rx="4" fill="#132338" stroke="#235f61" stroke-width="1" />\n'
            f'    <text x="{tx + tw // 2}" y="279" text-anchor="middle" class="pill">{html.escape(tag)}</text>'
        )
        tx += tw + 8
    tags_block = "\n".join(tags_svg)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 440 340" width="100%" role="img" aria-label="{html.escape(p['title'])}">
  <defs>
    <linearGradient id="well-fade" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="#0c1726" stop-opacity="0.18" />
      <stop offset="65%" stop-color="#0c1726" stop-opacity="0.32" />
      <stop offset="100%" stop-color="#0c1726" stop-opacity="0.92" />
    </linearGradient>
    <style>
      .badge-num {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
        font-size: 9.5px;
        font-weight: 700;
        fill: #f4ac3e;
        letter-spacing: 0.9px;
      }}
      .title {{
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        font-size: 18px;
        font-weight: 700;
        fill: #f1f5f9;
      }}
      .sub {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
        font-size: 9.5px;
        font-weight: 700;
        fill: {p["sub_color"]};
        letter-spacing: 0.7px;
      }}
      .desc {{
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        font-size: 12px;
        fill: #94a3b8;
      }}
      .pill {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
        font-size: 9.5px;
        font-weight: 600;
        fill: #cbd5e1;
      }}
      .cta {{
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        font-size: 11px;
        font-weight: 700;
        fill: #0c1726;
      }}
      .status {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
        font-size: 9.5px;
        font-weight: 600;
        fill: #94a3b8;
        letter-spacing: 0.6px;
      }}
      .sch-tag {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
        font-size: 8.5px;
        font-weight: 700;
        fill: #f4ac3e;
      }}
      .sch-title {{
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        font-size: 11.5px;
        font-weight: 700;
        fill: #f1f5f9;
      }}
      .sch-sub {{
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
        font-size: 9.5px;
        fill: #94a3b8;
      }}
    </style>
  </defs>

  <!-- Card Shell -->
  <rect x="0.6" y="0.6" width="438.8" height="338.8" rx="12" fill="#0c1726" stroke="#203b5b" stroke-width="1.2" />

  <!-- Upper Visual Well -->
{visual_block}

  <!-- Top-Left Project Number Badge -->
  <rect x="22" y="22" width="94" height="20" rx="5" fill="#0c1726" fill-opacity="0.90" stroke="#235f61" stroke-width="1" />
  <text x="69" y="35.5" text-anchor="middle" class="badge-num">{html.escape(p["num"])}</text>

  <!-- Text & Metadata -->
  <text x="18" y="194" class="title">{html.escape(p["title"])}</text>
  <text x="18" y="212" class="sub">{html.escape(p["subtitle"])}</text>
  <text x="18" y="233" class="desc">{html.escape(p["desc1"])}</text>
  <text x="18" y="250" class="desc">{html.escape(p["desc2"])}</text>

  <!-- Tech Pills -->
{tags_block}

  <!-- Bottom CTA Bar -->
  <rect x="18" y="298" width="132" height="26" rx="6" fill="#f4ac3e" />
  <text x="84" y="315" text-anchor="middle" class="cta">View repository &#8599;</text>

  <circle cx="332" cy="311" r="3.5" fill="{p["status_color"]}" />
  <text x="342" y="314.5" class="status">{html.escape(p["status"])}</text>
</svg>
'''


def main() -> None:
    for p in PROJECTS:
        out = CARDS / p["filename"]
        out.write_text(render_card(p), encoding="utf-8")
        print(f"Wrote {out.name} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
