#!/usr/bin/env python3
"""Draws the profile banner: a 3D solar system where the sun is the profile
picture and the skills orbit on tilted rings. No dependencies.

Usage: python banner.py <avatar-image> <output.svg>
"""
import base64, math, random, sys, os

W, H = 1200, 640
CX, CY, TILT, N = 600, 330, .34, 96
F = "font-family=\"'SF Mono','JetBrains Mono',Consolas,'Courier New',monospace\""
RINGS = [  # radius, seconds per orbit, colour, label, skills
    (165, 40, "#7dd3fc", "FRONTEND", ["HTML", "CSS", "JavaScript", "TypeScript", "React", "Next.js"]),
    (300, 70, "#c4b5fd", "BACKEND · DATA", ["Node.js", "Express", "REST APIs", "Supabase", "PostgreSQL", "MongoDB", "Prisma", "SQLite", "Vite", "Three.js"]),
    (455, 115, "#f472b6", "AI · MOBILE · CLOUD", ["Python", "Gemini API", "Claude API", "OpenAI API", "TensorFlow", "MediaPipe", "OpenCV", "Capacitor", "Leaflet", "MapLibre", "Vercel", "Docker", "AWS", "Cloudflare"]),
]


def chip(label, col, rx, phase, dur):
    tr, sc, op = [], [], []
    for i in range(N + 1):
        a = phase + 2 * math.pi * i / N
        x, y = CX + rx * math.cos(a), CY + rx * TILT * math.sin(a)
        d = (math.sin(a) + 1) / 2
        tr.append(f"{x:.1f} {y:.1f}"); sc.append(f"{.66 + .44 * d:.3f}"); op.append(f"{.4 + .6 * d:.2f}")
    w = len(label) * 8 + 32
    a = f'dur="{dur}s" repeatCount="indefinite"'
    return (f'<g><animateTransform attributeName="transform" type="translate" values="{";".join(tr)}" {a}/>'
            f'<g><animateTransform attributeName="transform" type="scale" values="{";".join(sc)}" {a}/>'
            f'<animate attributeName="opacity" values="{";".join(op)}" {a}/>'
            f'<rect x="{-w/2:.1f}" y="-13" width="{w:.1f}" height="26" rx="13" fill="#0b0e1f" stroke="{col}" stroke-opacity=".8"/>'
            f'<circle cx="{-w/2+13:.1f}" r="4.5" fill="{col}"/><circle cx="{-w/2+11.5:.1f}" cy="-1.5" r="1.5" fill="#fff" opacity=".7"/>'
            f'<text x="{-w/2+23:.1f}" y="4.5" {F} font-size="13" fill="#f1f5f9">{label}</text></g></g>')


def layer():
    return "".join(chip(t, c, rx, 2 * math.pi * i / len(items) + rx, d)
                   for rx, d, c, _, items in RINGS for i, t in enumerate(items))


def build(avatar_b64, mime):
    rnd = random.Random(5)
    stars = "".join(f'<circle class="{rnd.choice(["tw","tw2","tw3"])}" cx="{rnd.uniform(5,W-5):.0f}" cy="{rnd.uniform(5,H-5):.0f}" r="{rnd.choice([.5,.7,.9,1.1,1.4])}"/>' for _ in range(140))
    dust = "".join(f'<circle cx="{(380+rnd.uniform(-16,16))*math.cos(a):.1f}" cy="{(380+rnd.uniform(-16,16))*math.sin(a):.1f}" r="{rnd.choice([.7,1,1.3])}"/>' for a in [2*math.pi*i/150 for i in range(150)])
    rays = "".join(f'<path d="M0 -66 L{5 if i%2 else 3} -{104 if i%3 else 128} L0 -74 L-{5 if i%2 else 3} -{104 if i%3 else 128}Z" fill="#ffcf66" transform="rotate({i*22.5})"/>' for i in range(16))
    orbits = "".join(f'<ellipse cx="{CX}" cy="{CY}" rx="{r}" ry="{r*TILT:.1f}" fill="none" stroke="{c}" stroke-opacity=".22" stroke-dasharray="3 6"/>' for r, d, c, l, it in RINGS)
    legend = "".join(f'<circle cx="{46+i*230}" cy="{H-71}" r="4" fill="{c}"/><text x="{58+i*230}" y="{H-67}" {F} font-size="11" fill="#94a3b8" letter-spacing="1.5">{l}</text>' for i, (r, d, c, l, it) in enumerate(RINGS))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}">
<defs>
<radialGradient id="space" cx="50%" cy="55%" r="75%"><stop offset="0" stop-color="#0d1130"/><stop offset=".55" stop-color="#060814"/><stop offset="1" stop-color="#020308"/></radialGradient>
<radialGradient id="n1"><stop offset="0" stop-color="#7c3aed" stop-opacity=".28"/><stop offset="1" stop-color="#7c3aed" stop-opacity="0"/></radialGradient>
<radialGradient id="n2"><stop offset="0" stop-color="#0ea5e9" stop-opacity=".18"/><stop offset="1" stop-color="#0ea5e9" stop-opacity="0"/></radialGradient>
<radialGradient id="glow"><stop offset="0" stop-color="#ffcf66" stop-opacity=".8"/><stop offset=".3" stop-color="#ffab40" stop-opacity=".35"/><stop offset=".65" stop-color="#ff7a1a" stop-opacity=".08"/><stop offset="1" stop-color="#ff7a1a" stop-opacity="0"/></radialGradient>
<linearGradient id="rim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff3c4"/><stop offset=".5" stop-color="#ffb347"/><stop offset="1" stop-color="#f472b6"/></linearGradient>
<radialGradient id="shine" cx="35%" cy="30%" r="70%"><stop offset="0" stop-color="#fff" stop-opacity=".28"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#ff7a1a" stop-opacity=".35"/></radialGradient>
<clipPath id="face"><circle cx="{CX}" cy="{CY}" r="58"/></clipPath>
<clipPath id="back"><rect width="{W}" height="{CY}"/></clipPath><clipPath id="front"><rect y="{CY}" width="{W}" height="{H-CY}"/></clipPath>
<filter id="soft"><feGaussianBlur stdDeviation="6"/></filter>
<linearGradient id="tail" x1="1" y1="0" x2="0" y2="0"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<style>.tw{{animation:tw 3s ease-in-out infinite}}.tw2{{animation:tw 4.6s ease-in-out infinite 1.2s}}.tw3{{animation:tw 2.4s ease-in-out infinite .6s}}@keyframes tw{{0%,100%{{opacity:.2}}50%{{opacity:1}}}}
.c1{{animation:c1 10s linear infinite}}.c2{{animation:c2 14s linear infinite 5s}}@keyframes c1{{0%{{transform:translate(0,0);opacity:0}}3%{{opacity:1}}25%{{transform:translate(-700px,330px);opacity:0}}100%{{opacity:0}}}}@keyframes c2{{0%{{transform:translate(0,0);opacity:0}}3%{{opacity:1}}22%{{transform:translate(-520px,240px);opacity:0}}100%{{opacity:0}}}}</style>
</defs>
<rect width="{W}" height="{H}" rx="18" fill="url(#space)"/>
<ellipse cx="920" cy="140" rx="380" ry="170" fill="url(#n1)"/><ellipse cx="220" cy="480" rx="330" ry="150" fill="url(#n2)"/>
<ellipse cx="600" cy="300" rx="700" ry="40" fill="#c4b5fd" opacity=".05" transform="rotate(-12 600 300)" filter="url(#soft)"/>
<g fill="#e2e8f0">{stars}</g>
<g class="c1"><path d="M1160 30 L1290 -25" stroke="url(#tail)" stroke-width="2" stroke-linecap="round"/><circle cx="1160" cy="30" r="2.4" fill="#fff"/></g>
<g class="c2"><path d="M980 18 L1080 -22" stroke="url(#tail)" stroke-width="1.5" stroke-linecap="round"/><circle cx="980" cy="18" r="2" fill="#fff"/></g>
{orbits}
<g transform="translate({CX} {CY}) scale(1 {TILT})"><g fill="#a8a29e" opacity=".45"><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="150s" repeatCount="indefinite"/>{dust}</g></g>
<g clip-path="url(#back)">{layer()}</g>
<circle cx="{CX}" cy="{CY}" r="190" fill="url(#glow)"><animate attributeName="r" values="182;200;182" dur="6s" repeatCount="indefinite"/></circle>
<g transform="translate({CX} {CY})" opacity=".4"><g><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="80s" repeatCount="indefinite"/>{rays}</g></g>
<circle cx="{CX}" cy="{CY}" r="66" fill="none" stroke="#ffd36e" stroke-opacity=".5"><animate attributeName="r" values="66;84;66" dur="4s" repeatCount="indefinite"/><animate attributeName="stroke-opacity" values=".5;0;.5" dur="4s" repeatCount="indefinite"/></circle>
<circle cx="{CX}" cy="{CY}" r="63" fill="url(#rim)"/>
<image x="{CX-58}" y="{CY-58}" width="116" height="116" preserveAspectRatio="xMidYMid slice" clip-path="url(#face)" href="data:{mime};base64,{avatar_b64}" xlink:href="data:{mime};base64,{avatar_b64}"/>
<circle cx="{CX}" cy="{CY}" r="58" fill="url(#shine)"/>
<g clip-path="url(#front)">{layer()}</g>
<text x="40" y="48" {F} font-size="15" fill="#94a3b8" letter-spacing="3">SOLAR SYSTEM · @123JOLS</text>
<text x="1160" y="48" text-anchor="end" {F} font-size="14" fill="#64748b" letter-spacing="2">JOELITO LAURENTE · UI/UX &amp; SOFTWARE</text>
{legend}
<line x1="40" y1="598" x2="1160" y2="598" stroke="#1e293b"/>
<text x="40" y="620" {F} font-size="12" fill="#64748b" letter-spacing="2">✦ FROM IDEA TO APP · CEBU, PH</text>
<text x="1160" y="620" text-anchor="end" {F} font-size="12" fill="#64748b" letter-spacing="2">me at the center · 30 skills in orbit</text>
</svg>'''


MOBILE_RINGS = [
    (150, 34, "#7dd3fc", ["HTML", "CSS", "React", "TypeScript", "Next.js"]),
    (228, 60, "#f472b6", ["Node.js", "Supabase", "Python", "Figma", "Three.js", "AI APIs", "Docker"]),
]


def build_mobile(avatar_b64, mime):
    global CX, CY, TILT
    old = (CX, CY, TILT)
    CX, CY, TILT = 300, 318, .46
    W2, H2 = 600, 760
    FS = "font-family=\"'SF Mono','JetBrains Mono',Consolas,'Courier New',monospace\""
    SS = "font-family=\"'Segoe UI',-apple-system,Helvetica,Arial,sans-serif\""

    def mchip(label, col, rx, phase, dur):
        tr, sc, op = [], [], []
        for i in range(N + 1):
            a = phase + 2 * math.pi * i / N
            x, y = CX + rx * math.cos(a), CY + rx * TILT * math.sin(a)
            d = (math.sin(a) + 1) / 2
            tr.append(f"{x:.1f} {y:.1f}"); sc.append(f"{.7 + .4 * d:.3f}"); op.append(f"{.45 + .55 * d:.2f}")
        w = len(label) * 10.2 + 40
        a = f'dur="{dur}s" repeatCount="indefinite"'
        return (f'<g><animateTransform attributeName="transform" type="translate" values="{";".join(tr)}" {a}/>'
                f'<g><animateTransform attributeName="transform" type="scale" values="{";".join(sc)}" {a}/>'
                f'<animate attributeName="opacity" values="{";".join(op)}" {a}/>'
                f'<rect x="{-w/2:.1f}" y="-18" width="{w:.1f}" height="36" rx="18" fill="#0b0e1f" stroke="{col}" stroke-opacity=".85" stroke-width="1.5"/>'
                f'<circle cx="{-w/2+18:.1f}" r="6" fill="{col}"/>'
                f'<text x="{-w/2+31:.1f}" y="6" {FS} font-size="17" fill="#f1f5f9">{label}</text></g></g>')

    def mlayer():
        return "".join(mchip(t, c, rx, 2 * math.pi * i / len(items) + rx, d)
                       for rx, d, c, items in MOBILE_RINGS for i, t in enumerate(items))

    rnd = random.Random(8)
    stars = "".join(f'<circle class="{rnd.choice(["tw","tw2","tw3"])}" cx="{rnd.uniform(5,W2-5):.0f}" cy="{rnd.uniform(5,H2-5):.0f}" r="{rnd.choice([.7,1,1.3,1.7])}"/>' for _ in range(90))
    rays = "".join(f'<path d="M0 -74 L{6 if i%2 else 4} -{112 if i%3 else 138} L0 -82 L-{6 if i%2 else 4} -{112 if i%3 else 138}Z" fill="#ffcf66" transform="rotate({i*22.5})"/>' for i in range(16))
    orbits = "".join(f'<ellipse cx="{CX}" cy="{CY}" rx="{r}" ry="{r*TILT:.1f}" fill="none" stroke="{c}" stroke-opacity=".3" stroke-dasharray="4 7" stroke-width="1.3"/>' for r, d, c, it in MOBILE_RINGS)
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W2} {H2}" width="{W2}" height="{H2}">
<defs>
<radialGradient id="space" cx="50%" cy="40%" r="80%"><stop offset="0" stop-color="#0f1236"/><stop offset=".55" stop-color="#070918"/><stop offset="1" stop-color="#020308"/></radialGradient>
<radialGradient id="n1"><stop offset="0" stop-color="#7c3aed" stop-opacity=".35"/><stop offset="1" stop-color="#7c3aed" stop-opacity="0"/></radialGradient>
<radialGradient id="n2"><stop offset="0" stop-color="#ec4899" stop-opacity=".2"/><stop offset="1" stop-color="#ec4899" stop-opacity="0"/></radialGradient>
<radialGradient id="glow"><stop offset="0" stop-color="#ffcf66" stop-opacity=".85"/><stop offset=".3" stop-color="#ffab40" stop-opacity=".38"/><stop offset=".65" stop-color="#ff7a1a" stop-opacity=".08"/><stop offset="1" stop-color="#ff7a1a" stop-opacity="0"/></radialGradient>
<linearGradient id="rim" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff3c4"/><stop offset=".5" stop-color="#ffb347"/><stop offset="1" stop-color="#f472b6"/></linearGradient>
<linearGradient id="name" x1="0" x2="1"><stop offset="0" stop-color="#c4b5fd"/><stop offset=".5" stop-color="#7dd3fc"/><stop offset="1" stop-color="#f0abfc"/></linearGradient>
<radialGradient id="shine" cx="35%" cy="30%" r="70%"><stop offset="0" stop-color="#fff" stop-opacity=".28"/><stop offset=".5" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#ff7a1a" stop-opacity=".35"/></radialGradient>
<clipPath id="face"><circle cx="{CX}" cy="{CY}" r="66"/></clipPath>
<clipPath id="back"><rect width="{W2}" height="{CY}"/></clipPath><clipPath id="front"><rect y="{CY}" width="{W2}" height="{H2-CY}"/></clipPath>
<style>.tw{{animation:tw 3s ease-in-out infinite}}.tw2{{animation:tw 4.6s ease-in-out infinite 1.2s}}.tw3{{animation:tw 2.4s ease-in-out infinite .6s}}@keyframes tw{{0%,100%{{opacity:.2}}50%{{opacity:1}}}}
.up{{opacity:0;animation:up .9s ease-out .3s forwards}}@keyframes up{{from{{opacity:0;transform:translateY(12px)}}to{{opacity:1;transform:none}}}}</style>
</defs>
<rect width="{W2}" height="{H2}" rx="24" fill="url(#space)"/>
<ellipse cx="470" cy="120" rx="260" ry="150" fill="url(#n1)"/><ellipse cx="120" cy="560" rx="240" ry="140" fill="url(#n2)"/>
<g fill="#e2e8f0">{stars}</g>
<text x="300" y="58" text-anchor="middle" {FS} font-size="16" fill="#94a3b8" letter-spacing="4">SOLAR SYSTEM · @123JOLS</text>
{orbits}
<g clip-path="url(#back)">{mlayer()}</g>
<circle cx="{CX}" cy="{CY}" r="200" fill="url(#glow)"><animate attributeName="r" values="190;210;190" dur="6s" repeatCount="indefinite"/></circle>
<g transform="translate({CX} {CY})" opacity=".42"><g><animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="80s" repeatCount="indefinite"/>{rays}</g></g>
<circle cx="{CX}" cy="{CY}" r="74" fill="none" stroke="#ffd36e" stroke-opacity=".5"><animate attributeName="r" values="74;94;74" dur="4s" repeatCount="indefinite"/><animate attributeName="stroke-opacity" values=".5;0;.5" dur="4s" repeatCount="indefinite"/></circle>
<circle cx="{CX}" cy="{CY}" r="71" fill="url(#rim)"/>
<image x="{CX-66}" y="{CY-66}" width="132" height="132" preserveAspectRatio="xMidYMid slice" clip-path="url(#face)" href="data:{mime};base64,{avatar_b64}" xlink:href="data:{mime};base64,{avatar_b64}"/>
<circle cx="{CX}" cy="{CY}" r="66" fill="url(#shine)"/>
<g clip-path="url(#front)">{mlayer()}</g>
<g class="up">
<text x="300" y="560" text-anchor="middle" {SS} font-size="46" font-weight="700" fill="url(#name)" letter-spacing="1">Joelito Laurente</text>
<text x="300" y="602" text-anchor="middle" {FS} font-size="19" fill="#e2e8f0" letter-spacing="3">UI/UX DESIGNER · DEVELOPER</text>
<rect x="190" y="630" width="220" height="40" rx="20" fill="#34d399" fill-opacity=".12" stroke="#34d399" stroke-opacity=".6"/>
<circle cx="214" cy="650" r="6" fill="#34d399"><animate attributeName="opacity" values="1;.3;1" dur="1.6s" repeatCount="indefinite"/></circle>
<text x="312" y="656" text-anchor="middle" {FS} font-size="16" fill="#6ee7b7" letter-spacing="1">open to work</text>
</g>
<text x="300" y="726" text-anchor="middle" {FS} font-size="15" fill="#64748b" letter-spacing="3">✦ FROM IDEA TO APP · CEBU, PH</text>
</svg>'''
    CX, CY, TILT = old
    return svg


if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    data = open(src, "rb").read()
    mime = "image/png" if data[:4] == b"\x89PNG" else "image/jpeg"
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    b64 = base64.b64encode(data).decode()
    open(out, "w").write(build(b64, mime))
    mob = out.replace(".svg", "-mobile.svg")
    open(mob, "w").write(build_mobile(b64, mime))
    print("wrote", out, mob)
