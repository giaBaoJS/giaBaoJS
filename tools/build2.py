"""Round 2: C polished (c-universe), D studio (light, premium), E bento (paper tiles).

Foldy is the Foldy Freeze / Foldy Frenzy Foldy: the game's in-game sprites (sneak walk, idle + blink) and new
poses generated from them (/tmp/rdm2/sprites, cut by cut.py).
"""
import base64, io, math, sys
from pathlib import Path
from PIL import Image

from common import (C, LINKS, STACK, PAPER_DEFS, REDUCED, torn, esc, write, contrib_weeks, data_uri,
                    BALOO, BALOO_S, NUNITO, HAND)
from typeset import Doc, font
import build as v1
import os as _os
_RR = Path(_os.environ.get("README_ROOT", "/tmp/rdm2"))

OUT = (_RR / "out")
SPR = (_RR / "sprites")
OLD = (_RR / "old")
SHOTS = (_RR / "shots_app")
W = 1200
GB, GS, GM, GR = "Geist-Bold.ttf", "Geist-SemiBold.ttf", "Geist-Medium.ttf", "Geist-Regular.ttf"


# ------------------------------------------------------------------ sprites
def spr(name, w=None, h=None, density=2.0):
    """A sprite as a webp data URI at `density` x its display size. Returns (uri, w, h)."""
    im = Image.open(SPR / f"{name}.png").convert("RGBA")
    if h is not None:
        w = h * im.width / im.height
    h = w * im.height / im.width
    px = (max(1, round(w * density)), max(1, round(h * density)))
    if px[0] < im.width:
        im = im.resize(px, Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=90, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode(), w, h


def img(name, x, y, w=None, h=None, cls="", style=""):
    uri, iw, ih = spr(name, w, h)
    c = f' class="{cls}"' if cls else ""
    s = f' style="{style}"' if style else ""
    return f'<image{c}{s} href="{uri}" x="{x:.1f}" y="{y:.1f}" width="{iw:.1f}" height="{ih:.1f}"/>', iw, ih


def blink_idle(x, y, h, cls="bk", period=4.6):
    """The game's idle Foldy with its blink frame on top."""
    a, w, hh = img("game_idle", x, y, h=h)
    b, _, _ = img("game_idle_blink", x, y, h=h, cls=cls)
    p = 0.16 / period * 100
    css = (f"@keyframes {cls}{{0%,{100 - p:.2f}%{{opacity:0}}{100 - p + .01:.2f}%,100%{{opacity:1}}}}"
           f".{cls}{{opacity:0;animation:{cls} {period}s infinite steps(1)}}")
    return a + b, css, w


def sneak_walk(x0, x1, ground, h, dur=18.0, cls="sw"):
    """Foldy Freeze's sneak cycle (contact_a, pass_a, contact_d, pass_c), sliding from x0 to x1."""
    names = ["game_contact_a", "game_pass_a", "game_contact_d", "game_pass_c"]
    ims = [Image.open(SPR / f"{n}.png") for n in names]
    ref = max(i.height for i in ims)
    css = [f"@keyframes {cls}m{{from{{transform:translate({x0}px,0)}}to{{transform:translate({x1}px,0)}}}}",
           f".{cls}{{animation:{cls}m {dur}s linear infinite}}",
           f"@keyframes {cls}f{{0%,24.9%{{opacity:1}}25%,100%{{opacity:0}}}}"]
    out = []
    step = 0.2
    for i, (n, im) in enumerate(zip(names, ims)):
        fh = h * im.height / ref
        uri, fw, _ = spr(n, h=fh)
        css.append(f".{cls}{i}{{opacity:{1 if i == 0 else 0};animation:{cls}f {4 * step}s {-4 * step + i * step:.2f}s infinite steps(1)}}")
        out.append(f'<image class="{cls}{i}" href="{uri}" x="0" y="{ground - fh:.1f}" width="{fw:.1f}" height="{fh:.1f}"/>')
    css.append(f"@media (prefers-reduced-motion: reduce){{.{cls}0{{opacity:1!important}}}}")
    return f'<g class="{cls}">' + "".join(out) + "</g>", "".join(css)


def svg(doc, w, h, body, label, css="", defs=""):
    return doc.svg(w, h, f"<style>{css}{REDUCED}</style>" + body, label, PAPER_DEFS + SOFT + defs)


SOFT = """
<filter id="soft" x="-20%" y="-20%" width="140%" height="160%" color-interpolation-filters="sRGB">
  <feGaussianBlur in="SourceAlpha" stdDeviation="1"/><feOffset dy="1"/><feComponentTransfer><feFuncA type="linear" slope="0.06"/></feComponentTransfer><feMerge><feMergeNode/></feMerge>
  <feGaussianBlur in="SourceAlpha" stdDeviation="18" result="b"/><feOffset in="b" dy="14" result="o"/><feFlood flood-color="#1d2050" flood-opacity="0.07"/><feComposite in2="o" operator="in" result="s"/>
  <feMerge><feMergeNode in="s"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<filter id="softd" x="-20%" y="-20%" width="140%" height="160%" color-interpolation-filters="sRGB">
  <feGaussianBlur in="SourceAlpha" stdDeviation="18" result="b"/><feOffset in="b" dy="14" result="o"/><feFlood flood-color="#000" flood-opacity="0.45"/><feComposite in2="o" operator="in" result="s"/>
  <feMerge><feMergeNode in="s"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<filter id="drop" x="-20%" y="-20%" width="140%" height="150%" color-interpolation-filters="sRGB">
  <feGaussianBlur in="SourceAlpha" stdDeviation="6" result="b"/><feOffset in="b" dy="8" result="o"/><feFlood flood-color="#2b2d5b" flood-opacity="0.16"/><feComposite in2="o" operator="in" result="s"/>
  <feMerge><feMergeNode in="s"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
"""

FLOAT = ("@keyframes fl{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}"
         ".fl{animation:fl 4.8s ease-in-out infinite}")
HOP = ("@keyframes hop{0%,72%,100%{transform:translateY(0)}80%{transform:translateY(-12px)}88%{transform:translateY(0)}92%{transform:translateY(-3px)}}"
       ".hop{animation:hop 4.2s ease-out infinite}")


def wrap_text(doc, s, f, size, x, y, max_w, lh, fill, tracking=0.0):
    out = []
    for i, ln in enumerate(doc.wrap(s, f, size, max_w, tracking)):
        out.append(doc.text(ln, f, size, x, y + i * lh, fill, tracking=tracking))
    return "".join(out), len(doc.wrap(s, f, size, max_w, tracking))


# ================================================================== C polished
CT = v1.theme("c")
C_SECTIONS = [("01", "Peekafold", "A pop-up activity book for ages 3 to 5. Every page is a game.", "peek"),
              ("02", "The Foldy universe", "One papercraft hippo, many worlds.", "stargazer"),
              ("03", "Built with", "The tools behind the paper.", "builder"),
              ("04", "Upstream", "I give back to the tools I build with.", "giving"),
              ("05", "Activity", "What I folded this year.", "laptop")]
C_CARDS = [("Peekafold", "Pop-up books where every page is a game. No ads, no tracking.", "Live · App Store + Google Play", "reading", C["bubblegum"], "site", True),
           ("Foldy Toons", "Short cartoons: Foldy, a book, and a lot of trouble.", "New episodes on YouTube", "clapper", C["sky"], "youtube", False),
           ("Foldy Frenzy", "Swipe the way the arrow points. Fold it before the clock does.", "Coming soon", "folding", C["tangerine"], "foldyworld", False),
           ("Foldy Freeze", "Tiptoe to the cookie jar. Freeze when the owl wakes up.", "Coming soon", "sneaky", C["mint"], "foldyworld", False)]


def c_hero():
    doc = Doc()
    H, top = 610, 160
    plate = data_uri(OLD / "hero_c.png", max_w=1800, fmt="JPEG", quality=86)
    css = ""
    body = (f'<clipPath id="clip"><rect width="{W}" height="{H}" rx="24"/></clipPath><g clip-path="url(#clip)">'
            f'<rect width="{W}" height="{H}" fill="{C["night"]}"/>'
            f'<image href="{plate}" x="0" y="{top}" width="{W}" height="{W * 724 / 2172:.1f}"/>')
    # soft fade from the title band into the plate
    body += (f'<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{C["night"]}"/>'
             f'<stop offset="1" stop-color="{C["night"]}" stop-opacity="0"/></linearGradient>'
             f'<rect y="{top - 2}" width="{W}" height="40" fill="url(#fade)"/>')
    tw, c1 = v1.twinkles([(70, 46, 7), (250, 120, 5), (400, 34, 5), (800, 30, 5), (1040, 58, 7), (1140, 128, 5),
                          (150, 220, 5), (1010, 230, 5), (330, 300, 4), (880, 300, 4)], C["lemon"], points=5)
    css += c1 + v1.twinkles([], C["lemon"])[1]
    body += tw
    body += doc.text("Paul Nguyen", BALOO, 64, W / 2, 78, C["cream"], "middle")
    body += doc.text("FOUNDER OF PEEKAFOLD  ·  MAKER OF THE FOLDY UNIVERSE", NUNITO, 16, W / 2, 112, C["lemon"], "middle", tracking=0.16)
    body += doc.text("Every island below is something I build.", NUNITO, 19, W / 2, 142, "#c9c6ec", "middle")
    labels = [("Foldy Toons", 255, top + 32, C["sky"]), ("Foldy Frenzy", 945, top + 32, C["tangerine"]),
              ("Peekafold", 790, top + 170, C["bubblegum"]), ("Foldy Freeze", 150, top + 272, C["mint"]),
              ("Open source", 1045, top + 262, C["lilac"])]
    css += "@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}.bob{animation:bob 3.4s ease-in-out infinite}"
    for i, (s, x, y, col) in enumerate(labels):
        tw_ = font(BALOO_S).width(s, 18) + 30
        body += (f'<g class="bob" style="animation-delay:{-i * 0.6:.1f}s"><g filter="url(#liftnight)">'
                 f'<rect x="{x - tw_ / 2:.1f}" y="{y - 21}" width="{tw_:.1f}" height="32" rx="9" fill="{C["paper"]}"/>'
                 f'<rect x="{x - tw_ / 2:.1f}" y="{y - 21}" width="7" height="32" rx="3.5" fill="{col}"/></g>'
                 + doc.text(s, BALOO_S, 18, x + 4, y + 1, C["ink"], "middle") + "</g>")
    # Foldy waving on the open book, a paper shadow under his feet
    fh = 168
    uri, fw, _ = spr("hello", h=fh)
    fx, feet = 598 - fw / 2, top + 236
    body += f'<ellipse cx="600" cy="{feet - 4}" rx="{fw * 0.36:.1f}" ry="9" fill="#5a3f8f" opacity=".28"/>'
    body += f'<g class="hop"><image href="{uri}" x="{fx:.1f}" y="{feet - fh:.1f}" width="{fw:.1f}" height="{fh:.1f}"/></g>'
    css += HOP
    wk, c2 = sneak_walk(-120, W + 30, H - 12, 96, dur=20, cls="wk")
    css += c2 + "@media (prefers-reduced-motion: reduce){.wk{transform:translate(1060px,0)}}"
    body += wk + "</g>"
    return svg(doc, W, H, body, "Paul Nguyen, founder of Peekafold and maker of the Foldy universe: Foldy waves from an open pop-up book among floating paper islands.", css)


def c_header(i):
    num, title, sub, pose = C_SECTIONS[i]
    doc = Doc()
    H = 132
    body = (f'<rect x="0" y="8" width="{W}" height="{H - 16}" rx="20" fill="{CT["card"]}"/>'
            f'<rect x="0" y="8" width="{W}" height="{H - 16}" rx="20" fill="none" stroke="{C["lemon"]}" stroke-opacity=".18"/>'
            f'<path d="M40 66 l24 -24 l24 24 l-24 24z" fill="{C["lemon"]}"/>'
            + doc.text(num, BALOO, 21, 64, 73, C["night"], "middle")
            + doc.text(title, BALOO, 44, 112, 66, C["cream"])
            + doc.text(sub, NUNITO, 20, 114, 98, "#c9c6ec"))
    pic, fw, fh = img(pose, 0, 0, h=H - 18)
    pic = pic.replace('x="0.0" y="0.0"', f'x="{W - 40 - fw:.1f}" y="{9:.1f}"')
    body += f'<g class="fl" style="animation-delay:{-i * 0.9:.1f}s">{pic}</g>'
    return svg(doc, W, H, body, f"{num} {title}. {sub}", FLOAT)


def c_card(i):
    title, desc, status, pose, col, link, live = C_CARDS[i]
    doc = Doc()
    w, h = 590, 320
    css = HOP
    body = (f'<g filter="url(#drop)"><rect x="14" y="8" width="{w - 28}" height="{h - 40}" rx="26" fill="{CT["card"]}"/></g>'
            f'<rect x="14" y="8" width="{w - 28}" height="{h - 40}" rx="26" fill="none" stroke="{col}" stroke-opacity=".55" stroke-width="2"/>'
            f'<radialGradient id="g{i}" cx="0.5" cy="0.55" r="0.5"><stop offset="0" stop-color="{col}" stop-opacity=".42"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
            f'<circle cx="452" cy="160" r="122" fill="url(#g{i})"/>'
            f'<ellipse cx="452" cy="256" rx="92" ry="14" fill="{col}" opacity=".35"/>')
    pic, fw, fh = img(pose, 0, 0, h=206)
    if fw > 210:
        pic, fw, fh = img(pose, 0, 0, w=210)
    pic = pic.replace('x="0.0" y="0.0"', f'x="{452 - fw / 2:.1f}" y="{258 - fh:.1f}"')
    body += f'<g class="hop" style="animation-delay:{-i * 1.1:.1f}s">{pic}</g>'
    x = 44
    body += f'<rect x="{x}" y="44" width="34" height="6" rx="3" fill="{col}"/>'
    body += doc.text(title, BALOO, 36, x, 96, C["cream"])
    t, n = wrap_text(doc, desc, NUNITO, 20, x, 132, 278, 28, "#d6d3f2")
    body += t
    sw = font(NUNITO).width(status, 15) + 30
    sy = 224
    body += f'<rect x="{x}" y="{sy}" width="{sw:.1f}" height="34" rx="17" fill="{col}"/>' + doc.text(status, NUNITO, 15, x + 15, sy + 23, C["ink"])
    return svg(doc, w, h, body, f"{title}: {desc} {status}.", css)


def c_footer():
    doc = Doc()
    H = 270
    css = ""
    body = f'<clipPath id="fcl"><rect width="{W}" height="{H}" rx="24"/></clipPath><g clip-path="url(#fcl)"><rect width="{W}" height="{H}" fill="{C["night"]}"/>'
    tw, c1 = v1.twinkles([(90, 50, 6), (300, 30, 5), (520, 70, 4), (680, 26, 4), (960, 150, 5), (760, 60, 5)], C["lemon"], points=5)
    css += c1 + tw[0:0]
    body += tw
    body += f'<path d="M1108 40 a48 48 0 1 0 54 68 a40 40 0 1 1 -54 -68z" fill="{C["lemon"]}"/>'
    body += f'<path d="M0 206 Q220 172 440 200 T880 192 T1200 198 V270 H0z" fill="#4b3f8f"/>'
    body += f'<path d="M0 230 Q260 206 520 228 T1200 222 V270 H0z" fill="#3c3277"/>'
    pic, fw, fh = img("asleep", 0, 0, w=210)
    body += pic.replace('x="0.0" y="0.0"', f'x="{760:.1f}" y="{222 - fh:.1f}"')
    css += ("@keyframes z{0%{opacity:0;transform:translate(0,0) scale(.6)}20%{opacity:1}100%{opacity:0;transform:translate(30px,-60px) scale(1.25)}}"
            ".z{animation:z 3s ease-out infinite}")
    for i in range(3):
        body += f'<g class="z" style="animation-delay:{i}s">' + doc.text("z", BALOO, 30, 975, 112, C["cream"]) + "</g>"
    body += doc.text("Foldy's asleep.", BALOO, 40, 64, 104, C["cream"])
    body += doc.text("The next island is being folded.", BALOO_S, 28, 64, 144, "#e6e2ff")
    body += doc.text("Made in Ho Chi Minh City  ·  X @paulNguyenJS  ·  hello@peekafold.com", NUNITO, 18, 64, 182, "#c9c6ec")
    body += "</g>"
    return svg(doc, W, H, body, "Foldy is asleep under the moon. The next island is being folded. Made in Ho Chi Minh City.", css)


def build_c():
    d = OUT / "c-universe"
    a = d / "assets"
    write(a / "hero.svg", c_hero())
    for i in range(5):
        write(a / f"h0{i + 1}.svg", c_header(i))
    for i in range(4):
        write(a / f"card{i}.svg", c_card(i))
    write(a / "footer.svg", c_footer())
    # reused from round 1 (same theme): buttons, stats, stack, upstream, activity
    for i, (key, label, col) in enumerate(v1.BUTTONS):
        s, _ = v1.button(CT, label, col, i)
        write(a / f"btn-{key}.svg", s)
    write(a / "stats.svg", v1.stats(CT))
    write(a / "stack.svg", v1.stack(CT))
    write(a / "upstream.svg", v1.upstream(CT))
    write(a / "activity.svg", v1.activity(CT))
    btns = "\n".join(f'<a href="{LINKS[k]}"><img src="assets/btn-{k}.svg" height="48" alt="{esc(l)}"></a>' for k, l, _ in v1.BUTTONS)
    cards = [f'<a href="{LINKS[c[5]]}"><img src="assets/card{i}.svg" width="49%" alt="{esc(c[0])}: {esc(c[1])} {esc(c[2])}."></a>' for i, c in enumerate(C_CARDS)]
    h = lambda i: f'<img src="assets/h0{i + 1}.svg" width="100%" alt="{C_SECTIONS[i][0]} {esc(C_SECTIONS[i][1])}. {esc(C_SECTIONS[i][2])}">'
    md = f"""<!-- Mockup C v2 (c-universe). Artwork: tools/build2.py; clips: tools/clips2.py. -->

<a href="{LINKS['site']}"><img src="assets/hero.svg" width="100%" alt="Paul Nguyen, founder of Peekafold and maker of the Foldy universe."></a>

<p align="center"><b>Paul Nguyen</b> · founder of <a href="{LINKS['site']}">Peekafold</a> and maker of the Foldy universe · React Native, Skia, WebGPU · Ho Chi Minh City</p>

<p align="center">
{btns}
</p>

<img src="assets/stats.svg" width="100%" alt="2 stores live, 7 app languages, 190+ pull requests merged upstream, 4.3k contributions a year.">

<br><br>

{h(0)}

<a href="{LINKS['site']}"><img src="assets/peekafold-clip.webp" width="100%" alt="Peekafold in motion: real captures from the app."></a>

<br><br>

{h(1)}

<p align="center">
{cards[0]}
{cards[1]}
{cards[2]}
{cards[3]}
</p>

<a href="{LINKS['youtube']}"><img src="assets/toons-clip.webp" width="100%" alt="Three Foldy Toons shorts."></a>

<br><br>

{h(2)}

<img src="assets/stack.svg" width="100%" alt="Built with {', '.join(STACK)}.">

<br><br>

{h(3)}

<a href="{LINKS['prs']}"><img src="assets/upstream.svg" width="100%" alt="190+ pull requests merged into 60+ open-source projects."></a>

<br><br>

{h(4)}

<img src="assets/activity.svg" width="100%" alt="GitHub contributions in the last year, as paper tiles.">

<br><br>

<a href="{LINKS['x']}"><img src="assets/footer.svg" width="100%" alt="Foldy is asleep. Made in Ho Chi Minh City. Follow on X."></a>
"""
    (d / "README.md").write_text(md)


# ================================================================== D studio
def dt(dark):
    if dark:
        return dict(card="#161b22", line="#30363d", ink="#f0f6fc", sub="#b5bdc8", mute="#8b949e", acc="#b79cff",
                    chip="#21262d", chipink="#c9d1d9", filt="softd", page="#0d1117")
    return dict(card="#ffffff", line="#eceaf3", ink="#16173a", sub="#4b4f6b", mute="#7a7f96", acc="#7c5cff",
                chip="#f4f2fa", chipink="#4b4f6b", filt="soft", page="#ffffff")


def d_screens():
    """Three real app screens for the tablet in the hero, as JPEG data URIs."""
    out = []
    for f in sorted(SHOTS.glob("screen*.jpg")):
        out.append(data_uri(f, max_w=880, fmt="JPEG", quality=82))
    return out


def d_hero(dark):
    t = dt(dark)
    doc = Doc()
    H = 600
    css = FLOAT
    body = f'<g filter="url(#{t["filt"]})"><rect x="24" y="16" width="{W - 48}" height="{H - 56}" rx="34" fill="{t["card"]}"/></g>'
    body += f'<rect x="24" y="16" width="{W - 48}" height="{H - 56}" rx="34" fill="none" stroke="{t["line"]}"/>'
    x = 92
    body += doc.text("Founder  ·  Peekafold  ·  Ho Chi Minh City", GM, 19, x, 122, t["acc"])
    body += doc.text("Paul Nguyen", GB, 78, x, 204, t["ink"], tracking=-0.03)
    body += doc.text("I fold paper into apps.", GS, 31, x, 256, t["sub"], tracking=-0.01)
    tb, n = wrap_text(doc, "Founder of Peekafold, pop-up books for ages 3 to 5, and of the Foldy universe around them. React Native, Skia and WebGPU.", GR, 20, x, 304, 470, 31, t["mute"])
    body += tb
    sx = x
    for num, lab in [("2", "STORES LIVE"), ("7", "APP LANGUAGES"), ("190+", "PRS UPSTREAM")]:
        body += doc.text(num, GB, 48, sx, 462, t["ink"], tracking=-0.02)
        body += doc.text(lab, GM, 13, sx, 492, t["mute"], tracking=0.14)
        sx += max(font(GB).width(num, 48), font(GM).width(lab, 13) * 1.14) + 52
    # right side: ribbon, tablet with three app screens crossfading, Foldy peeking over it
    rib, rw, rh = img("ribbon", 0, 0, h=560)
    body += f'<g class="fl">' + rib.replace('x="0.0" y="0.0"', f'x="{880 - rw / 2:.1f}" y="{6:.1f}"') + "</g>"
    tx, ty, tw_, th_ = 640, 178, 460, 323
    screens = d_screens()
    body += (f'<g transform="rotate(-5 {tx + tw_ / 2} {ty + th_ / 2})"><g filter="url(#drop)">'
             f'<rect x="{tx}" y="{ty}" width="{tw_}" height="{th_}" rx="30" fill="#1c1d2e"/></g>'
             f'<clipPath id="scr"><rect x="{tx + 14}" y="{ty + 14}" width="{tw_ - 28}" height="{th_ - 28}" rx="18"/></clipPath>'
             f'<g clip-path="url(#scr)">')
    n = len(screens)
    per = 3.2
    css += (f"@keyframes sc{{0%{{opacity:0}}{100 / n * 0.12:.2f}%,{100 / n:.2f}%{{opacity:1}}{100 / n * 1.12:.2f}%,100%{{opacity:0}}}}"
            f".sc{{opacity:0;animation:sc {per * n}s infinite}}.sc0{{opacity:1}}")
    for i, s in enumerate(screens):
        body += (f'<image class="sc{" sc0" if i == 0 else ""}" style="animation-delay:{(i - 1) * per:.1f}s" href="{s}" '
                 f'x="{tx + 14}" y="{ty + 14}" width="{tw_ - 28}" height="{th_ - 28}" preserveAspectRatio="xMidYMid slice"/>')
    body += "</g>"
    pk, pw, ph = img("peek", 0, 0, w=150)
    body += (f'<g class="hop">' + pk.replace('x="0.0" y="0.0"', f'x="{tx + tw_ - pw - 34:.1f}" y="{ty - ph + 26:.1f}"') + "</g></g>")
    css += HOP
    return svg(doc, W, H, body, "Paul Nguyen. Founder of Peekafold. I fold paper into apps. 2 stores live, 7 app languages, 190+ PRs upstream.", css)


D_BUTTONS = [("site", "peekafold.com", True), ("appstore", "App Store", False), ("play", "Google Play", False),
             ("foldyworld", "Foldy World", False), ("x", "Follow on X", False), ("mail", "Email", False)]


def d_button(label, primary, dark):
    t = dt(dark)
    doc = Doc()
    tw_ = font(GS).width(label, 17)
    w, h = int(tw_ + (64 if primary else 44)), 48
    if primary:
        fg = "#16173a" if dark else "#ffffff"
        body = (f'<rect x="2" y="2" width="{w - 4}" height="{h - 4}" rx="22" fill="{t["acc"]}"/>'
                + doc.text(label, GS, 17, 22, 30, fg)
                + f'<path d="M{w - 34} 30 l9 -9 M{w - 32} 21 h7 v7" stroke="{fg}" stroke-width="2.2" fill="none" stroke-linecap="round"/>')
    else:
        body = (f'<rect x="2" y="2" width="{w - 4}" height="{h - 4}" rx="22" fill="{t["card"]}" stroke="{t["line"]}" stroke-width="1.5"/>'
                + doc.text(label, GS, 17, 22, 30, t["ink"]))
    return svg(doc, w, h, body, label)


def d_head(num, eyebrow, title, dark):
    t = dt(dark)
    doc = Doc()
    H = 150
    body = doc.text(f"{num} — {eyebrow}", GS, 16, 30, 62, t["acc"], tracking=0.16)
    body += doc.text(title, GB, 48, 28, 124, t["ink"], tracking=-0.025)
    return svg(doc, W, H, body, f"{num} {eyebrow}. {title}")


D_PRODUCTS = [("pose:reading", "Peekafold", "Paper pop-up books for ages 3 to 5. Count with Foldy, spell with ink stamps. No ads, no tracking.", ["Live", "iPhone · iPad", "Android"]),
              ("pose:clapper", "Foldy Toons", "Short cartoons starring Foldy, a book, and a lot of trouble. Made in-house.", ["YouTube", "Shorts"]),
              ("pose:folding", "Foldy Frenzy", "Swipe the way the arrow points. Fold the paper before the clock does.", ["Coming soon", "Godot 4"]),
              ("pose:sneaky", "Foldy Freeze", "Tiptoe to the cookie jar. Freeze when the owl wakes up.", ["Coming soon", "Godot 4"])]
D_CRAFT = [("icon2_rocket", "Shipping in public", "From the first fold to both stores in 2026: App Store on Dec 5, Google Play on Dec 11.", ["Expo", "Supabase", "Cloudflare"]),
           ("icon2_globe", "Seven languages", "English, Vietnamese, Spanish, German, Japanese, Korean and Chinese, each with its own type.", ["EN", "VI", "ES", "DE", "JA", "KO", "ZH"]),
           ("icon2_heart", "Kids first", "Wordless play, no losing, no streaks. Purchases stay behind a grown-up gate.", ["No ads", "No tracking", "Offline"]),
           ("icon2_gear", "Open source", "190+ pull requests merged into 60+ projects, mostly the tools I build with.", ["react-native-skia", "gesture-handler", "expo"])]


def d_card(icon, title, desc, chips, dark, i):
    t = dt(dark)
    doc = Doc()
    w, h = 590, 360
    body = (f'<g filter="url(#{t["filt"]})"><rect x="14" y="10" width="{w - 28}" height="{h - 36}" rx="28" fill="{t["card"]}"/></g>'
            f'<rect x="14" y="10" width="{w - 28}" height="{h - 36}" rx="28" fill="none" stroke="{t["line"]}"/>')
    if icon.startswith("pose:"):
        # a Foldy pose on the right, text on the left
        pic, iw, ih = img(icon[5:], 0, 0, h=228)
        if iw > 220:
            pic, iw, ih = img(icon[5:], 0, 0, w=220)
        body += f'<ellipse cx="{w - 150}" cy="{h - 50}" rx="84" ry="11" fill="{t["acc"]}" opacity=".12"/>'
        body += f'<g class="hop" style="animation-delay:{-i * 1.1:.1f}s">' + pic.replace('x="0.0" y="0.0"', f'x="{w - 150 - iw / 2:.1f}" y="{h - 52 - ih:.1f}"') + "</g>"
        body += doc.text(title, GB, 32, 46, 92, t["ink"], tracking=-0.02)
        tb, n = wrap_text(doc, desc, GR, 19, 46, 130, 300, 28, t["sub"])
        body += tb
        cx, cy, maxx = 46, 274, 380
    else:
        pic, iw, ih = img(icon, 0, 0, h=104)
        if iw > 130:
            pic, iw, ih = img(icon, 0, 0, w=130)
        body += f'<g class="fl" style="animation-delay:{-i * 1.2:.1f}s">' + pic.replace('x="0.0" y="0.0"', f'x="44" y="{40 + (104 - ih) / 2:.1f}"') + "</g>"
        body += doc.text(title, GB, 30, 46, 196, t["ink"], tracking=-0.02)
        tb, n = wrap_text(doc, desc, GR, 19, 46, 232, 490, 28, t["sub"])
        body += tb
        cx, cy, maxx = 46, 286, w - 40
    for j, ch in enumerate(chips):
        cw = font(GM).width(ch, 14) + 24
        if cx + cw > maxx:
            break
        hot = ch in ("Live", "Coming soon")
        fill = ("#e3f7ee" if ch == "Live" else "#fff1d6") if hot and not dark else (("#173b2c" if ch == "Live" else "#3b2f12") if hot else t["chip"])
        ink = ("#1f7a52" if ch == "Live" else "#9a6200") if hot and not dark else (("#7ee0ac" if ch == "Live" else "#ffd27a") if hot else t["chipink"])
        body += f'<rect x="{cx}" y="{cy}" width="{cw:.1f}" height="30" rx="15" fill="{fill}"/>' + doc.text(ch, GM, 14, cx + 12, cy + 20, ink)
        cx += cw + 8
    return svg(doc, w, h, body, f"{title}. {desc}", FLOAT + HOP)


def d_activity(dark):
    t = dt(dark)
    doc = Doc()
    total, weeks = contrib_weeks()
    weeks = weeks[-53:]
    cell, gap = 16, 4.6
    gw = len(weeks) * (cell + gap)
    x0 = (W - gw) / 2
    y0 = 118
    H = y0 + 7 * (cell + gap) + 70
    mx = sorted(c for w in weeks for c in w)[int(0.95 * sum(len(w) for w in weeks))] or 1
    ramp = (["#21262d", "#3b2f6e", "#5b45b0", "#8a6cf0", "#c4b0ff"] if dark else ["#f1eff7", "#ddd3ff", "#b79cff", "#8e6cf5", "#6343d8"])
    body = f'<g filter="url(#{t["filt"]})"><rect x="14" y="10" width="{W - 28}" height="{H - 30}" rx="28" fill="{t["card"]}"/></g>'
    body += f'<rect x="14" y="10" width="{W - 28}" height="{H - 30}" rx="28" fill="none" stroke="{t["line"]}"/>'
    body += doc.text(f"{total:,}", GB, 46, x0, 84, t["ink"], tracking=-0.02)
    body += doc.text("contributions in the last year", GM, 18, x0 + font(GB).width(f"{total:,}", 46) * 0.98 + 14, 82, t["mute"])
    css = ("@keyframes wv{0%,88%,100%{opacity:1}93%{opacity:.55}}.wv{animation:wv 7s ease-in-out infinite}")
    for wi, w in enumerate(weeks):
        body += f'<g class="wv" style="animation-delay:{wi * 0.05:.2f}s">'
        for di, c in enumerate(w):
            lvl = 0 if c == 0 else min(4, 1 + int(3 * c / mx))
            body += f'<rect x="{x0 + wi * (cell + gap):.1f}" y="{y0 + di * (cell + gap):.1f}" width="{cell}" height="{cell}" rx="4.5" fill="{ramp[lvl]}"/>'
        body += "</g>"
    return svg(doc, W, H, body, f"{total} GitHub contributions in the last year.", css)


def d_footer(dark):
    t = dt(dark)
    doc = Doc()
    H = 340
    body = f'<g filter="url(#{t["filt"]})"><rect x="14" y="10" width="{W - 28}" height="{H - 30}" rx="32" fill="{t["card"]}"/></g>'
    body += f'<rect x="14" y="10" width="{W - 28}" height="{H - 30}" rx="32" fill="none" stroke="{t["line"]}"/>'
    body += doc.text("Let's make something", GB, 50, 80, 120, t["ink"], tracking=-0.025)
    body += doc.text("kids love.", GB, 50, 80, 176, t["acc"], tracking=-0.025)
    body += doc.text("Press, partnerships and good ideas:", GR, 20, 82, 226, t["sub"])
    body += doc.text("hello@peekafold.com  ·  X @paulNguyenJS", GS, 20, 82, 258, t["ink"])
    pic, fw, fh = img("presenting", 0, 0, h=270)
    body += f'<ellipse cx="{W - 250}" cy="{H - 40}" rx="110" ry="13" fill="{t["acc"]}" opacity=".12"/>'
    body += '<g class="hop">' + pic.replace('x="0.0" y="0.0"', f'x="{W - 250 - fw / 2:.1f}" y="{H - 42 - fh:.1f}"') + "</g>"
    return svg(doc, W, H, body, "Let's make something kids love. hello@peekafold.com", HOP)


def pic_md(path_light, path_dark, width, alt, href=None, height=None):
    size = f'width="{width}"' if width else f'height="{height}"'
    tag = (f'<picture><source media="(prefers-color-scheme: dark)" srcset="{path_dark}">'
           f'<img src="{path_light}" {size} alt="{esc(alt)}"></picture>')
    return f'<a href="{href}">{tag}</a>' if href else tag


def build_d():
    d = OUT / "d-studio"
    a = d / "assets"
    for dark in (False, True):
        sub = a / ("dark" if dark else "light")
        write(sub / "hero.svg", d_hero(dark))
        for key, label, prim in D_BUTTONS:
            write(sub / f"btn-{key}.svg", d_button(label, prim, dark))
        for n, (num, eb, title) in enumerate([("01", "PRODUCTS", "One paper universe."), ("02", "CRAFT", "Built for small hands."),
                                              ("03", "IN MOTION", "Every page is a game."), ("04", "ACTIVITY", "A year of folding.")]):
            write(sub / f"h{num}.svg", d_head(num, eb, title, dark))
        for i, c in enumerate(D_PRODUCTS):
            write(sub / f"p{i}.svg", d_card(*c, dark, i))
        for i, c in enumerate(D_CRAFT):
            write(sub / f"c{i}.svg", d_card(*c, dark, i + 4))
        write(sub / "activity.svg", d_activity(dark))
        write(sub / "footer.svg", d_footer(dark))
    L = lambda f: f"assets/light/{f}"
    D = lambda f: f"assets/dark/{f}"
    btns = "\n".join(pic_md(L(f"btn-{k}.svg"), D(f"btn-{k}.svg"), None, l, LINKS[k], height=44) for k, l, _ in D_BUTTONS)
    links = ["site", "youtube", "foldyworld", "foldyworld"]
    prod = "\n".join(pic_md(L(f"p{i}.svg"), D(f"p{i}.svg"), "49%", f"{c[1]}. {c[2]}", LINKS[links[i]]) for i, c in enumerate(D_PRODUCTS))
    craft = "\n".join(pic_md(L(f"c{i}.svg"), D(f"c{i}.svg"), "49%", f"{c[1]}. {c[2]}", LINKS["prs"] if i == 3 else None) for i, c in enumerate(D_CRAFT))
    md = f"""<!-- Mockup D (d-studio): light-first, premium, with dark variants. Artwork: tools/build2.py. -->

{pic_md(L('hero.svg'), D('hero.svg'), '100%', 'Paul Nguyen. Founder of Peekafold. I fold paper into apps.', LINKS['site'])}

<p align="center"><b>Paul Nguyen</b> · founder of <a href="{LINKS['site']}">Peekafold</a> and maker of the Foldy universe · React Native, Skia, WebGPU · Ho Chi Minh City</p>

<p align="center">
{btns}
</p>

<br>

{pic_md(L('h01.svg'), D('h01.svg'), '100%', '01 Products. One paper universe.')}

<p align="center">
{prod}
</p>

<br>

{pic_md(L('h02.svg'), D('h02.svg'), '100%', '02 Craft. Built for small hands.')}

<p align="center">
{craft}
</p>

<br>

{pic_md(L('h03.svg'), D('h03.svg'), '100%', '03 In motion. Every page is a game.')}

{pic_md('assets/peekafold-clip.webp', 'assets/peekafold-clip-dark.webp', '100%', 'Peekafold in motion: real captures from the app.', LINKS['site'])}

{pic_md('assets/toons-clip.webp', 'assets/toons-clip-dark.webp', '100%', 'Three Foldy Toons shorts.', LINKS['youtube'])}

<br>

{pic_md(L('h04.svg'), D('h04.svg'), '100%', '04 Activity. A year of folding.')}

{pic_md(L('activity.svg'), D('activity.svg'), '100%', 'GitHub contributions in the last year.')}

<br>

{pic_md(L('footer.svg'), D('footer.svg'), '100%', "Let's make something kids love. hello@peekafold.com", LINKS['mail'])}
"""
    (d / "README.md").write_text(md)


# ================================================================== E bento
E_TINT = dict(lilac="#efe8ff", pink="#ffe8ef", sky="#e4f2ff", mint="#e2f6ed", lemon="#fff4cc", cream="#fff6e6", peach="#ffeadb")
E_DEEP = dict(lilac="#6c4fd8", pink="#d63d72", sky="#2e7fc7", mint="#1f8a5c", lemon="#a07400", cream="#a0603a", peach="#c45f17")


def tile(doc, w, h, tint, r=30):
    return (f'<g filter="url(#drop)"><rect x="8" y="6" width="{w - 16}" height="{h - 20}" rx="{r}" fill="{E_TINT[tint]}"/></g>'
            f'<rect x="8" y="6" width="{w - 16}" height="{h - 20}" rx="{r}" fill="{E_TINT[tint]}" filter="url(#grain)"/>')


def e_hero():
    doc = Doc()
    w, h = W, 540
    css = HOP + FLOAT
    body = tile(doc, w, h, "lilac", 36)
    # paper confetti
    import random
    rnd = random.Random(4)
    cols = [C["bubblegum"], C["sky"], C["lemon"], C["mint"], C["tangerine"]]
    css += "@keyframes cf{0%,100%{transform:translateY(0) rotate(0)}50%{transform:translateY(-10px) rotate(18deg)}}.cf{transform-box:fill-box;transform-origin:center;animation:cf 5s ease-in-out infinite}"
    for i in range(0):
        x, y = rnd.uniform(640, 1150), rnd.uniform(40, 470)
        s = rnd.uniform(9, 16)
        body += f'<rect class="cf" style="animation-delay:{-i * 0.4:.1f}s" x="{x:.0f}" y="{y:.0f}" width="{s:.0f}" height="{s * 0.6:.0f}" rx="2" fill="{cols[i % 5]}" transform="rotate({rnd.uniform(-40, 40):.0f} {x:.0f} {y:.0f})"/>'
    body += f'<circle cx="880" cy="290" r="200" fill="#ffffff" opacity=".55"/>'
    pic, fw, fh = img("hello", 0, 0, h=400)
    body += f'<ellipse cx="880" cy="480" rx="120" ry="16" fill="#6c4fd8" opacity=".14"/>'
    body += '<g class="hop">' + pic.replace('x="0.0" y="0.0"', f'x="{880 - fw / 2:.1f}" y="{482 - fh:.1f}"') + "</g>"
    x = 70
    body += doc.text("Hi, I'm", BALOO_S, 32, x, 136, E_DEEP["lilac"])
    body += doc.text("Paul Nguyen", BALOO, 86, x, 222, C["ink"])
    body += doc.text("I make paper that plays.", BALOO_S, 34, x, 274, "#e2577f")
    tb, n = wrap_text(doc, "Founder of Peekafold, pop-up books for ages 3 to 5, and the maker of Foldy and his universe.", NUNITO, 21, x, 326, 500, 31, "#4b4f6b")
    body += tb
    cx = x
    for s, col in [("Founder · Peekafold", "pink"), ("Ho Chi Minh City", "sky"), ("React Native · Skia · WebGPU", "mint")]:
        cw = font(NUNITO).width(s, 16) + 30
        if cx + cw > 610:
            break
        body += f'<rect x="{cx}" y="418" width="{cw:.1f}" height="38" rx="19" fill="#ffffff"/>' + doc.text(s, NUNITO, 16, cx + 15, 443, E_DEEP[col])
        cx += cw + 10
    return svg(doc, w, h, body, "Hi, I'm Paul Nguyen. I make paper that plays. Founder of Peekafold.", css)


def e_stats():
    doc = Doc()
    w, h = 400, 600
    body = tile(doc, w, h, "lemon")
    rows = [("2", "stores live", "App Store + Google Play"), ("7", "app languages", "EN · VI · ES · DE · JA · KO · ZH"), ("190+", "PRs upstream", "into 60+ open-source projects")]
    y = 84
    for i, (n, a, b) in enumerate(rows):
        body += doc.text(n, BALOO, 66, 42, y + 40, C["ink"])
        body += doc.text(a, BALOO_S, 24, 44 + font(BALOO).width(n, 66) + 12, y + 36, E_DEEP["lemon"])
        body += doc.text(b, NUNITO, 16, 44, y + 72, "#6b6355")
        if i < 2:
            body += f'<line x1="42" y1="{y + 106}" x2="{w - 42}" y2="{y + 106}" stroke="#e6d28a" stroke-width="2" stroke-dasharray="2 8" stroke-linecap="round"/>'
        y += 170
    return svg(doc, w, h, body, "2 stores live, 7 app languages, 190+ PRs upstream.")


E_SMALL = [("Foldy Toons", "Cartoon shorts", "On YouTube", "clapper", "sky"),
           ("Foldy Frenzy", "Fold it fast", "Coming soon", "folding", "peach"),
           ("Foldy Freeze", "Sneak a cookie", "Coming soon", "sneaky", "mint"),
           ("Peekafold", "Pop-up books", "Live on both stores", "reading", "pink")]


def e_small(i):
    title, line, pill, pose, tint = E_SMALL[i]
    doc = Doc()
    w, h = 300, 400
    body = tile(doc, w, h, tint, 28)
    body += f'<circle cx="{w / 2}" cy="150" r="96" fill="#ffffff" opacity=".6"/>'
    pic, fw, fh = img(pose, 0, 0, h=190)
    if fw > 220:
        pic, fw, fh = img(pose, 0, 0, w=220)
    body += f'<g class="hop" style="animation-delay:{-i * 1.05:.1f}s">' + pic.replace('x="0.0" y="0.0"', f'x="{w / 2 - fw / 2:.1f}" y="{246 - fh:.1f}"') + "</g>"
    body += doc.text(title, BALOO, 30, w / 2, 296, C["ink"], "middle")
    body += doc.text(line, NUNITO, 17, w / 2, 322, "#5b5e7a", "middle")
    pw = font(NUNITO).width(pill, 14) + 26
    body += f'<rect x="{w / 2 - pw / 2:.1f}" y="338" width="{pw:.1f}" height="28" rx="14" fill="#ffffff"/>' + doc.text(pill, NUNITO, 14, w / 2, 357, E_DEEP[tint], "middle")
    return svg(doc, w, h, body, f"{title}: {line}. {pill}.", HOP)


def e_stack():
    doc = Doc()
    w, h = 600, 440
    body = tile(doc, w, h, "sky")
    body += doc.text("Built with", BALOO, 36, 40, 74, C["ink"])
    pic, fw, fh = img("builder", 0, 0, h=190)
    body += '<g class="fl">' + pic.replace('x="0.0" y="0.0"', f'x="{w - 34 - fw:.1f}" y="{h - 30 - fh:.1f}"') + "</g>"
    cols = ["pink", "lilac", "mint", "lemon", "peach", "sky"]
    x, y = 40, 112
    for i, s in enumerate(STACK):
        cw = font(BALOO_S).width(s, 19) + 32
        if x + cw > (w - 36 if y < 200 else w - 200):
            x, y = 40, y + 52
        body += (f'<rect x="{x}" y="{y}" width="{cw:.1f}" height="40" rx="12" fill="#ffffff"/>'
                 f'<rect x="{x}" y="{y}" width="6" height="40" rx="3" fill="{E_DEEP[cols[i % 6]]}" opacity=".8"/>'
                 + doc.text(s, BALOO_S, 19, x + 17, y + 27, C["ink"]))
        x += cw + 10
    return svg(doc, w, h, body, "Built with " + ", ".join(STACK) + ".", FLOAT)


def e_activity():
    doc = Doc()
    w, h = 600, 440
    body = tile(doc, w, h, "mint")
    total, weeks = contrib_weeks()
    weeks = weeks[-26:]
    body += doc.text(f"{total:,}", BALOO, 46, 40, 82, C["ink"])
    body += doc.text("contributions in the last year", NUNITO, 17, 44 + font(BALOO).width(f"{total:,}", 46) + 10, 78, "#3f6b58")
    cell, gap = 15, 4.6
    x0, y0 = 40, 132
    mx = sorted(c for w_ in weeks for c in w_)[int(0.95 * sum(len(w_) for w_ in weeks))] or 1
    ramp = ["#ffffff", "#bfead5", C["mint"], "#3fb488", "#1f8a5c"]
    css = "@keyframes wv{0%,88%,100%{transform:translateY(0)}93%{transform:translateY(-3px)}}.wv{animation:wv 6s ease-in-out infinite}"
    for wi, wk in enumerate(weeks):
        body += f'<g class="wv" style="animation-delay:{wi * 0.06:.2f}s">'
        for di, c in enumerate(wk):
            lvl = 0 if c == 0 else min(4, 1 + int(3 * c / mx))
            body += f'<rect x="{x0 + wi * (cell + gap):.1f}" y="{y0 + di * (cell + gap):.1f}" width="{cell}" height="{cell}" rx="4" fill="{ramp[lvl]}"/>'
        body += "</g>"
    pic, fw, fh = img("laptop", 0, 0, h=150)
    body += pic.replace('x="0.0" y="0.0"', f'x="{w - 34 - fw:.1f}" y="{h - 30 - fh:.1f}"')
    body += doc.text("the last 26 weeks, one paper tile a day", NUNITO, 15, 40, y0 + 7 * (cell + gap) + 26, "#3f6b58")
    return svg(doc, w, h, body, f"{total} contributions this year.", css)


def e_footer():
    doc = Doc()
    w, h = W, 300
    body = tile(doc, w, h, "pink", 36)
    body += doc.text("See you on the next page.", BALOO, 50, w / 2, 104, C["ink"], "middle")
    body += doc.text("hello@peekafold.com  ·  X @paulNguyenJS  ·  peekafold.com", NUNITO, 20, w / 2, 144, "#7a4a5c", "middle")
    body += f'<path d="{torn(30, 236, w - 60, 40, 3, 12, seed=8, edges="t")}" fill="#ffd0de"/>'
    wk, css = sneak_walk(-20, w - 150, 244, 110, dur=16, cls="ew")
    body += f'<clipPath id="fc"><rect x="8" y="6" width="{w - 16}" height="{h - 20}" rx="36"/></clipPath><g clip-path="url(#fc)">{wk}</g>'
    return svg(doc, w, h, body, "See you on the next page. hello@peekafold.com", css)


def build_e():
    d = OUT / "e-bento"
    a = d / "assets"
    write(a / "hero.svg", e_hero())
    write(a / "stats.svg", e_stats())
    for i in range(4):
        write(a / f"t{i}.svg", e_small(i))
    write(a / "stack.svg", e_stack())
    write(a / "activity.svg", e_activity())
    write(a / "footer.svg", e_footer())
    links = ["youtube", "foldyworld", "foldyworld", "site"]
    small = "".join(f'<a href="{LINKS[links[i]]}"><img src="assets/t{i}.svg" width="24.75%" alt="{esc(t[0])}: {esc(t[1])}. {esc(t[2])}."></a>' for i, t in enumerate(E_SMALL))
    for i, (key, label, col) in enumerate(v1.BUTTONS):
        sv, _ = v1.button(v1.theme("a"), label, col, i)
        write(a / f"btn-{key}.svg", sv)
    btns = "\n".join(f'<a href="{LINKS[k]}"><img src="assets/btn-{k}.svg" height="48" alt="{esc(l)}"></a>' for k, l, _ in v1.BUTTONS)
    md = f"""<!-- Mockup E (e-bento): paper tiles in a bento grid. Artwork: tools/build2.py; clips: tools/clips2.py. -->

<a href="{LINKS['site']}"><img src="assets/hero.svg" width="100%" alt="Hi, I'm Paul Nguyen. I make paper that plays."></a>

<p align="center"><b>Paul Nguyen</b> · founder of <a href="{LINKS['site']}">Peekafold</a> and maker of the Foldy universe · React Native, Skia, WebGPU · Ho Chi Minh City</p>

<p align="center">
{btns}
</p>

<a href="{LINKS['site']}"><img src="assets/peekafold-clip.webp" width="66%" alt="Peekafold in motion: real captures from the app."></a><img src="assets/stats.svg" width="33%" alt="2 stores live, 7 app languages, 190+ PRs upstream.">

{small}

<a href="{LINKS['youtube']}"><img src="assets/toons-clip.webp" width="49.5%" alt="Three Foldy Toons shorts."></a><img src="assets/stack.svg" width="49.5%" alt="Built with {', '.join(STACK)}.">

<img src="assets/activity.svg" width="49.5%" alt="Contributions this year."><a href="{LINKS['prs']}"><img src="assets/upstream.svg" width="49.5%" alt="190+ pull requests merged into 60+ open-source projects."></a>

<a href="{LINKS['mail']}"><img src="assets/footer.svg" width="100%" alt="See you on the next page. hello@peekafold.com"></a>
"""
    (d / "README.md").write_text(md)
    write(a / "upstream.svg", e_upstream())


def e_upstream():
    doc = Doc()
    w, h = 600, 440
    body = tile(doc, w, h, "peach")
    body += doc.text("190+", BALOO, 64, 40, 96, C["ink"])
    body += doc.text("PRs merged upstream", BALOO_S, 24, 44 + font(BALOO).width("190+", 64) + 10, 90, E_DEEP["peach"])
    body += doc.text("into 60+ open-source projects, including", NUNITO, 17, 40, 128, "#7a5a44")
    rows = [("react-native-skia", 8), ("rnx-kit", 7), ("hot-updater", 6), ("datetimepicker", 6), ("gesture-handler", 5), ("expo", 3)]
    mx = 8
    y = 168
    css = ("@keyframes gr{0%{transform:scaleX(0)}100%{transform:scaleX(1)}}"
           ".gr{transform-box:fill-box;transform-origin:0 50%;animation:gr 1.4s cubic-bezier(.2,.8,.2,1) both}")
    for i, (n, c) in enumerate(rows):
        body += doc.text(n, NUNITO, 18, 40, y + 18, "#4b3a2c")
        bw = 220 * c / mx
        body += f'<rect class="gr" style="animation-delay:{i * .08:.2f}s" x="230" y="{y + 2}" width="{bw:.1f}" height="22" rx="7" fill="{[C["tangerine"], C["bubblegum"], C["lemon"]][i % 3]}"/>'
        body += doc.text(str(c), BALOO_S, 18, 240 + bw, y + 20, C["ink"])
        y += 40
    return svg(doc, w, h, body, "190+ PRs merged upstream into 60+ open-source projects.", css)


if __name__ == "__main__":
    which = sys.argv[1:] or ["c", "d", "e"]
    for k in which:
        {"c": build_c, "d": build_d, "e": build_e}[k]()
        print("built", k)
