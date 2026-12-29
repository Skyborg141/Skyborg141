"""Draws every graphic on the profile README. Standard library only.

  python scripts/build_dashboard.py            redraw using data/contributions.json
  python scripts/build_dashboard.py --fetch    refresh that file from GitHub first (needs GITHUB_TOKEN)
  python scripts/build_dashboard.py --streak   redraw the owl streak card only

Edit the content blocks below (IMPACT, PROJECTS, RESEARCH, TIMELINE, QUOTE, LINKS) and rerun.
"""
import base64, datetime as dt, json, math, os, random, sys, urllib.request
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
DATA = ROOT / "data" / "contributions.json"
USER = "Skyborg141"

# ---------------------------------------------------------------- content
NAME = "Shouvik Banerjee Argha"
ROLE = "AI/ML and full-stack developer"
FOCUS = ["GANs in PyTorch, a private RAG chatbot", "and end-to-end web apps"]
DEGREE = "Computer Science graduate, BRAC University"

IMPACT = [
    ("77", "test cases written", "across 8 app modules"),
    ("32", "API requests tested", "in Postman, with JWT"),
    ("10", "projects built", "web, AI, games, finance"),
    ("7", "live demos", "open in your browser"),
]
PROJECTS = [  # slug, title, two lines, tech, call to action
    ("quattro-ai", "Quattro AI", ["Private AI chatbot that runs locally:", "documents, vision, code and images"], "FastAPI · Ollama · ChromaDB", "View code"),
    ("jatrify", "Jatrify", ["Ride-hailing for Dhaka with live GPS", "tracking, chat, calls and SOS"], "React · Express · MongoDB", "Live demo"),
    ("nouka", "Nouka: Boat Simulator", ["Steer an engine boat down an endless", "Bengal river, through five weathers"], "Three.js · GLSL · Vite", "Play it"),
    ("securenestbd", "SecureNestBD", ["Security-products store with cart,", "demo payments and an admin panel"], "PHP · MySQL · Bootstrap", "Live demo"),
    ("stochastoshi", "Stochastoshi", ["Crypto price simulator with six models,", "backtested against real prices"], "JavaScript · Canvas · Web Workers", "Live demo"),
    ("varisight", "Varisight", ["Benchmark a stock portfolio against", "the market, with full risk metrics"], "Python · pandas · Plotly", "Live demo"),
    ("wave-equation", "Wave Equation Simulator", ["A vibrating drum skin in 3D, solved", "with maths and tested for accuracy"], "Python · NumPy · Plotly", "Live demo"),
]
RESEARCH_TAG = "Ongoing · Preparing conference paper"  # set to "" once published
RESEARCH = [  # same shape as PROJECTS
    ("attn-gan", "Attn-GAN", ["Attention-guided GAN that clears noise", "from low-dose brain CT scans"], "PyTorch · Self-attention · PatchGAN", "View code"),
    ("bangla-sentiment", "Sentiment Classification", ["Sorting 14,678 Bangla restaurant reviews", "into positive, negative and neutral"], "PyTorch · TensorFlow · NLP", "View code"),
]
TIMELINE = [
    ("Jul 2020", "Started the BSc", ["Computer Science,", "BRAC University"]),
    ("Nov 2025", "Graduated", ["Thesis: Attn-GAN for", "clearer brain CT scans"]),
    ("Feb \u2013 May 2026", "SQA Engineering Intern", ["B-Trac Solutions:", "77 test cases, API suite"]),
    ("Dec 2026", "Launch month", ["Jatrify, Varisight", "and more went live"]),
    ("Now", "Going deeper on AI", ["LLMs, RAG and", "transformers"]),
]
QUOTE = ["Test it like it will break.", "Build it like someone is riding home on it."]
LINKS = [("linkedin", "LinkedIn"), ("website", "Website"), ("scholar", "Scholar"), ("email", "Email")]

# ---------------------------------------------------------------- theme
NAVY, DEEP, CARD, LINE = "#0B1D42", "#081430", "#10264F", "#24477F"
BLUE, SKY, ICE, WHITE, MUTED, MOON = "#3B82F6", "#60A5FA", "#BFDBFE", "#F1F6FF", "#A9BFE2", "#FFD98A"


def font(weight):
    raw = (ROOT / "scripts" / "fonts" / f"Poppins-{weight}.woff2").read_bytes()
    return base64.b64encode(raw).decode()


FONT = "".join(
    f"@font-face{{font-family:P;font-weight:{n};src:url(data:font/woff2;base64,{font(w)}) format('woff2')}}"
    for n, w in ((400, "Regular"), (700, "Bold")))
STILL = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"


def svg(name, w, h, body, label, css="", bg=True, r=18):
    back = (f'<rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="{r}" fill="url(#bg)" stroke="{LINE}" stroke-width="1.5"/>' if bg else "")
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(label, quote=True)}">'
        f'<style>{FONT}text{{font-family:P,"Segoe UI",Helvetica,Arial,sans-serif}}{css}{STILL}</style>'
        f'<defs><linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{CARD}"/><stop offset="1" stop-color="{NAVY}"/></linearGradient>'
        f'<clipPath id="card"><rect width="{w}" height="{h}" rx="{r}"/></clipPath></defs>'
        f'{back}{body}</svg>\n', encoding="utf-8")


def t(x, y, s, size=16, fill=WHITE, bold=False, anchor="start", extra=""):
    return f'<text x="{x:g}" y="{y:g}" font-size="{size}" fill="{fill}" font-weight="{700 if bold else 400}" text-anchor="{anchor}" {extra}>{escape(str(s))}</text>'


def arrow(x, y, c=SKY):
    return f'<path d="M{x} {y+9}l9-9m-7 0h7v7" fill="none" stroke="{c}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'


def stars(w, h, n, seed, clear=(0, 0, 0, 0)):
    """Scattered stars, leaving the clear box (x0, y0, x1, y1) empty for text."""
    rnd = random.Random(seed)
    out = ""
    for _ in range(n):
        x, y, r, o = rnd.uniform(12, w - 12), rnd.uniform(12, h), rnd.choice((.8, 1.1, 1.6)), rnd.uniform(.35, .9)
        if not (clear[0] < x < clear[2] and clear[1] < y < clear[3]):
            out += f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="{ICE}" opacity="{o:.2f}"/>'
    return out


CYAN, PINK, VIOLET = "#22D3EE", "#F472D0", "#8B7BFF"


def windows(rnd, x, y, w, h, lit, cw=3, ch=4, gx=8, gy=10):
    """Lit windows on a facade, as one path per colour to keep the file small."""
    out = {}
    cols, rows = int((w - 8) // gx), int((h - 10) // gy)
    x0 = x + (w - (cols * gx - (gx - cw))) / 2
    for r in range(rows):
        for c in range(cols):
            if rnd.random() < lit:
                col = rnd.choices((SKY, CYAN, ICE, MOON, PINK), (5, 4, 3, 2, 1))[0]
                out[col] = out.get(col, "") + f"M{x0+c*gx:.0f} {y+9+r*gy:.0f}h{cw}v{ch}h-{cw}z"
    return "".join(f'<path d="{d}" fill="{c}"/>' for c, d in out.items())


def row(rnd, w, ground, top, widths, fill, edge, lit, op):
    """One layer of the skyline. top(x) gives the allowed (highest, lowest) roof height."""
    x, b = -6, ""
    while x < w:
        bw = rnd.randint(*widths)
        y = rnd.randint(*top(x + bw / 2))
        roof = rnd.choice(("flat", "flat", "step", "slant", "mast"))
        d = {"step": f"M{x} {ground}V{y+12}h{bw*.25:.0f}V{y}h{bw*.5:.0f}v12H{x+bw}V{ground}Z",
             "slant": f"M{x} {ground}V{y+13}L{x+bw} {y}V{ground}Z"}.get(roof, f"M{x} {ground}V{y}H{x+bw}V{ground}Z")
        b += f'<path d="{d}" fill="{fill}" stroke="{edge}" stroke-width="1"/>'
        if roof == "mast":
            b += f'<path d="M{x+bw/2:.0f} {y}v-18" stroke="{edge}" stroke-width="1.6"/><circle class="blink" cx="{x+bw/2:.0f}" cy="{y-19}" r="1.8" fill="{PINK}" style="animation-delay:-{rnd.random()*3:.1f}s"/>'
        b += windows(rnd, x, y + 12, bw, ground - y - 12, lit)
        x += bw + rnd.randint(-2, 5)
    return f'<g opacity="{op}">{b}</g>'


def sign(x, y, w, h, colour, label="", size=13, flick=False):
    """Neon sign: glow, tube outline, then upright letters stacked down it."""
    b = f'<rect x="{x-5}" y="{y-5}" width="{w+10}" height="{h+10}" rx="8" fill="{colour}" opacity=".18"/><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="#070F26" stroke="{colour}" stroke-width="2"/>'
    step = h / (len(label) + .35) if label else 0
    for i, ch in enumerate(label):
        b += t(x + w / 2, y + step * (i + .92), ch, size, colour, True, "middle")
    return f'<g{" class=flick" if flick else ""}>{b}</g>'.replace("class=flick", 'class="flick"')


def car(y, dur, delay, colour, w, left):
    k = -1 if left else 1
    return (f'<g style="animation:{"cl" if left else "cr"} {dur}s linear -{delay}s infinite"><g transform="translate(0 {y}) scale({k} 1)">'
            f'<path d="M-46 0H-9" stroke="{colour}" stroke-width="2" opacity=".45" stroke-linecap="round"/><path d="M-9 2q2-6 9-6t10 5l1 2q-10 3-20-1Z" fill="{ICE}"/><circle cx="11" cy="1" r="2" fill="#fff"/><circle cx="-9" cy="1" r="1.8" fill="{colour}"/></g></g>')


def hero(name, w, h, narrow):
    rnd = random.Random(21)
    ground = h - 34
    css = (f"@keyframes cr{{from{{transform:translateX(-60px)}}to{{transform:translateX({w+60}px)}}}}@keyframes cl{{from{{transform:translateX({w+60}px)}}to{{transform:translateX(-60px)}}}}"
           "@keyframes blink{0%,55%{opacity:1}65%,90%{opacity:.15}}.blink{animation:blink 3s infinite}"
           "@keyframes flick{0%,91%,95%,100%{opacity:1}93%,97%{opacity:.35}}.flick{animation:flick 7s infinite}"
           "@keyframes rain{to{transform:translate(-14px,70px)}}.rain{animation:rain .9s linear infinite}")
    if narrow:
        far = lambda x: (212, 246)
        mid = lambda x: (232, 272)
        mx, my, r = 340, 60, 32
    else:
        ramp = lambda x: max(0, min(1, (x - 590) / 90))
        far = lambda x: (int(196 - 130 * ramp(x)), int(226 - 90 * ramp(x)))
        mid = lambda x: (int(218 - 100 * ramp(x)), int(250 - 70 * ramp(x)))
        mx, my, r = 700, 92, 62
    b = '<g clip-path="url(#card)">' + f'<rect width="{w}" height="{h}" fill="url(#sky)"/>'
    b += stars(w, ground - 150, 40, 7, (0, 26, 345, 200) if narrow else (30, 44, 610, 190))
    # banded moon behind the towers
    b += f'<circle cx="{mx}" cy="{my}" r="{r*1.45:g}" fill="{SKY}" opacity=".10"/><clipPath id="bands">' + "".join(
        f'<rect x="{mx-r}" y="{my-r+a*2*r:.1f}" width="{2*r}" height="{c*2*r:.1f}"/>' for a, c in ((0, .5), (.54, .1), (.69, .08), (.82, .06), (.93, .07))) + \
        f'</clipPath><circle cx="{mx}" cy="{my}" r="{r}" fill="url(#moon)" clip-path="url(#bands)"/>'
    b += row(rnd, w, ground, far, (24, 44), "#15357A", "#1F4A9F", .16, .8)
    b += f'<rect y="{ground-120}" width="{w}" height="120" fill="url(#haze)"/>'
    b += car(222 if narrow else 206, 17, 13, PINK, w, False)
    b += row(rnd, w, ground, mid, (32, 58), "#0C2154", "#2A5DBE", .3, 1)
    # hand-placed towers with signs
    if narrow:
        towers = ((-8, 58, 236), (150, 50, 242), (322, 86, 214))
        signs = [sign(14, 252, 20, 46, CYAN, "ML", 14), sign(338, 230, 24, 62, PINK, "AI", 17, True), sign(166, 262, 18, 34, VIOLET, "JS", 11)]
    else:
        towers = ((-8, 74, 222), (196, 62, 232), (418, 70, 226), (612, 62, 128), (744, 104, 74))
        signs = [sign(18, 236, 22, 44, CYAN, "ML", 14), sign(440, 240, 20, 40, VIOLET, "JS", 12), sign(626, 148, 24, 84, CYAN, "CODE", 15), sign(764, 98, 32, 78, PINK, "AI", 24, True), sign(212, 248, 28, 30, MOON)]
        signs.append(f'<path d="M222 256l-5 7 5 7M230 256l5 7-5 7" fill="none" stroke="{MOON}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>')
    for x, tw, y in towers:
        b += f'<path d="M{x} {ground}V{y}H{x+tw}V{ground}Z" fill="#081638" stroke="{SKY}" stroke-width="1.3"/><path d="M{x} {y}H{x+tw}" stroke="{CYAN}" stroke-width="2.4"/>'
        b += windows(rnd, x, y + 4, tw, ground - y - 4, .34)
        b += f'<path d="M{x+tw*.7:.0f} {y}v-22m-5 7h10" stroke="{SKY}" stroke-width="1.6"/><circle class="blink" cx="{x+tw*.7:.0f}" cy="{y-23}" r="2.2" fill="{PINK}"/>'
    b += "".join(signs)
    b += car(204 if narrow else 188, 15, 3, CYAN, w, True)
    # wet street with neon reflections
    b += f'<rect y="{ground}" width="{w}" height="{h-ground}" fill="url(#road)"/><path d="M0 {ground}H{w}" stroke="{CYAN}" stroke-width="2"/>'
    glow = ((24, CYAN), (178, VIOLET), (350, PINK)) if narrow else ((29, CYAN), (226, MOON), (450, VIOLET), (638, CYAN), (780, PINK))
    for x, c in glow:
        b += "".join(f'<rect x="{x-ww/2:g}" y="{ground+yy}" width="{ww}" height="3" rx="1.5" fill="{c}" opacity="{o}"/>' for yy, ww, o in ((6, 30, .75), (13, 46, .5), (20, 34, .35), (27, 54, .2)))
    drops = "".join(f"M{rnd.randint(0, w+20)} {rnd.randint(-70, h)}l-3 14" for _ in range(40 if narrow else 80))
    b += f'<path class="rain" d="{drops}" stroke="{ICE}" stroke-width="1" opacity=".16"/></g>'
    if narrow:
        b += t(26, 58, "Shouvik", 34, bold=True) + t(26, 98, "Banerjee Argha", 34, bold=True)
        b += t(26, 130, ROLE, 18, ICE) + t(26, 154, FOCUS[0], 14, MUTED) + t(26, 173, FOCUS[1], 14, MUTED)
        b += t(26, 198, "CS graduate, BRAC University", 14, ICE)
    else:
        b += t(44, 82, NAME, 44, bold=True) + t(44, 121, ROLE, 24, ICE) + t(44, 151, " ".join(FOCUS), 16, MUTED) + t(44, 177, DEGREE, 16, MUTED)
    grad = lambda i, *st: f'<linearGradient id="{i}" x1="0" y1="0" x2="0" y2="1">' + "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in st) + "</linearGradient>"
    b = "<defs>" + grad("sky", (0, "#050B20", 1), (.6, "#0F2A66", 1), (1, "#2456B8", 1)) + grad("moon", (0, "#E8F2FF", 1), (1, SKY, 1)) + \
        grad("haze", (0, BLUE, 0), (1, BLUE, .45)) + grad("road", (0, "#0B1E4B", 1), (1, "#050B20", 1)) + "</defs>" + b
    svg(name, w, h, b, f"{NAME}. {ROLE}. {' '.join(FOCUS)}. {DEGREE}.", css, bg=False)


def impact(name, w, cols):
    gap, th = 12, 132
    tw = (w - gap * (cols - 1)) / cols
    rows = math.ceil(len(IMPACT) / cols)
    b = ""
    for i, (n, what, detail) in enumerate(IMPACT):
        x, y = (i % cols) * (tw + gap), (i // cols) * (th + gap)
        b += f'<rect x="{x+.75:g}" y="{y+.75:g}" width="{tw-1.5:g}" height="{th-1.5}" rx="16" fill="url(#bg)" stroke="{LINE}" stroke-width="1.5"/>'
        b += t(x + 18, y + 58, n, 46, SKY, True) + t(x + 18, y + 88, what, 15.5, WHITE, True) + t(x + 18, y + 110, detail, 13.5, MUTED)
    svg(name, w, rows * th + (rows - 1) * gap, b, "; ".join(f"{a} {c} {d}" for a, c, d in IMPACT), bg=False)


# ---------------------------------------------------------------- owl streak
def fetch():
    token = os.environ["GITHUB_TOKEN"]

    def gql(q):
        req = urllib.request.Request("https://api.github.com/graphql", json.dumps({"query": q}).encode(),
                                     {"Authorization": f"bearer {token}", "User-Agent": USER})
        with urllib.request.urlopen(req, timeout=30) as r:
            out = json.load(r)
        if out.get("errors"):
            raise SystemExit(out["errors"])
        return out["data"]["user"]

    today = dt.datetime.now(dt.timezone.utc).date()
    first = int(gql(f'{{user(login:"{USER}"){{createdAt}}}}')["createdAt"][:4])
    days = {}
    for y in range(first, today.year + 1):
        cal = gql(f'{{user(login:"{USER}"){{contributionsCollection(from:"{y}-01-01T00:00:00Z",to:"{y}-12-31T23:59:59Z")'
                  '{contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}')
        for wk in cal["contributionsCollection"]["contributionCalendar"]["weeks"]:
            for d in wk["contributionDays"]:
                if d["contributionCount"] and d["date"] <= today.isoformat():
                    days[d["date"]] = d["contributionCount"]
    DATA.parent.mkdir(exist_ok=True)
    DATA.write_text(json.dumps({"asOf": today.isoformat(), "days": dict(sorted(days.items()))}, indent=0) + "\n")


def streaks():
    raw = json.loads(DATA.read_text())
    today = dt.date.fromisoformat(raw["asOf"])
    days = {dt.date.fromisoformat(k): v for k, v in raw["days"].items()}
    one = dt.timedelta(1)
    longest = run = 0
    prev = None
    for d in sorted(days):
        run = run + 1 if prev and d - prev == one else 1
        longest, prev = max(longest, run), d
    d = today if today in days else today - one
    cur = 0
    while d in days:
        cur, d = cur + 1, d - one
    year = sum(v for k, v in days.items() if today - dt.timedelta(365) <= k <= today)
    recent = [(today - dt.timedelta(i), days.get(today - dt.timedelta(i), 0)) for i in range(13, -1, -1)]
    weeks = [sum(days.get(today - dt.timedelta(7 * i + j), 0) for j in range(7)) for i in range(51, -1, -1)]
    mood = "awake" if today in days else ("drowsy" if cur else "asleep")
    return dict(today=today, cur=cur, longest=longest, year=year, recent=recent, weeks=weeks, mood=mood)


def owl(x, y, s, mood):
    lid = {"awake": 0, "drowsy": 24, "asleep": 48}[mood]
    b = f'<g transform="translate({x} {y}) scale({s})">'
    b += f'<path d="M-112 100Q-40 90 20 98T118 88" fill="none" stroke="#3A2A2E" stroke-width="13" stroke-linecap="round"/>'
    b += f'<path d="M84 90q12-20 30-20q-4 20-30 20ZM-92 98q-18-12-20-28q20 4 20 28Z" fill="{BLUE}"/>'
    b += f'<path d="M-24 84L-32 132Q-14 142 0 134Q14 142 32 132L24 84Z" fill="#17408F"/><path d="M-10 96v36M10 96v36" stroke="#0E2C66" stroke-width="3"/>'
    b += f'<path d="M-62 -72Q-66 -104 -58 -116Q-34 -104 -20 -92H20Q34 -104 58 -116Q66 -104 62 -72Q74 -30 66 30Q56 96 0 98Q-56 96 -66 30Q-74 -30 -62 -72Z" fill="#2563EB"/>'
    b += '<path d="M0 -8Q46 -6 44 36Q38 88 0 90Q-38 88 -44 36Q-46 -6 0 -8Z" fill="#BFDBFE"/>'
    for r, yy in enumerate((22, 40, 58)):
        k = 3 - (r % 2)
        for i in range(k):
            b += f'<path d="M{(i-(k-1)/2)*22-8:g} {yy}q8 12 16 0" fill="none" stroke="{BLUE}" stroke-width="3.4" stroke-linecap="round"/>'
    b += '<path d="M-64 -18Q-92 30 -56 78Q-40 40 -48 0ZM64 -18Q92 30 56 78Q40 40 48 0Z" fill="#1D4ED8"/>'
    b += '<path d="M-68 26q10 12 18 4M-66 44q8 10 16 4M68 26q-10 12-18 4M66 44q-8 10-16 4" fill="none" stroke="#60A5FA" stroke-width="2.6" stroke-linecap="round"/>'
    b += '<path d="M0 -84Q26 -96 48 -80Q68 -56 52 -28Q32 -6 0 -18Q-32 -6 -52 -28Q-68 -56 -48 -80Q-26 -96 0 -84Z" fill="#93C5FD"/>'
    for sx, cid in ((-28, "el"), (28, "er")):
        b += f'<clipPath id="{cid}"><circle cx="{sx}" cy="-50" r="23"/></clipPath><circle cx="{sx}" cy="-50" r="23" fill="{MOON}"/><circle cx="{sx}" cy="-50" r="13" fill="#071230"/><circle cx="{sx+5}" cy="-56" r="4.6" fill="#fff"/>'
        b += f'<g clip-path="url(#{cid})"><rect x="{sx-25}" y="-122" width="50" height="48" fill="#3B82F6" transform="translate(0 {lid})"/>'
        if mood == "awake":
            b += f'<rect class="lid" x="{sx-25}" y="-122" width="50" height="48" fill="#3B82F6"/>'
        b += f'</g><circle cx="{sx}" cy="-50" r="23" fill="none" stroke="#1D4ED8" stroke-width="3.5"/>'
    b += '<path d="M-9 -36Q0 -44 9 -36L0 -17Z" fill="#F59E0B"/>'
    b += "".join(f'<path d="M{a} 88v11" stroke="#F59E0B" stroke-width="7" stroke-linecap="round"/>' for a in (-30, -20, -10, 10, 20, 30))
    if mood == "asleep":
        b += t(64, -104, "z", 26, ICE, True) + t(84, -126, "z", 20, ICE, True)
    return b + "</g>"


def moon(x, y, r, n):
    if n:
        return f'<circle cx="{x:g}" cy="{y:g}" r="{r+5}" fill="{MOON}" opacity=".16"/><circle cx="{x:g}" cy="{y:g}" r="{r}" fill="{MOON}"/>'
    return f'<circle cx="{x:g}" cy="{y:g}" r="{r-.75}" fill="{NAVY}" stroke="#4A6CA8" stroke-width="1.5"/>'


def plural(n):
    return f"{n} day" + ("" if n == 1 else "s")


def streak(name, w, narrow):
    s = streaks()
    note = {"awake": "Wide awake: new code today", "drowsy": "Waiting for today's commit", "asleep": "Napping until the next commit"}[s["mood"]]
    css = "@keyframes lid{0%,94%,100%{transform:translateY(0)}97%{transform:translateY(48px)}}.lid{animation:lid 6s infinite}"
    h = 636 if narrow else 372
    b = '<g clip-path="url(#card)">' + (stars(w, 190, 26, 3) if narrow else stars(270, 330, 34, 3)) + "</g>"
    if narrow:
        b += owl(200, 128, .84, s["mood"]) + t(200, 262, note, 15, ICE, anchor="middle")
        x0, x1, ys, ym, yb = 24, w - 24, 312, 402, 598
    else:
        b += owl(142, 172, 1.0, s["mood"]) + t(142, 340, note, 15, ICE, anchor="middle")
        x0, x1, ys, ym, yb = 296, w - 34, 66, 156, 332
    span = x1 - x0
    stats = [(plural(s["cur"]), "current streak"), (plural(s["longest"]), "longest streak"), (f'{s["year"]:,}', "past 12 months")]
    for i, (big, small) in enumerate(stats):
        x = x0 + i * span / 3
        b += t(x, ys, big, 24 if narrow else 32, WHITE, True) + t(x, ys + 24, small, 13.5 if narrow else 15, MUTED)
    b += t(x0, ym - 18, "Last 14 days: a lit moon is a day with contributions", 12.5 if narrow else 14, MUTED)
    step = span / 14
    for i, (d, n) in enumerate(s["recent"]):
        cx = x0 + step * (i + .5)
        b += moon(cx, ym + 10, 8.5 if narrow else 11, n) + t(cx, ym + 41, "MTWTFSS"[d.weekday()], 12.5, WHITE if i == 13 else MUTED, i == 13, "middle")
    # weekly bars: one series, one hue, peak labelled
    bh, top = 62, max(max(s["weeks"]), 1)
    b += t(x0, yb - bh - 34, "Contributions per week", 12.5 if narrow else 14, MUTED)
    bw = span / 52
    for i, v in enumerate(s["weeks"]):
        x = x0 + i * bw
        if v:
            hh = max(3, bh * v / top)
            b += f'<path d="M{x+1:.1f} {yb}v{-hh+2:.1f}q0-2 2-2h{bw-6:.1f}q2 0 2 2V{yb}Z" fill="{SKY}"/>'
    pk = len(s["weeks"]) - 1 - s["weeks"][::-1].index(max(s["weeks"]))
    if max(s["weeks"]):
        px = min(x0 + pk * bw + bw / 2, x1 - 12)
        b += t(px, yb - bh - 6, top, 13, WHITE, True, "middle")
    b += f'<path d="M{x0} {yb+.5}H{x1}" stroke="#4A6CA8"/>'
    start = s["today"] - dt.timedelta(364)
    b += t(x0, yb + 20, f"{start:%b %Y}", 12.5, MUTED) + t(x1, yb + 20, f'{s["today"].day} {s["today"]:%b %Y}', 12.5, MUTED, anchor="end")
    svg(name, w, h, b, f'Owl streak tracker. Current streak {plural(s["cur"])}, longest {plural(s["longest"])}, {s["year"]} contributions in the past 12 months.', css)


# ---------------------------------------------------------------- projects
ICONS = {
    "quattro-ai": '<rect x="4" y="8" width="40" height="28" rx="8"/><path d="M14 36v8l9-8M16 22h.1M24 22h.1M32 22h.1"/>',
    "attn-gan": '<path d="M24 6C13 6 6 14 6 25s8 17 18 17 18-6 18-17S35 6 24 6ZM24 6v36M24 15q-8-3-10 4 4 1 4 6-6 1-6 6M24 15q8-3 10 4-4 1-4 6 6 1 6 6"/>',
    "bangla-sentiment": '<path d="M5 7h38v28H23l-9 8v-8H5ZM17 17h.1M31 17h.1M16 24q8 7 16 0"/>',
    "jatrify": '<path d="M24 44S8 29 8 18a16 16 0 0 1 32 0c0 11-16 26-16 26Z"/><circle cx="24" cy="18" r="6"/>',
    "nouka": '<path d="M3 24q9 8 21 8t21-8q-5 17-21 17T3 24ZM14 29q1-13 10-13t10 13M4 46q5-4 10 0t10 0 10 0 10 0"/>',
    "securenestbd": '<path d="M24 4 41 10V23q0 14-17 21Q7 37 7 23V10ZM16 24l6 6 11-12"/>',
    "wave-equation": '<ellipse cx="24" cy="15" rx="20" ry="9"/><path d="M4 15v18q0 9 20 9t20-9V15M10 15q3.5-6 7 0t7 0 7 0 7 0"/>',
    "stochastoshi": '<path d="M4 26l8-6 6 8 7-14 6 9 13-17M18 28l8 4 7-3 11 7M18 28l7 11 8-1 11 7"/>',
    "varisight": '<path d="M5 43h38M11 43V28M21 43V17M31 43V23M41 43V7"/>',
}


def project(slug, title, lines, tech, cta, tag=""):
    b = f'<g transform="translate(24 24)" fill="none" stroke="{SKY}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round">{ICONS[slug]}</g>'
    b += t(88, 45 if tag else 56, title, 22, WHITE, True)
    if tag:
        b += f'<rect x="88" y="55" width="{len(tag)*6.6+36:.0f}" height="23" rx="11.5" fill="{CYAN}" fill-opacity=".12" stroke="{CYAN}" stroke-width="1.2"/><circle cx="101" cy="66.5" r="3.5" fill="{CYAN}"/>' + t(111, 71, tag, 12.5, CYAN)
    b += t(24, 108, lines[0], 16, ICE) + t(24, 131, lines[1], 16, ICE)
    b += t(24, 168, tech, 13.5, MUTED) + t(358, 168, cta, 13.5, SKY, True, "end") + arrow(365, 158)
    svg(f"project-{slug}", 400, 190, b, f"{title}. {tag + '. ' if tag else ''}{' '.join(lines)}. {tech}. {cta}.")


# ---------------------------------------------------------------- timeline
STOPS = (CYAN, VIOLET, PINK, MOON)
HOVER = ("@keyframes bob{50%{transform:translateY(-4px)}}.bob{animation:bob 3.6s ease-in-out infinite}"
         "@keyframes flow{to{stroke-dashoffset:-60}}.flow{animation:flow 2.4s linear infinite}"
         "@keyframes jet{50%{opacity:.35}}.jet{animation:jet .7s ease-in-out infinite}")


def hovercar(x, y, s=1.0):
    return (f'<g transform="translate({x:g} {y:g}) scale({s})"><ellipse cx="0" cy="20" rx="44" ry="6" fill="{CYAN}" opacity=".35"/><g class="bob">'
            f'<path class="jet" d="M-50 -4H-84M-50 3H-72" stroke="{PINK}" stroke-width="4" stroke-linecap="round"/>'
            f'<path d="M-24 -11Q-14 -29 4 -29Q22 -28 32 -10Z" fill="{CYAN}" opacity=".9"/><path d="M4 -29V-10" stroke="#070F26" stroke-width="3"/>'
            f'<path d="M-50 -9L-26 -13H30Q50 -9 56 2Q54 9 44 10H-42Q-52 6 -50 -9Z" fill="#E8F2FF"/><path d="M-48 1H54" stroke="{BLUE}" stroke-width="4"/>'
            f'<path d="M-34 13h18M14 13h18" stroke="{CYAN}" stroke-width="5" stroke-linecap="round"/><circle cx="51" cy="-2" r="3.4" fill="{MOON}"/><path d="M-50 -9l-6-9h12l8 6Z" fill="{PINK}"/></g></g>')


def highway(d, width):
    """Glow, neon edges, dark deck, moving lane markings."""
    line = lambda c, w, o=1, x="": f'<path {x} d="{d}" fill="none" stroke="{c}" stroke-width="{w}" opacity="{o}"/>'
    return ('<g clip-path="url(#card)">' + line(CYAN, width + 20, .10) + line(CYAN, width + 10, .18) + line(CYAN, width + 1) + line("#070F26", width - 4)
            + line(BLUE, width - 12, .35) + line("#0A1738", width - 15) + line(ICE, 2.4, .9, 'class="flow" stroke-dasharray="18 42" stroke-linecap="round"') + "</g>")


def stop(x, y, c):
    return f'<circle cx="{x}" cy="{y}" r="17" fill="{c}" opacity=".22"/><circle cx="{x}" cy="{y}" r="10" fill="#070F26" stroke="{c}" stroke-width="3.5"/><circle cx="{x}" cy="{y}" r="3.6" fill="{c}"/>'


def timeline_wide():
    w, h, n = 840, 372, len(TIMELINE)
    xs = [92 + i * 164 for i in range(n)]
    mid, a = 186, 26
    ys = [mid + (a if i % 2 else -a) for i in range(n)]
    d = f"M-20 {mid+a}C10 {mid+a} 50 {ys[0]} {xs[0]} {ys[0]}"
    for i in range(1, n):
        m = (xs[i - 1] + xs[i]) / 2
        d += f"C{m} {ys[i-1]} {m} {ys[i]} {xs[i]} {ys[i]}"
    d += f"C{xs[-1]+40} {ys[-1]} {w} {mid} {w+20} {mid}"
    b = highway(d, 34)
    for i, (when, what, lines) in enumerate(TIMELINE):
        x, y, up = xs[i], ys[i], i % 2 == 0
        if i < n - 1:
            b += stop(x, y, STOPS[i % 4])
        y0 = 48 if up else 270
        b += f'<path d="M{x} {y0+72 if up else y+26}V{y-26 if up else y0-20}" stroke="{STOPS[i % 4]}" stroke-width="1.8" stroke-dasharray="2 5" stroke-linecap="round"/>' if i < n - 1 else ""
        ax = w - 20 if i == n - 1 else x
        an = "end" if i == n - 1 else "middle"
        b += t(ax, y0, when, 14, CYAN, True, an) + t(ax, y0 + 23, what, 15, WHITE, True, an)
        b += t(ax, y0 + 44, lines[0], 13.5, MUTED, anchor=an) + t(ax, y0 + 62, lines[1], 13.5, MUTED, anchor=an)
    b += hovercar(xs[-1] - 4, ys[-1] - 4, .82)
    svg("timeline", w, h, b, label_tl(), HOVER)


def label_tl():
    return "Journey. " + " ".join(f"{a}: {b}, {' '.join(c)}." for a, b, c in TIMELINE)


def timeline_narrow():
    w, gap, n = 400, 118, len(TIMELINE)
    h = 40 + gap * n
    pts = [(62 + (12 if i % 2 else -12), 62 + i * gap) for i in range(n)]
    d = f"M50 -20C50 10 {pts[0][0]} 20 {pts[0][0]} {pts[0][1]}"
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        d += f"C{x0} {(y0+y1)/2} {x1} {(y0+y1)/2} {x1} {y1}"
    d += f"V{h+20}"
    b = highway(d, 36)
    for i, ((x, y), (when, what, lines)) in enumerate(zip(pts, TIMELINE)):
        if i < n - 1:
            b += stop(x, y, STOPS[i % 4])
        b += t(128, y - 20, when, 15, CYAN, True) + t(128, y + 4, what, 18, WHITE, True)
        b += t(128, y + 27, lines[0], 15, MUTED) + t(128, y + 47, lines[1], 15, MUTED)
    b += hovercar(pts[-1][0] + 8, pts[-1][1] - 2, .58)
    svg("timeline-mobile", w, h, b, label_tl(), HOVER)


# ---------------------------------------------------------------- quote + links
def quote():
    label = " ".join(QUOTE)
    mark = lambda x, y, s: f'<path transform="translate({x} {y}) scale({s})" d="M0 26V14Q0 2 13 0v6Q7 8 7 13h6v13ZM19 26V14Q19 2 32 0v6Q26 8 26 13h6v13Z" fill="{BLUE}"/>'
    svg("quote", 840, 150, mark(44, 48, 1.7) + t(124, 68, QUOTE[0], 26, WHITE, True) + t(124, 106, QUOTE[1], 26, SKY, True), label)
    svg("quote-mobile", 400, 196, mark(26, 26, 1.1) + t(26, 92, QUOTE[0], 23, WHITE, True) + t(26, 126, "Build it like someone", 23, SKY, True) + t(26, 158, "is riding home on it.", 23, SKY, True), label)


GLYPH = {
    "linkedin": '<circle cx="8" cy="7" r="4"/><circle cx="17" cy="9" r="3"/><path d="M1 21q0-8 7-8t7 8M17 14q6 0 6 7"/>',
    "website": '<circle cx="12" cy="12" r="10"/><path d="M2 12h20M12 2q-9 10 0 20M12 2q9 10 0 20"/>',
    "scholar": '<path d="M12 3 1 9l11 6 11-6ZM5 12v6q7 5 14 0v-6M23 9v7"/>',
    "email": '<rect x="1" y="4" width="22" height="16" rx="3"/><path d="m2 6 10 8L22 6"/>',
}


def links():
    for slug, label in LINKS:
        b = f'<g transform="translate(22 14)" fill="none" stroke="{SKY}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{GLYPH[slug]}</g>'
        svg(f"link-{slug}", 192, 52, b + t(58, 32.5, label, 17, WHITE, True) + arrow(160, 21), label, r=14)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    if "--fetch" in sys.argv:
        fetch()
    streak("streak", 840, False)
    streak("streak-mobile", 400, True)
    if "--streak" not in sys.argv:
        hero("hero", 840, 320, False)
        hero("hero-mobile", 400, 360, True)
        impact("impact", 840, 4)
        impact("impact-mobile", 400, 2)
        for p in PROJECTS:
            project(*p)
        for p in RESEARCH:
            project(*p, tag=RESEARCH_TAG)
        timeline_wide()
        timeline_narrow()
        quote()
        links()
