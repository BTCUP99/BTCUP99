"""Draw one slim project panel per repo (dark SVG, 1000x100) from live GitHub data.

Run by .github/workflows/panel.yml every day; keeps the last good numbers when the API is unreachable.
Also draws the button row under each card. Add a project by adding an entry to PROJECTS and a block\nwith its panel, GIF strip and buttons to README.md.
"""
import base64
import datetime as dt
import html
import json
import os
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
CACHE = ASSETS / "panel-data.json"

PROJECTS = [
    dict(slug="gagcha", repo="BTCUP99/gagcha", title="Gagcha 笑抽", art="tile", image="gagcha-machine.png",
         badge=("New", "#8b5cf6"), accent="#8b5cf6",
         tag="一句话或一张图，抽出一组中文搞怪 GIF 的 Codex 技能"),
    dict(slug="postglow", repo="BTCUP99/postglow", title="Postglow · 账号复盘", art="icon", image="postglow-icon.png",
         badge=("New", "#5b6cff"), accent="#5b6cff",
         tag="在本地复盘你的 X 帖子：哪条被看了，什么时候发更好"),
    dict(slug="jax", repo="BTCUP99/jax-stopwatch", title="jax-stopwatch", art="watch", image="jax-face.jpg",
         badge=("Active", "#22c55e"), accent="#ff9a4d",
         tag="把 M5Stack StopWatch 变成 Codex / Agent 的随身语音入口"),
    dict(slug="grok-avatar", repo="BTCUP99/grok-bot-avatar-tool", title="Grok Bot 头像工具", art="icon",
         image="grok-milkcat.png", badge=("Preview", "#2dd4bf"), accent="#2dd4bf",
         tag="给 Grok Bot 换上 42 款原创头像 · 社区工具（非官方）"),
]


def api(path):
    request = urllib.request.Request(f"https://api.github.com/{path}", headers={"Accept": "application/vnd.github+json"})
    if os.environ.get("GITHUB_TOKEN"):
        request.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
    with urllib.request.urlopen(request, timeout=20) as response:
        return json.load(response)


def collect(repo, data):
    try:
        info = api(f"repos/{repo}")
        data.update(stars=info["stargazers_count"], forks=info["forks_count"], issues=info["open_issues_count"],
                    pushed=info["pushed_at"][:10])
    except Exception as error:  # keep the last good values
        print(repo, "repo:", error)
    try:
        releases = api(f"repos/{repo}/releases?per_page=1")  # newest, pre-releases included
        if releases:
            data["release"] = releases[0]["tag_name"]
    except Exception as error:
        print(repo, "release:", error)
    try:
        runs = api(f"repos/{repo}/actions/runs?branch=main&status=completed&per_page=1")["workflow_runs"]
        if runs:
            data["ci"] = runs[0]["conclusion"]
    except Exception as error:
        print(repo, "ci:", error)
    return data


THEMES = {
    "dark": dict(bg1="#0b0f17", bg2="#141a28", card="#ffffff08", line="#ffffff1c", fg="#f3f5f9", sub="#aeb6c6",
                 muted="#727c90", bezel="#2d323c", glow=".5"),
}


def art(p, t):
    path = ASSETS / p["image"]
    mime = "image/png" if path.suffix == ".png" else "image/jpeg"
    src = f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()
    if p["art"] == "watch":
        return (f'<circle cx="170" cy="200" r="132" fill="{t["bezel"]}"/><circle cx="170" cy="200" r="122" fill="#0b0c0f"/>'
                f'<circle cx="170" cy="200" r="112" fill="#000"/>'
                f'<image clip-path="url(#screen)" x="58" y="88" width="224" height="224" href="{src}" xlink:href="{src}"/>')
    if p["art"] == "tile":  # an opaque square picture: round its corners like an app icon
        return (f'<rect x="66" y="104" width="208" height="208" rx="46" fill="#000" opacity=".18" filter="url(#blur)"/>'
                f'<image clip-path="url(#tile)" x="50" y="80" width="240" height="240" href="{src}" xlink:href="{src}"/>')
    # App icon: the PNG already carries the macOS squircle; add a soft shadow under it.
    return (f'<rect x="66" y="104" width="208" height="208" rx="46" fill="#000" opacity=".18" filter="url(#blur)"/>'
            f'<image x="50" y="80" width="240" height="240" href="{src}" xlink:href="{src}"/>')


def width(text, size):
    """Rough text width: CJK is square, spaces and dots are narrow, other characters average out."""
    return sum(size * (1.0 if ord(c) > 0x2e80 else 0.3 if c in " ·.-" else 0.58) for c in text)


def panel(p, data, theme):
    """A 1000x100 name strip; the project's GIF sits right under it, so the bottom corners stay square."""
    t = THEMES[theme]
    ci = data.get("ci")
    ci_text, ci_color = {"success": ("passing", "#22c55e"), "failure": ("failing", "#ef4444")}.get(ci, ("—", t["muted"]))
    stats = [("★", str(data.get("stars", 0)), t["fg"]), ("RELEASE", data.get("release") or "—", t["fg"]),
             ("CI", ci_text, ci_color)]
    sizes = [(len(label) * 8.6, width(value, 15)) for label, value, _ in stats]  # 11px caps with letter-spacing
    x = 976 - sum(lw + vw + 34 for lw, vw in sizes) - 8 * (len(stats) - 1)  # right-aligned
    pills = ""
    for (label, value, color), (lw, vw) in zip(stats, sizes):
        w = lw + vw + 34
        pills += (f'<g transform="translate({x:.0f},20)"><rect width="{w:.0f}" height="30" rx="15" fill="{t["card"]}" stroke="{t["line"]}"/>'
                  f'<text x="14" y="20" class="label">{label}</text>'
                  f'<text x="{lw + 22:.0f}" y="20" class="value" fill="{color}">{html.escape(value)}</text></g>')
        x += w + 8
    badge, color = p["badge"]
    bx, bw = 108 + width(p["title"], 26) + 14, width(badge, 12) + 40
    updated = data.get("pushed") or dt.date.today().isoformat()
    title = html.escape(p["title"])
    s = 68 / 240  # the art is drawn in a 240px box centred on (170, 200); shrink it to 68px centred on (58, 50)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1000" height="100" viewBox="0 0 1000 100" role="img" aria-label="{title} project panel">
<defs>
<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{t["bg1"]}"/><stop offset="1" stop-color="{t["bg2"]}"/></linearGradient>
<radialGradient id="glow" cx=".5" cy=".5" r=".5"><stop offset="0" stop-color="{p["accent"]}" stop-opacity="{t["glow"]}"/><stop offset="1" stop-color="{p["accent"]}" stop-opacity="0"/></radialGradient>
<clipPath id="tile"><rect x="50" y="80" width="240" height="240" rx="52"/></clipPath>
<clipPath id="screen"><circle cx="170" cy="200" r="112"/></clipPath>
<filter id="blur" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="12"/></filter>
<style>
text{{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",Helvetica,Arial,sans-serif}}
.title{{font-size:26px;font-weight:700;fill:{t["fg"]}}}
.tag{{font-size:15px;fill:{t["sub"]}}}
.label{{font-size:11px;font-weight:600;letter-spacing:1px;fill:{t["muted"]}}}
.value{{font-size:15px;font-weight:700}}
.foot{{font-size:12px;fill:{t["muted"]}}}
.pulse{{animation:pulse 2.4s ease-in-out infinite}} @keyframes pulse{{50%{{opacity:.35}}}}
</style>
</defs>
<path d="M20 0H980A20 20 0 0 1 1000 20V100H0V20A20 20 0 0 1 20 0Z" fill="url(#bg)"/>
<circle cx="58" cy="50" r="64" fill="url(#glow)"/>
<g transform="translate({58 - 170 * s:.1f},{50 - 200 * s:.1f}) scale({s:.4f})">{art(p, t)}</g>
<text x="108" y="44" class="title">{title}</text>
<g transform="translate({bx:.0f},23)"><rect width="{bw:.0f}" height="26" rx="13" fill="{color}1f" stroke="{color}66"/>
<circle cx="16" cy="13" r="4.5" fill="{color}" class="pulse"/><text x="27" y="18" font-size="12" font-weight="600" fill="{color}">{badge}</text></g>
<text x="108" y="76" class="tag">{html.escape(p["tag"])}</text>
<text x="976" y="77" text-anchor="end" class="foot">Updated {updated}</text>
{pills}
</svg>
'''

# Secondary buttons shared by every card: file name -> label.
BUTTONS = {"quickstart": "快速开始", "install": "安装指南", "dmg": "↓ 下载 DMG", "macos": "↓ 下载 macOS 版",
           "changelog": "更新记录", "feedback": "反馈"}


def button(label, fill, stroke, color):
    """A 36px-high button image; README links each one on its own, so GitHub keeps it visible."""
    w = round(width(label, 14) + 40)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="36" viewBox="0 0 {w} 36" role="img" aria-label="{html.escape(label)}">
<style>text{{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",Helvetica,Arial,sans-serif;font-size:14px;font-weight:600}}</style>
<rect x=".5" y=".5" width="{w - 1}" height="35" rx="9" fill="{fill}" stroke="{stroke}"/>
<text x="{w / 2}" y="23" text-anchor="middle" fill="{color}">{html.escape(label)}</text>
</svg>
'''


if __name__ == "__main__":
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    if "stars" in cache:  # the old single-project format
        cache = {"BTCUP99/jax-stopwatch": cache}
    for p in PROJECTS:
        cache[p["repo"]] = collect(p["repo"], cache.get(p["repo"], {}))
        # Dark only: the strip sits on top of a dark GIF and should read as one card in either GitHub theme.
        (ASSETS / f"panel-{p['slug']}.svg").write_text(panel(p, cache[p["repo"]], "dark"))
        (ASSETS / f"btn-view-{p['slug']}.svg").write_text(button("查看项目 →", p["accent"], p["accent"], "#ffffff"))
    for name, label in BUTTONS.items():
        # Light, like GitHub's own buttons, so the coloured "查看项目" stands out.
        (ASSETS / f"btn-{name}.svg").write_text(button(label, "#f6f8fa", "#d1d9e0", "#1f2328"))
    CACHE.write_text(json.dumps(cache, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(cache, ensure_ascii=False))
