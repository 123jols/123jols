#!/usr/bin/env python3
"""Draws an animated SVG: a spaceship shoots down every square of a GitHub
contribution graph. No dependencies.

Usage:
  GITHUB_TOKEN=... python space_shooter.py <github-user> <output.svg>
  python space_shooter.py --sample <output.svg>      # made-up data for previews
"""
import json, os, random, sys, urllib.request, datetime as dt

# ---------- data ----------
QUERY = """query($login:String!){user(login:$login){
followers{totalCount}
repositories(ownerAffiliations:OWNER,first:100,privacy:PUBLIC,isFork:false){totalCount nodes{stargazerCount
 languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}}
contributionsCollection{totalCommitContributions totalPullRequestContributions totalIssueContributions
 totalRepositoryContributions restrictedContributionsCount
 contributionCalendar{totalContributions weeks{contributionDays{date contributionCount contributionLevel weekday}}}}}}"""
LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}


def fetch(user, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": user}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    u = json.load(urllib.request.urlopen(req))["data"]["user"]
    cc = u["contributionsCollection"]; cal = cc["contributionCalendar"]
    weeks = [[(d["date"], d["weekday"], LEVEL[d["contributionLevel"]]) for d in w["contributionDays"]] for w in cal["weeks"]]
    counts = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]]
    langs = {}
    for r in u["repositories"]["nodes"]:
        for e in r["languages"]["edges"]:
            n = e["node"]["name"]; langs.setdefault(n, [0, e["node"]["color"] or "#94a3b8"]); langs[n][0] += e["size"]
    stats = {"total": cal["totalContributions"], "commits": cc["totalCommitContributions"] + cc["restrictedContributionsCount"],
             "prs": cc["totalPullRequestContributions"], "repos": u["repositories"]["totalCount"],
             "stars": sum(r["stargazerCount"] for r in u["repositories"]["nodes"]), "followers": u["followers"]["totalCount"],
             "langs": langs, "counts": counts}
    return weeks, cal["totalContributions"], stats


def sample_stats(weeks, total):
    rnd = random.Random(2)
    return {"total": total, "commits": total - 20, "prs": 6, "repos": 5, "stars": 1, "followers": 0,
            "langs": {"HTML": [81, "#e34c26"], "TypeScript": [18, "#3178c6"], "CSS": [1, "#663399"]},
            "counts": [sum(d[2] for d in w) * rnd.randint(1, 3) for w in weeks]}


def sample():
    rnd = random.Random(7)
    start = dt.date(2025, 12, 7) - dt.timedelta(days=dt.date(2025, 12, 7).weekday() + 1)
    weeks, total = [], 0
    for w in range(53):
        days = []
        for d in range(7):
            day = start + dt.timedelta(days=w * 7 + d)
            heat = 0 if w < 26 else (0.25 if w < 47 else 0.75)
            lvl = 0
            if rnd.random() < heat:
                lvl = rnd.choice([1, 1, 2, 2, 3, 4] if w > 47 else [1, 1, 1, 2, 3])
                total += lvl * 2
            days.append((day.isoformat(), d, lvl))
        weeks.append(days)
    return weeks, total


# ---------- drawing ----------
COLORS = ["#121530", "#312e81", "#5b21b6", "#8b5cf6", "#c4b5fd"]
CELL, GAP = 11, 3
PITCH = CELL + GAP
LEFT, TOP = 46, 64
FS, SHIP, TWO_LINE_HUD = 11, 1.0, False
SHOT, MOVE_PER_COL, MIN_MOVE = 0.16, 0.035, 0.18


def build(weeks, total, user):
    cols = len(weeks)
    gw, gh = cols * PITCH, 7 * PITCH
    W = LEFT + gw + 30
    ship_y = TOP + gh + 52 * SHIP
    H = ship_y + 46 * SHIP
    cx = lambda c: LEFT + c * PITCH + CELL / 2
    cy = lambda r: TOP + r * PITCH + CELL / 2

    # ---- timeline ----
    t, x_now = 0.6, cx(0) - 40
    ship_keys = [(0, x_now)]
    shots = []  # (time, col, row)
    for c, week in enumerate(weeks):
        targets = sorted([d for d in week if d[2] > 0], key=lambda d: -d[1])
        if not targets:
            continue
        x = cx(c)
        move = max(MIN_MOVE, abs(x - x_now) * MOVE_PER_COL / PITCH)
        ship_keys.append((t, x_now))
        t += move
        ship_keys.append((t, x))
        for d in targets:
            shots.append((t, c, d[1]))
            t += SHOT
        x_now = x
    end_fire = t
    T = end_fire + 2.6
    ship_keys += [(end_fire + .4, x_now), (T - .3, cx(0) - 40), (T, cx(0) - 40)]
    pct = lambda s: f"{100 * s / T:.3f}%"

    css, body = [], []
    css.append(".tw{animation:tw 3s ease-in-out infinite}.tw2{animation:tw 4.4s ease-in-out infinite 1.1s}"
               "@keyframes tw{0%,100%{opacity:.2}50%{opacity:1}}"
               ".fl{animation:fl .12s steps(2) infinite}@keyframes fl{50%{transform:scaleY(.6)}}"
               ".spin{animation:spin 3s linear infinite;transform-box:fill-box;transform-origin:center}"
               "@keyframes spin{to{transform:rotate(360deg)}}")

    # ship path
    css.append("@keyframes ship{" + "".join(f"{pct(k)}{{transform:translateX({x:.1f}px)}}" for k, x in ship_keys) + "}")
    css.append(f".ship{{animation:ship {T:.2f}s linear infinite}}")

    # reticle follows the current target
    if shots:
        rk = [(0, shots[0][1], shots[0][2], 0)]
        for (s, c, r) in shots:
            rk.append((max(0, s - SHOT * .6), c, r, 1))
            rk.append((s + SHOT * .4, c, r, 1))
        rk.append((end_fire + .2, shots[-1][1], shots[-1][2], 0))
        rk.append((T, shots[0][1], shots[0][2], 0))
        css.append("@keyframes ret{" + "".join(
            f"{pct(s)}{{transform:translate({cx(c):.1f}px,{cy(r):.1f}px);opacity:{o}}}" for s, c, r, o in rk) + "}")
        css.append(f".ret{{animation:ret {T:.2f}s steps(1,end) infinite}}")

    # stars
    rnd = random.Random(3)
    stars = "".join(f'<circle class="{rnd.choice(["tw","tw2"])}" cx="{rnd.uniform(4,W-4):.0f}" cy="{rnd.uniform(4,H-4):.0f}" r="{rnd.choice([.5,.7,.9,1.2])}"/>' for _ in range(90))

    # month + day labels
    starts, last = [], None
    for c, week in enumerate(weeks):
        m = dt.date.fromisoformat(week[0][0]).strftime("%b")
        if m != last:
            starts.append((c, m)); last = m
    labels = []
    for i, (c, m) in enumerate(starts):
        nxt = starts[i + 1][0] if i + 1 < len(starts) else cols
        if nxt - c >= 3:
            labels.append(f'<text x="{LEFT + c * PITCH}" y="{TOP - 10}" class="lb">{m}</text>')
    for r, n in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        labels.append(f'<text x="{LEFT - 8}" y="{cy(r) + FS*.32:.1f}" class="lb" text-anchor="end">{n}</text>')

    # cells
    hit = {(c, r): s for s, c, r in shots}
    cells = []
    for c, week in enumerate(weeks):
        for (_, r, lvl) in week:
            x, y = LEFT + c * PITCH, TOP + r * PITCH
            if (c, r) in hit:
                s = hit[(c, r)]
                name = f"h{c}_{r}"
                col = COLORS[lvl]
                css.append(f"@keyframes {name}{{0%,{pct(s)}{{fill:{col}}}{pct(s+.04)}{{fill:#fff}}{pct(s+.2)},{pct(T-.5)}{{fill:{COLORS[0]}}}100%{{fill:{col}}}}}")
                cells.append(f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2.5" style="animation:{name} {T:.2f}s linear infinite"/>')
            else:
                cells.append(f'<rect x="{x}" y="{y}" width="{CELL}" height="{CELL}" rx="2.5" fill="{COLORS[lvl]}"/>')

    # lasers + explosions
    fx = []
    for i, (s, c, r) in enumerate(shots):
        x, y = cx(c), cy(r)
        n = f"z{i}"
        css.append(f"@keyframes {n}{{0%,{pct(s-.07)}{{opacity:0}}{pct(s-.06)},{pct(s)}{{opacity:1}}{pct(s+.03)},100%{{opacity:0}}}}")
        css.append(f"@keyframes {n}b{{0%,{pct(s)}{{opacity:0;transform:scale(.2)}}{pct(s+.01)}{{opacity:1;transform:scale(.4)}}{pct(s+.35)},100%{{opacity:0;transform:scale(1.6)}}}}")
        fx.append(f'<g style="animation:{n} {T:.2f}s linear infinite;opacity:0">'
                  f'<line x1="{x}" y1="{ship_y-16*SHIP}" x2="{x}" y2="{y}" stroke="#f472b6" stroke-width="{5*SHIP}" stroke-opacity=".25" stroke-linecap="round"/>'
                  f'<line x1="{x}" y1="{ship_y-16*SHIP}" x2="{x}" y2="{y}" stroke="#fde7f3" stroke-width="{1.6*SHIP}" stroke-linecap="round"/></g>')
        fx.append(f'<g style="animation:{n}b {T:.2f}s ease-out infinite;opacity:0;transform-box:fill-box;transform-origin:center">'
                  f'<circle cx="{x}" cy="{y}" r="9" fill="none" stroke="#7dd3fc" stroke-width="1.5"/>'
                  f'<circle cx="{x}" cy="{y}" r="4" fill="#fde68a"/>'
                  + "".join(f'<circle cx="{x+dx}" cy="{y+dy}" r="1.3" fill="#f9a8d4"/>' for dx, dy in [(-9,-4),(8,-7),(9,5),(-6,8),(0,-11)]) + "</g>")

    reticle = (f'<g class="ret"><g transform="scale({SHIP})"><g class="spin"><circle r="10" fill="none" stroke="#34d399" stroke-width="1.2" stroke-dasharray="4 3.85"/></g>'
               '<path d="M-14 0h6M8 0h6M0 -14v6M0 8v6" stroke="#34d399" stroke-width="1.4"/></g></g>') if shots else ""

    ship = (f'<g class="ship"><g transform="translate(0 {ship_y}) scale({SHIP})">'
            '<g class="fl" style="transform-origin:0 14px"><path d="M-5 14 L0 34 L5 14Z" fill="#f472b6" opacity=".9"/><path d="M-2.5 14 L0 26 L2.5 14Z" fill="#fde68a"/></g>'
            '<path d="M0 -18 C6 -10 8 0 8 12 L-8 12 C-8 0 -6 -10 0 -18Z" fill="#e2e8f0"/>'
            '<path d="M-8 2 L-22 14 L-22 18 L-8 12Z M8 2 L22 14 L22 18 L8 12Z" fill="#7c3aed"/>'
            '<path d="M-22 14 L-22 18 M22 14 L22 18" stroke="#7dd3fc" stroke-width="2"/>'
            '<ellipse cy="-4" rx="3.5" ry="6" fill="#7dd3fc"/><ellipse cx="-1" cy="-6" rx="1.2" ry="2.5" fill="#fff" opacity=".8"/>'
            '<rect x="-8" y="10" width="16" height="4" rx="1" fill="#94a3b8"/></g></g>')

    hits = len(shots)
    if TWO_LINE_HUD:
        hud = (f'<text x="{W/2}" y="34" class="hud" text-anchor="middle">◉ TARGETING · @{user.upper()}</text>'
               f'<text x="{W/2}" y="60" class="hud" text-anchor="middle" style="fill:#f472b6">{total} CONTRIBUTIONS · {hits} TARGETS</text>')
    else:
        hud = (f'<text x="{LEFT}" y="26" class="hud">◉ TARGETING CONTRIBUTIONS · @{user.upper()}</text>'
               f'<text x="{W-30}" y="26" class="hud" text-anchor="end">{total} CONTRIBUTIONS · {hits} TARGETS</text>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<style>.lb{{font:{FS}px 'SF Mono',Consolas,'Courier New',monospace;fill:#64748b}}.hud{{font:{FS}px 'SF Mono',Consolas,'Courier New',monospace;fill:#94a3b8;letter-spacing:2px}}{"".join(css)}</style>
<rect width="{W}" height="{H}" rx="14" fill="#05070d"/>
<g fill="#e2e8f0">{stars}</g>
{hud}
{"".join(labels)}
<g>{"".join(cells)}</g>
{"".join(fx)}
{reticle}
<line x1="{LEFT}" y1="{ship_y+30}" x2="{LEFT+gw}" y2="{ship_y+30}" stroke="#7c3aed" stroke-opacity=".25" stroke-dasharray="2 6"/>
{ship}
</svg>'''


def build_mobile(weeks, total, user):
    global CELL, GAP, PITCH, LEFT, TOP, FS, SHIP, TWO_LINE_HUD
    keep = (CELL, GAP, PITCH, LEFT, TOP, FS, SHIP, TWO_LINE_HUD)
    CELL, GAP = 17, 4; PITCH = CELL + GAP; LEFT, TOP = 62, 112; FS, SHIP, TWO_LINE_HUD = 17, 1.55, True
    try:
        return build(weeks[-26:], total, user)
    finally:
        CELL, GAP, PITCH, LEFT, TOP, FS, SHIP, TWO_LINE_HUD = keep


def telemetry_mobile(st, user):
    W, H = 600, 760
    F = "'SF Mono',Consolas,'Courier New',monospace"
    rnd = random.Random(4)
    stars = "".join(f'<circle class="tw" style="animation-delay:{rnd.uniform(0,3):.1f}s" cx="{rnd.uniform(4,W-4):.0f}" cy="{rnd.uniform(4,H-4):.0f}" r="{rnd.choice([.6,.9,1.2])}"/>' for _ in range(55))
    tiles = [("CONTRIBUTIONS", st["total"], "#c4b5fd"), ("COMMITS", st["commits"], "#7dd3fc"),
             ("PULL REQUESTS", st["prs"], "#f472b6"), ("PUBLIC REPOS", st["repos"], "#34d399")]
    out = []
    for i, (lab, val, col) in enumerate(tiles):
        x, y = 30 + (i % 2) * 280, 80 + (i // 2) * 128
        out.append(f'<g class="in" style="animation-delay:{.2+i*.15:.2f}s">'
                   f'<rect x="{x}" y="{y}" width="260" height="112" rx="16" fill="#0b0e1f" stroke="#1e1b4b" stroke-width="1.5"/>'
                   f'<circle cx="{x+236}" cy="{y+24}" r="6" fill="{col}"><animate attributeName="opacity" values="1;.25;1" dur="2s" begin="{i*.5}s" repeatCount="indefinite"/></circle>'
                   f'<text x="{x+22}" y="{y+62}" font-family="{F}" font-size="44" font-weight="700" fill="{col}">{val}</text>'
                   f'<text x="{x+22}" y="{y+92}" font-family="{F}" font-size="16" fill="#94a3b8" letter-spacing="2">{lab}</text></g>')
    langs = sorted(st["langs"].items(), key=lambda kv: -kv[1][0])[:4]
    tot = sum(v[0] for _, v in langs) or 1
    ly = 368
    out.append(f'<text x="30" y="{ly}" font-family="{F}" font-size="16" fill="#94a3b8" letter-spacing="3">ELEMENTS DISCOVERED</text>')
    x = 30
    for i, (n, (size, col)) in enumerate(langs):
        w = max(4, 540 * size / tot)
        out.append(f'<rect x="{x:.1f}" y="{ly+16}" width="{w:.1f}" height="14" fill="{col}" class="grow" style="animation-delay:{.6+i*.12:.2f}s;transform-origin:{x:.1f}px 0"/>')
        x += w
    for i, (n, (size, col)) in enumerate(langs):
        cx_, cy_ = 30 + (i % 2) * 280, ly + 66 + (i // 2) * 34
        out.append(f'<g class="in" style="animation-delay:{.9+i*.1:.2f}s"><circle cx="{cx_+8}" cy="{cy_-6}" r="8" fill="{col}"/>'
                   f'<text x="{cx_+26}" y="{cy_}" font-family="{F}" font-size="19" fill="#e2e8f0">{n} <tspan fill="#64748b">{100*size/tot:.0f}%</tspan></text></g>')
    counts = st["counts"][-52:]
    ax, ay, aw, ah = 30, 520, 540, 200
    mx = max(counts) or 1
    pts = [(ax + aw * i / (len(counts) - 1), ay + 30 + (ah - 30) - (ah - 50) * c / mx) for i, c in enumerate(counts)]
    line = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    out.append(f'<text x="{ax}" y="{ay}" font-family="{F}" font-size="16" fill="#94a3b8" letter-spacing="3">ORBIT ACTIVITY · 52 WEEKS</text>')
    out.append(f'<path d="{line} L{ax+aw} {ay+ah} L{ax} {ay+ah} Z" fill="url(#ar)" class="in" style="animation-delay:1.6s"/>')
    out.append(f'<path d="{line}" fill="none" stroke="#a78bfa" stroke-width="3" stroke-linejoin="round" class="draw"/>')
    px, py = pts[-1]
    out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="6" fill="#7dd3fc"/><circle cx="{px:.1f}" cy="{py:.1f}" r="6" fill="none" stroke="#7dd3fc" stroke-width="2"><animate attributeName="r" values="6;20" dur="1.6s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0" dur="1.6s" repeatCount="indefinite"/></circle>')
    pk = max(range(len(counts)), key=lambda i: counts[i])
    out.append(f'<text x="{min(pts[pk][0], 520):.1f}" y="{pts[pk][1]-12:.1f}" text-anchor="middle" font-family="{F}" font-size="16" fill="#f472b6">peak {counts[pk]}</text>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<defs><linearGradient id="ar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7c3aed" stop-opacity=".5"/><stop offset="1" stop-color="#7c3aed" stop-opacity="0"/></linearGradient></defs>
<style>.tw{{animation:tw 3s ease-in-out infinite}}@keyframes tw{{0%,100%{{opacity:.2}}50%{{opacity:1}}}}
.in{{opacity:0;animation:in .6s ease-out forwards}}@keyframes in{{to{{opacity:1}}}}
.grow{{transform:scaleX(0);animation:grow .8s ease-out forwards}}@keyframes grow{{to{{transform:scaleX(1)}}}}
.draw{{stroke-dasharray:2000;stroke-dashoffset:2000;animation:draw 2.2s ease-out .4s forwards}}@keyframes draw{{to{{stroke-dashoffset:0}}}}</style>
<rect width="{W}" height="{H}" rx="22" fill="#05070d"/><g fill="#e2e8f0">{stars}</g>
<text x="300" y="46" text-anchor="middle" font-family="{F}" font-size="17" fill="#94a3b8" letter-spacing="4">☄ TELEMETRY · ★ {st["stars"]}</text>
{"".join(out)}
</svg>'''


def telemetry(st, user):
    W, H = 900, 380
    F = "'SF Mono',Consolas,'Courier New',monospace"
    rnd = random.Random(9)
    stars = "".join(f'<circle class="tw" style="animation-delay:{rnd.uniform(0,3):.1f}s" cx="{rnd.uniform(4,W-4):.0f}" cy="{rnd.uniform(4,H-4):.0f}" r="{rnd.choice([.5,.7,1])}"/>' for _ in range(60))
    tiles = [("CONTRIBUTIONS", st["total"], "#c4b5fd"), ("COMMITS", st["commits"], "#7dd3fc"),
             ("PULL REQUESTS", st["prs"], "#f472b6"), ("PUBLIC REPOS", st["repos"], "#34d399")]
    out = []
    for i, (lab, val, col) in enumerate(tiles):
        x = 30 + i * 212
        out.append(f'<g class="in" style="animation-delay:{.2+i*.15:.2f}s">'
                   f'<rect x="{x}" y="58" width="196" height="84" rx="10" fill="#0b0e1f" stroke="#1e1b4b"/>'
                   f'<circle cx="{x+176}" cy="78" r="4" fill="{col}"><animate attributeName="opacity" values="1;.25;1" dur="2s" begin="{i*.5}s" repeatCount="indefinite"/></circle>'
                   f'<text x="{x+18}" y="107" font-family="{F}" font-size="30" font-weight="700" fill="{col}">{val}</text>'
                   f'<text x="{x+18}" y="128" font-family="{F}" font-size="10.5" fill="#94a3b8" letter-spacing="2">{lab}</text></g>')
    # languages
    langs = sorted(st["langs"].items(), key=lambda kv: -kv[1][0])[:6]
    tot = sum(v[0] for _, v in langs) or 1
    lx, ly, lw = 30, 172, 360
    out.append(f'<text x="{lx}" y="{ly}" font-family="{F}" font-size="11" fill="#94a3b8" letter-spacing="2">ELEMENTS DISCOVERED</text>')
    x = lx
    for i, (n, (size, col)) in enumerate(langs):
        w = max(3, lw * size / tot)
        out.append(f'<rect x="{x:.1f}" y="{ly+12}" width="{w:.1f}" height="10" fill="{col}" class="grow" style="animation-delay:{.6+i*.12:.2f}s;transform-origin:{x:.1f}px 0"/>')
        x += w
    for i, (n, (size, col)) in enumerate(langs):
        cx_, cy_ = lx + (i % 2) * 180, ly + 50 + (i // 2) * 26
        out.append(f'<g class="in" style="animation-delay:{.9+i*.1:.2f}s"><circle cx="{cx_+6}" cy="{cy_-4}" r="6" fill="{col}"/>'
                   f'<text x="{cx_+20}" y="{cy_}" font-family="{F}" font-size="12.5" fill="#e2e8f0">{n} <tspan fill="#64748b">{100*size/tot:.1f}%</tspan></text></g>')
    # activity chart
    counts = st["counts"][-52:]
    ax, ay, aw, ah = 420, 172, 450, 160
    mx = max(counts) or 1
    pts = [(ax + aw * i / (len(counts) - 1), ay + 20 + ah - 20 - (ah - 30) * c / mx) for i, c in enumerate(counts)]
    line = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    area = line + f" L{ax+aw} {ay+ah} L{ax} {ay+ah} Z"
    out.append(f'<text x="{ax}" y="{ay}" font-family="{F}" font-size="11" fill="#94a3b8" letter-spacing="2">ORBIT ACTIVITY · 52 WEEKS</text>')
    for g in range(4):
        gy = ay + 20 + g * (ah - 20) / 3
        out.append(f'<line x1="{ax}" y1="{gy:.1f}" x2="{ax+aw}" y2="{gy:.1f}" stroke="#1e1b4b" stroke-dasharray="2 4"/>')
    out.append(f'<path d="{area}" fill="url(#ar)" class="in" style="animation-delay:1.6s"/>')
    out.append(f'<path d="{line}" fill="none" stroke="#a78bfa" stroke-width="2" stroke-linejoin="round" class="draw"/>')
    px, py = pts[-1]
    out.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4" fill="#7dd3fc" class="in" style="animation-delay:2.2s"/>'
               f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4" fill="none" stroke="#7dd3fc"><animate attributeName="r" values="4;14" dur="1.6s" repeatCount="indefinite"/><animate attributeName="opacity" values="1;0" dur="1.6s" repeatCount="indefinite"/></circle>')
    pk = max(range(len(counts)), key=lambda i: counts[i])
    out.append(f'<text x="{pts[pk][0]:.1f}" y="{pts[pk][1]-10:.1f}" text-anchor="middle" font-family="{F}" font-size="10.5" fill="#f472b6" class="in" style="animation-delay:2.3s">peak {counts[pk]}</text>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<defs><linearGradient id="ar" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7c3aed" stop-opacity=".45"/><stop offset="1" stop-color="#7c3aed" stop-opacity="0"/></linearGradient></defs>
<style>.tw{{animation:tw 3s ease-in-out infinite}}@keyframes tw{{0%,100%{{opacity:.2}}50%{{opacity:1}}}}
.in{{opacity:0;animation:in .6s ease-out forwards}}@keyframes in{{to{{opacity:1}}}}
.grow{{transform:scaleX(0);animation:grow .8s ease-out forwards}}@keyframes grow{{to{{transform:scaleX(1)}}}}
.draw{{stroke-dasharray:2000;stroke-dashoffset:2000;animation:draw 2.2s ease-out .4s forwards}}@keyframes draw{{to{{stroke-dashoffset:0}}}}</style>
<rect width="{W}" height="{H}" rx="14" fill="#05070d"/><g fill="#e2e8f0">{stars}</g>
<text x="30" y="36" font-family="{F}" font-size="12" fill="#94a3b8" letter-spacing="3">☄ TELEMETRY · @{user.upper()}</text>
<text x="{W-30}" y="36" text-anchor="end" font-family="{F}" font-size="11" fill="#64748b" letter-spacing="2">★ {st["stars"]} STARS · {st["followers"]} CREW</text>
{"".join(out)}
</svg>'''


if __name__ == "__main__":
    if sys.argv[1] == "--sample":
        weeks, total = sample(); user = "123jols"; st = sample_stats(weeks, total)
    else:
        user = sys.argv[1]; weeks, total, st = fetch(user, os.environ["GITHUB_TOKEN"])
    out = sys.argv[2]
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    open(out, "w").write(build(weeks, total, user))
    d = os.path.dirname(out) or "."
    open(out.replace(".svg", "-mobile.svg"), "w").write(build_mobile(weeks, total, user))
    open(os.path.join(d, "telemetry.svg"), "w").write(telemetry(st, user))
    open(os.path.join(d, "telemetry-mobile.svg"), "w").write(telemetry_mobile(st, user))
    print("wrote", sorted(os.listdir(d)))
