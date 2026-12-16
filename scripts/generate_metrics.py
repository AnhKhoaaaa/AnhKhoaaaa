import html
import json
import os
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

USERNAME = os.environ.get("GITHUB_USER", "AnhKhoaaaa")

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes {
        name
        stargazerCount
        languages(first: 8, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node {
              name
              color
            }
          }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            contributionCount
            date
          }
        }
      }
    }
    followers {
      totalCount
    }
  }
}
"""


def fetch_github_stats(token: str) -> dict:
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": USERNAME}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "AnhKhoaaaa-Profile-Metrics",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "errors" in data:
        raise RuntimeError(f"GraphQL errors: {data['errors']}")
    return data["data"]["user"]


def render_metrics_svg(user: dict, theme: str) -> str:
    if theme == "dark":
        bg = "#0d1117"
        card_bg = "#161b22"
        border = "#21262d"
        inner_border = "#30363d"
        text_primary = "#e6edf3"
        text_muted = "#8b949e"
        accent = "#f59e0b"
        bar_bg = "#21262d"
        bar_mid = "#92400e"
        bar_soft = "#451a03"
    else:
        bg = "#ffffff"
        card_bg = "#f6f8fa"
        border = "#d0d7de"
        inner_border = "#d8dee4"
        text_primary = "#1f2328"
        text_muted = "#57606a"
        accent = "#d97706"
        bar_bg = "#eaeef2"
        bar_mid = "#f59e0b"
        bar_soft = "#fde68a"

    repos = user["repositories"]
    repo_count = repos["totalCount"]
    contrib = user["contributionsCollection"]
    total_contribs = contrib["contributionCalendar"]["totalContributions"]
    commits = contrib["totalCommitContributions"] + contrib["restrictedContributionsCount"]
    prs = contrib["totalPullRequestContributions"]

    # Last 16 weeks weekly sums
    weeks = contrib["contributionCalendar"]["weeks"][-16:]
    weekly_totals = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks]
    max_week = max(weekly_totals) if weekly_totals and max(weekly_totals) > 0 else 1

    # Aggregate languages
    lang_bytes: dict[str, int] = {}
    for node in repos["nodes"]:
        for edge in node["languages"]["edges"]:
            name = edge["node"]["name"]
            lang_bytes[name] = lang_bytes.get(name, 0) + edge["size"]

    total_bytes = sum(lang_bytes.values()) or 1
    top_langs = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)[:5]

    # Top 4 KPI strip
    kpis = [
        ("CONTRIBUTIONS (12M)", f"{total_contribs:,}"),
        ("COMMITS", f"{commits:,}"),
        ("PULL REQUESTS", f"{prs:,}"),
        ("ORIGINAL REPOS", f"{repo_count:,}"),
    ]
    kpi_svg_parts = []
    for idx, (label, val) in enumerate(kpis):
        x = 24 + idx * 218
        kpi_svg_parts.append(
            f'''    <g transform="translate({x}, 54)">
      <rect width="206" height="52" rx="6" fill="{card_bg}" stroke="{inner_border}" stroke-width="1" />
      <text x="14" y="20" class="kpi-label">{label}</text>
      <text x="14" y="42" class="kpi-val">{val}</text>
    </g>'''
        )
    kpi_svg = "\n".join(kpi_svg_parts)

    # 16-week sparkline bars (left panel: x=24..430, y=138..206)
    chart_base_y = 202
    chart_max_h = 52
    spark_bars = []
    for idx, val in enumerate(weekly_totals):
        bx = 36 + idx * 24
        bh = max(4, round((val / max_week) * chart_max_h)) if val > 0 else 3
        by = chart_base_y - bh
        ratio = val / max_week
        fill_color = accent if ratio >= 0.6 else (bar_mid if ratio >= 0.25 else bar_soft)
        if val == 0:
            fill_color = bar_bg
        delay = f"{idx * 0.04:.2f}s"
        spark_bars.append(
            f'      <rect x="{bx}" y="{by}" width="15" height="{bh}" rx="2" fill="{fill_color}" class="bar-v" style="animation-delay: {delay}" />'
        )
    spark_svg = "\n".join(spark_bars)

    # Top 5 Languages (right panel: x=468..896)
    lang_shades = [accent, "#d97706" if theme == "dark" else "#b45309", "#94a3b8", "#64748b", "#475569"]
    lang_rows = []
    for idx, (lname, lbytes) in enumerate(top_langs):
        pct = (lbytes / total_bytes) * 100.0
        ly = 138 + idx * 14
        track_w = 240
        fill_w = max(6, round((pct / 100.0) * track_w))
        shade = lang_shades[idx % len(lang_shades)]
        delay = f"{idx * 0.08:.2f}s"
        safe_lname = html.escape(lname)
        lang_rows.append(
            f'''      <text x="482" y="{ly + 8}" class="lang-name">{safe_lname}</text>
      <rect x="590" y="{ly}" width="{track_w}" height="7" rx="3.5" fill="{bar_bg}" />
      <rect x="590" y="{ly}" width="{fill_w}" height="7" rx="3.5" fill="{shade}" class="bar-h" style="animation-delay: {delay}" />
      <text x="882" y="{ly + 8}" text-anchor="end" class="lang-pct">{pct:.1f}%</text>'''
        )
    lang_svg = "\n".join(lang_rows)

    updated = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 920 264" width="100%" role="img" aria-label="GitHub Telemetry and Core Stack">
  <defs>
    <style>
      .header-label {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
        font-size: 11px;
        font-weight: 700;
        fill: {text_primary};
        letter-spacing: 1.4px;
      }}
      .updated {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
        font-size: 10.5px;
        fill: {text_muted};
      }}
      .kpi-label {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
        font-size: 9.5px;
        font-weight: 600;
        fill: {text_muted};
        letter-spacing: 0.8px;
      }}
      .kpi-val {{
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        font-size: 20px;
        font-weight: 700;
        fill: {text_primary};
      }}
      .sub-head {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
        font-size: 10px;
        font-weight: 600;
        fill: {text_muted};
        letter-spacing: 0.9px;
      }}
      .lang-name {{
        font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
        font-size: 11px;
        font-weight: 500;
        fill: {text_primary};
      }}
      .lang-pct {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
        font-size: 10.5px;
        fill: {text_muted};
      }}
      .stack-label {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
        font-size: 10px;
        font-weight: 700;
        fill: {accent};
        letter-spacing: 1px;
      }}
      .stack-items {{
        font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
        font-size: 11px;
        fill: {text_primary};
        letter-spacing: 0.2px;
      }}
      @keyframes grow-y {{
        from {{ transform: scaleY(0.08); opacity: 0.2; }}
        to {{ transform: scaleY(1); opacity: 1; }}
      }}
      @keyframes grow-x {{
        from {{ transform: scaleX(0.05); opacity: 0.2; }}
        to {{ transform: scaleX(1); opacity: 1; }}
      }}
      .bar-v {{
        transform-box: fill-box;
        transform-origin: bottom;
        animation: grow-y 0.7s cubic-bezier(0.22, 1, 0.36, 1) both;
      }}
      .bar-h {{
        transform-box: fill-box;
        transform-origin: left;
        animation: grow-x 0.8s cubic-bezier(0.22, 1, 0.36, 1) both;
      }}
    </style>
  </defs>

  <rect x="0.5" y="0.5" width="919" height="263" rx="10" fill="{bg}" stroke="{border}" stroke-width="1" />

  <!-- Header -->
  <rect x="24" y="20" width="14" height="2" rx="1" fill="{accent}" />
  <text x="46" y="25" class="header-label">GITHUB TELEMETRY · @{html.escape(USERNAME)}</text>
  <text x="896" y="25" text-anchor="end" class="updated">SYNCED {updated}</text>

  <line x1="24" y1="40" x2="896" y2="40" stroke="{border}" stroke-width="1" />

  <!-- KPI Strip -->
{kpi_svg}

  <!-- Lower Panels -->
  <rect x="24" y="116" width="428" height="98" rx="6" fill="{card_bg}" stroke="{inner_border}" stroke-width="1" />
  <text x="36" y="133" class="sub-head">16-WEEK ACTIVITY CADENCE</text>
  <text x="438" y="133" text-anchor="end" class="updated">PEAK {max_week}/WK</text>
{spark_svg}

  <rect x="468" y="116" width="428" height="98" rx="6" fill="{card_bg}" stroke="{inner_border}" stroke-width="1" />
  <text x="482" y="133" class="sub-head">LANGUAGE DISTRIBUTION</text>
{lang_svg}

  <!-- Core Stack Footer Strip -->
  <rect x="24" y="224" width="872" height="26" rx="5" fill="{card_bg}" stroke="{inner_border}" stroke-width="1" />
  <text x="36" y="241" class="stack-label">STACK</text>
  <line x1="80" y1="231" x2="80" y2="243" stroke="{inner_border}" stroke-width="1" />
  <text x="92" y="241" class="stack-items">Python · C++ · TypeScript · Dart · FastAPI · React · Flutter · Three.js · PostgreSQL · Supabase · Docker · Linux</text>
</svg>
'''


def main() -> None:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if not token:
        raise SystemExit("GITHUB_TOKEN environment variable is required")
    user = fetch_github_stats(token)
    for theme in ("dark", "light"):
        out = ASSETS / f"metrics-{theme}.svg"
        out.write_text(render_metrics_svg(user, theme), encoding="utf-8")
        print(f"Wrote {out.name} ({out.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
