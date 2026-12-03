"""Builds the profile SVGs in assets/ from live GitHub data. Run: GITHUB_TOKEN=... python gen.py"""
import base64, datetime as dt, hashlib, json, os, textwrap, urllib.request
from html import escape

USER = "adittyapn"
BIO = "Full Stack Developer & Front-end Developer. Currently working."  # used when the GitHub bio is empty
HIDDEN = {"tria.com"}  # repos kept off the monitor
FEATURED = ["internet-bill-management", "sistem-keuangan-kss-2023", "contact_app", "openmusic-api-v3"]

MONO = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Courier New',monospace"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
BG, CARD, LINE, TEXT, MUTED, GREEN = "#0d1117", "#161b22", "#30363d", "#e6edf3", "#8b949e", "#7ee787"
HEAT = ["#1c2230", "#0e4429", "#006d32", "#26a641", "#39d353"]
LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}

Q = """query($login:String!){user(login:$login){
  name bio avatarUrl(size:24) followers{totalCount} pullRequests{totalCount}
  repositories(ownerAffiliations:OWNER,privacy:PUBLIC,first:100,orderBy:{field:PUSHED_AT,direction:DESC}){
    totalCount nodes{name description stargazerCount isFork primaryLanguage{name color}
      defaultBranchRef{target{...on Commit{history(first:6){nodes{messageHeadline committedDate}}}}}}}
  contributionsCollection{contributionCalendar{totalContributions
    weeks{contributionDays{contributionCount date contributionLevel}}}}}}"""


def fetch():
    req = urllib.request.Request("https://api.github.com/graphql",
                                 json.dumps({"query": Q, "variables": {"login": USER}}).encode(),
                                 {"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}"})
    data = json.load(urllib.request.urlopen(req))
    if "errors" in data:
        raise SystemExit(data["errors"])
    return data["data"]["user"]


def svg(w, h, body, style=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
            f'shape-rendering="crispEdges"><style>{style}</style>{body}</svg>')


def panel(w, h):
    return f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="10" fill="{CARD}" stroke="{LINE}"/>'


def t(x, y, s, size=12, fill=TEXT, font=MONO, extra=""):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" fill="{fill}" {extra}>{escape(str(s))}</text>'


def r(x, y, w, h, fill, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" {extra}/>'


def streaks(days):
    best = cur = 0
    for d in days:
        cur = cur + 1 if d["contributionCount"] else 0
        best = max(best, cur)
    cur, tail = 0, days[::-1]
    if tail and not tail[0]["contributionCount"]:
        tail = tail[1:]  # today still counts as "in progress"
    for d in tail:
        if not d["contributionCount"]:
            break
        cur += 1
    return cur, best


def room(name, commits, langs, today):
    W, H = 880, 400
    b = [r(0, 0, W, 312, "#1a1d33")]
    b += [r(x, 0, 4, 304, "#1e2240") for x in range(16, W, 32)]
    b += [r(0, 304, W, 8, "#2a2f55"), r(0, 312, W, 88, "#2b1e17")]
    for i, y in enumerate(range(334, 400, 22)):
        b.append(r(0, y, W, 4, "#22170f"))
        b += [r(x + (i % 2) * 60, y - 18, 4, 18, "#22170f") for x in range(40, W, 120)]
    # window: night city
    b += [r(56, 48, 176, 136, "#3a3f6b"), r(64, 56, 160, 120, "url(#sky)")]
    b += [r(x, y, 4, 4, "#fff", f'class="tw" style="animation-delay:{i*.7}s"')
          for i, (x, y) in enumerate([(80, 68), (120, 84), (100, 100), (160, 72), (208, 104), (76, 116)])]
    b += [r(176, 68, 20, 20, "#f5e6a8"), r(184, 64, 16, 16, "#152150")]
    for x, w, h in [(64, 20, 40), (84, 16, 28), (100, 24, 52), (124, 14, 32), (138, 22, 46), (160, 18, 24), (178, 26, 56), (204, 20, 36)]:
        b.append(r(x, 176 - h, w, h, "#0a0f22"))
        b += [r(x + 4 + (k % 2) * 8, 176 - h + 6 + (k // 2) * 10, 4, 4, "#f2c94c")
              for k in range(0, h // 10 * 2, 3)]
    b += [r(136, 56, 8, 120, "#3a3f6b"), r(64, 112, 160, 6, "#3a3f6b"), r(48, 184, 192, 8, "#4a4f80")]
    b += [r(200, 150, 8, 22, "#3fb950"), r(192, 156, 8, 4, "#3fb950"), r(192, 148, 4, 8, "#3fb950"),
          r(208, 160, 8, 4, "#3fb950"), r(212, 154, 4, 8, "#3fb950"), r(194, 170, 20, 14, "#b5651d")]
    # neon sign
    b.append(f'<g class="neon" filter="url(#glow)"><rect x="268" y="28" width="344" height="52" rx="8" fill="none" '
             f'stroke="#ff4fd8" stroke-width="3"/>' + t(440, 63, name.upper(), 22, "#ffe3f8", MONO,
             'font-weight="700" text-anchor="middle" letter-spacing="2" textLength="310" lengthAdjust="spacingAndGlyphs"') + "</g>")
    # lamp + light cone
    b += ['<polygon points="330,128 290,236 380,236" fill="#ffd866" opacity=".07"/>',
          r(312, 228, 32, 8, "#2d3348"), r(324, 136, 6, 92, "#2d3348"), r(312, 120, 34, 12, "#ffd866")]
    # monitor with scrolling commits
    lines = [f"{c[0]}: {c[1]}"[:36] for c in commits] or ["no public commits yet"]
    n = len(lines)
    txt = "".join(t(368, 122 + i * 14, ln, 10, GREEN) for i, ln in enumerate(lines + lines))
    b += [r(466, 212, 28, 20, "#2d3348"), r(446, 228, 68, 8, "#2d3348"),
          r(352, 100, 256, 116, "#2d3348"), r(360, 108, 240, 100, "#0a0e14"),
          f'<g clip-path="url(#scr)"><g class="scroll">{txt}</g></g>',
          r(360, 194, 240, 14, "#0a0e14"), t(368, 204, "$ git log --oneline", 10, "#c9d1d9"),
          r(486, 196, 6, 10, GREEN, 'class="blink"')]
    # desk, keyboard, mug
    b += [r(300, 236, 360, 12, "#6b4a32"), r(300, 248, 360, 4, "#4e3423"),
          r(312, 252, 12, 60, "#4e3423"), r(636, 252, 12, 60, "#4e3423"),
          r(548, 252, 88, 40, "#5a3d29"), r(584, 268, 16, 4, "#c9a26b"),
          r(372, 230, 72, 6, "#3b4260"), r(612, 214, 18, 22, "#e6edf3"), r(630, 220, 6, 10, "#e6edf3"),
          r(616, 218, 10, 4, "#6b4a32")]
    b += [r(616 + i * 5, 206, 3, 6, "#8b949e", f'class="steam" style="animation-delay:{i*.5}s"') for i in range(2)]
    b += [r(330, 342, 300, 28, "#3d2a5c"), r(330, 352, 300, 4, "#5b3f86")]
    # calendar
    b += [r(712, 40, 80, 84, "#e6edf3"), r(712, 40, 80, 20, "#e5534b"),
          t(752, 55, today.strftime("%b").upper(), 12, "#fff", MONO, 'font-weight="700" text-anchor="middle"'),
          t(752, 108, today.day, 36, "#161b22", MONO, 'font-weight="700" text-anchor="middle"')]
    # rack: one LED per language
    rack_h = 24 + 18 * max(len(langs), 1)
    top = 304 - rack_h
    b += [r(700, top, 104, rack_h, "#23283f"), r(700, top, 104, 4, "#343a5c")]
    for i, (lang, color) in enumerate(langs):
        y = top + 16 + i * 18
        b += [r(710, y, 84, 14, "#181c2e"),
              r(714, y + 3, 8, 8, color or MUTED, f'class="led" style="animation-delay:{i*.4}s"'),
              t(728, y + 11, lang[:10], 9, "#c9d1d9")]
    b.append(t(W - 12, H - 10, f"updated {today:%Y-%m-%d}", 10, "#ffffff", SANS, 'opacity=".45" text-anchor="end"'))
    defs = ('<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1330"/>'
            '<stop offset="1" stop-color="#25336b"/></linearGradient>'
            '<clipPath id="scr"><rect x="360" y="108" width="240" height="86"/></clipPath>'
            '<filter id="glow" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/>'
            '<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>')
    style = (f".scroll{{animation:up {n*1.6}s linear infinite}}@keyframes up{{to{{transform:translateY(-{n*14}px)}}}}"
             ".blink{animation:bl 1s steps(1) infinite}@keyframes bl{50%{opacity:0}}"
             ".tw{animation:tw 3s ease-in-out infinite}@keyframes tw{50%{opacity:.2}}"
             ".neon{animation:nn 6s infinite}@keyframes nn{0%,92%,100%{opacity:1}94%{opacity:.5}96%{opacity:.9}}"
             ".led{animation:tw 2.4s steps(2) infinite}"
             ".steam{animation:st 2s ease-out infinite}@keyframes st{from{transform:translateY(0);opacity:.8}to{transform:translateY(-12px);opacity:0}}")
    return svg(W, H, defs + '<rect width="880" height="400" rx="10" fill="#1a1d33"/>' + "".join(b), style)


def about(u, avatar_b64, stars):
    W, H = 880, 170
    bio = u["bio"] or BIO
    meta = f"{u['followers']['totalCount']} followers · {u['repositories']['totalCount']} repositories · ★ {stars} stars"
    body = [panel(W, H), t(28, 40, "~/about", 13, GREEN),
            t(28, 82, u["name"] or USER, 28, TEXT, SANS, 'font-weight="700"'),
            t(28, 110, bio, 15, "#c9d1d9", SANS), t(28, 142, meta, 12, MUTED),
            r(720, 22, 128, 128, "#f2c94c"), r(724, 26, 120, 120, BG),
            f'<image x="724" y="26" width="120" height="120" style="image-rendering:pixelated" '
            f'href="data:image/png;base64,{avatar_b64}"/>']
    return svg(W, H, "".join(body))


def stats(items):
    W, H = 880, 96
    body = [panel(W, H)]
    for i, (num, label) in enumerate(items):
        x = 28 + i * 214
        if i:
            body.append(r(x - 20, 20, 1, 56, LINE))
        body += [t(x, 52, num, 30, TEXT, MONO, 'font-weight="700"'), t(x, 76, label.upper(), 11, MUTED, MONO, 'letter-spacing="2"')]
    return svg(W, H, "".join(body))


def header(title):
    return svg(880, 48, t(0, 32, "▌" + title.upper(), 22, GREEN, MONO, 'font-weight="700" letter-spacing="3"')
               + f'<line x1="{30 + len(title) * 17}" y1="25" x2="880" y2="25" stroke="{LINE}" stroke-dasharray="4 6"/>')


def identicon(name, x, y):
    h = hashlib.md5(name.encode()).digest()
    hue = h[0] * 360 // 256
    out = [f'<rect x="{x}" y="{y}" width="96" height="96" rx="8" fill="hsl({hue},45%,18%)"/>']
    for row in range(5):
        for col in range(3):
            if h[1 + row * 3 + col] % 2:
                for c in {col, 4 - col}:
                    out.append(r(x + 8 + c * 16, y + 8 + row * 16, 16, 16, f"hsl({hue},70%,62%)"))
    return "".join(out)


def card(repo):
    W, H = 430, 150
    lang = repo["primaryLanguage"] or {"name": "—", "color": MUTED}
    desc = textwrap.wrap(repo["description"] or "A project in progress.", 36)[:2]
    body = [panel(W, H), identicon(repo["name"], 20, 20), t(132, 40, repo["name"][:28], 14, TEXT, MONO, 'font-weight="700"')]
    body += [t(132, 64 + i * 18, ln, 12, MUTED, SANS) for i, ln in enumerate(desc)]
    body += [t(132, 132, f"★ {repo['stargazerCount']}", 12, GREEN),
             f'<circle cx="{W - 120}" cy="128" r="5" fill="{lang["color"] or MUTED}"/>',
             t(W - 108, 132, lang["name"], 12, MUTED, SANS)]
    return svg(W, H, "".join(body))


def activity(weeks, cur, best, year_total):
    W, H = 880, 230
    body = [panel(W, H), t(28, 40, "~/activity", 13, GREEN)]
    for wi, wk in enumerate(weeks[-26:]):
        for d in wk["contributionDays"]:
            dow = dt.date.fromisoformat(d["date"]).isoweekday() % 7
            body.append(r(28 + wi * 18, 64 + dow * 18, 14, 14, HEAT[LEVEL[d["contributionLevel"]]],
                          'rx="2"'))
    for i, (label, val) in enumerate([("current streak", f"{cur} days"), ("best streak", f"{best} days"),
                                      ("past year", f"{year_total:,}")]):
        y = 70 + i * 52
        body += [t(560, y, label.upper(), 10, MUTED, MONO, 'letter-spacing="2"'), t(560, y + 26, val, 22, TEXT, SANS, 'font-weight="700"')]
    return svg(W, H, "".join(body))


def main():
    u = fetch()
    repos = [x for x in u["repositories"]["nodes"] if not x["isFork"]]
    stars = sum(x["stargazerCount"] for x in repos)
    commits = sorted(((x["name"], c["messageHeadline"], c["committedDate"]) for x in repos if x["defaultBranchRef"] and x["name"] not in HIDDEN
                      for c in x["defaultBranchRef"]["target"]["history"]["nodes"]), key=lambda c: c[2], reverse=True)[:10]
    langs = list(dict.fromkeys((x["primaryLanguage"]["name"], x["primaryLanguage"]["color"])
                               for x in repos if x["primaryLanguage"]))[:7]
    cal = u["contributionsCollection"]
    days = [d for w in cal["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    cur, best = streaks(days)
    avatar = base64.b64encode(urllib.request.urlopen(u["avatarUrl"]).read()).decode()
    today = dt.date.today()
    by_name = {x["name"]: x for x in u["repositories"]["nodes"]}  # featured forks allowed

    os.makedirs("assets", exist_ok=True)
    files = {
        "room.svg": room(u["name"] or USER, commits, langs, today),
        "about.svg": about(u, avatar, stars),
        "stats.svg": stats([(f'{cal["contributionCalendar"]["totalContributions"]:,}', "contributions"), (str(u["pullRequests"]["totalCount"]), "pull reqs"),
                            (str(stars), "stars"), (f"{best}d", "best streak")]),
        "projects.svg": header("Projects"),
        "activity.svg": activity(cal["contributionCalendar"]["weeks"], cur, best, cal["contributionCalendar"]["totalContributions"]),
    }
    files |= {f"card-{i}.svg": card(by_name[n]) for i, n in enumerate(FEATURED) if n in by_name}
    for name, content in files.items():
        with open(f"assets/{name}", "w", encoding="utf-8") as f:
            f.write(content)


if __name__ == "__main__":
    assert streaks([{"contributionCount": c} for c in [1, 1, 0, 1, 1, 1, 0]]) == (3, 3)
    assert streaks([{"contributionCount": c} for c in [1, 0, 1, 1]]) == (2, 2)
    main()
