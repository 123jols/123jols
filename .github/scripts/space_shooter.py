#!/usr/bin/env python3
"""Draws an animated SVG: a spaceship shoots down every square of a GitHub
contribution graph. No dependencies.

Usage:
  GITHUB_TOKEN=... python space_shooter.py <github-user> <output.svg>
  python space_shooter.py --sample <output.svg>      # made-up data for previews
"""
import json, os, random, sys, urllib.request, datetime as dt

# ---------- data ----------
QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount contributionLevel weekday}}}}}}"""
LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}


def fetch(user, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": user}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    cal = json.load(urllib.request.urlopen(req))["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    weeks = [[(d["date"], d["weekday"], LEVEL[d["contributionLevel"]]) for d in w["contributionDays"]] for w in cal["weeks"]]
    return weeks, cal["totalContributions"]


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
SHOT, MOVE_PER_COL, MIN_MOVE = 0.16, 0.035, 0.18


def build(weeks, total, user):
    cols = len(weeks)
    gw, gh = cols * PITCH, 7 * PITCH
    W = LEFT + gw + 30
    ship_y = TOP + gh + 52
    H = ship_y + 46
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
        labels.append(f'<text x="{LEFT - 8}" y="{cy(r) + 3.5}" class="lb" text-anchor="end">{n}</text>')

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
                  f'<line x1="{x}" y1="{ship_y-16}" x2="{x}" y2="{y}" stroke="#f472b6" stroke-width="5" stroke-opacity=".25" stroke-linecap="round"/>'
                  f'<line x1="{x}" y1="{ship_y-16}" x2="{x}" y2="{y}" stroke="#fde7f3" stroke-width="1.6" stroke-linecap="round"/></g>')
        fx.append(f'<g style="animation:{n}b {T:.2f}s ease-out infinite;opacity:0;transform-box:fill-box;transform-origin:center">'
                  f'<circle cx="{x}" cy="{y}" r="9" fill="none" stroke="#7dd3fc" stroke-width="1.5"/>'
                  f'<circle cx="{x}" cy="{y}" r="4" fill="#fde68a"/>'
                  + "".join(f'<circle cx="{x+dx}" cy="{y+dy}" r="1.3" fill="#f9a8d4"/>' for dx, dy in [(-9,-4),(8,-7),(9,5),(-6,8),(0,-11)]) + "</g>")

    reticle = ('<g class="ret"><g class="spin"><circle r="10" fill="none" stroke="#34d399" stroke-width="1.2" stroke-dasharray="4 3.85"/></g>'
               '<path d="M-14 0h6M8 0h6M0 -14v6M0 8v6" stroke="#34d399" stroke-width="1.4"/></g>') if shots else ""

    ship = (f'<g class="ship"><g transform="translate(0 {ship_y})">'
            '<g class="fl" style="transform-origin:0 14px"><path d="M-5 14 L0 34 L5 14Z" fill="#f472b6" opacity=".9"/><path d="M-2.5 14 L0 26 L2.5 14Z" fill="#fde68a"/></g>'
            '<path d="M0 -18 C6 -10 8 0 8 12 L-8 12 C-8 0 -6 -10 0 -18Z" fill="#e2e8f0"/>'
            '<path d="M-8 2 L-22 14 L-22 18 L-8 12Z M8 2 L22 14 L22 18 L8 12Z" fill="#7c3aed"/>'
            '<path d="M-22 14 L-22 18 M22 14 L22 18" stroke="#7dd3fc" stroke-width="2"/>'
            '<ellipse cy="-4" rx="3.5" ry="6" fill="#7dd3fc"/><ellipse cx="-1" cy="-6" rx="1.2" ry="2.5" fill="#fff" opacity=".8"/>'
            '<rect x="-8" y="10" width="16" height="4" rx="1" fill="#94a3b8"/></g></g>')

    hits = len(shots)
    hud = (f'<text x="{LEFT}" y="26" class="hud">◉ TARGETING CONTRIBUTIONS · @{user.upper()}</text>'
           f'<text x="{W-30}" y="26" class="hud" text-anchor="end">{total} CONTRIBUTIONS · {hits} TARGETS</text>')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<style>.lb{{font:11px 'SF Mono',Consolas,'Courier New',monospace;fill:#64748b}}.hud{{font:11px 'SF Mono',Consolas,'Courier New',monospace;fill:#94a3b8;letter-spacing:2px}}{"".join(css)}</style>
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


if __name__ == "__main__":
    if sys.argv[1] == "--sample":
        weeks, total = sample(); user = "123jols"
    else:
        user = sys.argv[1]; weeks, total = fetch(user, os.environ["GITHUB_TOKEN"])
    out = sys.argv[2]
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    open(out, "w").write(build(weeks, total, user))
    print("wrote", out)
