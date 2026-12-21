"""Shared pieces for the three paper README mockups: facts, embedding, paper filters, shapes."""
import base64, io, json, math, random
from pathlib import Path
from PIL import Image

from typeset import Doc, font
import os as _os
_RR = Path(_os.environ.get("README_ROOT", "/tmp/rdm2"))

ROOT = _RR
OUT = ROOT / "out"
GEN = ROOT / "gen"
FOLDY = Path("/Volumes/PersonalProject/Personal/peekafold/apps/mobile/assets/generated/cast2d-foldy/foldy")

BALOO = "Baloo2-ExtraBold.ttf"
BALOO_S = "Baloo2-SemiBold.ttf"
NUNITO = "Nunito-Bold.ttf"
HAND = "PatrickHand-Regular.ttf"

C = dict(bubblegum="#ff8fb1", tangerine="#ff9f43", lemon="#ffd84d", mint="#7ed6b2", sky="#7cc6ff",
         lilac="#b79cff", leaf="#8bd17c", ink="#2b2d5b", cream="#fff6e6", paper="#fffaf0",
         shadow="#c98b6b", night="#26305e", cover="#ae92f2", kraft="#c98a5a", kraftd="#a8693f")

# ---- facts (checked 2026-12-19) ----
LINKS = dict(
    site="https://peekafold.com",
    appstore="https://apps.apple.com/app/id6826731572",
    play="https://play.google.com/store/apps/details?id=com.giabaojs.peekafold",
    foldyworld="https://foldyworld.com",
    x="https://x.com/paulNguyenJS",
    youtube="https://www.youtube.com/@peekafold",
    prs="https://github.com/search?q=is%3Apr+author%3AgiaBaoJS+is%3Amerged+-org%3AContestGG+-user%3Aanhquan291+-user%3Anguyenphutrong+-user%3AgiaBaoJS+-user%3Avietgangzz&type=pullrequests",
    mail="mailto:hello@peekafold.com",
    repos="https://github.com/giaBaoJS?tab=repositories",
)
STATS = [("2", "stores live"), ("7", "app languages"), ("190+", "PRs merged upstream"), ("4.3k", "contributions a year")]
UPSTREAM_TOP = [("react-native-skia", 8), ("rnx-kit", 7), ("hot-updater", 6), ("datetimepicker", 6),
                ("gesture-handler", 5), ("expo", 3), ("nitro", 3), ("unocss", 10), ("react-hook-form", 9), ("mantine", 7)]
UNIVERSE = [
    ("Peekafold", "A pop-up activity book where every fold is a game.", "Live: App Store + Google Play", "read", C["bubblegum"], "site"),
    ("Foldy Toons", "Short cartoons. Foldy, a book, and a lot of trouble.", "New episodes on YouTube", "laugh", C["sky"], "youtube"),
    ("Foldy Frenzy", "Swipe the way the arrow points. Fold it before the clock does.", "Coming soon", "magnify", C["tangerine"], "foldyworld"),
    ("Foldy Freeze", "Tiptoe to the cookie jar. Freeze when the owl wakes up.", "Coming soon", "tiptoe", C["mint"], "foldyworld"),
]
STACK = ["React Native", "Expo", "Skia", "WebGPU", "Reanimated", "Supabase", "Godot 4", "Next.js", "Cloudflare", "TypeScript"]


def contrib_weeks():
    d = json.load(open(ROOT / "contrib.json"))
    cal = d["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    return cal["totalContributions"], [[day["contributionCount"] for day in w["contributionDays"]] for w in cal["weeks"]]


# ---- embedding ----
def data_uri(path, max_w=None, fmt="PNG", quality=85, crop=None):
    im = Image.open(path)
    if crop:
        im = im.crop(crop)
    if max_w and im.width > max_w:
        im = im.resize((max_w, round(im.height * max_w / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    if fmt == "JPEG":
        im.convert("RGB").save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
        mime = "jpeg"
    elif fmt == "WEBP":
        im.save(buf, "WEBP", quality=quality, method=6)
        mime = "webp"
    else:
        if im.mode == "RGBA":
            im = im.quantize(colors=200, method=Image.FASTOCTREE, dither=Image.FLOYDSTEINBERG)
        im.save(buf, "PNG", optimize=True)
        mime = "png"
    return f"data:image/{mime};base64," + base64.b64encode(buf.getvalue()).decode()


def foldy(pose, size=220):
    """A Foldy pose cut to its art box (1024 canvas -> size px). Returns (uri, w, h)."""
    im = Image.open(FOLDY / f"{pose}.png").convert("RGBA")
    return im


def foldy_pair(pose, size=240):
    """Open-eyed and shut-eyed frames of one pose, cropped to the same box."""
    a = Image.open(FOLDY / f"{pose}.png").convert("RGBA")
    shut_p = FOLDY / f"{pose}_shut.png"
    b = Image.open(shut_p).convert("RGBA") if shut_p.exists() else None
    box = a.getbbox()
    if b:
        bb = b.getbbox()
        box = (min(box[0], bb[0]), min(box[1], bb[1]), max(box[2], bb[2]), max(box[3], bb[3]))
    out = []
    for im in (a, b):
        if im is None:
            out.append(None)
            continue
        c = im.crop(box)
        c = c.resize((size, round(c.height * size / c.width)), Image.LANCZOS)
        buf = io.BytesIO()
        c.save(buf, "WEBP", quality=88, method=6)
        out.append("data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode())
    w = size
    h = round((box[3] - box[1]) * size / (box[2] - box[0]))
    return out[0], out[1], w, h


def walk_frames(direction="r", h=150):
    """Six walk frames on one shared box (keeps the ground line), as webp data URIs."""
    ims = [Image.open(FOLDY / f"walk_{direction}_{i}.png").convert("RGBA") for i in range(1, 7)]
    lifts = [0, 0, 11, 7, 0, 0]
    box = None
    for im in ims:
        b = im.getbbox()
        box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    box = (box[0], box[1] - 12, box[2], 990)
    out = []
    scale = h / (box[3] - box[1])
    w = round((box[2] - box[0]) * scale)
    for im, lift in zip(ims, lifts):
        c = im.crop(box)
        if lift:
            shifted = Image.new("RGBA", c.size)
            shifted.paste(c, (0, -lift))
            c = shifted
        c = c.resize((w, h), Image.LANCZOS)
        buf = io.BytesIO()
        c.save(buf, "WEBP", quality=88, method=6)
        out.append("data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode())
    return out, w, h


# ---- svg helpers ----
PAPER_DEFS = """
<filter id="grain" x="0" y="0" width="100%" height="100%">
  <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="3" seed="7" result="n"/>
  <feColorMatrix in="n" type="matrix" values="0 0 0 0 0.45  0 0 0 0 0.33  0 0 0 0 0.22  0 0 0 0.09 0" result="g"/>
  <feComposite in="g" in2="SourceGraphic" operator="in" result="gi"/>
  <feMerge><feMergeNode in="SourceGraphic"/><feMergeNode in="gi"/></feMerge>
</filter>
<filter id="lift" x="-10%" y="-10%" width="120%" height="135%" color-interpolation-filters="sRGB">
  <feGaussianBlur in="SourceAlpha" stdDeviation="1.2"/><feOffset dy="1.5" result="a"/>
  <feFlood flood-color="#7a4a2e" flood-opacity="0.28"/><feComposite in2="a" operator="in" result="s1"/>
  <feGaussianBlur in="SourceAlpha" stdDeviation="5"/><feOffset dy="5" result="b"/>
  <feFlood flood-color="#7a4a2e" flood-opacity="0.18"/><feComposite in2="b" operator="in" result="s2"/>
  <feMerge><feMergeNode in="s2"/><feMergeNode in="s1"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<filter id="liftnight" x="-10%" y="-10%" width="120%" height="135%" color-interpolation-filters="sRGB">
  <feGaussianBlur in="SourceAlpha" stdDeviation="1.2"/><feOffset dy="1.5" result="a"/>
  <feFlood flood-color="#0b1030" flood-opacity="0.5"/><feComposite in2="a" operator="in" result="s1"/>
  <feGaussianBlur in="SourceAlpha" stdDeviation="5"/><feOffset dy="5" result="b"/>
  <feFlood flood-color="#0b1030" flood-opacity="0.4"/><feComposite in2="b" operator="in" result="s2"/>
  <feMerge><feMergeNode in="s2"/><feMergeNode in="s1"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
"""

REDUCED = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"


def torn(x, y, w, h, amp=3.0, step=14, seed=1, edges="tblr"):
    """A rectangle whose chosen edges are torn (jagged), as a path d string."""
    r = random.Random(seed)
    pts = []

    def edge(x0, y0, x1, y1, torn_):
        n = max(2, int(math.hypot(x1 - x0, y1 - y0) / step))
        nx, ny = (y1 - y0), -(x1 - x0)
        L = math.hypot(nx, ny) or 1
        nx, ny = nx / L, ny / L
        for i in range(n):
            t = i / n
            j = r.uniform(-amp, amp) if torn_ and i else 0
            pts.append((x0 + (x1 - x0) * t + nx * j, y0 + (y1 - y0) * t + ny * j))

    edge(x, y, x + w, y, "t" in edges)
    edge(x + w, y, x + w, y + h, "r" in edges)
    edge(x + w, y + h, x, y + h, "b" in edges)
    edge(x, y + h, x, y, "l" in edges)
    return "M" + " L".join(f"{a:.1f} {b:.1f}" for a, b in pts) + "Z"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def write(path, s):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(s)
    return path.stat().st_size


def blink_css(cls, period=5.0, at=0.0):
    """CSS for an open/shut pair: shut frame shows for ~0.16 s every period seconds."""
    p = 0.16 / period * 100
    return (f"@keyframes {cls}{{0%,{100 - p:.2f}%{{opacity:0}}{100 - p + 0.01:.2f}%,100%{{opacity:1}}}}"
            f".{cls}{{opacity:0;animation:{cls} {period}s {-at:.2f}s infinite steps(1)}}")


def foldy_blink(pose, x, y, w, cls, period=5.0, at=0.0, extra=""):
    o, s, iw, ih = foldy_pair(pose, size=int(w * 1.6))
    h = w * ih / iw
    g = f'<g {extra}><image href="{o}" x="{x}" y="{y}" width="{w}" height="{h:.1f}"/>'
    if s:
        g += f'<image class="{cls}" href="{s}" x="{x}" y="{y}" width="{w}" height="{h:.1f}"/>'
    g += "</g>"
    return g, blink_css(cls, period, at) if s else "", h


def walker(x0, x1, ground_y, h, dur=14.0, direction="r", cls="wk"):
    """Foldy walking across: 6 frames swapped at 10 fps, the group sliding from x0 to x1."""
    frames, w, fh = walk_frames(direction, h)
    css = [f"@keyframes {cls}m{{from{{transform:translate({x0}px,0)}}to{{transform:translate({x1}px,0)}}}}",
           f".{cls}{{animation:{cls}m {dur}s linear infinite}}",
           f"@keyframes {cls}f{{0%,16.6%{{opacity:1}}16.7%,100%{{opacity:0}}}}"]
    imgs = []
    for i, f in enumerate(frames):
        css.append(f".{cls}{i}{{opacity:0;animation:{cls}f .6s {-0.6 + i * 0.1:.2f}s infinite steps(1)}}")
        imgs.append(f'<image class="{cls}{i}" href="{f}" x="0" y="{ground_y - fh}" width="{w}" height="{fh}"/>')
    body = f'<g class="{cls}">' + "".join(imgs) + "</g>"
    return body, "".join(css), w


def text_block(doc, lines, f, size, x, y, lh, fill, anchor="start"):
    out = []
    for i, ln in enumerate(lines):
        out.append(doc.text(ln, f, size, x, y + i * lh, fill, anchor))
    return "".join(out)
