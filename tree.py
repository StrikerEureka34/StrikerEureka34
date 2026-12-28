"""Draws the profile banner for a given day. Usage: python tree.py out.svg [YYYY-MM-DD]   or   python tree.py check
One looping CSS timeline: no scripts and no external files, because GitHub blocks both inside README images."""
import math, random, sys, xml.dom.minidom
from datetime import date, timedelta

def build(today):
    new_year = today >= date(2027, 1, 1)
    random.seed(27)
    W, H, T = 840, 440, 22.0            # T = loop length in seconds
    CX = 640                            # tree centre
    css, body = [], []
    p = lambda s: f"{s / T * 100:.2f}%"

    def kf(name, stops):                # stops: [(seconds, "css"), ...]
        css.append(f"@keyframes {name}{{" + "".join(f"{p(s)}{{{c}}}" for s, c in stops) + "}")
        css.append(f".{name}{{animation:{name} {T:g}s linear infinite}}")

    def show(name, on, off=21.3):       # hidden, then visible from `on` to `off`
        kf(name, [(0, "opacity:0"), (on, "opacity:0"), (on + .15, "opacity:1"), (off, "opacity:1"), (off + .4, "opacity:0"), (T, "opacity:0")])

    # ---------- sky, hills
    stars = "".join(f'<circle cx="{random.randint(8, W-8)}" cy="{random.randint(6, 210)}" r="{random.choice([.7,.9,1.3])}" opacity="{random.choice([.35,.55,.8])}"/>' for _ in range(60))
    def pine(x, y, s, fill):
        return f'<path fill="{fill}" d="M{x} {y-34*s:g}l{9*s:g} {14*s:g}h{-4*s:g}l{8*s:g} {12*s:g}h{-26*s:g}l{8*s:g} {-12*s:g}h{-4*s:g}z"/>'
    far = "".join(pine(x, y, s, "#1c3357") for x, y, s in [(22,322,1.3),(500,318,1.1),(524,322,1.5),(545,320,1),(778,316,1.6),(806,318,1.2),(828,314,1.7)])
    body.append(f'''<rect width="{W}" height="{H}" fill="url(#sky)"/><g fill="#dce9ff">{stars}</g>
    <path fill="#182c4e" d="M0 312Q120 262 260 300T520 296T840 286V440H0z"/>{far}''')

    # ---------- fireworks (behind the tree)
    bursts = [] if today > date(2027, 1, 3) else [(394,42,24,"#ffd76a",12.1),(588,40,22,"#ff6b6b",12.7),(762,84,50,"#8fe3ff",12.4),(792,206,28,"#ffd76a",13.3),(500,190,30,"#ff6b6b",13.6)]
    for i, (x, y, r, c, t0) in enumerate(bursts):
        rays = "".join(f"M{math.cos(a)*r*.4:.1f} {math.sin(a)*r*.4:.1f}L{math.cos(a)*r:.1f} {math.sin(a)*r:.1f}" for a in (k*math.pi/7 for k in range(14)))
        dots = "".join(f'<circle cx="{math.cos(a)*r*1.18:.1f}" cy="{math.sin(a)*r*1.18:.1f}" r="1.6"/>' for a in (k*math.pi/7 for k in range(14)))
        st = [(0, "opacity:0;transform:scale(.05)")]
        for k in range(3):
            s = t0 + k * 2.9
            st += [(s, "opacity:0;transform:scale(.05)"), (s+.12, "opacity:1;transform:scale(.25)"), (s+.8, "opacity:1;transform:scale(1)"), (s+1.9, "opacity:0;transform:scale(1.12)")]
        kf(f"f{i}", st + [(T, "opacity:0;transform:scale(.05)")])
        body.append(f'<g transform="translate({x} {y})"><g class="f{i}" fill="{c}" stroke="{c}" stroke-width="2.2" stroke-linecap="round"><path d="{rays}"/>{dots}</g></g>')

    # ---------- Santa (drawn before the tree and the window, so both hide him)
    def deer(x, nose):
        return (f'<g transform="translate({x} 366)"><path fill="none" stroke="#6f452c" stroke-width="3.6" stroke-linecap="round" d="M-12-26L-15 0M-6-24L-4 0M9-24L7 0M14-26L17 0"/><ellipse cy="-31" rx="19" ry="9.5" fill="#9a6540"/>'
                f'<path fill="#9a6540" d="M8-34L20-54L29-49L19-25z"/><ellipse cx="29" cy="-53" rx="9" ry="5.4" fill="#9a6540" transform="rotate(14 29-53)"/><path stroke="#d9434a" stroke-width="3.4" d="M14-42L23-37"/>'
                f'<path fill="none" stroke="#e2c197" stroke-width="2.2" stroke-linecap="round" d="M24-57q-3-9-11-13M19-64l1-9M27-57q2-10 9-14M30-65l-2-8"/><circle cx="38" cy="-50" r="{3.2 if nose else 2}" fill="{'#ff4b4b' if nose else '#3b2417'}"/></g>')
    if not new_year:
        santa = ('<g transform="translate(500 366)"><path fill="none" stroke="#e9d9b0" stroke-width="1.4" opacity=".45" d="M22-46Q120-20 230-36T290-38"/>'
                 '<path fill="#2f7d57" d="M-36-40q-8-34 14-38q22 2 18 38z"/><path fill="none" stroke="#ffcf56" stroke-width="3" d="M-31-74q9 5 18 0"/>'
                 '<path fill="#d9434a" d="M-6-36q-2-32 13-33q17 1 16 33z"/><path fill="#fff" d="M-6-44h29v5h-29z"/><path stroke="#d9434a" stroke-width="8" stroke-linecap="round" d="M12-58L24-48"/><circle cx="26" cy="-46" r="4.4" fill="#fff"/>'
                 '<circle cx="9" cy="-76" r="8.6" fill="#f3c9a4"/><path fill="#fff" d="M.5-76q0 17 9 17q9 0 8.500-17q-4 5-8.500 5q-5 0-9-5z"/><circle cx="12" cy="-78" r="1.300" fill="#2a1a12"/>'
                 '<path fill="#d9434a" d="M0-82Q2-98 14-95Q4-94-9-86Q6-92 18-82z"/><path stroke="#fff" stroke-width="4.200" stroke-linecap="round" d="M0-82H18"/><circle cx="-9" cy="-86" r="3.600" fill="#fff"/>'
                 '<path fill="#a8242e" d="M-42-46q2 32 12 36H28q16-3 15-26q-7 5-14 4H-14q-18 0-28-14z"/><path fill="none" stroke="#ffcf56" stroke-width="2.600" stroke-linecap="round" d="M-42-46q10 14 28 14H29q7 1 14-4"/>'
                 '<path fill="none" stroke="#ffcf56" stroke-width="3.600" stroke-linecap="round" d="M-40 0H36q13 0 13-13M-24 0V-10M20 0V-10"/></g>')
        kf("sl", [(0,"transform:translate(-430px,-40px);opacity:0"),(4.5,"transform:translate(-430px,-40px);opacity:0"),(4.55,"transform:translate(-430px,-40px);opacity:1;animation-timing-function:cubic-bezier(.2,.7,.3,1)"),
                  (6.3,"transform:translate(0,0);opacity:1"),(9.8,"transform:translate(0,0);opacity:1;animation-timing-function:cubic-bezier(.6,0,.8,.5)"),(11.6,"transform:translate(390px,-150px);opacity:1"),(11.65,"transform:translate(390px,-150px);opacity:0"),(T,"transform:translate(-430px,-40px);opacity:0")])
        body.append(f'<g class="sl">{deer(733, False)}{deer(788, True)}{santa}</g>')

    # ---------- tree
    def tier(y0, y1, w, fill):
        h = y1 - y0
        half = lambda s: f"C{CX+s*w*.22:g} {y0+h*.45:g} {CX+s*w*.6:g} {y1-h*.16:g} {CX+s*w:g} {y1}Q{CX+s*w*.72:g} {y1+11} {CX+s*w*.48:g} {y1+3}Q{CX+s*w*.24:g} {y1+15} {CX} {y1+5}"
        def edge(sd, a, b):
            pt = lambda t: (CX + sd*w*(3*(1-t)**2*t*.22 + 3*(1-t)*t*t*.6 + t**3), (1-t)**3*y0 + 3*(1-t)**2*t*(y0+h*.45) + 3*(1-t)*t*t*(y1-h*.16) + t**3*y1 + 1)
            return "M" + "L".join("%.1f %.1f" % pt(a + (b-a)*k/6) for k in range(7))
        return (f'<path fill="{fill}" d="M{CX} {y0}{half(-1)}z"/><path fill="{fill}" d="M{CX} {y0}{half(1)}z"/><path fill="#04140f" opacity=".32" d="M{CX} {y0}{half(1)}z"/>'
                f'<path fill="none" stroke="#eef6ff" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round" opacity=".95" d="{edge(-1,.6,.95)}{edge(1,.72,.9)}"/>')
    body.append(f'<path fill="#4a2f23" d="M{CX-13} 330h26v46h-26z"/>' + tier(205,338,122,"#14563f") + tier(152,262,92,"#196a4c") + tier(108,196,62,"#1f7d59"))

    RED, GOLD, ICE = "#ff5a5f", "#ffcf56", "#8fe3ff"
    # rows top to bottom: (branch point on trunk, [(x offset, y, colour)...], main commit y)
    rows = [(None, [], 146), (150, [(-36,188,RED),(36,188,ICE)], None), (196, [(-34,232,GOLD),(34,232,RED),(-68,254,ICE),(68,254,GOLD)], 208), (262, [(-46,302,RED),(46,302,GOLD),(-94,330,GOLD),(94,330,RED)], 276)]
    SLOTS = [(612,326),(667,326),(640,240),(640,176),(614,272),(666,272),(572,316),(708,316),(620,163),(660,163),(640,308),(591,257)]
    day = (today - date(2026, 12, 27)).days                # 28 Dec is day 1
    extra = SLOTS[:max(0, min(day, len(SLOTS)))]
    fresh = extra[-1] if 0 < day <= len(SLOTS) else None   # today's bulb arrives during the loop
    row_of = lambda y: 1 if y < 180 else 2 if y < 262 else 3
    old_n = sum(len(r[1]) + (r[2] is not None) for r in rows) + len(extra) - (fresh is not None)
    n = old_n + (fresh is not None)
    back = 7.5 if new_year else 8.9                        # second at which today's bulb appears
    sick = day % 13
    body.append(f'<path stroke="#0a2b20" stroke-width="3.5" stroke-linecap="round" d="M{CX} 118V336"/>')
    seen = 0
    for i, (by, nodes, my) in enumerate(rows):
        off, on = 3.4 + i*.3, 6.2 + (len(rows)-1-i)*.75      # out from the top, back from the bottom
        if not new_year: kf(f"r{i}", [(0,"opacity:1"),(off,"opacity:1"),(off+.08,"opacity:.25"),(off+.16,"opacity:.9"),(off+.28,"opacity:.1"),(on,"opacity:.1"),(on+.08,"opacity:.8"),(on+.16,"opacity:.2"),(on+.35,"opacity:1"),(T,"opacity:1")])
        g = ""
        for s in ((-1, 1) if nodes else ()):
            side = [q for q in nodes if q[0]*s > 0]; ex, ey, col = side[-1]
            g += f'<path fill="none" stroke="{col}" stroke-width="2.6" stroke-linecap="round" d="M{CX} {by}C{CX} {by+(ey-by)*.6:g} {CX+ex*.45:g} {ey-(ey-by)*.42:g} {CX+ex} {ey}"/>'
        pts = [(CX+x, y, c) for x, y, c in nodes] + ([(CX, my, GOLD if i else ICE)] if my else [])
        pts += [(x, y, (RED, GOLD, ICE)[k % 3]) for k, (x, y) in enumerate(extra) if row_of(y) == i and (x, y) != fresh]
        for j, (x, y, c) in enumerate(pts):
            bad = new_year and seen == sick; seen += 1
            if bad: kf("bad", [(0,"opacity:1")] + [(t/10, f"opacity:{o}") for t, o in zip(range(3, 72, 3), [.15,.9,.2,.2,1,.1,.1,.7]*3)] + [(7.4,"opacity:.1"),(7.5,"opacity:1"),(T,"opacity:1")])
            g += f'<g{" class=" + chr(34) + "bad" + chr(34) if bad else ""}><g class="tw" style="animation-delay:-{(i*5+j*3)%7*.4:.1f}s"><circle cx="{x}" cy="{y}" r="15" fill="{c}" opacity=".22"/></g><circle cx="{x}" cy="{y}" r="6.8" fill="{c}" stroke="#fff" stroke-width="2"/></g>'
        body.append(f'<g class="r{i}">{g}</g>')
    if fresh:
        x, y = fresh; c = (RED, GOLD, ICE)[(len(extra)-1) % 3]
        kf("fr", [(0,"opacity:0;transform:scale(0)"),(back,"opacity:0;transform:scale(0)"),(back+.25,"opacity:1;transform:scale(1.9)"),(back+.6,"opacity:1;transform:scale(1)"),(21.3,"opacity:1;transform:scale(1)"),(21.7,"opacity:0;transform:scale(1)"),(T,"opacity:0;transform:scale(0)")])
        body.append(f'<g transform="translate({x} {y})"><g class="fr"><circle r="17" fill="{c}" opacity=".3"/><circle r="7.4" fill="{c}" stroke="#fff" stroke-width="2.2"/></g></g>')
    star = "M0-19L5.2-6.4L18.4-5.6L8.2 3L11.5 16L0 8.8L-11.5 16L-8.2 3L-18.4-5.6L-5.2-6.4z"
    if not new_year: show("st", 12.0)
    body.append(f'<g transform="translate({CX} 102)"><path d="{star}" fill="#3a4766" stroke="#5a6a90"/><g class="st"><circle r="34" fill="url(#glow)"/><path d="{star}" fill="#ffe28a" stroke="#fff6d6" stroke-width="1.5"/></g></g>')

    # ---------- ground, gifts, terminal
    def gift(x, y, w, h, c, r):
        m = x + w/2
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{c}"/><path fill="#000" opacity=".16" d="M{m} {y}h{w/2}v{h}h{-w/2}z"/><path fill="{r}" d="M{m-3} {y}h6v{h}h-6z"/>'
                f'<path fill="none" stroke="{r}" stroke-width="3.4" stroke-linejoin="round" d="M{m} {y}q-13-13-14-4q1 5 14 4q13-13 14-4q-1 5-14 4"/>')
    TX, TY, TW, TH = 40, 158, 414, 218
    # ---------- snow: each layer drawn twice, one height apart, so the loop has no seam
    for k, (cnt, r, op, dur) in enumerate([(30,1.3,.55,19),(22,2.1,.75,13),(12,3.1,.9,9)]):
        fl = "".join(f'<circle cx="{random.randint(0,W)}" cy="{random.randint(0,H)}" r="{r*random.uniform(.75,1.2):.1f}"/>' for _ in range(cnt))
        body.append(f'<g class="sw" style="animation-duration:{5+k*1.7:g}s"><g class="sn" style="animation-duration:{dur}s" fill="#fff" opacity="{op}"><g id="s{k}">{fl}</g><use href="#s{k}" y="-{H}"/></g></g>')

    CW, FS, LX = 10.4, 17, TX + 20
    body.append('<path fill="#c9dcf4" d="M0 366Q150 344 330 362T640 356T840 350V440H0z"/>')
    body.append(gift(556,338,40,34,"#d9434a","#ffe08a") + gift(690,344,34,28,"#e9b949","#fff4d2") + gift(728,332,30,40,"#3d8fc4","#eaf7ff"))
    body.append(f'<rect x="{TX}" y="{TY}" width="{TW}" height="{TH}" rx="11" fill="#0a1222" stroke="#33476e" stroke-width="1.4"/><path fill="#16223b" d="M{TX+.7} {TY+30}V{TY+11}a10.3 10.3 0 0 1 10.3-10.3h{TW-22}a10.3 10.3 0 0 1 10.3 10.3V{TY+30}z"/>'
                + "".join(f'<circle cx="{TX+20+k*18}" cy="{TY+16}" r="5" fill="{c}"/>' for k, c in enumerate([RED, GOLD, "#3fbf7f"]))
                + f'<text x="{TX+TW/2}" y="{TY+21}" text-anchor="middle" font-size="13.5" fill="#8ea3c9">ayush@github ~</text>')

    def line(i, y, text, fill, on, typed=None):
        m = len(text); t = text.replace("&", "&amp;")
        head = f'<tspan fill="#3fbf7f">$</tspan>{t[1:]}' if t.startswith("$") else t
        out = f'<text x="{LX}" y="{y}" font-size="{FS}" fill="{fill}" textLength="{m*CW:g}" xml:space="preserve">{head}</text>'
        show(f"l{i}", on)
        if typed:                       # a cover the colour of the window shrinks away one character at a time
            a, b, end = typed; k = m - 2
            kf(f"c{i}", [(0,"transform:scaleX(1)"),(a,f"transform:scaleX(1);animation-timing-function:steps({k},end)"),(b,"transform:scaleX(0)"),(T,"transform:scaleX(0)")])
            kf(f"u{i}", [(0,"transform:translateX(0);opacity:1"),(a,f"transform:translateX(0);opacity:1;animation-timing-function:steps({k},end)"),(b,f"transform:translateX({k*CW:g}px);opacity:1"),(end,f"transform:translateX({k*CW:g}px);opacity:1"),(end+.05,f"transform:translateX({k*CW:g}px);opacity:0"),(T,"transform:translateX(0);opacity:0")])
            x = LX + 2*CW
            out += f'<rect class="c{i} cov" x="{x:g}" y="{y-15}" width="{k*CW+2:g}" height="21" fill="#0a1222" transform="scale(0 1)"/><rect class="u{i}" x="{x:g}" y="{y-14}" width="9" height="18" fill="#dce9ff" opacity="0"/>'
        body.append(f'<g class="l{i}">{out}</g>')
    y0 = TY + 60
    new_txt = ", 1 new bulb" if fresh else ""
    if new_year:
        line(1, y0,     "$ kubectl get bulbs", "#e8f0ff", .1, (.7, 2.2, 2.6))
        line(2, y0+31,  f"✗ {old_n-1}/{old_n} lit, 1 flickering", RED, 2.7)
        line(3, y0+62,  f'$ git commit -m "fix: bulb {sick+1}"', "#e8f0ff", 4.2, (4.6, 7.0, 7.4))
        line(4, y0+93,  f"✓ {n}/{n} lit{new_txt}", "#5fe0a0", 7.6)
        line(5, y0+124, f"day {(today - date(2026, 12, 31)).days} of 2027", GOLD, 8.6)
    else:
        line(1, y0,     "$ krknctl run christmas-lights-out", "#e8f0ff", .1, (.7, 3.0, 4.7))
        line(2, y0+31,  f"✗ {old_n}/{old_n} lights down", RED, 4.8)
        line(3, y0+62,  f"✓ {n}/{n} back up{new_txt}", "#5fe0a0", 9.0)
        line(4, y0+93,  "$ git checkout -b 2027", "#e8f0ff", 9.7, (10.1, 11.6, 11.9))
        line(5, y0+124, "Switched to a new branch '2027'", GOLD, 12.0)
    # snow resting on the window, then a drift burying its foot
    body.append(f'<path fill="#f4f9ff" d="M{TX+4} {TY+3}Q{TX+10} {TY-9} {TX+52} {TY-8}T{TX+130} {TY-5}T{TX+214} {TY-10}T{TX+300} {TY-5}T{TX+372} {TY-9}Q{TX+TW-6} {TY-8} {TX+TW-3} {TY+4}Q{TX+TW-30} {TY+1} {TX+300} {TY+2}T{TX+130} {TY+2}T{TX+4} {TY+3}z"/>')
    body.append('<path fill="#eaf3ff" d="M0 384Q90 366 210 379T470 378T700 372T840 380V440H0z"/><path fill="#fff" d="M0 410Q180 392 380 408T840 400V440H0z"/>')

    # ---------- name and clock
    if not new_year: show("ny", 12.0)
    if not new_year: kf("ck", [(0,"opacity:1"),(11.95,"opacity:1"),(12.05,"opacity:0"),(21.4,"opacity:0"),(21.9,"opacity:1"),(T,"opacity:1")])
    body.append(f'''<g><text x="{TX}" y="78" font-size="50" font-weight="700" fill="#fff" textLength="300" lengthAdjust="spacingAndGlyphs">Ayush Kumar</text><text x="{TX+2}" y="112" font-size="21" fill="#bcd0f2">Developer and AI engineer</text></g>
    <g text-anchor="middle"><g class="ck" opacity="0"><text x="495" y="86" font-size="38" font-weight="700" fill="#bcd0f2">23:59</text><text x="495" y="110" font-size="15" fill="#8ea3c9">31 Dec 2026</text></g>
    <g class="ny"><text x="495" y="90" font-size="50" font-weight="700" fill="#ffd76a">2027</text><text x="495" y="114" font-size="15.5" fill="#ffe9ae">happy new year</text></g></g>''')

    css += ["text{font-family:ui-monospace,'JetBrains Mono',SFMono-Regular,Consolas,Menlo,monospace}",
            ".cov{transform-box:fill-box;transform-origin:100% 50%}",
            f"@keyframes sn{{to{{transform:translateY({H}px)}}}}.sn{{animation:sn linear infinite}}",
            "@keyframes sw{to{transform:translateX(16px)}}.sw{animation:sw ease-in-out infinite alternate}",
            "@keyframes tw{50%{opacity:.25}}.tw{animation:tw 2.8s ease-in-out infinite}",
            "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"]
    title = "A Christmas tree drawn as a git graph: a flickering bulb gets fixed and a new one is added for 2027" if new_year else "Lights out: a Christmas tree drawn as a git graph loses its lights, Santa brings a new bulb, and it checks out 2027"
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{title}"><title>{title}</title><style>{"".join(css)}</style>
    <defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#0a1230"/><stop offset=".8" stop-color="#27457a"/></linearGradient><radialGradient id="glow"><stop stop-color="#ffe28a" stop-opacity=".75"/><stop offset="1" stop-color="#ffe28a" stop-opacity="0"/></radialGradient><clipPath id="card"><rect width="{W}" height="{H}" rx="14"/></clipPath></defs>
    <g clip-path="url(#card)">{chr(10).join(body)}</g></svg>'''
    xml.dom.minidom.parseString(svg.encode())      # fails loudly if the SVG is malformed
    assert "<script" not in svg and svg.count("http") == 1   # GitHub blocks scripts and external files
    return svg

if __name__ == "__main__":
    if sys.argv[1] == "check":
        for k in range(40):             # 28 Dec to early February; build() asserts that each one is valid
            d = date(2026, 12, 28) + timedelta(k); svg = build(d); bulbs = 13 + min(k + 1, 12)
            assert f"{bulbs}/{bulbs}" in svg, d
            assert ('class="sl"' in svg) == (d.year == 2026), d                 # Santa only before New Year
            assert ('class="f0"' in svg) == (d <= date(2027, 1, 3)), d          # fireworks stop after 3 Jan
        print("40 days ok")
    else:
        out = build(date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else date.today())
        open(sys.argv[1], "w", encoding="utf-8", newline="\n").write(out)
