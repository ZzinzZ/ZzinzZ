"""Build the NaN-styled landing-page SVG sections for the GitHub profile README.

Usage:  python tools/build.py      (writes assets/*.svg)

Every SVG is self-contained (fonts + images inlined as base64) because GitHub
renders README images with no external requests and no JavaScript. Motion is
pure CSS keyframes inside each SVG.
"""
import base64
import random
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
SRC = HERE / "src"
OUT = HERE.parent / "assets"
OUT.mkdir(exist_ok=True)

# ---- NaN design tokens (from nan-solutions.tech) -------------------------
INK, INK2, DEVICE, LINE = "#0b0b0d", "#151518", "#1d1d22", "#2a282e"
MUTE, SOFT, PAPER = "#8b8790", "#cdc9cf", "#f2efec"
RED, RED_HOT = "#e1131b", "#f02a31"
W = 1000

FONTS = {
    "bvp4": ("Be Vietnam Pro", 400, "bvp-400.woff2"),
    "bvp7": ("Be Vietnam Pro", 700, "bvp-700.woff2"),
    "bvp9": ("Be Vietnam Pro", 900, "bvp-900.woff2"),
    "jos": ("Josefin Sans", 600, "josefin.woff2"),
    "mono": ("JetBrains Mono", 500, "jbmono.woff2"),
}


def b64(name):
    data = (SRC / name).read_bytes()
    mime = {"png": "image/png", "jpg": "image/jpeg", "woff2": "font/woff2"}[name.rsplit(".", 1)[1]]
    return f"data:{mime};base64,{base64.b64encode(data).decode()}"


def font_css(keys):
    out = []
    for k in keys:
        fam, wt, f = FONTS[k]
        out.append(f"@font-face{{font-family:'{fam}';font-weight:{wt};src:url({b64(f)}) format('woff2')}}")
    return "".join(out)


BASE_CSS = f"""
.lbl{{font-family:'Josefin Sans',sans-serif;font-weight:600;letter-spacing:.28em;text-transform:uppercase}}
.disp{{font-family:'Be Vietnam Pro',sans-serif;font-weight:900;letter-spacing:-.02em}}
.h{{font-family:'Be Vietnam Pro',sans-serif;font-weight:700;letter-spacing:-.01em}}
.body{{font-family:'Be Vietnam Pro',sans-serif;font-weight:400}}
.mono{{font-family:'JetBrains Mono',monospace;font-weight:500}}
.red{{fill:{RED}}} .white{{fill:{PAPER}}} .mute{{fill:{MUTE}}} .soft{{fill:{SOFT}}}
@keyframes up{{from{{opacity:0;transform:translateY(18px)}}to{{opacity:1;transform:none}}}}
@keyframes fade{{from{{opacity:0}}to{{opacity:1}}}}
@keyframes twinkle{{0%,100%{{opacity:.15}}50%{{opacity:1}}}}
@keyframes grow{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}
.up{{opacity:0;animation:up .9s cubic-bezier(.2,.7,.2,1) forwards}}
.fade{{opacity:0;animation:fade 1.2s ease forwards}}
.grow{{transform-box:fill-box;transform-origin:left center;transform:scaleX(0);animation:grow 1s cubic-bezier(.7,0,.2,1) forwards}}
"""


def svg(h, body, fonts, css="", radius=18):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{h}" viewBox="0 0 {W} {h}" fill="none">
<style>{font_css(fonts)}{BASE_CSS}{css}</style>
<defs><clipPath id="frame"><rect width="{W}" height="{h}" rx="{radius}"/></clipPath></defs>
<g clip-path="url(#frame)">
<rect width="{W}" height="{h}" fill="{INK}"/>
{body}
</g>
</svg>"""


def d(s):  # css delay helper
    return f'style="animation-delay:{s:.2f}s"'


def section_label(x, y, text, delay=0.0):
    return (f'<rect class="grow" x="{x}" y="{y-5}" width="34" height="1.5" fill="{RED}" {d(delay)}/>'
            f'<text class="lbl red fade" x="{x+46}" y="{y}" font-size="12" {d(delay+.2)}>{text}</text>')


def grid_bg(h, step=50, color=INK2):
    lines = [f'<path d="M{x} 0V{h}" stroke="{color}"/>' for x in range(step, W, step)]
    lines += [f'<path d="M0 {y}H{W}" stroke="{color}"/>' for y in range(step, h, step)]
    return "<g>" + "".join(lines) + "</g>"


def particles(n, box, seed, size=(3, 6), color=RED):
    rnd = random.Random(seed)
    x0, y0, x1, y1 = box
    out = []
    for _ in range(n):
        s = rnd.choice(range(size[0], size[1] + 1))
        out.append(
            f'<rect x="{rnd.uniform(x0, x1):.0f}" y="{rnd.uniform(y0, y1):.0f}" width="{s}" height="{s}" fill="{color}" '
            f'style="animation:twinkle {rnd.uniform(2.5, 6):.1f}s {rnd.uniform(0, 5):.1f}s ease-in-out infinite;opacity:.15"/>')
    return "<g>" + "".join(out) + "</g>"


def pixel_logo(x, y, cell, sample=5, gap=1.0, seed=1):
    """Re-draw the NaN logo as a red pixel grid that assembles column by column."""
    im = Image.open(SRC / "logo-nan.png").convert("RGBA")
    w, h = im.size
    cols, rows = w // sample, h // sample
    rnd = random.Random(seed)
    groups = 18
    rects = []
    for r in range(rows):
        for c in range(cols):
            box = im.crop((c * sample, r * sample, (c + 1) * sample, (r + 1) * sample))
            alpha = box.getchannel("A").resize((1, 1), Image.BOX).getpixel((0, 0)) / 255
            if alpha < 0.5:
                continue
            g = min(groups - 1, c * groups // cols)
            extra = " fl" if rnd.random() < 0.06 else ""
            rects.append(f'<rect class="px g{g}{extra}" x="{x + c * cell:.1f}" y="{y + r * cell:.1f}" '
                         f'width="{cell - gap:.1f}" height="{cell - gap:.1f}"/>')
    css = (f".px{{fill:{RED};opacity:0;transform-box:fill-box;transform-origin:center;"
           f"animation:drop .7s cubic-bezier(.2,.8,.2,1) forwards}}"
           "@keyframes drop{0%{opacity:0;transform:translateY(-36px) scale(.3)}100%{opacity:1;transform:none}}"
           "@keyframes flick{0%,100%{opacity:1}50%{opacity:.25}}"
           + "".join(f".g{i}{{animation-delay:{.15 + i * .06:.2f}s}}" for i in range(groups))
           + f".fl{{animation:drop .7s cubic-bezier(.2,.8,.2,1) forwards,flick 2.4s 2.4s ease-in-out infinite}}")
    return "<g>" + "".join(rects) + "</g>", css, cols * cell, rows * cell


def mascot(x, y, scale, walk_from, walk_to, dur=18):
    """Pixel mascot sprite (4 frames, 133x160 each) walking along a line."""
    fw, fh = 133, 160
    sw, sh = fw * scale, fh * scale
    return f"""<g style="animation:walk {dur}s linear infinite">
<svg x="{x}" y="{y}" width="{sw:.0f}" height="{sh:.0f}" viewBox="0 0 {fw} {fh}" overflow="hidden">
<image href="{b64('mascot-walk.png')}" width="532" height="160" style="animation:sprite .7s steps(4) infinite" image-rendering="pixelated"/>
</svg></g>""", (f"@keyframes sprite{{from{{transform:translateX(0)}}to{{transform:translateX(-532px)}}}}"
                 f"@keyframes walk{{from{{transform:translateX({walk_from}px)}}to{{transform:translateX({walk_to}px)}}}}")


# ---- 1. HERO ---------------------------------------------------------------
def hero():
    h = 560
    logo, lcss, lw, lh = pixel_logo(0, 0, cell=11, sample=5)
    lx, ly = (W - lw) / 2, 118
    walker, wcss = mascot(0, 466, 0.42, -80, W + 20)
    words = ["BUILD", "INNOVATE", "GROW"]
    rot = "".join(
        f'<text class="lbl white rot" x="{W/2}" y="{ly + lh + 54:.0f}" font-size="14" text-anchor="middle" '
        f'style="animation-delay:{1.6 + i * 2:.1f}s">{w}</text>' for i, w in enumerate(words))
    css = lcss + wcss + """
.rot{opacity:0;animation:rot 6s ease-in-out infinite}
@keyframes rot{0%{opacity:0;letter-spacing:.6em}6%,28%{opacity:1;letter-spacing:.28em}34%,100%{opacity:0}}
"""
    body = f"""
{grid_bg(h)}
{particles(70, (0, 0, W, h), seed=7)}
<image href="{b64('logo-nan.png')}" x="40" y="30" width="80" height="24" class="fade"/>
<text class="lbl mute fade" x="{W/2}" y="47" font-size="11" text-anchor="middle" {d(.3)}>Portfolio 2026</text>
<g class="fade" {d(.4)}>
  <rect x="852" y="26" width="108" height="34" rx="17" stroke="{SOFT}" stroke-opacity=".6"/>
  <text class="h white" x="906" y="48" font-size="14" text-anchor="middle">Contact</text>
</g>
<g transform="translate({lx:.1f} {ly})">{logo}</g>
<rect class="red fade" x="{W/2 - 70}" y="{ly + lh + 49:.0f}" width="5" height="5" {d(1.4)}/>
<rect class="red fade" x="{W/2 + 65}" y="{ly + lh + 49:.0f}" width="5" height="5" {d(1.4)}/>
{rot}
<text class="h white up" x="40" y="436" font-size="26" {d(1.2)}>Nhat Anh Nguyen</text>
<text class="body mute up" x="40" y="462" font-size="14" {d(1.35)}>From NaN Solutions · Websites · Apps · AI &amp; Automation</text>
<text class="lbl mute up" x="960" y="436" font-size="11" text-anchor="end" {d(1.3)}>Technology studio</text>
<text class="lbl red up" x="960" y="462" font-size="11" text-anchor="end" {d(1.45)}>Build · Innovate · Grow</text>
<rect class="grow" x="40" y="534" width="920" height="1.5" fill="{RED}" {d(1)}/>
{walker}
"""
    return svg(h, body, ["bvp4", "bvp7", "jos"], css)


# ---- 2. MANIFESTO ---------------------------------------------------------
BULB = """
......#......
..#...#...#..
...#.....#...
.............
....#####....
...#.....#...
..#.......#..
..#..#.#..#..
..#..#.#..#..
..#...#...#..
...#..#..#...
....#.#.#....
....#####....
.............
....#####....
.............
.....###.....
""".strip().splitlines()


def manifesto():
    h = 400
    lines = [
        [("Not every problem comes", PAPER)],
        [("with a ready ", PAPER), ("answer.", RED)],
        [("I find the answer inside", PAPER)],
        [("the idea and turn it into", PAPER)],
        [("a product.", PAPER)],
    ]
    txt, clips = [], []
    for i, segs in enumerate(lines):
        y = 120 + i * 52
        spans = "".join(f'<tspan fill="{c}">{t}</tspan>' for t, c in segs)
        txt.append(f'<text class="h" x="40" y="{y}" font-size="42" fill="{LINE}">{"".join(t for t, _ in segs)}</text>')
        clips.append(f'<clipPath id="w{i}"><rect class="wipe" x="40" y="{y - 44}" width="640" height="56" {d(.5 + i * .55)}/></clipPath>')
        txt.append(f'<text class="h" x="40" y="{y}" font-size="42" clip-path="url(#w{i})">{spans}</text>')
    # pixel bulb
    cell, bx, by = 14, 735, 70
    rays = {(0, 6), (1, 2), (1, 10), (2, 3), (2, 9)}
    bulb = []
    for r, row in enumerate(BULB):
        for c, ch in enumerate(row):
            if ch == "#":
                cls = "ray" if (r, c) in rays else "bulb"
                bulb.append(f'<rect class="{cls}" x="{bx + c * cell}" y="{by + r * cell}" width="{cell - 2}" height="{cell - 2}"/>')
    css = f"""
.wipe{{transform-box:fill-box;transform-origin:left;transform:scaleX(0);animation:grow 1.1s cubic-bezier(.7,0,.2,1) forwards}}
.bulb{{fill:{RED};animation:glow 3s ease-in-out infinite}}
.ray{{fill:{RED};animation:twinkle 1.5s ease-in-out infinite}}
@keyframes glow{{0%,100%{{opacity:.75}}50%{{opacity:1}}}}
.halo{{animation:halo 3s ease-in-out infinite}}
@keyframes halo{{0%,100%{{opacity:.10}}50%{{opacity:.28}}}}
"""
    body = f"""
<defs>{''.join(clips)}<radialGradient id="hg"><stop offset="0" stop-color="{RED}"/><stop offset="1" stop-color="{RED}" stop-opacity="0"/></radialGradient></defs>
{grid_bg(h)}
{section_label(40, 58, "Why NaN")}
{''.join(txt)}
<circle class="halo" cx="{bx + 6.5 * cell}" cy="{by + 7.5 * cell}" r="150" fill="url(#hg)"/>
<g>{''.join(bulb)}</g>
"""
    return svg(h, body, ["bvp7", "jos"], css)


# ---- 3. SERVICES ----------------------------------------------------------
SERVICES = [
    ("01", "Websites", ["Responsive, SEO-ready sites", "built for speed, from landing", "pages to full platforms."], ["Next.js", "GSAP", "SEO"], "svc-1.jpg"),
    ("02", "Software &amp; Apps", ["Web apps, iOS &amp; Android,", "admin systems shaped around", "how your business works."], ["React", "Flutter", "Node"], "svc-2.jpg"),
    ("03", "AI &amp; Automation", ["AI agents and workflows that", "take repetitive work off", "your team's plate."], ["Agents", "LLM", "Bots"], "svc-3.jpg"),
]


def chip(x, y, label):
    w = 18 + len(label) * 7.4
    return (f'<rect x="{x}" y="{y}" width="{w:.0f}" height="26" rx="13" fill="{INK}" fill-opacity=".6" stroke="{LINE}"/>'
            f'<text class="h soft" x="{x + w / 2:.0f}" y="{y + 17}" font-size="11.5" text-anchor="middle">{label}</text>'), w


def services():
    h = 556
    cw, chh, gap, top = 293, 360, 20, 120
    cards = []
    for i, (num, title, desc, tags, img) in enumerate(SERVICES):
        x = 40 + i * (cw + gap)
        delay = .3 + i * .18
        chips, cx = [], x + 22
        for t in tags:
            c, w_ = chip(cx, top + chh - 50, t)
            chips.append(c)
            cx += w_ + 8
        cards.append(f"""
<g class="up" {d(delay)}>
  <clipPath id="c{i}"><rect x="{x}" y="{top}" width="{cw}" height="{chh}" rx="6"/></clipPath>
  <g clip-path="url(#c{i})">
    <image href="{b64(img)}" x="{x - 60}" y="{top}" width="{cw + 120}" height="{chh}" preserveAspectRatio="xMidYMid slice" opacity=".55" class="kb" style="animation-delay:{i * 2}s"/>
    <rect x="{x}" y="{top}" width="{cw}" height="{chh}" fill="url(#shade)"/>
  </g>
  <rect x="{x}" y="{top}" width="{cw}" height="{chh}" rx="6" stroke="{LINE}"/>
  <rect class="act" x="{x}" y="{top}" width="{cw}" height="{chh}" rx="6" stroke="{RED}" stroke-width="1.5" style="animation-delay:{i * 2}s"/>
  <rect x="{x + 14}" y="{top + 20}" width="78" height="28" rx="14" fill="{INK}" fill-opacity=".75"/>
  <text class="mono red" x="{x + 53}" y="{top + 39}" font-size="13" text-anchor="middle">{num} / 03</text>
  <text class="h white" x="{x + 22}" y="{top + 190}" font-size="28">{title}</text>
  {''.join(f'<text class="body soft" x="{x + 22}" y="{top + 224 + k * 21}" font-size="14">{t}</text>' for k, t in enumerate(desc))}
  {''.join(chips)}
</g>""")
    bars = "".join(
        f'<rect class="bar" x="{40 + i * 60}" y="{h - 44}" width="52" height="6" fill="{RED}" style="animation-delay:{i * 2}s"/>'
        f'<rect x="{40 + i * 60}" y="{h - 44}" width="52" height="6" fill="{LINE}" opacity=".7"/>' for i in range(3))
    css = """
.kb{animation:kb 12s ease-in-out infinite alternate}
@keyframes kb{from{transform:translateX(0)}to{transform:translateX(-50px)}}
.act{opacity:0;animation:act 6s ease-in-out infinite}
@keyframes act{0%,4%{opacity:0}10%,30%{opacity:1}36%,100%{opacity:0}}
.bar{opacity:0;animation:act 6s ease-in-out infinite}
"""
    body = f"""
<defs><linearGradient id="shade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{INK}" stop-opacity=".2"/><stop offset=".45" stop-color="{INK}" stop-opacity=".55"/><stop offset="1" stop-color="{INK}" stop-opacity=".97"/></linearGradient></defs>
{grid_bg(h)}
{section_label(40, 58, "Services")}
<text class="lbl white fade" x="40" y="88" font-size="13" {d(.3)}>What I do</text>
<text class="mono mute fade" x="960" y="58" font-size="13" text-anchor="end" {d(.3)}>01 — 03</text>
{''.join(cards)}
<g>{bars}</g>
<text class="lbl mute" x="960" y="{h - 36}" font-size="11" text-anchor="end">Websites · Apps · AI</text>
"""
    return svg(h, body, ["bvp4", "bvp7", "jos", "mono"], css)


# ---- 4. WORK --------------------------------------------------------------
def work_header():
    h = 150
    body = f"""
{grid_bg(h)}
{particles(18, (620, 20, 980, 130), seed=3)}
{section_label(40, 58, "Selected work")}
<text class="disp white up" x="40" y="112" font-size="40" {d(.2)}>Projects built <tspan class="red">with care.</tspan></text>
<text class="mono mute fade" x="960" y="58" font-size="13" text-anchor="end" {d(.4)}>06 PROJECTS</text>
"""
    return svg(h, body, ["bvp9", "jos", "mono"], radius=18)


PROJECTS = [
    # slug, num, title, tags, bg, shot, shot_kind, icon
    ("moodeat", "01", "MoodEat", "MOBILE APP · FOOD", "work-1.jpg", "s-moodeat-home.jpg", "phone", "icon-moodeat.png"),
    ("quantvn", "02", "QuantVN", "WEB PLATFORM · FINTECH", "work-3.jpg", "s-quantvn.jpg", "laptop", "icon-quantvn.png"),
    ("tgod", "03", "TGOD Duel", "WEB3 GAME · TRADING", "work-4.jpg", "s-tgod-match.jpg", "phone", "icon-tgod.png"),
    ("wanderlock", "04", "Wanderlock", "MOBILE APP · TRAVEL", "work-5.jpg", "s-wanderlock-1.jpg", "phone", "icon-wanderlock.png"),
    ("foodbridge", "05", "FoodBridge", "B2B MARKETPLACE · F&amp;B", "process.jpg", None, "markets", None),
    ("nan", "06", "NaN Solutions", "STUDIO WEBSITE · MOTION", "svc-1.jpg", "og-en.jpg", "laptop", None),
]


def project_card(p, idx):
    slug, num, title, tags, bg, shot, kind, icon = p
    cw, ch = 500, 300
    seed_delay = .1
    if kind == "phone":
        dev = f"""<g class="float">
  <rect x="330" y="34" width="128" height="262" rx="20" fill="{DEVICE}" stroke="#2a2a31" stroke-width="3"/>
  <clipPath id="s{idx}"><rect x="336" y="40" width="116" height="250" rx="15"/></clipPath>
  <image href="{b64(shot)}" x="336" y="40" width="116" height="252" preserveAspectRatio="xMidYMin slice" clip-path="url(#s{idx})"/>
  <rect x="374" y="46" width="40" height="8" rx="4" fill="{DEVICE}"/>
</g>"""
    elif kind == "laptop":
        dev = f"""<g class="float">
  <rect x="268" y="76" width="212" height="136" rx="8" fill="{DEVICE}" stroke="#2a2a31" stroke-width="3"/>
  <clipPath id="s{idx}"><rect x="275" y="83" width="198" height="122" rx="3"/></clipPath>
  <image href="{b64(shot)}" x="275" y="83" width="198" height="122" preserveAspectRatio="xMidYMin slice" clip-path="url(#s{idx})"/>
  <path d="M252 214h244l-10 12H262z" fill="#2a2a31"/>
</g>"""
    else:  # markets
        dev = f"""<g class="float">
  {''.join(f'<g transform="translate(300 {70 + k * 58})"><rect width="170" height="44" rx="22" fill="{INK}" fill-opacity=".75" stroke="{RED if k == 0 else LINE}"/><text class="mono white" x="22" y="28" font-size="15">{cc}</text><text class="body soft" x="62" y="28" font-size="13">{nm}</text></g>' for k, (cc, nm) in enumerate([("VN", "Vietnam"), ("CN", "China"), ("AU", "Australia")]))}
  <path d="M320 114v14M320 172v14" stroke="{RED}" stroke-width="2" stroke-dasharray="3 3"/>
</g>"""
    ic = (f'<image href="{b64(icon)}" x="26" y="26" width="30" height="30"/>' if icon
          else f'<rect x="26" y="26" width="30" height="30" rx="6" fill="{RED}"/><rect x="34" y="34" width="6" height="6" fill="{INK}"/><rect x="42" y="42" width="6" height="6" fill="{INK}"/>')
    css = """
.float{animation:float 5s ease-in-out infinite}
@keyframes float{0%,100%{transform:translateY(0)}50%{transform:translateY(-8px)}}
.kb{animation:kb 14s ease-in-out infinite alternate}
@keyframes kb{from{transform:scale(1)}to{transform:scale(1.08) translateX(-20px)}}
.cta-arrow{animation:nudge 1.6s ease-in-out infinite}
@keyframes nudge{0%,100%{transform:translateX(0)}50%{transform:translateX(5px)}}
"""
    body = f"""
<defs><linearGradient id="sh" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{INK}" stop-opacity=".97"/><stop offset=".55" stop-color="{INK}" stop-opacity=".6"/><stop offset="1" stop-color="{INK}" stop-opacity=".25"/></linearGradient>
<linearGradient id="rd" x1="0" y1="1" x2="0" y2="0"><stop offset="0" stop-color="{RED}" stop-opacity=".35"/><stop offset=".5" stop-color="{RED}" stop-opacity="0"/></linearGradient></defs>
<image class="kb" href="{b64(bg)}" width="{cw}" height="{ch}" preserveAspectRatio="xMidYMid slice" opacity=".7"/>
<rect width="{cw}" height="{ch}" fill="url(#sh)"/>
<rect width="{cw}" height="{ch}" fill="url(#rd)"/>
{ic}
<text class="mono red" x="68" y="46" font-size="13">{num}</text>
<text class="h white up" x="26" y="168" font-size="32" {d(seed_delay)}>{title}</text>
<text class="lbl soft up" x="26" y="196" font-size="10.5" {d(seed_delay + .1)}>{tags}</text>
<g class="up" {d(seed_delay + .2)}>
  <rect x="26" y="236" width="140" height="36" rx="18" fill="{RED}"/>
  <text class="h white" x="48" y="259" font-size="13">View project</text>
  <path class="cta-arrow" d="M138 254h12m-5-5 5 5-5 5" stroke="{PAPER}" stroke-width="1.8" stroke-linecap="round"/>
</g>
{dev}
<rect width="{cw}" height="{ch}" rx="14" stroke="{LINE}" stroke-width="2"/>
"""
    svg_text = svg(ch, body, ["bvp4", "bvp7", "jos", "mono"], css, radius=14)
    return svg_text.replace(f'width="{W}" height="{ch}" viewBox="0 0 {W} {ch}"', f'width="{cw}" height="{ch}" viewBox="0 0 {cw} {ch}"') \
        .replace(f'<rect width="{W}" height="{ch}" rx="14"/>', f'<rect width="{cw}" height="{ch}" rx="14"/>') \
        .replace(f'<rect width="{W}" height="{ch}" fill="{INK}"/>', f'<rect width="{cw}" height="{ch}" fill="{INK}"/>')


# ---- 5. STACK HEADER ------------------------------------------------------
def stack_header():
    h = 110
    body = f"""
{grid_bg(h)}
{section_label(40, 50, "Stack &amp; numbers")}
<text class="h white up" x="40" y="86" font-size="24" {d(.2)}>Tools I ship with, and what the graph says.</text>
"""
    return svg(h, body, ["bvp7", "jos"])


# ---- 6. CTA ---------------------------------------------------------------
def cta():
    h = 360
    css = """
.pulse{transform-box:fill-box;transform-origin:center;animation:pulse 2.2s ease-out infinite}
@keyframes pulse{0%{opacity:.7;transform:scale(1)}100%{opacity:0;transform:scale(1.35,1.9)}}
.cta-arrow{animation:nudge 1.6s ease-in-out infinite}
@keyframes nudge{0%,100%{transform:translateX(0)}50%{transform:translateX(6px)}}
"""
    body = f"""
<defs><radialGradient id="glow" cx=".5" cy="1"><stop offset="0" stop-color="{RED}" stop-opacity=".35"/><stop offset="1" stop-color="{RED}" stop-opacity="0"/></radialGradient></defs>
{grid_bg(h)}
<rect width="{W}" height="{h}" fill="url(#glow)"/>
{particles(60, (0, 0, W, h), seed=11)}
{section_label(40, 58, "Contact")}
<text class="disp white up" x="40" y="148" font-size="64" {d(.2)}>Have an idea?</text>
<text class="disp red up" x="40" y="220" font-size="64" {d(.4)}>Let's build it.</text>
<g class="up" {d(.6)}>
  <rect class="pulse" x="700" y="166" width="230" height="56" rx="28" stroke="{RED}" stroke-width="2"/>
  <rect x="700" y="166" width="230" height="56" rx="28" fill="{RED}"/>
  <text class="h white" x="736" y="200" font-size="17">Start a project</text>
  <path class="cta-arrow" d="M880 194h18m-7-7 7 7-7 7" stroke="{PAPER}" stroke-width="2.2" stroke-linecap="round"/>
</g>
<rect class="grow" x="40" y="280" width="920" height="1.5" fill="{LINE}" {d(.8)}/>
<text class="lbl mute fade" x="40" y="318" font-size="11" {d(1)}>nan-solutions.tech</text>
<text class="lbl mute fade" x="{W/2}" y="318" font-size="11" text-anchor="middle" {d(1.1)}>Websites · Apps · AI &amp; Automation</text>
<text class="lbl red fade" x="960" y="318" font-size="11" text-anchor="end" {d(1.2)}>© 2026 NaN Solutions</text>
"""
    return svg(h, body, ["bvp7", "bvp9", "jos"], css)


def main():
    files = {
        "hero.svg": hero(),
        "manifesto.svg": manifesto(),
        "services.svg": services(),
        "work.svg": work_header(),
        "stack.svg": stack_header(),
        "cta.svg": cta(),
    }
    for i, p in enumerate(PROJECTS):
        files[f"project-{p[0]}.svg"] = project_card(p, i)
    for name, text in files.items():
        (OUT / name).write_text(text, encoding="utf-8")
        print(f"{name:28s} {len(text.encode()) / 1024:7.1f} KB")


if __name__ == "__main__":
    main()
