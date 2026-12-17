import html
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

ITEMS = [
    (
        "01 · MEC-QA",
        "MEC System for Vietnamese Traditional Medicine QA",
        "Multi-expert collaboration & domain-grounded reasoning",
        0.78,
        "0s",
    ),
    (
        "02 · XAI-CF",
        "Counterfactual Explanations in XAI",
        "Actionable recourse experiments & faithfulness evaluation",
        0.66,
        "0.6s",
    ),
    (
        "03 · HARNESS",
        "Agentic Harness Engineering",
        "Tool-use loops, eval harnesses & deterministic guardrails",
        0.84,
        "1.2s",
    ),
    (
        "04 · NLP",
        "NLP Research Project",
        "Vietnamese domain representation & structured extraction",
        0.58,
        "1.8s",
    ),
]


def render_now_svg(theme: str) -> str:
    if theme == "dark":
        bg = "#0c1726"
        card_bg = "#132338"
        border = "#203b5b"
        inner_border = "#235f61"
        text_primary = "#f1f5f9"
        text_secondary = "#94a3b8"
        accent = "#f4ac3e"
        track = "#203b5b"
        tag_bg = "#132338"
        item_accents = ["#439f50", "#f4ac3e", "#bf553f", "#439f50"]
    else:
        bg = "#ffffff"
        card_bg = "#f6f8fa"
        border = "#d0d7de"
        inner_border = "#235f61"
        text_primary = "#0c1726"
        text_secondary = "#475569"
        accent = "#bf553f"
        track = "#e2e8f0"
        tag_bg = "#fef3c7"
        item_accents = ["#439f50", "#d98a1c", "#bf553f", "#235f61"]

    cards = []
    positions = [(24, 56), (468, 56), (24, 134), (468, 134)]
    card_w = 428
    card_h = 66

    for idx, ((tag, title, desc, pct, delay), (x, y)) in enumerate(zip(ITEMS, positions)):
        bar_w = int((card_w - 32) * pct)
        safe_tag = html.escape(tag)
        safe_title = html.escape(title)
        safe_desc = html.escape(desc)
        bar_color = item_accents[idx % len(item_accents)]
        cards.append(
            f'''    <g transform="translate({x}, {y})">
      <rect width="{card_w}" height="{card_h}" rx="8" fill="{card_bg}" stroke="{inner_border}" stroke-opacity="0.65" stroke-width="1" />
      <text x="16" y="21" class="tag">{safe_tag}</text>
      <text x="16" y="39" class="item-title">{safe_title}</text>
      <text x="16" y="54" class="item-desc">{safe_desc}</text>
      <rect x="16" y="{card_h - 4}" width="{card_w - 32}" height="2" rx="1" fill="{track}" />
      <rect x="16" y="{card_h - 4}" width="{bar_w}" height="2" rx="1" fill="{bar_color}" class="pulse-bar" style="animation-delay: {delay}" />
    </g>'''
        )

    cards_svg = "\n".join(cards)

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 220" width="100%" role="img" aria-label="Currently Building">
  <defs>
    <style>
      .header-label {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
        font-size: 11px;
        font-weight: 700;
        fill: {text_primary};
        letter-spacing: 1.4px;
      }}
      .quarter {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
        font-size: 11px;
        font-weight: 600;
        fill: {accent};
        letter-spacing: 1px;
      }}
      .tag {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
        font-size: 10px;
        font-weight: 700;
        fill: {accent};
        letter-spacing: 0.9px;
      }}
      .item-title {{
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        font-size: 13.5px;
        font-weight: 600;
        fill: {text_primary};
      }}
      .item-desc {{
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        font-size: 11.5px;
        fill: {text_secondary};
      }}
      @keyframes cursor-blink {{
        0%, 49% {{ opacity: 1; }}
        50%, 100% {{ opacity: 0.15; }}
      }}
      @keyframes bar-breathe {{
        0%, 100% {{ opacity: 0.45; }}
        50% {{ opacity: 0.95; }}
      }}
      .cursor {{
        animation: cursor-blink 1.2s infinite;
      }}
      .pulse-bar {{
        animation: bar-breathe 4.2s ease-in-out infinite;
      }}
    </style>
  </defs>

  <rect x="0.5" y="0.5" width="919" height="219" rx="10" fill="{bg}" stroke="{border}" stroke-width="1" />

  <!-- Header -->
  <rect x="24" y="20" width="14" height="2" rx="1" fill="{accent}" />
  <text x="46" y="25" class="header-label">CURRENTLY BUILDING</text>
  <rect x="190" y="15" width="7" height="12" rx="1" fill="{accent}" class="cursor" />
  <rect x="832" y="13" width="64" height="18" rx="4" fill="{tag_bg}" stroke="{accent}" stroke-opacity="0.35" stroke-width="1" />
  <text x="864" y="25" text-anchor="middle" class="quarter">Q4 2026</text>

  <line x1="24" y1="42" x2="896" y2="42" stroke="{border}" stroke-width="1" />

  <!-- 2x2 Grid -->
{cards_svg}
</svg>
'''


def main() -> None:
    for theme in ("dark", "light"):
        out = ASSETS / f"now-{theme}.svg"
        out.write_text(render_now_svg(theme), encoding="utf-8")
        print(f"Wrote {out.name} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
