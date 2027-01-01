"""Round 4: hero B "Pop-up meadow", picked from round 3.

Round 3: C "Paper Day" — the picked C, re-done in daylight.

Hero ideas A-D (sky balloons, pop-up meadow, banner sky, paper street), each with a night plate and seasonal Foldy;
clickable hero slices; an About card; a live "Now folding" card, a Shipped strip and a streak-aware activity card
(data from tools/data3.py); paper logo chips; a separate contact section; a night footer whose z's rise from Foldy.
Every text-heavy card also has a narrow version swapped in by <picture media="(max-width: 700px)">.
"""
import base64, io, json, math, re, sys
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from common import C, PAPER_DEFS, REDUCED, esc, write, BALOO, BALOO_S, NUNITO
from typeset import Doc, font
import build as v1
import build2 as b2
import os as _os
_RR = Path(_os.environ.get("README_ROOT", "/tmp/rdm2"))

ROOT = _RR
OUT = ROOT / "out"
SPR = ROOT / "sprites"
GEN = ROOT / "gen3"
DATA = json.loads((ROOT / "data" / "data.json").read_text())
LOGOS = ROOT / "logos"
W = 1200
MW = 640  # narrow (phone) card width
MQ = "(max-width: 700px)"

INK, SUB, MUTE = "#2b2d5b", "#545781", "#8a8cab"
PAPER, CARD, LINE = "#fffaf0", "#fffdf8", "#efe4d2"
SKY = "#7cc6ff"
SHADES = ["#f1ebdf", "#d9ccff", "#b79cff", "#8c6cf0", "#6247d0"]
DARK = False


def _mix(a, b, t):
    a, b = [int(a[i:i + 2], 16) for i in (1, 3, 5)], [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


def set_theme(dark):
    """Light = cream paper on GitHub white. Dark = indigo paper with ivory ink (GitHub dark is #0d1117)."""
    global INK, SUB, MUTE, PAPER, CARD, LINE, SHADES, DEFS, DARK
    DARK = dark
    if dark:
        INK, SUB, MUTE = "#fff4e2", "#c8c5ea", "#9896c2"
        PAPER, CARD, LINE = "#2b3163", "#20254a", "#353c70"
        SHADES = ["#2a3060", "#4b3f8f", "#6c55c8", "#9c84ff", "#c9b8ff"]
        for k in TINT_L:
            TINT[k] = _mix(CARD, k, .26)
            DEEP[k] = _mix(k, "#ffffff", .28)
        DEFS = DEFS_L.replace("#8a5a3a", "#000000").replace("#5a3a6a", "#000000")
    else:
        INK, SUB, MUTE = "#2b2d5b", "#545781", "#8a8cab"
        PAPER, CARD, LINE = "#fffaf0", "#fffdf8", "#efe4d2"
        SHADES = ["#f1ebdf", "#d9ccff", "#b79cff", "#8c6cf0", "#6247d0"]
        TINT.update(TINT_L)
        DEEP.update(DEEP_L)
        DEFS = DEFS_L

LINKS = dict(
    site="https://peekafold.com",
    appstore="https://apps.apple.com/app/id6826731572",
    play="https://play.google.com/store/apps/details?id=com.giabaojs.peekafold",
    foldyworld="https://foldyworld.com",
    x="https://x.com/paulNguyenJS",
    youtube="https://www.youtube.com/@peekafold",
    prs="https://github.com/search?q=is%3Apr+author%3AgiaBaoJS+is%3Amerged+-org%3AContestGG+-user%3Aanhquan291+-user%3Anguyenphutrong+-user%3AgiaBaoJS+-user%3Avietgangzz&type=pullrequests",
    mail="mailto:giabaofrontend@gmail.com",
    frenzy_web="https://foldyworld.com/foldy-frenzy",
    freeze_web="https://foldyworld.com/foldy-freeze",
    frenzy_ios="https://apps.apple.com/app/id6846454854",
    freeze_ios="https://apps.apple.com/app/id6846459310",
    boom_web="https://foldyworld.com/foldy-boom",
    stack_web="https://foldyworld.com/foldy-stack",
    peel_web="https://foldyworld.com/foldy-peel",
    quack_web="https://foldyworld.com/foldy-quack-glider",
    planet_web="https://foldyworld.com/planet-glow-up",
)
EMAIL, XHANDLE = "giabaofrontend@gmail.com", "@paulNguyenJS"
# Which games the App Store already sells (tools/data3.py looks them up twice a day); the others are in App Review.
LIVE = DATA.get("stores") or {k: {} for k in ("peekafold", "frenzy", "freeze")}
NEW_GAMES = [("boom", "Boom"), ("stack", "Stack"), ("peel", "Peel"), ("quack", "Quack")]
SENT_TO_REVIEW = "2026-12-25"
# the second half of each store name ("Foldy Boom: Marble Pop"); the App Store's own name wins once Apple sells the app
SUBTITLE = {"Peekafold": ("peekafold", "Pop-up Play Books"), "Foldy Toons": (None, "Cartoon Shorts"),
            "Foldy Frenzy": ("frenzy", "Origami Game"), "Foldy Freeze": ("freeze", "Cookie Sneak"),
            "Foldy Boom": ("boom", "Marble Pop"), "Foldy Stack": ("stack", "Snack Tower"),
            "Foldy Peel": ("peel", "Sticker Puzzle"), "Foldy Quack": ("quack", "Paper Plane"),
            "Planet Glow Up": ("planet", "Pimple Popping")}


def subtitle(title):
    key, sub = SUBTITLE[title]
    head, sep, tail = LIVE.get(key, {}).get("name", "").partition(": ")
    return tail if sep and head == title else sub


def plus(names):
    """Boom + Quack; Boom, Peel + Quack."""
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " + " + names[-1]
NUM = ["no", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]

from functools import lru_cache
b2.spr = lru_cache(maxsize=None)(b2.spr)
spr, img, wrap_text = b2.spr, b2.img, b2.wrap_text
HOP, FLOAT = b2.HOP, b2.FLOAT
POP = ("@keyframes pop{0%{transform:scale(0)}60%{transform:scale(1.08)}80%{transform:scale(.97)}100%{transform:scale(1)}}"
       ".pop{transform-box:fill-box;transform-origin:50% 100%;animation:pop .7s cubic-bezier(.3,1.4,.5,1) both}"
       "@keyframes drop{0%{opacity:0;transform:translateY(-26px)}100%{opacity:1;transform:translateY(0)}}"
       ".drop{animation:drop .8s cubic-bezier(.2,1.2,.4,1) both}")
DEFS = """
<filter id="card" x="-10%" y="-10%" width="120%" height="140%" color-interpolation-filters="sRGB">
  <feGaussianBlur in="SourceAlpha" stdDeviation="1.4"/><feOffset dy="1.5" result="a"/><feFlood flood-color="#8a5a3a" flood-opacity=".14"/><feComposite in2="a" operator="in" result="s1"/>
  <feGaussianBlur in="SourceAlpha" stdDeviation="9"/><feOffset dy="9" result="b"/><feFlood flood-color="#8a5a3a" flood-opacity=".13"/><feComposite in2="b" operator="in" result="s2"/>
  <feMerge><feMergeNode in="s2"/><feMergeNode in="s1"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<filter id="tag" x="-10%" y="-20%" width="120%" height="160%" color-interpolation-filters="sRGB">
  <feGaussianBlur in="SourceAlpha" stdDeviation="1"/><feOffset dy="1.5" result="a"/><feFlood flood-color="#5a3a6a" flood-opacity=".25"/><feComposite in2="a" operator="in" result="s1"/>
  <feGaussianBlur in="SourceAlpha" stdDeviation="4"/><feOffset dy="4" result="b"/><feFlood flood-color="#5a3a6a" flood-opacity=".18"/><feComposite in2="b" operator="in" result="s2"/>
  <feMerge><feMergeNode in="s2"/><feMergeNode in="s1"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
"""
DEFS_L = DEFS


def svg(doc, w, h, body, label, css="", vb=None):
    s = doc.svg(w, h, f"<style>{css}{REDUCED}</style>" + body, label, PAPER_DEFS + b2.SOFT + DEFS)
    if vb:  # a window of a wider drawing (hero slices; the sky strip and the ground slices also cut rows)
        x0, x1 = vb[:2]
        y0, y1 = vb[2:] if len(vb) == 4 else (0, h)
        s = s.replace(f'viewBox="0 0 {w} {h}"', f'viewBox="{x0} {y0} {x1 - x0} {y1 - y0}"', 1)
        s = s.replace(f'width="{w}" height="{h}"', f'width="{x1 - x0}" height="{y1 - y0}"', 1)
    return s


def halo_text(doc, s, f, size, x, y, fill, halo, hw, anchor="start", tracking=0.0):
    """Text with a soft paper-coloured outline behind it (stays legible on busy art)."""
    t = doc.text(s, f, size, x, y, fill, anchor, tracking)
    scale = size / font(f).upem
    back = t.replace(f'<g fill="{fill}"', f'<g fill="{halo}" stroke="{halo}" stroke-width="{hw / scale:.0f}" stroke-linejoin="round"', 1)
    return back + t


def paper_tag(doc, s, x, y, col, size=18, cls="bob", delay=0.0, pop_delay=None):
    tw = font(BALOO_S).width(s, size) + 30
    g = (f'<g filter="url(#tag)"><rect x="{x - tw / 2:.1f}" y="{y - 21}" width="{tw:.1f}" height="32" rx="9" fill="{PAPER}"/>'
         f'<rect x="{x - tw / 2:.1f}" y="{y - 21}" width="7" height="32" rx="3.5" fill="{col}"/></g>'
         + doc.text(s, BALOO_S, size, x + 4, y + 1, INK, "middle"))
    inner = f'<g class="{cls}" style="animation-delay:{delay:.1f}s">{g}</g>'
    if pop_delay is not None:
        inner = f'<g class="pop" style="animation-delay:{pop_delay:.2f}s">{inner}</g>'
    return inner


# ================================================================== hero
WORLD = dict(toons=("Foldy Toons", C["sky"], "youtube"), freeze=("Foldy Freeze", C["mint"], "freeze_web"),
             peek=("Peekafold", C["bubblegum"], "site"), frenzy=("Foldy Frenzy", C["tangerine"], "frenzy_web"),
             oss=("Open source", C["lilac"], "prs"))
ORDER = ["toons", "freeze", "peek", "frenzy", "oss"]

# coordinates are in plate space (the 1536x1024 picture scaled to 1200x800); oy = rows cropped off the top.
# phone: the portrait hero is the plate window x 330..870 from row `oy`, scaled to 640 wide (760 tall).
HEROES = {
    "A": dict(name="Sky balloons", oy=40, H=720, foldy=(600, 590, 178), duck=dict(y=676, h=128, dur=18),
              title=96, tags=dict(toons=(105, 448), freeze=(290, 553), peek=(752, 560), frenzy=(865, 448), oss=(1090, 552)),
              cuts=[0, 205, 378, 792, 966, 1200], phone=dict(oy=40, duck=600)),
    "P": dict(name="Cast poster", poster=True, cuts=None),
    "B": dict(name="Pop-up meadow", oy=40, H=720, foldy=(600, 622, 214), duck=dict(y=262, h=108, dur=17),
              title=98, tags=dict(toons=(352, 560), freeze=(165, 690), peek=(600, 668), frenzy=(860, 556), oss=(1040, 690)),
              owl=(166, 482, 118), sky=312, order=["freeze", "toons", "peek", "frenzy", "oss"],
              cuts=[0, 240, 470, 735, 950, 1200], phone=dict(oy=90, duck=250)),
    "C": dict(name="Banner sky", oy=100, H=700, foldy=(600, 598, 132), banner=True,
              tags=dict(toons=(118, 434), freeze=(345, 438), peek=(600, 436), frenzy=(870, 470), oss=(1080, 458)),
              cuts=[0, 232, 470, 730, 962, 1200], phone=dict(oy=170, duck=230)),
    "D": dict(name="Paper street", oy=40, H=720, foldy=(600, 572, 158), duck=dict(y=226, h=96, dur=16), railing=(450, 503, 750, 574),
              title=80, signs=dict(toons=(112, 500, 150), freeze=(322, 543, 92), peek=(600, 352, 170),
                                   frenzy=(878, 550, 112), oss=(1095, 517, 146)),
              cuts=[0, 227, 433, 767, 985, 1200], phone=dict(oy=40, duck=236)),
}
SEASON_SPRITE = dict(none="hello", christmas="foldy_christmas", tet="foldy_tet", halloween="foldy_halloween",
                     midautumn="foldy_midautumn")
PX0, PX1, PW, PH = 330, 870, 640, 760


@lru_cache(maxsize=None)
def plate_img(key, night):
    p = GEN / (f"night{key}.png" if night else f"hero{key}.png")
    if not p.exists():
        p = GEN / f"hero{key}.png"
    return Image.open(p).convert("RGB").resize((1800, 1200), Image.LANCZOS)


def plate_uri(key, night, x0=0, x1=W, y0=0, y1=800):
    im = plate_img(key, night)
    k = 1800 / W
    im = im.crop((round(x0 * k), round(y0 * k), round(x1 * k), round(y1 * k)))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=84, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def duck_flight(y, h, dur, x0=-260, x1=W + 80, park=930, cls="dk"):
    uri, dw, dh = spr("duck_fly", h=h)
    css = (f"@keyframes {cls}{{from{{transform:translateX({x0}px)}}to{{transform:translateX({x1}px)}}}}"
           f".{cls}{{animation:{cls} {dur}s linear infinite}}"
           "@keyframes dkb{0%,100%{transform:translateY(0) rotate(-2deg)}50%{transform:translateY(-12px) rotate(3deg)}}"
           ".dkb{transform-box:fill-box;transform-origin:50% 50%;animation:dkb 2.6s ease-in-out infinite}"
           "@keyframes trl{to{stroke-dashoffset:-32}}.trl{animation:trl .8s linear infinite}"
           f"@media (prefers-reduced-motion: reduce){{.{cls}{{transform:translateX({park}px)}}}}")
    ty = y + dh * .16
    trail = (f'<path class="trl" d="M{-dw * 1.5:.0f} {ty + 10:.0f} Q{-dw * .8:.0f} {ty - 14:.0f} {dw * .12:.0f} {ty:.0f}" fill="none" '
             f'stroke="#ffffff" stroke-width="{max(3, h / 30):.1f}" stroke-dasharray="10 6" stroke-linecap="round" opacity=".85"/>')
    g = (f'<g class="{cls}"><g class="dkb">{trail}<image href="{uri}" x="0" y="{y - dh / 2:.1f}" width="{dw:.1f}" height="{dh:.1f}"/></g></g>')
    return g, css


def duck_hover(cx, y, h, amp=30):
    """The duck circling in one patch of sky. The desktop hero is cut into five clickable slices, and each slice runs
    its own animation clock, so anything that crosses a slice edge goes out of step (two ducks, jumps). The duck stays
    inside one slice instead."""
    uri, dw, dh = spr("duck_fly", h=h)
    css = (f"@keyframes dh{{0%,100%{{transform:translate({-amp}px,0) rotate(-3deg)}}25%{{transform:translate(0,-16px) rotate(2deg)}}"
           f"50%{{transform:translate({amp}px,0) rotate(4deg)}}75%{{transform:translate(0,12px) rotate(-1deg)}}}}"
           ".dh{transform-box:fill-box;transform-origin:50% 50%;animation:dh 6.5s ease-in-out infinite}"
           "@keyframes trl{to{stroke-dashoffset:-32}}.trl{animation:trl .8s linear infinite}")
    x0, ty = cx - dw / 2, y + dh * .16
    trail = (f'<path class="trl" d="M{x0 - dw * .5:.0f} {ty + 8:.0f} Q{x0 - dw * .2:.0f} {ty - 8:.0f} {x0 + dw * .12:.0f} {ty:.0f}" fill="none" '
             f'stroke="#ffffff" stroke-width="{max(3, h / 30):.1f}" stroke-dasharray="10 6" stroke-linecap="round" opacity=".85"/>')
    return f'<g class="dh">{trail}<image href="{uri}" x="{x0:.1f}" y="{y - dh / 2:.1f}" width="{dw:.1f}" height="{dh:.1f}"/></g>', css


def banner_plane(doc, cx, cy):
    """Duck's plane towing the name banner: flies in once, then hovers."""
    uri, dw, dh = spr("duck_fly", h=120)
    bw, bh = 600, 104
    bx, by = cx - bw / 2 - 70, cy - bh / 2
    px, py = bx + bw + 120, cy - dh / 2 - 26
    wave = (f"M{bx} {by + 6} Q{bx + bw * .25} {by - 8} {bx + bw * .5} {by + 4} T{bx + bw} {by} "
            f"L{bx + bw} {by + bh} Q{bx + bw * .75} {by + bh + 10} {bx + bw * .5} {by + bh + 2} T{bx} {by + bh + 6} "
            f"L{bx + 22} {by + bh / 2 + 4} Z")
    rope = f'<path d="M{bx + bw} {by + 10} L{px + 18} {py + dh * .62} M{bx + bw} {by + bh - 8} L{px + 18} {py + dh * .66}" stroke="#a8693f" stroke-width="2.4" fill="none"/>'
    body = (f'<g class="bin"><g class="bhv">{rope}<g filter="url(#tag)"><path d="{wave}" fill="#fffaf0"/></g>'
            f'<path d="{wave}" fill="none" stroke="{C["bubblegum"]}" stroke-width="5" stroke-opacity=".9"/>'
            f'<path d="M{bx + 30} {by + 16} H{bx + bw - 16}" stroke="{C["lemon"]}" stroke-width="5" stroke-linecap="round" opacity=".9"/>'
            + doc.text("Paul Nguyen", BALOO, 66, bx + bw / 2 + 8, by + bh / 2 + 25, "#2b2d5b", "middle")
            + f'<image href="{uri}" x="{px:.1f}" y="{py:.1f}" width="{dw:.1f}" height="{dh:.1f}"/></g></g>')
    css = ("@keyframes bin{0%{transform:translateX(-1400px)}100%{transform:translateX(0)}}"
           ".bin{animation:bin 2.6s cubic-bezier(.2,.9,.3,1) both}"
           "@keyframes bhv{0%,100%{transform:translateY(0) rotate(-.6deg)}50%{transform:translateY(-10px) rotate(.8deg)}}"
           ".bhv{transform-box:fill-box;transform-origin:50% 50%;animation:bhv 4.2s ease-in-out 2.6s infinite}")
    return body, css


def ribbon(doc, cx, y, night=False, size=18):
    """One paper ribbon under the name: what Paul does."""
    s = "Mobile engineer  ·  Founder of Foldy World"
    tw = font(NUNITO).width(s, size) + size * 3.6
    hh = size * 2
    fill, fg = ("#fffaf0", "#2b2d5b") if not night else ("#3a4580", "#fff6e6")
    return (f'<g filter="url(#tag)"><rect x="{cx - tw / 2:.1f}" y="{y}" width="{tw:.1f}" height="{hh}" rx="{hh / 2}" fill="{fill}"/></g>'
            f'<circle cx="{cx - tw / 2 + size:.1f}" cy="{y + hh / 2}" r="{size * .28:.1f}" fill="{C["bubblegum"]}"/>'
            f'<circle cx="{cx + tw / 2 - size:.1f}" cy="{y + hh / 2}" r="{size * .28:.1f}" fill="{C["sky"]}"/>'
            + doc.text(s, NUNITO, size, cx, y + hh * .68, fg, "middle"))


def frames(seq, x, y, h, name, ref=None, bob=None, path=None):
    """Frame-by-frame animation (a sprite sheet in SVG): seq = [(sprite, seconds), ...], drawn bottom-centred at (x, y).
    Frames swap hard (steps timing: never two frames half-visible at once). A soft continuous motion on the whole group
    (breathing, or a hop per step with bob=[(seconds, lift_px), ...]) keeps it alive between swaps.
    Only frame 0 shows when animations are off (reduced motion)."""
    total = sum(t for _, t in seq)
    ref = ref or seq[0][0]
    rim = Image.open(SPR / f"{ref}.png")
    k = h / rim.height
    wins, t0 = {}, 0.0
    for n, t in seq:
        wins.setdefault(n, []).append((t0 / total * 100, (t0 + t) / total * 100))
        t0 += t
    out, css = "", ""
    for j, (n, ws) in enumerate(wins.items()):
        im = Image.open(SPR / f"{n}.png")
        fw, fh = im.width * k, im.height * k
        uri, _, _ = spr(n, w=fw)
        stops = {0.0: 0, 100.0: 0}
        for a_, b_ in ws:
            stops[round(a_, 3)] = 1
            if round(b_, 3) not in stops or b_ < 99.999:
                stops.setdefault(round(b_, 3), 0)
        if ws[-1][1] >= 99.999 and ws[0][0] == 0:
            stops[100.0] = 1
        kf = "".join(f"{p_:.3f}%{{opacity:{v}}}" for p_, v in sorted(stops.items()))
        css += f"@keyframes {name}{j}{{{kf}}}.{name}{j}{{animation:{name}{j} {total:.2f}s steps(1,end) infinite}}"
        op = 1 if ws[0][0] == 0 else 0
        out += f'<image class="{name}{j}" style="opacity:{op}" href="{uri}" x="{x - fw / 2:.1f}" y="{y - fh:.1f}" width="{fw:.1f}" height="{fh:.1f}"/>'
    if path:  # lift in px at the start of each step, eased to the next one (a jump arc in step with the frames)
        kf, acc = "", 0.0
        for (_, t), lift in zip(seq, path):
            kf += f"{acc / total * 100:.3f}%{{transform:translateY({-lift}px)}}"
            acc += t
        css += (f"@keyframes {name}b{{{kf}100%{{transform:translateY({-path[0]}px)}}}}"
                f".{name}b{{animation:{name}b {total:.2f}s ease-in-out infinite}}")
    elif bob:
        bt = sum(t for t, _ in bob)
        kf, acc = "", 0.0
        for t, lift in bob:
            kf += f"{acc / bt * 100:.2f}%{{transform:translateY(0)}}{(acc + t * .45) / bt * 100:.2f}%{{transform:translateY({-lift}px)}}"
            acc += t
        css += f"@keyframes {name}b{{{kf}100%{{transform:translateY(0)}}}}.{name}b{{animation:{name}b {bt:.2f}s ease-in-out infinite}}"
    else:
        css += (f"@keyframes {name}b{{0%,100%{{transform:scale(1,1)}}50%{{transform:scale(1.012,.985)}}}}"
                f".{name}b{{transform-box:fill-box;transform-origin:50% 100%;animation:{name}b 2.2s ease-in-out infinite}}")
    return f'<g class="{name}b">{out}</g>', css


RIB = {C["sky"]: "sky", C["mint"]: "mint", C["bubblegum"]: "bubblegum", C["tangerine"]: "tangerine", C["lilac"]: "lilac"}


def ribbon_tag(doc, s, x, y, col, size=21, delay=0.0, pop_delay=None):
    """A cut-paper swallowtail banner (3-slice sprite, the middle stretches) with the label on it."""
    key = RIB.get(col, "lilac")
    if not (SPR / f"rib_{key}_m.png").exists():
        return paper_tag(doc, s, x, y, col, delay=delay, pop_delay=pop_delay)
    bh = size * 2.05
    tw = font(BALOO).width(s, size)
    parts = []
    for side in ("l", "m", "r"):
        im = Image.open(SPR / f"rib_{key}_{side}.png")
        parts.append((side, im.width / im.height * bh))
    lw, rw = parts[0][1], parts[2][1]
    mw = tw + 14
    x0 = x - (lw + mw + rw) / 2
    g = ""
    xx = x0
    for side, pw in parts:
        ww = mw if side == "m" else pw
        uri, _, _ = spr(f"rib_{key}_{side}", h=bh)
        g += f'<image href="{uri}" x="{xx:.1f}" y="{y - bh / 2:.1f}" width="{ww + (1 if side != "r" else 0):.1f}" height="{bh:.1f}" preserveAspectRatio="none"/>'
        xx += ww
    g += doc.text(s, BALOO, size, x, y + size * .34 - 2, "#2b2d5b", "middle")
    inner = f'<g class="bob" style="animation-delay:{delay:.1f}s">{g}</g>'
    if pop_delay is not None:
        inner = f'<g class="pop" style="animation-delay:{pop_delay:.2f}s">{inner}</g>'
    return inner


FOLDY_FRAMES = {"none": ["g_idle", "g_idle_blink", "g_tada"]}
for _s in ("christmas", "tet", "halloween", "midautumn"):
    FOLDY_FRAMES[_s] = [f"fr_{_s}_{i}" for i in range(3)]


def foldy_cycle(season):
    f = FOLDY_FRAMES[season]
    if not all((SPR / f"{n}.png").exists() for n in f):
        return None
    i, b, t = f
    return [(i, 1.8), (b, .12), (i, 1.2), (b, .12), (i, .3), (t, 1.1), (i, .9)]


def season_decor(season, oy, xl=90, xr=1110, phone=False, part=None, seam=None):
    """Scene dressing per season, in plate coordinates (xl, xr = the usable left and right edges)."""
    if season == "none":
        return "", ""
    out, css = [], ""
    span = xr - xl
    if season == "christmas":
        css += ("@keyframes snow{from{transform:translateY(-60px) rotate(0)}to{transform:translateY(860px) rotate(220deg)}}"
                ".snow{transform-box:fill-box;transform-origin:center;animation:snow linear infinite}")
        if part:  # flakes fade out just above the seam in the sky strip, and fade in just below it on the ground
            t = (seam + oy + 100) / 920 * 100
            fade = (f"0%{{opacity:1}}{t - 9:.1f}%{{opacity:1}}{t - .5:.1f}%{{opacity:0}}100%{{opacity:0}}" if part == "sky" else
                    f"0%{{opacity:0}}{t + .5:.1f}%{{opacity:0}}{t + 9:.1f}%{{opacity:1}}100%{{opacity:1}}")
            css += f"@keyframes snf{{{fade}}}.snf{{animation:snf linear infinite}}"
        for i in range(11):
            x = xl - 60 + (span + 120) * ((i * 0.618) % 1)
            s = 18 + (i * 7) % 20
            uri, w_, h_ = spr("decor_snowflake", h=s)
            st = f"animation-duration:{9 + i % 5 * 1.6:.1f}s;animation-delay:{-i * 1.3:.1f}s"
            img = f'<image href="{uri}" x="{x:.0f}" y="{-oy - 40}" width="{w_:.0f}" height="{h_:.0f}" opacity=".95"/>'
            if part:
                img = f'<g class="snf" style="{st}">{img}</g>'
            out.append(f'<g class="snow" style="{st}">{img}</g>')
        uri, w_, h_ = spr("decor_garland", w=300)
        if phone:  # the big name sits at the top on phones: no garlands there
            return "".join(out), css
        out.append(f'<image href="{uri}" x="{xl - 110}" y="{-oy + 26}" width="{w_:.0f}" height="{h_:.0f}"/>')
        out.append(f'<g transform="translate({xr + 110} 0) scale(-1 1)"><image href="{uri}" x="0" y="{-oy + 26}" width="{w_:.0f}" height="{h_:.0f}"/></g>')
    if season in ("tet", "midautumn"):
        name = "decor_lantern" if season == "tet" else "decor_starlantern"
        css += ("@keyframes swing{0%,100%{transform:rotate(-6deg)}50%{transform:rotate(6deg)}}"
                ".swing{transform-box:fill-box;transform-origin:50% 0;animation:swing 3.2s ease-in-out infinite}")
        for j, (x, s, d) in enumerate([(xl, 112, 0), (xr, 96, -1.4), (xl + 150, 78, -.7), (xr - 150, 70, -2.1)]):
            uri, w_, h_ = spr(name, h=s)
            top = -oy + (150 if phone else 40)
            out.append(f'<g class="swing" style="animation-delay:{d}s"><path d="M{x} {top - 60} V{top + 4}" stroke="#a8693f" stroke-width="2"/>'
                       f'<image href="{uri}" x="{x - w_ / 2:.0f}" y="{top:.0f}" width="{w_:.0f}" height="{h_:.0f}"/></g>')
        if season == "tet":
            uri, w_, h_ = spr("decor_blossom", h=190)
            out.append(f'<image href="{uri}" x="{xl - 120}" y="{800 - oy - 210}" width="{w_:.0f}" height="{h_:.0f}"/>')
            out.append(f'<g transform="translate({2 * xr + 120} 0) scale(-1 1)"><image href="{uri}" x="{xr}" y="{800 - oy - 230}" width="{w_:.0f}" height="{h_:.0f}"/></g>')
    if season == "halloween":
        css += ("@keyframes bat{0%{transform:translate(0,0)}25%{transform:translate(60px,-30px)}50%{transform:translate(120px,10px)}"
                "75%{transform:translate(50px,30px)}100%{transform:translate(0,0)}}"
                ".bat{animation:bat 7s ease-in-out infinite}"
                "@keyframes flap{0%,100%{transform:scaleY(1)}50%{transform:scaleY(.7)}}"
                ".flap{transform-box:fill-box;transform-origin:center;animation:flap .5s ease-in-out infinite}")
        for j, (x, y, s) in enumerate([(xl, 170, 70), (xr - 160, 140, 60), (xl + span * .45, 300, 48)]):
            uri, w_, h_ = spr("decor_bat", h=s)
            out.append(f'<g class="bat" style="animation-delay:{-j * 2.3:.1f}s"><g class="flap"><image href="{uri}" x="{x:.0f}" y="{y - oy}" width="{w_:.0f}" height="{h_:.0f}"/></g></g>')
        for x, s in [(xl - 30, 96), (xr - 60, 80)]:
            uri, w_, h_ = spr("decor_pumpkin", h=s)
            out.append(f'<image href="{uri}" x="{x:.0f}" y="{800 - oy - s - 40}" width="{w_:.0f}" height="{h_:.0f}"/>')
    return "".join(out), css


def scene(key, season, night, vb, oy, phone=False, part=None):
    """Everything drawn in plate coordinates: plate, labels, Foldy, railing, duck, season.
    part: "sky" (the full-width top strip, where the duck flies) or "ground" (the clickable slices under it)."""
    h = HEROES[key]
    doc = Doc()
    css = ""
    x0, x1 = vb[:2]
    if phone:
        po = h["phone"]["oy"]
        body = f'<image href="{plate_uri(key, night, PX0, PX1, po, po + 642)}" x="{PX0}" y="{po - oy}" width="{PX1 - PX0}" height="642" preserveAspectRatio="none"/>'
    else:
        if part:  # only the rows this picture shows (the plate is 800 tall, drawn from y = -oy)
            ya, yb = (0, h["sky"]) if part == "sky" else (h["sky"], h["H"])
            body = (f'<image href="{plate_uri(key, night, x0, x1, ya + oy, yb + oy)}" x="{x0}" y="{ya}" width="{x1 - x0}" '
                    f'height="{yb - ya}" preserveAspectRatio="none"/>')
        else:
            body = f'<image href="{plate_uri(key, night, x0, x1)}" x="{x0}" y="{-oy}" width="{x1 - x0}" height="800" preserveAspectRatio="none"/>'
    if night:
        spots = [(70, 60, 6), (240, 150, 5), (1000, 140, 6), (1150, 230, 5), (110, 300, 4), (1080, 320, 4)]
        if phone:
            spots = [(360, 220, 5), (850, 240, 5), (420, 330, 4), (800, 330, 4)]
        tw, c1 = v1.twinkles(spots, C["lemon"], points=5)
        body += tw
        css += c1
    if "signs" in h:
        for i, (k, (sx, sy_, sw)) in enumerate(h["signs"].items()):
            label = {"toons": "Toons", "freeze": "Freeze", "peek": "Peekafold", "frenzy": "Frenzy", "oss": "Open source"}[k]
            size = 22 if sw > 120 else 19
            if k == "peek":
                body += (f'<g class="pop" style="animation-delay:{.3 + i * .12:.2f}s"><g filter="url(#tag)"><rect x="{sx - sw / 2}" y="{sy_ - oy - 22}" width="{sw}" height="40" rx="12" fill="#fffaf0"/></g>'
                         f'<rect x="{sx - sw / 2 + 3}" y="{sy_ - oy - 19}" width="{sw - 6}" height="34" rx="10" fill="none" stroke="{C["bubblegum"]}" stroke-width="2.5"/>'
                         + doc.text(label, BALOO, 24, sx, sy_ - oy + 7, "#c2416f", "middle") + "</g>")
            else:
                body += f'<g class="pop" style="animation-delay:{.3 + i * .12:.2f}s">' + doc.text(label, BALOO, size, sx, sy_ - oy + size * .36, "#7a4a2e" if not night else "#5b3a2a", "middle") + "</g>"
    elif phone and "peek" in h.get("tags", {}):
        tx, ty_ = h["tags"]["peek"]
        body += ribbon_tag(doc, "Peekafold", tx, ty_ - oy, C["bubblegum"], size=26, pop_delay=.5)
    elif not phone and part != "sky":
        for i, (k, (tx, ty_)) in enumerate(h["tags"].items()):
            label, col, _ = WORLD[k]
            big = k == "peek"
            body += ribbon_tag(doc, label, tx, ty_ - oy, col, size=24 if big else 20, delay=-i * .6, pop_delay=.4 + i * .12)
    if part != "sky":  # Foldy and the owl stand below the seam
        fx, fy, fh = h["foldy"]
        pose = SEASON_SPRITE[season] if (season != "none" or not night) else "stargazer"
        uri, fw, fhh = spr(pose, h=fh)
        if fw > fh * 1.05:
            uri, fw, fhh = spr(pose, w=fh * 1.05)
        feet = fy - oy
        body += f'<ellipse cx="{fx}" cy="{feet - 3}" rx="{fw * .34:.1f}" ry="8" fill="#4a2f6f" opacity=".22"/>'
        cyc = foldy_cycle(season) if (season != "none" or not night) else None
        if cyc:
            fr, cf = frames(cyc, fx, feet, fh * 1.02, "fd")
            body += f'<g class="pop" style="animation-delay:.15s">{fr}</g>'
            css += cf
        else:
            body += (f'<g class="pop" style="animation-delay:.15s"><g class="hop"><image href="{uri}" x="{fx - fw / 2:.1f}" y="{feet - fhh:.1f}" '
                     f'width="{fw:.1f}" height="{fhh:.1f}"/></g></g>')
            css += HOP
        if "owl" in h:  # Foldy Freeze's real owl: asleep, peeks, sleeps again
            ox, oyy, oh = h["owl"]
            seq = [("owl_idle_shut", 3.0), ("owl_idle_half", .25), ("owl_idle", 1.2), ("owl_idle_half", .15), ("owl_idle_shut", 1.0)]
            fr, cf = frames(seq, ox, oyy - oy, oh, "ow")
            body += f'<ellipse cx="{ox}" cy="{oyy - oy - 2}" rx="{oh * .3:.0f}" ry="5" fill="#7a4a2e" opacity=".2"/>' + fr
            css += cf
    if "railing" in h:
        rx0, ry0, rx1, ry1 = h["railing"]
        im = plate_img(key, night).crop((round(rx0 * 1.5), round(ry0 * 1.5), round(rx1 * 1.5), round(ry1 * 1.5)))
        buf = io.BytesIO()
        im.save(buf, "JPEG", quality=88)
        body += (f'<image href="data:image/jpeg;base64,{base64.b64encode(buf.getvalue()).decode()}" x="{rx0}" y="{ry0 - oy}" '
                 f'width="{rx1 - rx0}" height="{ry1 - ry0}" preserveAspectRatio="none"/>')
    seam = h["sky"] if part else None
    d_, c_ = season_decor(season, oy, *((PX0 + 50, PX1 - 50) if phone else (90, 1110)), phone=phone, part=part, seam=seam)
    body += d_
    css += c_
    if "hover" in h and not phone:
        hx, hy, hh = h["hover"]
        if x0 <= hx < x1:  # only the slice that holds the duck draws it
            g, c3 = duck_hover(hx, hy - oy, hh)
            body += g
            css += c3
    elif "duck" in h and not phone and part != "ground":
        d = h["duck"]
        g, c3 = duck_flight(d["y"] - oy, d["h"], d["dur"])
        body += g
        css += c3
    return doc, body, css


def hero(key, season="none", night=False, vb=None, part=None):
    h = HEROES[key]
    H, oy = h["H"], h["oy"]
    vb = vb or (0, W)
    doc, sc, css = scene(key, season, night, vb, oy, part=part)
    if part:
        vb = (vb[0], vb[1]) + ((0, h["sky"]) if part == "sky" else (h["sky"], H))
    css += POP + "@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}.bob{animation:bob 3.4s ease-in-out infinite}"
    body = f'<clipPath id="hc"><rect width="{W}" height="{H}" rx="24"/></clipPath><g clip-path="url(#hc)">' + sc
    ink_t, halo = ("#2b2d5b", "#fffaf0") if not night else ("#fff6e6", "#26305e")
    if part == "ground":
        pass
    elif h.get("banner"):
        b, c2 = banner_plane(doc, 600, 200)
        body += b + f'<g class="drop" style="animation-delay:2.2s">' + ribbon(doc, 600, 262, night) + "</g>"
        css += c2
    else:
        ny = h["title"]
        body += '<g class="drop">' + halo_text(doc, "Paul Nguyen", BALOO, 76, 600, ny, ink_t, halo, 9, "middle")
        body += ribbon(doc, 600, ny + 22, night) + "</g>"
    body += "</g>"
    label = ("Paul Nguyen, mobile engineer, founder of Foldy World and maker of the Foldy universe. "
             f"{h['name']}: Foldy waves from the middle of the little worlds he builds.")
    return svg(doc, W, H, body, label, css, vb=vb)


def hero_phone(key, season="none", night=False):
    """Portrait hero for phones: the middle of the plate, Foldy big, the name large, no world labels."""
    h = HEROES[key]
    po = h["phone"]["oy"]
    s = PW / (PX1 - PX0)
    doc, sc, css = scene(key, season, night, (PX0, PX1), po, phone=True)
    css += POP
    body = (f'<clipPath id="hp"><rect width="{PW}" height="{PH}" rx="28"/></clipPath><g clip-path="url(#hp)">'
            f'<g transform="scale({s:.5f}) translate({-PX0} 0)">{sc}</g>')
    g, c3 = duck_flight(h["phone"]["duck"], 104, 11, x0=-200, x1=PW + 60, park=470, cls="dkp")
    body += g
    css += c3
    ink_t, halo = ("#2b2d5b", "#fffaf0") if not night else ("#fff6e6", "#26305e")
    body += '<g class="drop">' + halo_text(doc, "Paul Nguyen", BALOO, 82, PW / 2, 104, ink_t, halo, 10, "middle")
    body += ribbon(doc, PW / 2, 128, night, size=21) + "</g></g>"
    return svg(doc, PW, PH, body, "Paul Nguyen, mobile engineer and founder of Foldy World, with Foldy.", css)


THIN = ('<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="1" viewBox="0 0 1000 1"><title></title></svg>')


# ================================================================== small parts
BTN_ICON = {"peekafold.com": "btn_book", "App Store": "btn_phone", "Google Play": "btn_play", "Foldy World": "btn_globe"}


def button(label, dot):
    doc = Doc()
    f, size = BALOO_S, 21
    tw = font(f).width(label, size)
    ic = BTN_ICON.get(label)
    has = ic and (SPR / f"{ic}.png").exists()
    tx = 59 if has else 46
    w, h = int(tw + tx + 30), 60
    body = (f'<g filter="url(#tag)"><rect x="6" y="6" width="{w - 12}" height="{h - 20}" rx="20" fill="{PAPER}"/></g>'
            f'<rect x="6.75" y="6.75" width="{w - 13.5}" height="{h - 21.5}" rx="19.25" fill="none" stroke="{LINE}" stroke-width="1.5"/>')
    if has:
        _, iw0, _ = spr(ic, h=30)
        pic, _, _ = place(ic, 34, 41.5, **({"w": 36} if iw0 > 36 else {"h": 30}))
        body += f'<g class="wg">{pic}</g>'
    else:
        body += f'<circle cx="30" cy="26" r="7" fill="{dot}"/>'
    body += doc.text(label, f, size, tx, 33.5, INK)
    css = ("@keyframes wg{0%,100%{transform:rotate(-5deg)}50%{transform:rotate(5deg)}}"
           ".wg{transform-box:fill-box;transform-origin:50% 80%;animation:wg 3.2s ease-in-out infinite}")
    return svg(doc, w, h, body, label, css), w
    return svg(doc, w, h, body, label), w


BUTTONS = [("site", "peekafold.com", C["bubblegum"]), ("appstore", "App Store", C["sky"]), ("play", "Google Play", C["mint"]),
           ("foldyworld", "Foldy World", C["tangerine"])]


def card_bg(w, h, col=None, r=28, pad=14):
    s = f'<g filter="url(#card)"><rect x="{pad}" y="{pad - 4}" width="{w - 2 * pad}" height="{h - 2 * pad}" rx="{r}" fill="{CARD}"/></g>'
    s += f'<rect x="{pad + .75}" y="{pad - 3.25}" width="{w - 2 * pad - 1.5}" height="{h - 2 * pad - 1.5}" rx="{r - .75}" fill="none" stroke="{col or LINE}" stroke-opacity="{.6 if col else 1}" stroke-width="{2 if col else 1.5}"/>'
    return s


def place(name, x, y, w=None, h=None, anchor="bottom-center", cls=None, style=""):
    """Sprite placed by its bottom-centre (default)."""
    uri, iw, ih = spr(name, w, h)
    if anchor == "bottom-center":
        px, py = x - iw / 2, y - ih
    else:
        px, py = x, y
    c = f' class="{cls}"' if cls else ""
    st = f' style="{style}"' if style else ""
    return f'<image{c}{st} href="{uri}" x="{px:.1f}" y="{py:.1f}" width="{iw:.1f}" height="{ih:.1f}"/>', iw, ih


# ================================================================== poster hero (owner's pick 2026-12-28)
# One cast poster that does not depend on how many games exist: the team jumps on a paper sunburst, a season dresses
# the whole team (sprites/team_<season>_<who>.png), the day/night plate swaps the sky. The apps sit in a dock below.
PW, PH = 1200, 675
TEAM = dict(owl=(168, 292, 222), frog=(300, 452, 200), kitten=(186, 640, 168), bunny=(940, 540, 262), foldy=(600, 628, 468))
PARTICLE = dict(none="confetti", christmas="decor_snowflake", tet="decor_blossom", midautumn="decor_starlantern",
                halloween="decor_bat")


def team(season, who):
    name = f"team_{season}_{who}"
    return name if (SPR / f"{name}.png").exists() else f"team_none_{who}"


def poster_hero(season="none", night=False):
    doc = Doc()
    w, h = PW, PH
    plate = Image.open(ROOT / "gen5" / ("poster_night.jpg" if night else "poster_day.jpg")).convert("RGB")
    plate = plate.resize((w * 2, h * 2), Image.LANCZOS)
    buf = io.BytesIO()
    plate.save(buf, "JPEG", quality=84)
    body = (f'<clipPath id="pc"><rect width="{w}" height="{h}" rx="28"/></clipPath><g clip-path="url(#pc)">'
            f'<image href="data:image/jpeg;base64,{base64.b64encode(buf.getvalue()).decode()}" width="{w}" height="{h}"/>')
    css = ("@keyframes jp{0%,22%,78%,100%{transform:translateY(0)}50%{transform:translateY(-34px)}}"
           ".jp{animation:jp 1.8s cubic-bezier(.4,0,.6,1) infinite}"
           "@keyframes fa{0%,22%{visibility:hidden}22.01%,77.99%{visibility:visible}78%,100%{visibility:hidden}}"
           "@keyframes fb{0%,22%{visibility:visible}22.01%,77.99%{visibility:hidden}78%,100%{visibility:visible}}"
           ".fa{animation:fa 1.8s steps(1,end) infinite}.fb{animation:fb 1.8s steps(1,end) infinite}"
           "@keyframes ow{0%,100%{transform:translateY(0) rotate(-3deg)}50%{transform:translateY(-14px) rotate(3deg)}}"
           ".ow{transform-box:fill-box;transform-origin:50% 100%;animation:ow 2.4s ease-in-out infinite}"
           "@keyframes fr{0%,40%,100%{transform:translateY(0) scale(1,1)}10%{transform:translateY(0) scale(1.06,.92)}"
           "25%{transform:translateY(-38px) scale(.96,1.05)}}"
           ".fr{transform-box:fill-box;transform-origin:50% 100%;animation:fr 2.2s ease-in-out infinite;animation-delay:.5s}"
           "@keyframes kt{0%,100%{transform:translateY(0) rotate(0)}30%{transform:translateY(-10px) rotate(-4deg)}"
           "60%{transform:translateY(-6px) rotate(3deg)}}"
           ".kt{transform-box:fill-box;transform-origin:50% 100%;animation:kt 3.2s ease-in-out infinite}"
           "@keyframes bn{0%,100%{transform:rotate(-4deg)}50%{transform:rotate(4deg) translateY(-8px)}}"
           ".bn{transform-box:fill-box;transform-origin:50% 100%;animation:bn 2.6s ease-in-out infinite}"
           "@keyframes dx{0%{transform:translateX(-330px)}100%{transform:translateX(1530px)}}"
           ".dx{animation:dx 15s linear infinite}"
           "@keyframes dy{0%,100%{transform:translateY(0) rotate(-3deg)}50%{transform:translateY(-22px) rotate(3deg)}}"
           ".dy{transform-box:fill-box;transform-origin:center;animation:dy 2s ease-in-out infinite}"
           "@keyframes fall{0%{transform:translateY(-80px) rotate(0)}100%{transform:translateY(760px) rotate(360deg)}}"
           ".pf{transform-box:fill-box;transform-origin:center;animation:fall linear infinite}"
           "@keyframes tw{0%,100%{opacity:.25}50%{opacity:1}}.tw{animation:tw 2.4s ease-in-out infinite}")
    import random as _r
    rnd = _r.Random(7)
    if night:
        for i in range(26):
            x, y = rnd.uniform(30, w - 30), rnd.uniform(20, h * .55)
            body += f'<circle class="tw" style="animation-delay:{-rnd.uniform(0, 2.4):.2f}s" cx="{x:.0f}" cy="{y:.0f}" r="{rnd.uniform(1.4, 2.8):.1f}" fill="#fff4d6"/>'
    # falling season bits (confetti on ordinary days)
    kind = PARTICLE.get(season, "confetti")
    cols = ["#ff8fab", "#ffd166", "#8fd694", "#b39cff", "#ff9f68", "#ffffff"]
    for i in range(16):
        x = 40 + i * (w - 80) / 15 + rnd.uniform(-25, 25)
        dur, dl = rnd.uniform(9, 15), -rnd.uniform(0, 15)
        if kind == "confetti":
            sz = rnd.uniform(9, 14)
            el = f'<rect x="{x:.0f}" y="0" width="{sz:.0f}" height="{sz * .55:.0f}" rx="2" fill="{cols[i % 6]}"/>'
        else:
            sz = rnd.uniform(22, 34) if kind != "decor_starlantern" else rnd.uniform(34, 48)
            uri, iw, ih = spr(kind, h=sz)
            el = f'<image href="{uri}" x="{x:.0f}" y="0" width="{iw:.1f}" height="{ih:.1f}" opacity=".9"/>'
        body += f'<g class="pf" style="animation-duration:{dur:.1f}s;animation-delay:{dl:.1f}s">{el}</g>'
    # title: cream paper letters on a navy layer, then the pill
    title, tag = "Paul Nguyen", "Mobile engineer  \u00b7  Founder of Foldy World"
    ts = 104
    navy, cream = "#2b2d5b", "#fff1d6"
    t_back = doc.text(title, BALOO, ts, w / 2, 122, navy, "middle")
    t_back = t_back.replace('<g fill="#2b2d5b"', f'<g fill="{navy}" stroke="{navy}" stroke-width="{18 / (ts / font(BALOO).upem):.0f}" stroke-linejoin="round"', 1)
    body += (f'<g style="filter:drop-shadow(0 6px 6px rgba(30,30,80,.35))">{t_back}</g>'
             + doc.text(title, BALOO, ts, w / 2, 122, cream, "middle"))
    tw_ = font(BALOO_S).width(tag, 27) + 56
    body += (f'<g filter="url(#tag)"><rect x="{w / 2 - tw_ / 2:.0f}" y="146" width="{tw_:.0f}" height="48" rx="24" fill="{cream}" stroke="{navy}" stroke-width="3"/></g>'
             + doc.text(tag, BALOO_S, 27, w / 2, 179, navy, "middle"))
    # the team (back to front)
    def put(who, cls, delay=0.0):
        x, y, hh = TEAM[who]
        uri, iw, ih = spr(team(season, who), h=hh)
        return (f'<g class="{cls}" style="animation-delay:{delay:.2f}s"><image href="{uri}" x="{x - iw / 2:.1f}" y="{y - ih:.1f}" '
                f'width="{iw:.1f}" height="{ih:.1f}"/></g>')
    body += put("owl", "ow") + put("frog", "fr") + put("bunny", "bn", -.7) + put("kitten", "kt", -1.1)
    ud, dw, dh = spr(team(season, "duck"), h=150)  # top right, bobbing on its plane like the others
    body += f'<g class="dy"><image href="{ud}" x="{1030 - dw / 2:.1f}" y="{250 - dh:.1f}" width="{dw:.1f}" height="{dh:.1f}"/></g>'
    fx, fy, fh = TEAM["foldy"]
    ua, aw, ah = spr(team(season, "foldy_a"), h=fh * .84)
    ub, bw, bh = spr(team(season, "foldy_b"), h=fh * .86)
    body += (f'<g class="jp"><g class="fa"><image href="{ua}" x="{fx - aw / 2:.1f}" y="{fy - ah - 18:.1f}" width="{aw:.1f}" height="{ah:.1f}"/></g></g>'
             f'<g class="fb"><image href="{ub}" x="{fx - bw / 2:.1f}" y="{fy - bh:.1f}" width="{bw:.1f}" height="{bh:.1f}"/></g>')
    body += "</g>"
    return svg(doc, w, h, body, "Paul Nguyen, mobile engineer, founder of Foldy World: Foldy and friends jumping for joy.", css)


DOCK = [("peekafold", "Peekafold", "site"), ("frenzy", "Frenzy", "frenzy_web"), ("freeze", "Freeze", "freeze_web"),
        ("boom", "Boom", "boom_web"), ("quack", "Quack", "quack_web"), ("stack", "Stack", "stack_web"),
        ("peel", "Peel", "peel_web"), ("planet", "Planet", "planet_web"), ("toons", "Toons", "youtube")]


def dock_tile(i, narrow=False):
    key, label, _ = DOCK[i]
    doc = Doc()
    w, h, s = 132, 158, 100
    body = app_tile(key, (w - s) / 2, 12, s) + doc.text(label, BALOO_S, 21, w / 2, 146, INK, "middle")
    return svg(doc, w, h, body, label)


# ================================================================== section headers
SECTIONS = dict(
    now=("", "Now folding", "What is on my desk this week. Updated every day.", "peek", C["mint"]),
    universe=("01", "The Foldy universe", "One papercraft hippo, many worlds.", "stargazer", C["bubblegum"]),
    shipped=("02", "Shipped", (f"From the first fold to {NUM[len(LIVE)]} apps on the App Store." if len(LIVE) >= 7 else
                               f"From the first fold to {NUM[len(LIVE)]} apps live and {NUM[7 - len(LIVE)]} in App Review."), "flag", C["lilac"]),
    stack=("03", "Built with", "Whatever the idea needs. Mostly mobile.", "builder", C["sky"]),
    upstream=("04", "Upstream", "I give back to the tools I build with.", "giving", C["tangerine"]),
    activity=("05", "Activity", "What I folded this year.", "laptop", C["mint"]),
    hello=("06", "Say hello", "Ideas, partnerships, or just a paper crane.", "mail", C["bubblegum"]),
)


HEADER_STYLE = _os.environ.get("HEADER_STYLE", "band")
HEADER_STYLES = {"band": "Paper band", "hills": "Paper hills", "tape": "Washi label", "bunting": "Bunting"}


def header(key, narrow=False, style=None):
    """Section header on a full-width coloured paper band; four looks to pick from (HEADER_STYLE)."""
    from common import torn
    style = style or HEADER_STYLE
    num, title, sub, pose, col = SECTIONS[key]
    doc = Doc()
    w = MW if narrow else W
    H = 190 if narrow else 156
    bx, by, bw, bh = 14, 22, w - 28, H - 36
    tint = TINT[col]
    deep = DEEP[col]
    css = FLOAT
    body = ""
    clip = f'<clipPath id="hb"><rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="24"/></clipPath>'
    if style == "band":
        body += clip + f'<g filter="url(#lift)"><path d="{torn(bx, by, bw, bh, amp=3.2, step=12, seed=len(key), edges="b")}" fill="{tint}"/></g>'
        body += f'<g clip-path="url(#hb)"><circle cx="{w - 150}" cy="{by + bh / 2}" r="{bh * .9:.0f}" fill="{col}" opacity=".22"/></g>'
        import random
        r = random.Random(key)
        for j in range(9):
            cx, cy = r.uniform(w * .52, w - 260), r.uniform(by + 16, by + bh - 16)
            c_ = r.choice([col, C["lemon"], C["bubblegum"], C["sky"]])
            if j % 3 == 0:
                body += f'<rect x="{cx:.0f}" y="{cy:.0f}" width="9" height="9" rx="2" fill="{c_}" transform="rotate({r.randint(0, 80)} {cx:.0f} {cy:.0f})" opacity=".8"/>'
            elif j % 3 == 1:
                body += f'<circle cx="{cx:.0f}" cy="{cy:.0f}" r="4.5" fill="{c_}" opacity=".8"/>'
            else:
                body += f'<path d="M{cx:.0f} {cy:.0f} q6 -8 12 0 t12 0" fill="none" stroke="{c_}" stroke-width="3" stroke-linecap="round" opacity=".8"/>'
    elif style == "hills":
        body += clip + f'<linearGradient id="hg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{_mix(tint, "#ffffff" if not DARK else CARD, .45)}"/><stop offset="1" stop-color="{tint}"/></linearGradient>'
        body += f'<g filter="url(#lift)"><rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="24" fill="url(#hg)"/></g><g clip-path="url(#hb)">'
        yb = by + bh
        body += f'<path d="M{bx} {yb - 26} Q{w * .25} {yb - 58} {w * .5} {yb - 34} T{w} {yb - 50} V{yb} H{bx}z" fill="{col}" opacity=".28"/>'
        body += f'<path d="M{w * .45} {yb} Q{w * .7} {yb - 70} {w} {yb - 40} V{yb}z" fill="{col}" opacity=".5"/>'
        cl = "#ffffff" if not DARK else "#ffffff"
        for (cx, cy, k_) in [(w * .55, by + 34, 1), (w * .72, by + 22, .7)]:
            body += f'<g opacity="{.85 if not DARK else .14}" fill="{cl}"><ellipse cx="{cx}" cy="{cy}" rx="{34 * k_}" ry="{11 * k_}"/><circle cx="{cx - 10 * k_}" cy="{cy - 8 * k_}" r="{12 * k_}"/><circle cx="{cx + 10 * k_}" cy="{cy - 10 * k_}" r="{15 * k_}"/></g>'
        body += "</g>"
    elif style == "tape":
        pat = f'<pattern id="st" width="22" height="22" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><rect width="9" height="22" fill="{col}" opacity=".16"/></pattern>'
        body += clip + pat + f'<g filter="url(#lift)"><rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="24" fill="{tint}"/></g>'
        body += f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="24" fill="url(#st)"/>'
        lw_ = font(BALOO).width(title, 50 if narrow else 40) + (150 if num else 120)
        lw_ = max(lw_, font(NUNITO).width(sub, 17) + 110) if not narrow else lw_
        lx, ly, lh = 40, by + 14, bh - 28
        body += (f'<g transform="rotate(-1.2 {lx} {ly})"><g filter="url(#lift)"><path d="{torn(lx, ly, lw_, lh, amp=2.6, step=10, seed=3, edges="lr")}" fill="{PAPER if DARK else "#fffdf6"}"/></g>'
                 f'<rect x="{lx - 18}" y="{ly - 10}" width="62" height="22" fill="{col}" opacity=".75" transform="rotate(-24 {lx} {ly})"/>'
                 f'<rect x="{lx + lw_ - 44}" y="{ly + lh - 14}" width="62" height="22" fill="{col}" opacity=".75" transform="rotate(-24 {lx + lw_} {ly + lh})"/></g>')
    else:  # bunting
        body += clip + f'<g filter="url(#lift)"><rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="24" fill="{tint}"/></g><g clip-path="url(#hb)">'
        pal = [C["bubblegum"], C["lemon"], C["sky"], C["mint"], C["tangerine"], C["lilac"]]
        n = 13 if not narrow else 8
        x0, x1 = w * .42, w - 30
        y0 = by + 4
        sag = 16
        body += f'<path d="M{x0} {y0} Q{(x0 + x1) / 2} {y0 + sag * 2} {x1} {y0}" fill="none" stroke="{deep}" stroke-width="1.6" opacity=".6"/>'
        for j in range(n):
            t0, t1 = (j + .12) / n, (j + .88) / n
            def at(t):
                return x0 + (x1 - x0) * t, y0 + sag * 4 * t * (1 - t)
            (ax, ay), (bx2, by2) = at(t0), at(t1)
            mx, my = (ax + bx2) / 2, (ay + by2) / 2 + 26
            body += f'<path d="M{ax:.1f} {ay:.1f} L{bx2:.1f} {by2:.1f} L{mx:.1f} {my:.1f}z" fill="{pal[j % 6]}" opacity=".9"/>'
        body += "</g>"
    # title block
    tx = 46
    cy = by + bh / 2
    if num:
        body += f'<path d="M{tx} {cy} l27 -27 l27 27 l-27 27z" fill="{C["lemon"]}"/>' + doc.text(num, BALOO, 23, tx + 27, cy + 8.2, "#2b2d5b", "middle")
        tx += 70
    else:
        body += (f'<circle cx="{tx + 11}" cy="{cy}" r="11" fill="{C["mint"]}" opacity=".35" class="ping"/>'
                 f'<circle cx="{tx + 11}" cy="{cy}" r="6" fill="#1f9d6b"/>')
        tx += 34
    tink = INK
    if narrow:
        ts = 52
        while font(BALOO).width(title, ts) > w - tx - 190:
            ts -= 1
        body += doc.text(title, BALOO, ts, tx, cy + ts * .34, tink)
    else:
        body += doc.text(title, BALOO, 40, tx, cy - 2, tink) + doc.text(sub, NUNITO, 17, tx + 1, cy + 26, SUB)
    ph = bh + 22
    _, fw0, _ = spr(pose, h=ph)
    body += f'<ellipse cx="{w - 40 - fw0 / 2:.0f}" cy="{by + bh - 4}" rx="{fw0 * .3:.0f}" ry="5" fill="{deep}" opacity=".18"/>'
    if (SPR / f"{pose}_blink.png").exists():  # a blink now and then (sometimes a double blink)
        b_ = f"{pose}_blink"
        f_, c_ = frames([(pose, 3.2), (b_, .13), (pose, 2.6), (b_, .12), (pose, .14), (b_, .12)], w - 40 - fw0 / 2, by + bh - 2, ph, "hk")
        body += f'<g class="fl">{f_}</g>'
        css += c_
    else:
        pic, fw, fh = place(pose, w - 40 - fw0 / 2, by + bh - 2, h=ph)
        body += f'<g class="fl">{pic}</g>'
    css += "@keyframes ping{0%{transform:scale(.6);opacity:.6}100%{transform:scale(1.8);opacity:0}}.ping{transform-box:fill-box;transform-origin:center;animation:ping 1.8s ease-out infinite}"
    return svg(doc, w, H, body, f"{num} {title}. {sub}".strip(), css)


# ================================================================== about
STATS = [(str(len(LIVE)), "APPS LIVE"), ("7", "APP LANGUAGES"), ("60+", "OSS PROJECTS"), (f"{DATA['calendar']['total'] / 1000:.1f}k", "CONTRIBUTIONS")]
ABOUT_LINE = "I love making apps, start to finish."
ABOUT_BODY_OLD = ("I build mobile apps end to end: the engine, the art pipeline, the store pages. Swift, Kotlin, React Native, "
              "Godot or the web, whatever the idea needs. Right now that idea is Peekafold, pop-up books for ages 3 to 5, "
              "and the Foldy universe around it.")


ABOUT_BODY = ("Engine, art pipeline, store pages: I enjoy every part of it. Swift, Kotlin, React Native, Godot or the web, "
              "whatever the idea needs. I founded Foldy World: Peekafold, pop-up books for ages 3 to 5, and the Foldy games around it.")


def paul_waving(x, y, h, name="pw"):
    """Paper Paul, bottom-centred at (x, y), h tall, waving gently: the raised forearm is a separate cut-out that
    rotates about the elbow (smooth, no frame swaps). Returns (svg, css)."""
    full = Image.open(SPR / "paul_body.png")
    k = h / full.height
    w = full.width * k
    x0, y0 = x - w / 2, y - h
    ub, _, _ = spr("paul_body", h=h)
    bx0, by0, bx1, by1 = map(int, (SPR / "paul_arm.txt").read_text().split(","))
    ua, _, _ = spr("paul_arm", w=(bx1 - bx0) * k)
    px, py = x0 + 410 * k, y0 + 507 * k
    g = (f'<image href="{ub}" x="{x0:.1f}" y="{y0:.1f}" width="{w:.1f}" height="{h:.1f}"/>'
         f'<g class="{name}"><image href="{ua}" x="{x0 + bx0 * k:.1f}" y="{y0 + by0 * k:.1f}" width="{(bx1 - bx0) * k:.1f}" height="{(by1 - by0) * k:.1f}"/></g>')
    css = (f"@keyframes {name}{{0%,100%{{transform:rotate(-3deg)}}50%{{transform:rotate(6deg)}}}}"
           f".{name}{{transform-origin:{px:.1f}px {py:.1f}px;animation:{name} 1.9s ease-in-out infinite}}")
    return g, css


def about(narrow=False):
    doc = Doc()
    if not narrow:
        x = 64
        lines = doc.wrap(ABOUT_BODY, NUNITO, 19, 610)
        sy = 246 + len(lines) * 29 + 44
        pad = 62  # the same air above the eyebrow and below the stat labels
        top = 10
        bottom = sy + 24 + pad
        w, h = W, bottom + 18
        body = card_bg(w, h, r=30)
        body += doc.text("ABOUT ME", BALOO, 19, x, top + pad + 14, DEEP[C["lilac"]], tracking=0.14)
        body += doc.text("Hi, I'm Paul.", BALOO, 68, x, 158, INK)
        body += doc.text(ABOUT_LINE, BALOO_S, 30, x, 202, SUB)
        t, n = wrap_text(doc, ABOUT_BODY, NUNITO, 19, x, 246, 610, 29, SUB)
        body += t
        for i, (v, l) in enumerate(STATS):
            sx = x + i * 160
            if i:
                body += f'<rect x="{sx - 22}" y="{sy - 40}" width="1.5" height="62" fill="{LINE}"/>'
            body += doc.text(v, BALOO, 44, sx, sy, INK) + doc.text(l, BALOO, 15, sx + 1, sy + 24, SUB, tracking=0.1)
        cy = (top + bottom) / 2
        body += f'<circle cx="960" cy="{cy:.0f}" r="170" fill="{C["sky"]}" opacity=".18"/><circle cx="960" cy="{cy:.0f}" r="122" fill="{C["lemon"]}" opacity=".16"/>'
        pic, cw = paul_waving(960, cy + 186, 372)
        body += f'<g class="pop" style="animation-delay:.1s">{pic}</g>'
        return svg(doc, w, h, body, "About Paul: mobile engineer, founder of Foldy World. " + ABOUT_LINE + " " + ABOUT_BODY, POP + cw)
    w, h = MW, 1060
    body = card_bg(w, h, r=30)
    body += f'<circle cx="{w / 2}" cy="230" r="176" fill="{C["sky"]}" opacity=".18"/>'
    pic, cw = paul_waving(w / 2, 410, 356)
    body += pic
    x = 50
    body += doc.text("ABOUT ME", BALOO, 26, x, 480, DEEP[C["lilac"]], tracking=0.12)
    body += doc.text("Hi, I'm Paul.", BALOO, 72, x, 556, INK)
    body += doc.text(ABOUT_LINE, BALOO_S, 31, x, 604, SUB)
    t, n = wrap_text(doc, "Engine, art, store pages: I enjoy every part. I founded Foldy World: Peekafold and the Foldy games.", NUNITO, 27, x, 654, w - 100, 39, SUB)
    body += t
    sy = 654 + n * 39 + 70
    for i, (v, l) in enumerate(STATS):
        sx, yy = x + (i % 2) * 280, sy + (i // 2) * 110
        body += doc.text(v, BALOO, 56, sx, yy, INK) + doc.text(l, BALOO, 19, sx + 2, yy + 32, MUTE, tracking=0.1)
    return svg(doc, w, h, body, "About Paul: mobile engineer, founder of Foldy World. " + ABOUT_LINE, cw)


# ================================================================== now folding (live)
# the owner edits these three lines (data/now.json in the profile repo)
NOW_DESK = ["Five Foldy games: Android, in closed testing", "Peekafold: Rain or Shine + My Busy Day",
            "Stack 2.0 + three more games: on the workbench"]


def app_tile(key, x, y, s, cls="", delay=0.0, dim=False):
    """An app icon as a paper tile: rounded, cream border, soft shadow; (x, y) = top-left, s = size; dim = still in review."""
    uri, _, _ = spr(f"app_{key}", w=s)
    r = s * .23
    cid = f"ap{key}{int(x)}{int(y)}"
    if dim:  # resting and faded: not out yet
        cls, delay = "", 0.0
    op = ' opacity=".45"' if dim else ""
    return (f'<g class="{cls}" style="animation-delay:{delay:.2f}s"{op}><g filter="url(#tag)"><rect x="{x - 3:.1f}" y="{y - 3:.1f}" width="{s + 6:.1f}" height="{s + 6:.1f}" rx="{r + 3:.1f}" fill="{PAPER}"/></g>'
            f'<clipPath id="{cid}"><rect x="{x:.1f}" y="{y:.1f}" width="{s:.1f}" height="{s:.1f}" rx="{r:.1f}"/></clipPath>'
            f'<image clip-path="url(#{cid})" href="{uri}" x="{x:.1f}" y="{y:.1f}" width="{s:.1f}" height="{s:.1f}"/></g>')


def date_span(a, b):
    """"Dec 26" for one day, "Dec 26–31" or "Dec 30 – Jan 2" for several."""
    a, b = fmt_date(a), fmt_date(b)
    return a if a == b else (a + "–" + b.split()[-1] if a.split()[0] == b.split()[0] else a + " – " + b)


def review_state():
    """What the middle of the Now card shows: the games still with Apple, the new ones just out, or Peekafold."""
    import datetime as dt
    pending = [(k, n) for k, n in NEW_GAMES if k not in LIVE]
    out = [(k, n) for k, n in NEW_GAMES if k in LIVE]
    if pending and out:  # some are out, the rest still with Apple: lead with the news, dim the waiting tiles
        rels = sorted(LIVE[k].get("released", SENT_TO_REVIEW) for k, _ in out)
        return dict(kind="new", keys=[k for k, _ in out + pending], dim=[k for k, _ in pending], eyebrow="NEW ON THE APP STORE",
                    title=plus([n for _, n in out]), sub=f"Live since {date_span(rels[0], rels[-1])}",
                    sub2=f"{plus([n for _, n in pending])}: in App Review")
    if pending:
        names = [n for _, n in pending]
        return dict(kind="review", keys=[k for k, _ in pending], eyebrow="IN APP REVIEW",
                    title=f"{NUM[len(pending)].capitalize()} new game{'s' if len(pending) > 1 else ''}",
                    sub=(", ".join(names[:-1]) + " and " + names[-1]) if len(names) > 1 else names[0],
                    sub2=f"Sent to Apple on {fmt_date(SENT_TO_REVIEW)}")
    rel = max(LIVE[k].get("released", "2000-01-01") for k, _ in NEW_GAMES)
    if (dt.date.fromisoformat(DATA["generated"][:10]) - dt.date.fromisoformat(rel)).days <= 21:
        return dict(kind="new", keys=[k for k, _ in NEW_GAMES], eyebrow="NEW ON THE APP STORE", title="Four new games",
                    sub="Boom, Stack, Peel and Quack", sub2=f"Live since {fmt_date(rel)}")
    a = DATA["appstore"]
    return dict(kind="peek", keys=[], eyebrow="PEEKAFOLD ON THE APP STORE", title=f"Version {a['version']}",
                sub=f"Updated {fmt_date(a['updated'])}  ·  live since {fmt_date(a['released'])}", sub2="Also on Google Play")


def now_alt():
    t, rv = DATA["toons"]["latest"], review_state()
    mid = (f"{rv['title']} in App Review: {rv['sub']}" if rv["kind"] == "review" else
           f"{rv['title']} on the App Store: {rv['sub']}" if rv["kind"] == "new" else f"Peekafold {DATA['appstore']['version']} on the App Store")
    if rv.get("dim"):
        mid += "; " + rv["sub2"]
    return f"Now folding: new Foldy Toon {t['title']}; {mid}; on my desk: " + "; ".join(NOW_DESK) + "."


def thumb_uri(w, ratio=4 / 3):
    im = Image.open(ROOT / "data" / "toon.jpg").convert("RGB")
    # oar2 is the Short's 9:16 cover; keep a 3:4 window around the middle
    ch = round(im.width * ratio)
    top = max(0, round(im.height * .47 - ch / 2))
    im = im.crop((0, top, im.width, top + ch))
    im = im.resize((w * 2, round(w * 2 * im.height / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=82)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode(), im.height / 2


def fmt_date(s):
    import datetime as dt
    d = dt.date.fromisoformat(s)
    return d.strftime("%b ") + str(d.day)


def now_card(narrow=False):
    doc = Doc()
    t = DATA["toons"]["latest"]
    rv = review_state()
    stamp = "Auto-updated " + fmt_date(DATA["generated"][:10])
    css = ("@keyframes pl{0%,100%{transform:scale(1)}50%{transform:scale(1.1)}}"
           ".pl{transform-box:fill-box;transform-origin:center;animation:pl 2.2s ease-in-out infinite}"
           "@keyframes tb{0%,100%{transform:translateY(0) rotate(-2deg)}50%{transform:translateY(-6px) rotate(2deg)}}"
           ".tb{transform-box:fill-box;transform-origin:50% 100%;animation:tb 2.6s ease-in-out infinite}")
    if not narrow:
        w, h = W, 330
        body = card_bg(w, h, r=28)
        tw_ = 176
        uri, th = thumb_uri(tw_)
        x, y = 46, 46
        body += (f'<clipPath id="tc"><rect x="{x}" y="{y}" width="{tw_}" height="{th:.0f}" rx="16"/></clipPath>'
                 f'<g filter="url(#tag)"><rect x="{x - 6}" y="{y - 6}" width="{tw_ + 12}" height="{th + 12:.0f}" rx="20" fill="{PAPER}"/></g>'
                 f'<image clip-path="url(#tc)" href="{uri}" x="{x}" y="{y}" width="{tw_}" height="{th:.1f}"/>'
                 f'<g class="pl"><circle cx="{x + tw_ / 2}" cy="{y + th / 2:.0f}" r="26" fill="#ffffff" opacity=".92"/>'
                 f'<path d="M{x + tw_ / 2 - 8} {y + th / 2 - 13:.0f} l22 13 l-22 13z" fill="#e5484d"/></g>')
        x1 = x + tw_ + 34
        body += doc.text("NEW FOLDY TOON", BALOO, 15, x1, 86, DEEP[C["mint"]], tracking=0.14)
        tsize = 34
        while font(BALOO).width(t["title"], tsize) > 230:
            tsize -= 1
        body += doc.text(t["title"], BALOO, tsize, x1, 128, INK) + doc.text(f"Out {fmt_date(t['date'])} on YouTube", NUNITO, 17, x1, 158, SUB)
        cta = "Watch  →"
        body += f'<rect x="{x1}" y="186" width="{font(BALOO_S).width(cta, 17) + 34:.0f}" height="36" rx="18" fill="{INK}"/>' + doc.text(cta, BALOO_S, 17, x1 + 17, 210, CARD)
        # 2 the new games with Apple (or just out), else Peekafold's version
        x2 = 560
        body += f'<rect x="{x2 - 30}" y="50" width="1.5" height="{h - 100}" fill="{LINE}"/>'
        if rv["keys"]:
            n = len(rv["keys"])
            s_, gap = (58, 12) if n <= 4 else (46, 9)
            for i, k in enumerate(rv["keys"]):
                body += app_tile(k, x2 + 2 + i * (s_ + gap), 150 - s_ - 6, s_, "tb", -i * .45, k in rv.get("dim", ()))
        else:
            ic, _, _ = place("icon3_phone", x2 + 32, 150, h=88)
            body += ic
        body += doc.text(rv["eyebrow"], BALOO, 15, x2, 186, DEEP[C["lilac"]], tracking=0.14)
        ts = 34
        while font(BALOO).width(rv["title"], ts) > 280:
            ts -= 1
        body += doc.text(rv["title"], BALOO, ts, x2, 226, INK)
        body += doc.text(rv["sub"], NUNITO, 16, x2, 254, SUB)
        body += doc.text(rv["sub2"], NUNITO, 16, x2, 278, SUB)
        # 3 desk
        x3 = 872
        body += f'<rect x="{x3 - 30}" y="50" width="1.5" height="{h - 100}" fill="{LINE}"/>'
        body += doc.text("ON MY DESK", BALOO, 15, x3, 86, DEEP[C["tangerine"]], tracking=0.14)
        for i, item in enumerate(NOW_DESK):
            yy = 128 + i * 56
            name, _, rest = item.partition(": ")
            body += f'<rect x="{x3}" y="{yy - 17}" width="20" height="20" rx="6" fill="{[C["tangerine"], C["mint"], C["bubblegum"]][i]}"/>'
            body += doc.text(name, BALOO_S, 20, x3 + 32, yy, INK) + doc.text(rest, NUNITO, 15, x3 + 32, yy + 22, SUB)
        body += doc.text(stamp, NUNITO, 13, w - 46, h - 30, MUTE, "end")
        return svg(doc, w, h, body, now_alt(), css)
    w, h = MW, 900
    body = card_bg(w, h, r=28)
    tw_ = 210
    uri, th = thumb_uri(tw_)
    x, y = 46, 46
    body += (f'<clipPath id="tc"><rect x="{x}" y="{y}" width="{tw_}" height="{th:.0f}" rx="18"/></clipPath>'
             f'<image clip-path="url(#tc)" href="{uri}" x="{x}" y="{y}" width="{tw_}" height="{th:.1f}"/>'
             f'<g class="pl"><circle cx="{x + tw_ / 2}" cy="{y + th / 2:.0f}" r="34" fill="#ffffff" opacity=".92"/>'
             f'<path d="M{x + tw_ / 2 - 10} {y + th / 2 - 17:.0f} l28 17 l-28 17z" fill="#e5484d"/></g>')
    x1 = x + tw_ + 34
    body += doc.text("NEW TOON", BALOO, 24, x1, 110, DEEP[C["mint"]], tracking=0.12)
    tl = doc.wrap(t["title"], BALOO, 48, w - x1 - 40)
    for i, ln in enumerate(tl):
        body += doc.text(ln, BALOO, 48, x1, 168 + i * 52, INK)
    body += doc.text(f"Out {fmt_date(t['date'])}", NUNITO, 28, x1, 168 + len(tl) * 52 + 4, SUB)
    y2 = y + th + 80
    body += doc.text(rv["eyebrow"] if rv["kind"] != "peek" else "ON THE APP STORE", BALOO, 24, x, y2, DEEP[C["lilac"]], tracking=0.12)
    if rv["keys"]:
        s_ = 104
        gap = (w - 2 * x - len(rv["keys"]) * s_) / max(1, len(rv["keys"]) - 1)
        for i, k in enumerate(rv["keys"]):
            body += app_tile(k, x + i * (s_ + gap), y2 + 28, s_, "tb", -i * .45, k in rv.get("dim", ()))
        body += doc.text(rv["title"], BALOO, 44, x, y2 + 196, INK)
        yd = y2 + 286
        if rv.get("dim"):
            body += doc.text(rv["sub2"], NUNITO, 28, x, y2 + 238, SUB)
            yd += 34
    else:
        body += doc.text(f"Peekafold {DATA['appstore']['version']}", BALOO, 48, x, y2 + 56, INK)
        yd = y2 + 136
    body += doc.text("ON MY DESK", BALOO, 24, x, yd, DEEP[C["tangerine"]], tracking=0.12)
    for i, item in enumerate(NOW_DESK[:2]):
        body += doc.text(item.split(": ")[0], BALOO_S, 32, x, yd + 50 + i * 46, INK)
    h = int(yd + 50 + 46 + 90)
    body = body.replace(card_bg(w, 900, r=28), card_bg(w, h, r=28), 1)
    body += doc.text(stamp, NUNITO, 20, w - 46, h - 40, MUTE, "end")
    return svg(doc, w, h, body, "Now folding.", css)


# ================================================================== universe cards
def _status(key):
    return "App Store · Android soon" if key in LIVE else "Coming soon · in App Review"


CARDS = [("Peekafold", "Pop-up books where every page is a game. No ads.", "App Store + Google Play", "reading", C["bubblegum"], "site"),
         ("Foldy Toons", "Short cartoons: Foldy, a book, and a lot of trouble.", "New episodes on YouTube", "director", C["sky"], "youtube"),
         ("Foldy Frenzy", "Swipe the way the arrow points. Fold it before the clock does.", _status("frenzy"), "folding", C["tangerine"], "frenzy_web"),
         ("Foldy Freeze", "Tiptoe to the cookie jar. Freeze when the owl wakes up.", _status("freeze"), "sneak", C["lilac"], "freeze_web"),
         ("Foldy Boom", "Pop marbles, feed the friends, then hear the burp.", _status("boom"), "boom", C["bubblegum"], "boom_web"),
         ("Foldy Stack", "Stack the snacks sky high. Then eat the lot.", _status("stack"), "stack", C["mint"], "stack_web"),
         ("Foldy Peel", "Peel the stickers in the right order. Dress up a friend.", _status("peel"), "peel", C["tangerine"], "peel_web"),
         ("Foldy Quack", "Hold to climb, let go to dive. A duck on a paper plane.", _status("quack"), "quack", C["sky"], "quack_web"),
         # not a Foldy game: its own art on the card, no Foldy; built for both stores, not sent in yet
         ("Planet Glow Up", "Steam it, squeeze it, peel it. A spa for grubby little planets.",
          "App Store · Android soon" if "planet" in LIVE else "Coming soon · iOS + Android", None, C["lilac"], "planet_web")]
# each card: its painted plate (gen4) and where Foldy stands, in plate pixels (1536 x 1024)
CARD_ART = {"Peekafold": dict(plate="card_peek2", foldy=(1000 + 150, 690, 400), shift=150),
            "Foldy Toons": dict(plate="card_toons2", foldy=(1010, 870, 480)),
            "Foldy Frenzy": dict(plate="card_frenzy", foldy=(1110, 905, 480)),
            "Foldy Freeze": dict(plate="card_freeze", foldy=(960, 935, 450), owl=(1395, 312, 185)),
            "Foldy Boom": dict(plate="card_boom", foldy=(930, 930, 430), frog=(1290, 925, 250)),
            "Foldy Stack": dict(plate="card_stack", foldy=(925, 950, 450)),
            "Foldy Peel": dict(plate="card_peel", foldy=(960, 948, 450)),
            "Foldy Quack": dict(plate="card_quack", foldy=(1000, 860, 390), duck=(1150, 400, 250)),
            "Planet Glow Up": dict(plate="card_planet")}
SHORT = {"Peekafold": "Pop-up books where every page is a game.", "Foldy Toons": "Short cartoons starring Foldy.",
         "Foldy Frenzy": "Fold it before the clock does.", "Foldy Freeze": "Tiptoe. Freeze. Grab the cookie.",
         "Foldy Boom": "Pop marbles. Feed the friends.", "Foldy Stack": "Stack it high. Eat it all.",
         "Foldy Peel": "Peel. Stick. Smile!", "Foldy Quack": "Hold to climb. Let go to dive.",
         "Planet Glow Up": "The spa for planets."}
CARD_Y0, CARD_Y1 = 70, 954  # plate rows kept (the crop)


@lru_cache(maxsize=None)
def card_plate(name, w, h, shift=0):
    im = Image.open(GEN.parent / "gen4" / f"{name}.png").convert("RGB")
    if shift:  # slide the scene right: repeat the calm left edge, drop the same width on the right
        wide = Image.new("RGB", (1536 + shift, 1024))
        wide.paste(im.crop((0, 0, 1, 1024)).resize((shift, 1024)), (0, 0))
        wide.paste(im, (shift, 0))
        im = wide.crop((0, 0, 1536, 1024))
    im = im.crop((0, CARD_Y0, 1536, CARD_Y1)).resize((round(w * 2), round(h * 2)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=86, method=6)
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()


def boom_anim(art, k, ox, oy, X, Y, Hh):
    """Foldy holds a marble, tosses it; it flies in an arc into the frog's open mouth; the frog burps a bubble, Foldy laughs."""
    T = 4.6
    f_, css = frames([("fr_boom_0", 1.2), ("fr_boom_1", .55), ("fr_boom_2", .85), ("fr_boom_3", 1.2), ("fr_boom_2", .14),
                      ("fr_boom_0", .66)], X, Y, Hh, "bm", ref="fr_boom_0")
    gx, gy, gh = art["frog"]
    FX, FY, FH = ox + gx * k, oy + (gy - CARD_Y0) * k, gh * k
    g_, c_ = frames([("fr_frog_0", 1.95), ("fr_frog_1", .7), ("fr_frog_0", 1.95)], FX, FY, FH, "fg", ref="fr_frog_0")
    css += c_
    # where the marble is in the toss frame (sprite fractions) and where the frog's mouth is
    rim = Image.open(SPR / "fr_boom_0.png")
    kk = Hh / rim.height
    b1 = Image.open(SPR / "fr_boom_1.png")
    mx0, my0 = X - b1.width * kk / 2 + .80 * b1.width * kk, Y - b1.height * kk + .135 * b1.height * kk
    fr0 = Image.open(SPR / "fr_frog_0.png")
    fk = FH / fr0.height
    mx1, my1 = FX, FY - fr0.height * fk * .5
    r = 7.5
    p0, p1 = 1.75 / T * 100, 2.3 / T * 100  # in flight between these (% of the loop)
    css += (f"@keyframes bmx{{0%,{p0:.2f}%{{transform:translateX(0);opacity:1}}{p1:.2f}%{{transform:translateX({mx1 - mx0:.1f}px);opacity:1}}"
            f"{p1 + .01:.2f}%,100%{{transform:translateX({mx1 - mx0:.1f}px);opacity:0}}}}"
            f".bmx{{animation:bmx {T}s linear infinite;opacity:0}}"
            f"@keyframes bmy{{0%,{p0:.2f}%{{transform:translateY(0);animation-timing-function:ease-out}}{(p0 + p1) / 2:.2f}%{{transform:translateY(-58px);animation-timing-function:ease-in}}"
            f"{p1:.2f}%,100%{{transform:translateY({my1 - my0:.1f}px)}}}}.bmy{{animation:bmy {T}s infinite}}"
            f"@keyframes bmv{{0%,{p0 - .01:.2f}%{{opacity:0}}{p0:.2f}%,{p1:.2f}%{{opacity:1}}{p1 + .01:.2f}%,100%{{opacity:0}}}}.bmv{{animation:bmv {T}s steps(1,end) infinite;opacity:0}}")
    marble = (f'<radialGradient id="mbg" cx=".35" cy=".3" r=".75"><stop offset="0" stop-color="#fff6c2"/><stop offset=".45" stop-color="#ffd23f"/>'
              f'<stop offset="1" stop-color="#e09a12"/></radialGradient>'
              f'<g class="bmv"><g class="bmx"><g class="bmy"><circle cx="{mx0:.1f}" cy="{my0:.1f}" r="{r}" fill="url(#mbg)" stroke="#fff3d6" stroke-width="1.6"/></g></g></g>')
    # the burp: three paper bubbles float up from the frog after the catch
    q0 = 2.75 / T * 100
    bub = ""
    for j, (bx, br, dl) in enumerate([(-8, 11, 0), (10, 8, .2), (-1, 6, .4)]):
        css += (f"@keyframes bb{j}{{0%,{q0:.2f}%{{transform:translateY(0) scale(.3);opacity:0}}{q0 + 3:.2f}%{{opacity:1}}"
                f"{q0 + 18:.2f}%{{opacity:.9}}{q0 + 28:.2f}%{{transform:translateY(-70px) scale(1.05);opacity:0}}100%{{opacity:0}}}}"
                f".bb{j}{{transform-box:fill-box;transform-origin:center;animation:bb{j} {T}s ease-out {dl}s infinite;opacity:0}}")
        bub += (f'<g class="bb{j}"><circle cx="{mx1 + bx:.1f}" cy="{my1 - 22:.1f}" r="{br}" fill="#ffffff" fill-opacity=".72" stroke="#ffffff" stroke-width="2"/>'
                f'<circle cx="{mx1 + bx - br * .35:.1f}" cy="{my1 - 22 - br * .35:.1f}" r="{br * .22:.1f}" fill="#ffffff"/></g>')
    shadow = f'<ellipse cx="{FX:.0f}" cy="{FY - 3:.0f}" rx="{FH * .34:.0f}" ry="{FH * .05:.0f}" fill="#1d1640" opacity=".22"/>'
    return f_ + shadow + g_ + bub + marble, css


def card_foldy(title, k, ox, oy):
    """Foldy (and the owl) on a card plate: k = display px per plate px, (ox, oy) = plate origin on the card."""
    art = CARD_ART[title]
    if "foldy" not in art:  # a game of its own: the plate is the whole picture
        return "", ""
    fx, fy, fh = art["foldy"]
    X, Y, Hh = ox + fx * k, oy + (fy - CARD_Y0) * k, fh * k
    out, css = f'<ellipse cx="{X:.0f}" cy="{Y - 3:.0f}" rx="{Hh * .28:.0f}" ry="{Hh * .04:.0f}" fill="#1d1640" opacity=".28"/>', ""
    if title == "Foldy Freeze":  # walks on tiptoe, freezes (shh) while the owl peeks
        seq = [("g_pass_a", .3), ("g_pass_c", .3)] * 6 + [("g_shh", 1.85)]
        f_, c_ = frames(seq, X, Y, Hh, "fz", ref="g_idle", bob=[(.3, 7)] * 12 + [(1.85, 0)])
        out += f_
        css += c_
        oxx, oyy, oh = art["owl"]
        oseq = [("owl_idle_shut", 3.5), ("owl_idle_half", .1), ("owl_idle", 1.6), ("owl_idle_half", .15)]
        f_, c_ = frames(oseq, ox + oxx * k, oy + (oyy - CARD_Y0) * k, oh * k, "oz")
        out += f_
        css += c_
    elif title == "Foldy Toons" and (SPR / "fr_director_0.png").exists():
        f_, c_ = frames([("fr_director_0", 1.4), ("fr_director_1", .9), ("fr_director_0", .5), ("fr_director_1", .9)], X, Y, Hh, "dr")
        out += f_
        css += c_
    elif title == "Foldy Frenzy" and (SPR / "fr_folding_3.png").exists():  # folds, blinks, shows off the crane
        f_, c_ = frames([("fr_folding_0", 1.5), ("fr_folding_1", .13), ("fr_folding_0", .9), ("fr_folding_2", .45),
                         ("fr_folding_3", .45), ("fr_folding_2", .45), ("fr_folding_3", 1.2)], X, Y, Hh, "fo", ref="fr_folding_0",
                        bob=[(1.5, 0), (.13, 0), (.9, 0), (.45, 8), (.45, 4), (.45, 8), (1.2, 3)])
        out += f_
        css += c_
    elif title == "Peekafold" and (SPR / "fr_reading_3.png").exists():  # reads, blinks, looks up and laughs
        f_, c_ = frames([("fr_reading_0", 1.6), ("fr_reading_1", .13), ("fr_reading_0", 1.0), ("fr_reading_2", 1.1),
                         ("fr_reading_3", .7), ("fr_reading_2", .5)], X, Y, Hh, "rd", ref="fr_reading_0")
        out += f_
        css += c_
    elif title == "Foldy Boom" and (SPR / "fr_boom_3.png").exists():  # tosses a marble, the frog catches it, burps
        out_, css_ = boom_anim(art, k, ox, oy, X, Y, Hh)
        out += out_
        css += css_
    elif title == "Foldy Stack" and (SPR / "fr_stack_n.png").exists():  # chomps, chews, smiles
        f_, c_ = frames([("fr_stack_e", .7), ("fr_stack_f", .2), ("fr_stack_l", .2), ("fr_stack_m", .2), ("fr_stack_l", .2),
                         ("fr_stack_m", .2), ("fr_stack_l", .2), ("fr_stack_n", 1.3), ("fr_stack_f", .35)], X, Y, Hh, "sk", ref="fr_stack_e")
        out += f_
        css += c_
    elif title == "Foldy Peel" and (SPR / "fr_peel_5.png").exists():  # peels the star, sticks it on his belly, laughs
        f_, c_ = frames([("fr_peel_0", 1.2), ("fr_peel_1", .75), ("fr_peel_2", .9), ("fr_peel_3", .8), ("fr_peel_4", .14),
                         ("fr_peel_3", .6), ("fr_peel_5", 1.2)], X, Y, Hh, "pe", ref="fr_peel_0")
        out += f_
        css += c_
    elif title == "Foldy Quack" and (SPR / "fr_throw_5.png").exists():  # points at the duck flying overhead, cheers
        dx, dy, dh = art["duck"]
        f_, c_ = frames([("duck_fly", 1.1), ("duck_wave", .9)], ox + dx * k, oy + (dy - CARD_Y0) * k, dh * k, "dq", ref="duck_fly")
        out += f'<g class="dqp">{f_}</g>'
        css += c_ + ("@keyframes dqp{0%{transform:translate(0,0) rotate(0)}25%{transform:translate(-26px,-12px) rotate(-4deg)}"
                     "50%{transform:translate(-8px,8px) rotate(2deg)}75%{transform:translate(22px,-6px) rotate(4deg)}100%{transform:translate(0,0) rotate(0)}}"
                     ".dqp{transform-box:fill-box;transform-origin:50% 50%;animation:dqp 6s ease-in-out infinite}")
        f_, c_ = frames([("fr_throw_0", 1.6), ("fr_throw_1", .45), ("fr_throw_5", .9), ("fr_throw_1", .45)], X, Y, Hh, "qt",
                        ref="fr_throw_0", path=[0, 0, 18, 0])
        out += f_
        css += c_
    else:
        pose = CARDS[[c[0] for c in CARDS].index(title)][3]
        pic, fw, fh2 = place(pose, X, Y, h=Hh)
        out += f'<g class="hop">{pic}</g>'
        css += HOP
    return out, css


TINT_L = {C["bubblegum"]: "#ffe9f0", C["sky"]: "#e6f3ff", C["tangerine"]: "#fff0e1", C["mint"]: "#e4f7ee", C["lilac"]: "#efe9ff", C["lemon"]: "#fff6d6"}
DEEP_L = {C["bubblegum"]: "#c2416f", C["sky"]: "#2b78bd", C["tangerine"]: "#b95a0e", C["mint"]: "#1f8a5c", C["lilac"]: "#6c4fd8", C["lemon"]: "#9a7400"}
TINT, DEEP = dict(TINT_L), dict(DEEP_L)


def card(i, narrow=False):
    """A universe card: a painted cut-paper scene per world, the words on its calm left side, Foldy animated on top."""
    title, desc, status, pose, col, link = CARDS[i]
    doc = Doc()
    w, h = (590, 348) if not narrow else (MW, 380)
    m, r = 12, 26
    iw, ih = w - 2 * m, h - 2 * m - 10
    k = iw / 1536
    ihp = (CARD_Y1 - CARD_Y0) * k  # plate height on the card (fills the frame, cropped by the clip)
    oy = m + (ih - ihp) / 2
    body = (f'<g filter="url(#card)"><rect x="{m - 4}" y="{m - 4}" width="{iw + 8}" height="{ih + 8}" rx="{r + 4}" fill="{PAPER if not DARK else LINE}"/></g>'
            f'<clipPath id="cp{i}"><rect x="{m}" y="{m}" width="{iw}" height="{ih}" rx="{r}"/></clipPath><g clip-path="url(#cp{i})">'
            f'<image href="{card_plate(CARD_ART[title]["plate"], iw, ihp, CARD_ART[title].get("shift", 0))}" x="{m}" y="{oy:.1f}" width="{iw}" height="{ihp:.1f}" preserveAspectRatio="none"/>')
    body += (f'<linearGradient id="sc{i}" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#1d1640" stop-opacity=".34"/>'
             f'<stop offset=".5" stop-color="#1d1640" stop-opacity=".1"/><stop offset=".62" stop-color="#1d1640" stop-opacity="0"/></linearGradient>'
             f'<rect x="{m}" y="{m}" width="{iw}" height="{ih}" fill="url(#sc{i})"/>')
    f_, css = card_foldy(title, k, m, oy)
    body += f_ + "</g>"
    cream, soft, gold = "#fff6e6", "#fff0f6", "#ffe1a1"
    sub = subtitle(title)
    x = m + 26
    sh = 'style="filter:drop-shadow(0 2px 3px rgba(40,20,60,.35))"'
    if not narrow:
        body += f'<g {sh}>' + doc.text(title, BALOO, 38, x, 82, cream) + doc.text(sub, BALOO_S, 21, x, 112, gold)
        t, n = wrap_text(doc, desc, NUNITO, 17.5, x, 146, 205, 25, cream)
        body += t + "</g>"
        fs = 14.5
        sw = font(BALOO_S).width(status, fs) + 40
        py = ih + m - 58
    else:
        body += f'<g {sh}>' + doc.text(title, BALOO, 50, x, 96, cream) + doc.text(sub, BALOO_S, 29, x, 134, gold)
        t, n = wrap_text(doc, SHORT[title], NUNITO, 27, x, 182, 250, 36, cream)
        body += t + "</g>"
        status = {"New episodes on YouTube": "Watch on YouTube"}.get(status, status.split(" · ")[0])
        fs = 22
        sw = font(BALOO_S).width(status, fs) + 40
        py = ih + m - 76
    ph = fs * 2.3
    body += (f'<g filter="url(#tag)"><rect x="{x}" y="{py:.1f}" width="{sw:.1f}" height="{ph:.1f}" rx="{ph / 2:.1f}" fill="{cream}"/></g>'
             + doc.text(status, BALOO_S, fs, x + 20, py + ph / 2 + fs * .36, DEEP_L[col]))
    return svg(doc, w, h, body, f"{title}: {sub}. {desc} {status}.", css)


# ================================================================== shipped
def _shipped():
    """The milestones; the four new games move from "sent to App Review" to "live" by themselves once Apple sells them."""
    out = [("2026-11-07", "First Foldy Toon", "Peekaboo Champion", C["sky"], "icon3_tv", None),
           ("2026-12-05", "Peekafold", "Live on the App Store", C["bubblegum"], "icon3_phone", None),
           ("2026-12-11", "Google Play", "Peekafold on Android", C["mint"], "icon3_plane", None),
           ("2026-12-17", "Frenzy + Freeze", "Live on the App Store", C["tangerine"], ("icon4_crane", "icon4_cookie"), "Dec 17–18"),
           ("2026-12-28", "foldyworld.com", "Every game, one home", C["sky"], "icon3_pin", None)]
    live = [(k, n) for k, n in NEW_GAMES if k in LIVE]
    pend = [n for k, n in NEW_GAMES if k not in LIVE]
    if live:
        rels = sorted(LIVE[k].get("released", SENT_TO_REVIEW) for k, _ in live)
        lab = None if rels[0] == rels[-1] else date_span(rels[0], rels[-1])
        icons = {"boom": "fr_frog_0", "quack": "duck_fly"}
        ic = tuple(icons[k] for k, _ in live) if len(live) == 2 and all(k in icons for k, _ in live) else "icon4_star"
        if pend:
            title = plus([n for _, n in live]) if len(live) < 3 else f"{NUM[len(live)].capitalize()} new games"
            out += [(rels[0], title, "Live on the App Store" if len(live) < 3 else plus([n for _, n in live]), C["lilac"], ic, lab),
                    ("next", plus(pend), "In App Review now", C["lemon"], "icon3_envelope", None)]
        else:
            out += [(rels[0], "Four new games", "Live on the App Store", C["lilac"], "icon4_star", lab),
                    ("next", "Android", "For all seven games", C["lemon"], "icon4_rocket", None)]
    else:
        out += [(SENT_TO_REVIEW, "Four new games", "Sent to App Review", C["lilac"], "icon3_envelope", None),
                ("next", "Seven games live", "On iOS and Android", C["lemon"], "icon4_rocket", None)]
    return out


SHIPPED = _shipped()


def ship_icon(ic, x, y, h):
    if isinstance(ic, tuple):  # two worlds in one step: two smaller icons, side by side
        big = {"duck_fly": 1.3}  # the duck's sticker edge leaves it small for its box
        a_, _, _ = place(ic[0], x - 15, y - 2, h=h * .78 * big.get(ic[0], 1))
        b_, _, _ = place(ic[1], x + 13 if ic[1] in big else x + 16, y + 2, h=h * .72 * big.get(ic[1], 1))
        return a_ + b_
    return place(ic, x, y, h=h)[0]


def shipped(narrow=False):
    doc = Doc()
    items = sorted(SHIPPED[:-1], key=lambda s: s[0]) + SHIPPED[-1:]
    css = ("@keyframes dash{to{stroke-dashoffset:-40}}.dash{animation:dash 2.4s linear infinite}"
           "@keyframes nx{0%,100%{transform:scale(1)}50%{transform:scale(1.12)}}.nx{transform-box:fill-box;transform-origin:center;animation:nx 1.8s ease-in-out infinite}")
    if not narrow:
        w, h = W, 300
        body = card_bg(w, h, r=28)
        n = len(items)
        xs = [130 + i * (w - 260) / (n - 1) for i in range(n)]
        ly = 150
        body += f'<path d="M{xs[0]} {ly} H{xs[-2]}" stroke="{C["lilac"]}" stroke-width="5" stroke-linecap="round" opacity=".55"/>'
        body += f'<path class="dash" d="M{xs[-2]} {ly} H{xs[-1]}" stroke="{C["tangerine"]}" stroke-width="5" stroke-dasharray="12 8" stroke-linecap="round"/>'
        for i, ((d, t, s, col, ic, lab), x) in enumerate(zip(items, xs)):
            nxt = d == "next"
            dot = f'<circle cx="{x}" cy="{ly}" r="44" fill="{TINT[col]}" stroke="{col}" stroke-width="2.5"/>'
            icon = ship_icon(ic, x, ly + 30, 62)
            body += (f'<g class="nx">{dot}{icon}</g>' if nxt else dot + icon)
            date = "Next" if nxt else (lab or fmt_date(d))
            body += doc.text(date.upper(), BALOO, 16, x, 76, DEEP[col], "middle", tracking=0.14)
            room = (w - 260) / (n - 1) - 14  # one slot between two dots: the words shrink to fit it
            ts = min(23, 23 * room / font(BALOO).width(t, 23))
            ss = min(16, 16 * room / font(NUNITO).width(s, 16))
            body += doc.text(t, BALOO, ts, x, 230, INK, "middle") + doc.text(s, NUNITO, ss, x, 256, SUB, "middle")
        return svg(doc, w, h, body, "Shipped: " + "; ".join(f"{d} {t}" for d, t, *_ in items), css)
    w = MW
    h = 120 + len(items) * 150
    body = card_bg(w, h, r=28)
    lx = 110
    body += f'<path d="M{lx} 110 V{110 + (len(items) - 2) * 150}" stroke="{C["lilac"]}" stroke-width="6" opacity=".55"/>'
    body += f'<path class="dash" d="M{lx} {110 + (len(items) - 2) * 150} v150" stroke="{C["tangerine"]}" stroke-width="6" stroke-dasharray="12 8"/>'
    for i, (d, t, s, col, ic, lab) in enumerate(items):
        y = 110 + i * 150
        body += f'<circle cx="{lx}" cy="{y}" r="50" fill="{TINT[col]}" stroke="{col}" stroke-width="3"/>'
        body += ship_icon(ic, lx, y + 34, 70)
        body += doc.text(("Next" if d == "next" else (lab or fmt_date(d))).upper(), BALOO, 22, lx + 90, y - 22, DEEP[col], tracking=0.12)
        body += doc.text(t, BALOO, 40, lx + 90, y + 20, INK) + doc.text(s, NUNITO, 26, lx + 90, y + 54, SUB)
    return svg(doc, w, h, body, "Shipped.", css)


# ================================================================== stack (paper logo chips)
STACK = [("react", "React Native", "#149eca"), ("swift", "Swift", "#F05138"), ("kotlin", "Kotlin", "#7F52FF"),
         ("expo", "Expo", "#1b1f3b"), ("typescript", "TypeScript", "#3178C6"), ("nextdotjs", "Next.js", "#1b1f3b"),
         ("bun", "Bun", "#9a6a3a"), (None, "Skia", "#e8578a"), ("unity", "Unity", "#1b1f3b"), ("godotengine", "Godot 4", "#478CBF"),
         (None, "WebGPU", "#2b9a66"), ("blender", "Blender", "#E87D0D"), ("supabase", "Supabase", "#2fb37a"),
         ("cloudflare", "Cloudflare", "#F38020"), ("posthog", "PostHog", "#e5732a"), ("sentry", "Sentry", "#584774")]


def logo_path(name):
    s = (LOGOS / f"{name}.svg").read_text()
    return re.search(r'<path d="([^"]+)"', s).group(1)


def chip(doc, x, y, w, h, key, label, col, size=20, isz=34):
    if DARK:  # a near-black logo (Unity, Next.js, Expo, Sentry) would vanish on the night card: draw it in pale ink
        r_, g_, b_ = (int(col[i:i + 2], 16) for i in (1, 3, 5))
        if .2126 * r_ + .7152 * g_ + .0722 * b_ < 95:
            col = "#e6e2ff"
    body = (f'<g filter="url(#tag)"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="{PAPER}"/></g>'
            f'<rect x="{x + .75}" y="{y + .75}" width="{w - 1.5}" height="{h - 1.5}" rx="15.25" fill="none" stroke="{LINE}" stroke-width="1.5"/>')
    ix, iy = x + 18, y + (h - isz) / 2
    body += f'<rect x="{ix - 6}" y="{iy - 6}" width="{isz + 12}" height="{isz + 12}" rx="12" fill="{col}" opacity=".12"/>'
    if key:
        sc = isz / 24
        body += f'<path transform="translate({ix} {iy}) scale({sc:.4f})" d="{logo_path(key)}" fill="{col}"/>'
    else:
        k_ = isz / 24
        if label == "Skia":  # three paint strokes
            body += "".join(f'<path transform="translate({ix} {iy}) scale({k_:.4f})" d="M3 {17 - j * 5} C8 {12 - j * 5} 14 {20 - j * 5} 21 {13 - j * 5}" '
                            f'fill="none" stroke="{c_}" stroke-width="3.2" stroke-linecap="round"/>' for j, c_ in enumerate(["#e8578a", "#4aa8f0", "#f2b705"]))
        else:  # a small isometric cube
            body += (f'<g transform="translate({ix} {iy}) scale({k_:.4f})" stroke-linejoin="round">'
                     f'<path d="M12 2 L21 7 L12 12 L3 7Z" fill="#7fd9ae"/><path d="M3 7 L12 12 L12 22 L3 17Z" fill="#2b9a66"/>'
                     f'<path d="M21 7 L12 12 L12 22 L21 17Z" fill="#1f7a50"/></g>')
    body += doc.text(label, BALOO_S, size, ix + isz + 18, y + h / 2 + size * .36, INK)
    return body


def stack(narrow=False):
    doc = Doc()
    css = ("@keyframes sw{0%,100%{transform:rotate(-1deg)}50%{transform:rotate(1deg)}}"
           ".sw{transform-box:fill-box;transform-origin:50% 0;animation:sw 4s ease-in-out infinite}")
    if not narrow:
        cols, cw, chh = 4, 262, 58
        w, h = W, 44 + math.ceil(len(STACK) / cols) * (chh + 18) + 42
        body = card_bg(w, h, r=28)
        gx = (w - 60 - cols * cw) / (cols - 1)
        for i, (k, label, col) in enumerate(STACK):
            r_, c_ = divmod(i, cols)
            x, y = 30 + c_ * (cw + gx), 44 + r_ * (chh + 18)
            body += f'<g class="sw" style="animation-delay:{-i * .37:.2f}s">' + chip(doc, x, y, cw, chh, k, label, col) + "</g>"
        return svg(doc, w, h, body, "Built with " + ", ".join(s[1] for s in STACK) + ".", css)
    w = MW
    rows = math.ceil(len(STACK) / 2)
    h = 70 + rows * 96
    body = card_bg(w, h, r=28)
    for i, (k, label, col) in enumerate(STACK):
        r_, c_ = divmod(i, 2)
        body += chip(doc, 38 + c_ * 288, 40 + r_ * 96, 276, 78, k, label, col, size=28, isz=44)
    return svg(doc, w, h, body, "Built with " + ", ".join(s[1] for s in STACK) + ".", css)


# ================================================================== upstream
UP = [("react-native-skia", 8), ("rnx-kit", 7), ("hot-updater", 6), ("datetimepicker", 6), ("gesture-handler", 5),
      ("expo", 3), ("nitro", 3), ("unocss", 10), ("react-hook-form", 9), ("mantine", 7)]


FIXES = [("react-native-skia", "Kept an ImageSVG's offset when x or y is zero."),
         ("gesture-handler", "Fixed trackpad pan coordinates on the web."),
         ("expo", "iOS config plugin: skip empty locales instead of stopping.")]


def upstream(narrow=False):
    doc = Doc()
    cols = [C["bubblegum"], C["sky"], C["lemon"], C["mint"], C["tangerine"], C["lilac"]]
    css = "@keyframes gr{from{transform:scaleX(0)}to{transform:scaleX(1)}}.gr{transform-box:fill-box;transform-origin:0 50%;animation:gr 1.2s cubic-bezier(.2,.8,.3,1) both}"
    items = sorted(UP, key=lambda u: -u[1])[:8]
    mx = max(v for _, v in items)
    if not narrow:
        w, h = W, 500
        body = card_bg(w, h, r=28)
        body += doc.text("190+", BALOO, 60, 56, 108, INK) + doc.text("PRs merged into 60+ open-source projects", BALOO_S, 23, 216, 100, SUB)
        for i, (n, v) in enumerate(items):
            c_, r_ = divmod(i, 4)
            x, y = 56 + c_ * 560, 162 + r_ * 40
            body += doc.text(n, NUNITO, 18, x, y + 6, INK)
            bw = 230 * v / mx
            body += f'<rect class="gr" style="animation-delay:{i * .08:.2f}s" x="{x + 200}" y="{y - 12}" width="{bw:.0f}" height="22" rx="7" fill="{cols[i % 6]}"/>'
            body += doc.text(str(v), BALOO, 18, x + 212 + bw, y + 6, SUB)
        y0 = 342
        body += f'<rect x="56" y="{y0 - 30}" width="{w - 112}" height="1.5" fill="{LINE}"/>'
        body += doc.text("RECENT FIXES", BALOO, 15, 56, y0, DEEP[C["tangerine"]], tracking=0.14)
        for i, (repo, what) in enumerate(FIXES):
            y = y0 + 38 + i * 36
            pw = font(BALOO_S).width(repo, 16) + 26
            body += f'<rect x="56" y="{y - 20}" width="{pw:.0f}" height="28" rx="14" fill="{TINT[cols[i]]}" stroke="{cols[i]}" stroke-width="1.5"/>'
            body += doc.text(repo, BALOO_S, 16, 69, y - 1, DEEP[cols[i]]) + doc.text(what, NUNITO, 17, 56 + pw + 16, y, SUB)
        return svg(doc, w, h, body, "190+ pull requests merged into 60+ open-source projects. Recent fixes: " + " ".join(f"{r}: {t}" for r, t in FIXES), css)
    w = MW
    items = items[:5]
    h = 220 + len(items) * 64 + 80 + len(FIXES) * 92
    body = card_bg(w, h, r=28)
    body += doc.text("190+", BALOO, 84, 46, 124, INK) + doc.text("PRs merged upstream", BALOO_S, 30, 266, 114, SUB)
    for i, (n, v) in enumerate(items):
        y = 200 + i * 64
        body += doc.text(n, NUNITO, 26, 46, y, INK)
        bw = 200 * v / mx
        body += f'<rect class="gr" x="330" y="{y - 22}" width="{bw:.0f}" height="30" rx="9" fill="{cols[i % 6]}"/>' + doc.text(str(v), BALOO, 26, 344 + bw, y, SUB)
    y0 = 200 + len(items) * 64 + 30
    body += doc.text("RECENT FIXES", BALOO, 24, 46, y0, DEEP[C["tangerine"]], tracking=0.12)
    for i, (repo, what) in enumerate(FIXES):
        y = y0 + 56 + i * 92
        body += doc.text(repo, BALOO_S, 28, 46, y, DEEP[cols[i]])
        for j, ln in enumerate(doc.wrap(what, NUNITO, 24, w - 92)[:2]):
            body += doc.text(ln, NUNITO, 24, 46, y + 32 + j * 30, SUB)
    return svg(doc, w, h, body, "190+ pull requests merged upstream.", css)


# ================================================================== activity (streak-aware Foldy)
def streak_state():
    c = DATA["calendar"]
    if c["idle_days"] >= 3:
        return "yawnsit", "Taking a short break.", f"Back soon. Last fold {c['idle_days']} days ago."
    if c["streak"] >= 7:
        return "cheer", f"{c['streak']}-day streak!", "Folding every single day."
    return "folding", f"{c['streak']}-day streak", "Folding along."


CHEER_SEQ = [("fr_cheer_0", .24, 0), ("fr_cheer_1", .12, 22), ("fr_cheer_2", .22, 50), ("fr_cheer_3", .24, 56),
             ("fr_cheer_4", .14, 26), ("fr_cheer_5", .18, 0), ("fr_cheer_0", .18, 0), ("fr_cheer_1", .12, 22),
             ("fr_cheer_2", .22, 50), ("fr_cheer_3", .24, 56), ("fr_cheer_4", .14, 26), ("fr_cheer_5", 1.3, 0)]


def cheer_anim(x, y, h, k=1.0):
    """The streak Foldy jumping for joy (two jumps, then a rest), paper confetti bursting at each peak."""
    seq = [(n, t) for n, t, _ in CHEER_SEQ]
    f_, css = frames(seq, x, y, h, "ch", ref="fr_cheer_2", path=[l * k for _, _, l in CHEER_SEQ])
    total = sum(t for _, t in seq)
    peaks, acc = [], 0.0
    for n, t, _ in CHEER_SEQ:
        if n == "fr_cheer_2":
            peaks.append(acc / total * 100)
        acc += t
    import random
    r = random.Random(7)
    pal = [C["lemon"], C["bubblegum"], C["sky"], C["mint"], C["tangerine"]]
    conf = ""
    for i in range(14):
        ang = -math.pi * (.08 + .84 * i / 13)
        d = h * r.uniform(.42, .62)
        dx, dy = math.cos(ang) * d, math.sin(ang) * d
        p0 = peaks[i % 2]
        kf = (f"0%,{p0:.2f}%{{opacity:0;transform:translate(0,0) scale(.3) rotate(0)}}"
              f"{p0 + 1:.2f}%{{opacity:1}}"
              f"{p0 + 14:.2f}%{{opacity:1;transform:translate({dx:.0f}px,{dy:.0f}px) scale(1) rotate({r.randint(120, 300)}deg)}}"
              f"{p0 + 24:.2f}%{{opacity:0;transform:translate({dx * 1.1:.0f}px,{dy + h * .16:.0f}px) scale(.9) rotate({r.randint(300, 420)}deg)}}100%{{opacity:0}}")
        css += f"@keyframes cf{i}{{{kf}}}.cf{i}{{transform-box:fill-box;transform-origin:center;opacity:0;animation:cf{i} {total:.2f}s ease-out infinite}}"
        cx, cy = x, y - h * .62
        col = pal[i % 5]
        if i % 3 == 0:
            conf += f'<rect class="cf{i}" x="{cx - 4:.0f}" y="{cy - 9:.0f}" width="8" height="18" rx="3" fill="{col}"/>'
        elif i % 3 == 1:
            conf += f'<circle class="cf{i}" cx="{cx:.0f}" cy="{cy:.0f}" r="5.5" fill="{col}"/>'
        else:
            conf += f'<path class="cf{i}" d="M{cx:.0f} {cy - 8:.0f} l2.6 5.4 5.9 .8 -4.3 4.1 1 5.9 -5.2 -2.8 -5.2 2.8 1 -5.9 -4.3 -4.1 5.9 -.8z" fill="{col}"/>'
    return conf + f_, css


def flame_anim(x, y, h):
    """The streak flame: six cut-paper frames flickering in a loop."""
    seq = [(f"fr_flame_{i}", .11) for i in range(6)]
    f_, css = frames(seq, x, y, h, "fl6", ref="fr_flame_0")
    return f_, css


def activity(narrow=False):
    doc = Doc()
    c = DATA["calendar"]
    pose, big, small = streak_state()
    shades = SHADES

    def lvl(v):
        return 0 if v == 0 else 1 if v < 4 else 2 if v < 9 else 3 if v < 16 else 4
    css = "@keyframes tl{0%{opacity:0;transform:scale(.4)}100%{opacity:1;transform:scale(1)}}.tl{transform-box:fill-box;transform-origin:center;animation:tl .5s ease-out both}" + HOP
    if not narrow:
        w, h = W, 360
        body = card_bg(w, h, r=28)
        body += doc.text(f"{c['total']:,}", BALOO, 52, 52, 100, INK) + doc.text("contributions in the last year", NUNITO, 18, 52 + font(BALOO).width(f"{c['total']:,}", 52) + 14, 96, SUB)
        weeks = c["weeks"][-53:]
        cell, gap = 12.5, 3
        x0, y0 = 52, 132
        for wi, wk in enumerate(weeks):
            for di, v in enumerate(wk):
                body += f'<rect class="tl" style="animation-delay:{wi * .02:.2f}s" x="{x0 + wi * (cell + gap)}" y="{y0 + di * (cell + gap)}" width="{cell}" height="{cell}" rx="4" fill="{shades[lvl(v)]}"/>'
        body += doc.text("one paper tile a day, the last 12 months", NUNITO, 14, x0, y0 + 7 * (cell + gap) + 26, MUTE)
        # streak Foldy + bubble
        fx = 1010
        if pose == "cheer" and (SPR / "fr_cheer_5.png").exists():
            f_, c_ = cheer_anim(fx, h - 34, 170, k=.8)
            body += f_
            css += c_
        else:
            pic, fw, fh = place(pose, fx, h - 40, h=200)
            body += f'<g class="hop">{pic}</g>'
        bw = max(font(BALOO).width(big, 26), font(NUNITO).width(small, 15)) + 40 + (40 if pose == "cheer" else 0)
        bx, by = fx - bw / 2, 44
        body += (f'<g filter="url(#tag)"><rect x="{bx:.0f}" y="{by}" width="{bw:.0f}" height="70" rx="16" fill="{TINT[C["lemon"]]}"/>'
                 f'<path d="M{fx - 10} {by + 70} l10 14 l10 -14z" fill="{TINT[C["lemon"]]}"/></g>'
                 + doc.text(big, BALOO, 26, fx + (20 if pose == "cheer" else 0), by + 34, INK, "middle")
                 + doc.text(small, NUNITO, 15, fx + (20 if pose == "cheer" else 0), by + 56, SUB, "middle"))
        if pose == "cheer" and (SPR / "fr_flame_5.png").exists():
            f_, c_ = flame_anim(bx + 32, by + 62, 60)
            body += f_
            css += c_
        elif pose == "cheer":
            ic, _, _ = place("icon3_flame", bx + 32, by + 58, h=46)
            body += ic
        return svg(doc, w, h, body, f"{c['total']} contributions in the last year. {big} {small}", css)
    w = MW
    h = 700
    body = card_bg(w, h, r=28)
    body += doc.text(f"{c['total']:,}", BALOO, 72, 50, 120, INK) + doc.text("contributions in the last year", NUNITO, 26, 50, 160, SUB)
    weeks = c["weeks"][-20:]
    cell, gap = 22, 5
    for wi, wk in enumerate(weeks):
        for di, v in enumerate(wk):
            body += f'<rect x="{50 + wi * (cell + gap)}" y="{200 + di * (cell + gap)}" width="{cell}" height="{cell}" rx="5" fill="{shades[lvl(v)]}"/>'
    body += doc.text("the last 20 weeks", NUNITO, 20, 50, 200 + 7 * 27 + 28, MUTE)
    if pose == "cheer" and (SPR / "fr_cheer_5.png").exists():
        f_, c_ = cheer_anim(160, h - 40, 190, k=.85)
        body += f_
        css += c_
    else:
        pic, fw, fh = place(pose, 160, h - 40, h=220)
        body += f'<g class="hop">{pic}</g>'
    bs = 46
    while font(BALOO).width(big, bs) > w - 340:
        bs -= 1
    body += doc.text(big, BALOO, bs, 290, h - 150, INK)
    for j, ln in enumerate(doc.wrap(small, NUNITO, 26, w - 340)[:2]):
        body += doc.text(ln, NUNITO, 26, 290, h - 108 + j * 32, SUB)
    return svg(doc, w, h, body, f"{c['total']} contributions. {big}", css)


# ================================================================== contact tiles
def contact(kind, narrow=False):
    doc = Doc()
    if kind == "mail":
        icon, eyebrow, big, small, col = "icon3_envelope", "EMAIL", EMAIL, "I read every letter.", C["bubblegum"]
    else:
        icon, eyebrow, big, small, col = "icon3_plane", "X / TWITTER", XHANDLE, "Demos, builds and Foldy news.", C["sky"]
    css = ("@keyframes wig{0%,100%{transform:rotate(-4deg)}50%{transform:rotate(4deg) translateY(-4px)}}"
           ".wig{transform-box:fill-box;transform-origin:50% 60%;animation:wig 3s ease-in-out infinite}")
    w, h = (590, 250) if not narrow else (MW, 250)
    body = (f'<g filter="url(#card)"><rect x="14" y="8" width="{w - 28}" height="{h - 36}" rx="26" fill="{CARD}"/></g>'
            f'<clipPath id="kc"><rect x="14" y="8" width="{w - 28}" height="{h - 36}" rx="26"/></clipPath>'
            f'<g clip-path="url(#kc)"><circle cx="{w - 90}" cy="{40}" r="150" fill="{TINT[col]}"/></g>'
            f'<rect x="14.75" y="8.75" width="{w - 29.5}" height="{h - 37.5}" rx="25.25" fill="none" stroke="{col}" stroke-opacity=".55" stroke-width="2"/>')
    if not narrow:
        ic, _, _ = place(icon, w - 110, 150, h=104)
        body += f'<g class="wig">{ic}</g>'
        body += doc.text(eyebrow, BALOO, 16, 48, 62, DEEP[col], tracking=0.14)
        size = 34
        while font(BALOO).width(big, size) > 330:
            size -= 1
        body += doc.text(big, BALOO, size, 48, 110, INK) + doc.text(small, NUNITO, 18, 48, 144, SUB)
        cta = "Write to me  →" if kind == "mail" else "Follow  →"
        cw = font(BALOO_S).width(cta, 18) + 36
        body += f'<rect x="48" y="166" width="{cw:.0f}" height="38" rx="19" fill="{INK}"/>' + doc.text(cta, BALOO_S, 18, 66, 191, CARD)
    else:
        ic, _, _ = place(icon, w - 100, h - 60, h=130)
        body += f'<g class="wig">{ic}</g>'
        body += doc.text(eyebrow, BALOO, 26, 44, 76, DEEP[col], tracking=0.12)
        size = 50
        while font(BALOO).width(big, size) > w - 220:
            size -= 1
        body += doc.text(big, BALOO, size, 44, 140, INK) + doc.text(small, NUNITO, 26, 44, 186, SUB)
    return svg(doc, w, h, body, f"{eyebrow}: {big}. {small}", css)


# ================================================================== footer (night)
def footer(narrow=False):
    doc = Doc()
    w, H = (W, 270) if not narrow else (MW, 420)
    css = ""
    body = f'<clipPath id="fcl"><rect width="{w}" height="{H}" rx="24"/></clipPath><g clip-path="url(#fcl)"><rect width="{w}" height="{H}" fill="{C["night"]}"/>'
    spots = [(90, 50, 6), (300, 30, 5), (520, 70, 4), (680, 26, 4), (1040, 160, 5), (760, 60, 5), (920, 40, 4)] if not narrow else [(60, 50, 6), (220, 30, 5), (420, 70, 4), (560, 120, 5)]
    tw, c1 = v1.twinkles(spots, C["lemon"], points=5)
    css += c1
    body += tw
    mx = 1108 if not narrow else 540
    body += f'<path d="M{mx} 40 a48 48 0 1 0 54 68 a40 40 0 1 1 -54 -68z" fill="{C["lemon"]}"/>'
    body += f'<path d="M0 {H - 64} Q{w * .18} {H - 98} {w * .37} {H - 70} T{w * .73} {H - 78} T{w} {H - 72} V{H} H0z" fill="#4b3f8f"/>'
    body += f'<path d="M0 {H - 40} Q{w * .22} {H - 64} {w * .43} {H - 42} T{w} {H - 48} V{H} H0z" fill="#3c3277"/>'
    fw_ = 210 if not narrow else 240
    fx = 760 if not narrow else w / 2 - fw_ / 2 + 40
    pic, fw, fh = img("asleep", 0, 0, w=fw_)
    fy = H - 48 - fh
    body += pic.replace('x="0.0" y="0.0"', f'x="{fx:.1f}" y="{fy:.1f}"')
    # z's rise from Foldy's head (upper left of the sprite is his face), drifting up and to the right
    zx, zy = fx + fw * .74, fy + fh * .16
    css += ("@keyframes z{0%{opacity:0;transform:translate(0,0) scale(.5)}15%{opacity:1}"
            "100%{opacity:0;transform:translate(46px,-96px) scale(1.3)}}"
            ".z{transform-box:fill-box;transform-origin:50% 50%;animation:z 3.6s ease-out infinite}")
    for i in range(3):
        body += f'<g class="z" style="animation-delay:{-i * 1.2:.1f}s">' + doc.text("z", BALOO, 26 + i * 2, zx, zy, C["cream"]) + "</g>"
    if not narrow:
        body += doc.text("Foldy's asleep.", BALOO, 40, 64, 104, C["cream"])
        body += doc.text("The next little world is being folded.", BALOO_S, 26, 64, 142, "#e6e2ff")
        body += doc.text("Made with paper, code and a lot of love.", NUNITO, 18, 64, 178, "#c9c6ec")
    else:
        body += doc.text("Foldy's asleep.", BALOO, 52, 44, 90, C["cream"])
        body += doc.text("Made with paper and code.", NUNITO, 26, 44, 132, "#c9c6ec")
    body += "</g>"
    if DARK:
        body += f'<rect x=".75" y=".75" width="{w - 1.5}" height="{H - 1.5}" rx="23.25" fill="none" stroke="#4b4f8a" stroke-width="1.5"/>'
    return svg(doc, w, H, body, "Foldy is asleep under the moon. Made with paper, code and a lot of love.", css)


# ================================================================== README
DQ = "(prefers-color-scheme: dark)"
MDQ = f"{MQ} and {DQ}"


def pic(base, w, alt, href=None, narrow=True):
    """Four variants: light/dark x desktop/phone. The first matching <source> wins."""
    if narrow:
        src = f'<source media="{MDQ}" srcset="assets/{base}-md.svg"><source media="{MQ}" srcset="assets/{base}-m.svg">'
    else:
        src = ""
    src += f'<source media="{DQ}" srcset="assets/{base}-d.svg">'
    tag = f'<picture>{src}<img src="assets/{base}.svg" width="{w}" alt="{esc(alt)}"></picture>'
    return f'<a href="{href}">{tag}</a>' if href else tag


def desk_only(base, w, alt, href=None, top=False):
    """Shown on desktop only (a 1-pixel transparent image on phones)."""
    al = ' align="top"' if top else ""
    tag = (f'<picture><source media="{MQ}" srcset="assets/thin.svg"><source media="{DQ}" srcset="assets/{base}-d.svg">'
           f'<img src="assets/{base}.svg" width="{w}"{al} alt="{esc(alt)}"></picture>')
    return f'<a href="{href}">{tag}</a>' if href else tag


def phone_only(base, alt, href=None):
    """Shown on phones only; desktop sees a 1x1 transparent dot. No width attribute: GitHub's max-width:100% makes the
    640-wide phone art fill the column, and the dot stays 1 px so it adds no line on desktop (keep these inline, no breaks)."""
    tag = (f'<picture><source media="{MDQ}" srcset="assets/{base}-md.svg"><source media="{MQ}" srcset="assets/{base}-m.svg">'
           f'<img src="assets/dot.svg" alt="{esc(alt)}"></picture>')
    return f'<a href="{href}">{tag}</a>' if href else tag


def variants(a, name, fn, narrow=True):
    for dark in (False, True):
        set_theme(dark)
        sfx = "-d" if dark else ""
        write(a / f"{name}{sfx}.svg", fn(False))
        if narrow:
            write(a / f"{name}-m{'d' if dark else ''}.svg", fn(True))
    set_theme(False)


def build(key, season, night, outdir):
    a = outdir / "assets"
    h = HEROES[key]
    (a).mkdir(parents=True, exist_ok=True)
    (a / "thin.svg").write_text(THIN)
    (a / "dot.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1" viewBox="0 0 1 1"><title></title></svg>')
    hero_alt = "Paul Nguyen, mobile engineer, founder of Foldy World and maker of the Foldy universe."
    if h.get("poster"):
        hero_alt = "Paul Nguyen, mobile engineer, founder of Foldy World: Foldy and friends jumping for joy."
        write(a / "hero.svg", poster_hero(season, night))
        write(a / "hero-d.svg", poster_hero(season, night))
        for i in range(len(DOCK)):
            variants(a, f"dock-{DOCK[i][0]}", lambda n, i=i: dock_tile(i), narrow=False)
        tiles = "\n".join(pic(f"dock-{k}", "", lab, LINKS[ln], narrow=False).replace(' width=""', f' width="{min(104, 720 // len(DOCK))}"') for k, lab, ln in DOCK)  # one row on a wide GitHub page
        hero_md = pic("hero", "100%", hero_alt, LINKS["foldyworld"], narrow=False) + '</p>\n\n<p align="center">\n' + tiles
    elif h["cuts"]:
        cuts = h["cuts"]
        parts, total = [], 0.0
        part = "ground" if "sky" in h else None
        for i in range(5):
            x0, x1 = cuts[i], cuts[i + 1]
            write(a / f"hero-{i}.svg", hero(key, season, night, vb=(x0, x1), part=part))
            write(a / f"hero-{i}-d.svg", hero(key, season, True, vb=(x0, x1), part=part))
            label, _, link = WORLD[h.get("order", ORDER)[i]]
            pct = math.floor((x1 - x0) / W * 99.8 * 1000) / 1000  # a hair under 100% in total, so the row never wraps
            total += pct
            parts.append(desk_only(f"hero-{i}", f"{pct:.3f}%", label, LINKS[link], top=bool(part)))
        hero_md = "".join(parts)
        if part:
            # The sky is one full-width picture (one animation clock), so the duck can fly across the whole hero;
            # the clickable worlds are the slices under it. align="top" removes the line gap between the two rows.
            # On phones the same picture shows the portrait hero.
            write(a / "hero-sky.svg", hero(key, season, night, part="sky"))
            write(a / "hero-sky-d.svg", hero(key, season, True, part="sky"))
            sky = (f'<a href="{LINKS["site"]}"><picture><source media="{MDQ}" srcset="assets/hero-phone-md.svg">'
                   f'<source media="{MQ}" srcset="assets/hero-phone-m.svg"><source media="{DQ}" srcset="assets/hero-sky-d.svg">'
                   f'<img src="assets/hero-sky.svg" width="{total:.3f}%" align="top" alt="{esc(hero_alt)}"></picture></a>')
            hero_md = sky + "<br>" + hero_md
    else:
        write(a / "hero.svg", hero(key, season, night))
        write(a / "hero-d.svg", hero(key, season, True))
        hero_md = desk_only("hero", "99.8%", hero_alt, LINKS["site"])
    if not h["cuts"]:
        pass
    if not h.get("poster"):
        write(a / "hero-phone-m.svg", hero_phone(key, season, night))
        write(a / "hero-phone-md.svg", hero_phone(key, season, True))
    if h.get("poster"):
        hero_md = '<p align="center">' + hero_md + "\n</p>"
    elif "sky" in h and h["cuts"]:
        hero_md = "<p>" + hero_md + "</p>"
    else:
        hero_md = "<p>" + hero_md + phone_only("hero-phone", hero_alt, LINKS["site"]) + "</p>"
    for k, label, dot in BUTTONS:
        variants(a, f"btn-{k}", lambda n, label=label, dot=dot: button(label, dot)[0], narrow=False)
    for name, fn in [("about", about), ("now", now_card), ("shipped", shipped), ("stack", stack), ("upstream", upstream),
                     ("activity", activity), ("footer", footer)]:
        variants(a, name, lambda n, fn=fn: fn(narrow=n))
    for k in SECTIONS:
        variants(a, f"h-{k}", lambda n, k=k: header(k, narrow=n))
    for i in range(len(CARDS)):
        variants(a, f"card{i}", lambda n, i=i: card(i, narrow=n))
    for k in ("mail", "x"):
        variants(a, f"contact-{k}", lambda n, k=k: contact(k, narrow=n))
    btns = "\n".join(f'<a href="{LINKS[k]}">' + pic(f"btn-{k}", "", l, narrow=False).replace(' width=""', ' height="44"') + "</a>" for k, l, _ in BUTTONS)
    hd = lambda k: pic(f"h-{k}", "100%", f"{SECTIONS[k][0]} {SECTIONS[k][1]}. {SECTIONS[k][2]}".strip())
    calt = lambda c: f"{c[0]}: {c[1]} {c[2]}."
    cards_d = "\n".join(desk_only(f"card{i}", "49%", calt(c), LINKS[c[5]]) for i, c in enumerate(CARDS))
    cards_m = "".join(phone_only(f"card{i}", calt(c), LINKS[c[5]]) for i, c in enumerate(CARDS))
    cont = [("mail", f"Email: {EMAIL}"), ("x", f"X: {XHANDLE}")]
    cont_d = "\n".join(desk_only(f"contact-{k}", "49%", alt, LINKS[k]) for k, alt in cont)
    cont_m = "".join(phone_only(f"contact-{k}", alt, LINKS[k]) for k, alt in cont)
    t = DATA["toons"]["latest"]
    md = f"""<!-- Paper Day README, hero {key} ({h['name']}). Built by tools/build4.py from data/data.json (tools/data3.py, daily Action). -->

{hero_md}

<p align="center">
{btns}
</p>

{pic("about", "100%", "About Paul. " + ABOUT_BODY)}

<br>

{hd("now")}

<a href="https://www.youtube.com/watch?v={t['id']}">{pic("now", "100%", now_alt())}</a>

<br>

{hd("universe")}

<p align="center">
{cards_d}{cards_m}
</p>

{hd("shipped")}

{pic("shipped", "100%", "Shipped: " + "; ".join(f"{lab or ('next' if d == 'next' else fmt_date(d))}: {t}, {s_}" for d, t, s_, _, _, lab in SHIPPED) + ".")}

<br>

{hd("stack")}

{pic("stack", "100%", "Built with " + ", ".join(s[1] for s in STACK) + ".")}

<br>

{hd("upstream")}

{pic("upstream", "100%", "190+ pull requests merged into 60+ open-source projects. Recent fixes: " + "; ".join(f"{r}: {w}" for r, w in FIXES), LINKS["prs"])}

<br>

{hd("activity")}

{pic("activity", "100%", "Contributions in the last year and the current streak.")}

<br>

{hd("hello")}

<p align="center">
{cont_d}{cont_m}
</p>

{pic("footer", "100%", "Foldy is asleep. Made with paper, code and a lot of love.")}
"""
    (outdir / "README.md").write_text(md)


def gallery(keys):
    g = OUT / "heroes"
    for key in keys:
        write(g / f"{key}-day.svg", hero(key))
        write(g / f"{key}-night.svg", hero(key, night=True))
        for se in ("christmas", "tet", "halloween", "midautumn"):
            write(g / f"{key}-{se}.svg", hero(key, se))
        write(g / f"{key}-phone.svg", hero_phone(key))
        write(g / f"{key}-phone-night.svg", hero_phone(key, night=True))
        write(g / f"{key}-phone-christmas.svg", hero_phone(key, "christmas"))


if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "profile":  # what the daily Action runs inside the profile repo
        build(_os.environ.get("PROFILE_HERO", "P"), DATA["season"], DATA["daypart"] == "night", Path(_os.environ.get("PROFILE_OUT", str(ROOT))))
        sys.exit()
    if args and args[0] == "headers":  # every header look, light and dark, for the owner to pick
        g = OUT / "headers"
        for st in HEADER_STYLES:
            for dark in (False, True):
                set_theme(dark)
                for k in SECTIONS:
                    write(g / f"{st}-{k}{'-d' if dark else ''}.svg", header(k, style=st))
                write(g / f"{st}-universe-m{'-d' if dark else ''}.svg", header("universe", narrow=True, style=st))
        set_theme(False)
        sys.exit()
    if args and args[0] == "gallery":
        gallery(args[1:] or ["B"])
        sys.exit()
    for key in args or ["B"]:
        build(key, DATA["season"], False, OUT / f"hero-{key}")
        print("built", key)
