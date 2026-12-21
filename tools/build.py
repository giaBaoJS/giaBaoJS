"""Builds three paper-style GitHub profile README mockups into /tmp/rdm2/out/<name>/.

  A  pop-up   : cream paper, a pop-up book; chapters with ribbons, pop-up cards
  B  scrapbook: kraft desk; sticky notes, polaroids with washi tape, a receipt
  C  universe : navy night; floating paper islands, glowing lanterns, a sleepy moon
"""
import math, random, sys
from common import *

W = 1200


def theme(name):
    if name == "a":
        return dict(key="a", dir="a-popup", bg=C["cream"], card=C["paper"], ink=C["ink"], sub="#5b5e8c",
                    accent=C["tangerine"], head=BALOO, body=NUNITO, filt="lift", dark=False)
    if name == "b":
        return dict(key="b", dir="b-scrapbook", bg="#d9a273", card="#fffdf7", ink="#3a2a20", sub="#6b5444",
                    accent=C["bubblegum"], head=HAND, body=NUNITO, filt="lift", dark=False)
    return dict(key="c", dir="c-universe", bg=C["night"], card="#313b73", ink="#fff6e6", sub="#c9c6ec",
                accent=C["lemon"], head=BALOO, body=NUNITO, filt="liftnight", dark=True)


def svg_doc(doc, w, h, body, label, css="", defs=""):
    style = f"<style>{css}{REDUCED}@media (prefers-reduced-motion: reduce){{.tg0,.wk0,.fw0{{opacity:1!important}}}}</style>" if css else ""
    return doc.svg(w, h, style + body, label, PAPER_DEFS + defs)


def bg_rect(t, w, h, r=22):
    return (f'<rect width="{w}" height="{h}" rx="{r}" fill="{t["bg"]}"/>'
            f'<rect width="{w}" height="{h}" rx="{r}" fill="{t["bg"]}" filter="url(#grain)"/>')


def star_path(cx, cy, r, points=4, inner=0.38):
    pts = []
    for i in range(points * 2):
        a = math.pi * i / points - math.pi / 2
        rr = r if i % 2 == 0 else r * inner
        pts.append(f"{cx + rr * math.cos(a):.1f} {cy + rr * math.sin(a):.1f}")
    return "M" + " L".join(pts) + "Z"


def twinkles(spots, color, cls="tw", points=4):
    css = (f"@keyframes {cls}{{0%,100%{{opacity:.25;transform:scale(.7)}}50%{{opacity:1;transform:scale(1)}}}}"
           f".{cls}{{transform-box:fill-box;transform-origin:center;animation:{cls} 2.6s ease-in-out infinite}}")
    g = []
    for i, (x, y, r) in enumerate(spots):
        g.append(f'<path class="{cls}" style="animation-delay:{-i * 0.47:.2f}s" d="{star_path(x, y, r, points)}" fill="{color}"/>')
    return "".join(g), css


# ------------------------------------------------------------------ hero
def hero(t):
    doc = Doc()
    k = t["key"]
    img = data_uri(GEN / f"hero_{k}.png", max_w=1600, fmt="JPEG", quality=84)
    css = ""
    if k == "c":
        H = 560
        top = 150
        body = (f'<clipPath id="clip"><rect width="{W}" height="{H}" rx="22"/></clipPath><g clip-path="url(#clip)">'
                f'<rect width="{W}" height="{H}" fill="{C["night"]}"/>'
                f'<image href="{img}" x="0" y="{top}" width="{W}" height="{W * 724 / 2172:.1f}" preserveAspectRatio="xMidYMid slice"/>')
        tw, c1 = twinkles([(80, 40, 7), (260, 110, 5), (420, 30, 6), (760, 36, 5), (985, 62, 7), (1120, 50, 6),
                           (1010, 210, 5), (150, 230, 5), (640, 205, 6), (1150, 300, 5)], C["lemon"], points=5)
        css += c1
        body += tw
        body += doc.text("Paul Nguyen", BALOO, 58, W / 2, 70, C["cream"], "middle")
        body += doc.text("FOUNDER OF PEEKAFOLD  ·  WELCOME TO THE FOLDY UNIVERSE", NUNITO, 16, W / 2, 104, C["lemon"], "middle", tracking=0.18)
        body += doc.text("I'm the founder of Peekafold. Every island below is something I build.", NUNITO, 19, W / 2, 132, "#c9c6ec", "middle")
        # island labels that bob
        labels = [("Peekafold", 735, 318, C["bubblegum"]), ("Foldy Toons", 255, 175, C["sky"]),
                  ("Foldy Frenzy", 945, 175, C["tangerine"]), ("Foldy Freeze", 160, 418, C["mint"]),
                  ("Open source", 1045, 405, C["lilac"])]
        css += "@keyframes bob{0%,100%{transform:translateY(0)}50%{transform:translateY(-6px)}}.bob{animation:bob 3.2s ease-in-out infinite}"
        for i, (s, x, y, col) in enumerate(labels):
            tw_ = font(BALOO_S).width(s, 17) + 26
            body += (f'<g class="bob" style="animation-delay:{-i * 0.6:.1f}s"><g filter="url(#liftnight)">'
                     f'<rect x="{x - tw_ / 2:.1f}" y="{y - 20}" width="{tw_:.1f}" height="30" rx="8" fill="{C["paper"]}"/>'
                     f'<rect x="{x - tw_ / 2:.1f}" y="{y - 20}" width="6" height="30" rx="3" fill="{col}"/></g>'
                     + doc.text(s, BALOO_S, 17, x + 3, y + 1, C["ink"], "middle") + "</g>")
        gf, cf, fh = foldy_blink("cheer", 548, 0, 104, "hc", period=4.4)
        css += cf + "@keyframes hj{0%,70%,100%{transform:translateY(0)}80%{transform:translateY(-14px)}90%{transform:translateY(0)}}.hj{animation:hj 3.4s ease-out infinite}"
        body += f'<g class="hj">' + gf.replace('y="0"', f'y="{top + 218 - fh:.1f}"') + "</g>"
        wk, c2, ww = walker(-140, W + 20, H - 14, 92, dur=16, cls="wk")
        css += c2
        body += wk + "</g>"
        alt = "Paul Nguyen. Welcome to the Foldy universe: Peekafold, Foldy Toons, Foldy Frenzy, Foldy Freeze and open source, as floating paper islands."
        return svg_doc(doc, W, H, body, alt, css)

    H = round(W * 725 / 2170)
    body = (f'<clipPath id="clip"><rect width="{W}" height="{H}" rx="22"/></clipPath><g clip-path="url(#clip)">'
            f'<image href="{img}" width="{W}" height="{H}" preserveAspectRatio="xMidYMid slice"/>')
    taglines = ["I fold paper into apps.", "I build pop-up books for little hands.", "I send my bug fixes upstream."]
    css += ("@keyframes tg{0%{opacity:0;transform:translateY(8px)}2%,31.4%{opacity:1;transform:translateY(0)}"
            "33.4%,100%{opacity:0;transform:translateY(-6px)}}.tg{opacity:0;animation:tg 10.5s ease-in-out infinite}")
    if k == "a":
        x0 = 64
        body += doc.text("FOUNDER  ·  PEEKAFOLD", NUNITO, 15, x0, 96, C["tangerine"], tracking=0.22)
        body += doc.text("Paul Nguyen", BALOO, 66, x0, 166, C["ink"])
        for i, s in enumerate(taglines):
            body += f'<g class="tg{" tg0" if i == 0 else ""}" style="animation-delay:{i * 3.5}s">' + doc.text(s, BALOO_S, 27, x0, 216, "#e2577f") + "</g>"
        lines = doc.wrap("I'm the maker of Foldy, a papercraft hippo who lives in a pop-up book. React Native, Skia and WebGPU, made in Ho Chi Minh City.", NUNITO, 19, 360)
        body += text_block(doc, lines, NUNITO, 19, x0, 262, 28, "#5b5e8c")
        tw, c1 = twinkles([(820, 70, 10), (1150, 300, 8), (705, 250, 7), (1160, 120, 6), (540, 60, 6)], C["lemon"])
        css += c1
        body += tw
        alt = "Paul Nguyen, founder of Peekafold. I fold paper into apps: Foldy the papercraft hippo pops out of an open pop-up book."
    else:
        x0 = 56
        # a taped note for the name
        body += (f'<g transform="rotate(-2 260 150)" filter="url(#lift)"><path d="{torn(40, 52, 470, 262, 2.2, 11, seed=3)}" fill="#fffdf7"/>'
                 f'<rect x="215" y="38" width="110" height="30" fill="{C["lilac"]}" opacity=".85" transform="rotate(3 270 53)"/>')
        body += doc.text("hi, I'm", HAND, 30, x0 + 22, 112, "#8a6a55")
        body += doc.text("Paul Nguyen", BALOO, 66, x0 + 20, 172, "#3a2a20")
        for i, s in enumerate(taglines):
            body += f'<g class="tg{" tg0" if i == 0 else ""}" style="animation-delay:{i * 3.5}s">' + doc.text(s, HAND, 30, x0 + 22, 214, "#d6456f") + "</g>"
        lines = doc.wrap("Founder of Peekafold. Maker of Foldy, the papercraft hippo. React Native, Skia, WebGPU. Ho Chi Minh City.", NUNITO, 18, 400)
        body += text_block(doc, lines, NUNITO, 18, x0 + 22, 250, 26, "#6b5444") + "</g>"
        # stamp
        css += ("@keyframes stamp{0%,8%{opacity:0;transform:scale(1.6) rotate(-14deg)}12%{opacity:1;transform:scale(.95) rotate(-10deg)}"
                "15%,100%{opacity:1;transform:scale(1) rotate(-10deg)}}.stamp{transform-box:fill-box;transform-origin:center;animation:stamp 9s ease-out infinite}")
        body += (f'<g class="stamp"><circle cx="590" cy="96" r="50" fill="none" stroke="#d6456f" stroke-width="4" opacity=".85"/>'
                 f'<circle cx="590" cy="96" r="42" fill="none" stroke="#d6456f" stroke-width="1.5" opacity=".85"/>'
                 + doc.text("SHIPPED", BALOO, 22, 590, 93, "#d6456f", "middle") + doc.text("DEC 2026", NUNITO, 12, 590, 112, "#d6456f", "middle") + "</g>")
        alt = "Hi, I'm Paul Nguyen, founder of Peekafold, on a paper craft desk with Foldy holding a pencil."
    body += "</g>"
    return svg_doc(doc, W, H, body, alt, css)


# ------------------------------------------------------------------ buttons
BUTTONS = [("site", "peekafold.com", C["bubblegum"]), ("appstore", "App Store", C["sky"]),
           ("play", "Google Play", C["mint"]), ("foldyworld", "Foldy World", C["tangerine"]), ("x", "Follow on X", C["lilac"]), ("mail", "Email", C["lemon"])]


def button(t, label, col, i):
    doc = Doc()
    tw_ = font(BALOO_S).width(label, 19)
    w = int(tw_ + 66)
    h = 60
    k = t["key"]
    fill = t["card"] if k != "a" else C["paper"]
    ink = t["ink"]
    rot = [-1.5, 1, -0.5, 1.5, -1][i % 5] if k == "b" else 0
    body = f'<g transform="rotate({rot} {w / 2} {h / 2})">'
    if k == "c":
        body += f'<rect x="6" y="6" width="{w - 12}" height="{h - 20}" rx="12" fill="{fill}" stroke="{col}" stroke-width="2" filter="url(#liftnight)"/>'
    elif k == "b":
        body += f'<path d="{torn(4, 6, w - 8, h - 13, 1.4, 9, seed=i + 4)}" fill="{fill}" filter="url(#lift)"/>'
        body += f'<rect x="{w / 2 - 22}" y="1" width="44" height="14" fill="{col}" opacity=".85"/>'
    else:
        body += f'<rect x="6" y="6" width="{w - 12}" height="{h - 20}" rx="12" fill="{fill}" filter="url(#lift)"/>'
        body += f'<rect x="6" y="6" width="{w - 12}" height="{h - 20}" rx="12" fill="{fill}" filter="url(#grain)"/>'
    body += f'<circle cx="28" cy="26" r="7" fill="{col}"/>'
    body += doc.text(label, BALOO_S, 19, 44, 32, ink) + "</g>"
    return svg_doc(doc, w, h, body, label), w


# ------------------------------------------------------------------ section header
def header(t, num, title, sub, pose, i):
    doc = Doc()
    k = t["key"]
    H = 104
    css = ""
    body = "" if k == "b" else bg_rect(t, W, H, 16)
    if k == "a":
        body += f'<path d="M40 14 h56 v78 l-28 -16 l-28 16z" fill="{C["bubblegum"]}" filter="url(#lift)"/>'
        body += doc.text(num, BALOO, 30, 68, 58, C["paper"], "middle")
        body += doc.text(title, BALOO, 44, 122, 56, C["ink"])
        body += doc.text(sub, NUNITO, 20, 124, 86, "#5b5e8c")
        body += f'<line x1="124" y1="98" x2="1040" y2="98" stroke="{C["shadow"]}" stroke-width="2" stroke-dasharray="2 9" stroke-linecap="round" opacity=".7"/>'
    elif k == "b":
        cols = [C["lemon"], C["mint"], C["sky"], C["bubblegum"], C["lilac"]]
        body += (f'<g transform="rotate(-1.5 300 52)" filter="url(#lift)"><path d="{torn(20, 12, 860, 80, 1.6, 12, seed=20 + i, edges="b")}" fill="{cols[i % 5]}"/>'
                 f'<rect x="20" y="12" width="860" height="80" fill="{cols[i % 5]}" filter="url(#grain)" opacity=".6"/>'
                 + doc.text(num, HAND, 30, 44, 64, "#3a2a20", tracking=0.05) + doc.text(title, HAND, 42, 96, 64, "#3a2a20")
                 + doc.text(sub, NUNITO, 18, 98 + font(HAND).width(title, 42) + 18, 62, "#5a4636") + "</g>")
    else:
        body += f'<path d="M30 56 l22 -22 l22 22 l-22 22z" fill="{C["lemon"]}"/>'
        body += doc.text(num, BALOO, 20, 52, 63, C["night"], "middle")
        body += doc.text(title, BALOO, 44, 96, 58, C["cream"])
        body += doc.text(sub, NUNITO, 20, 98, 88, "#c9c6ec")
        body += f'<line x1="98" y1="99" x2="1040" y2="99" stroke="{C["lemon"]}" stroke-width="2" stroke-dasharray="1 10" stroke-linecap="round" opacity=".55"/>'
    if pose:
        g, c, h = foldy_blink(pose, 1060, 0, 96, f"bl{i}", period=4.2 + i * 0.7, at=i * 1.3)
        if h > H - 6:
            g, c, h = foldy_blink(pose, 1060, 0, round(96 * (H - 6) / h), f"bl{i}", period=4.2 + i * 0.7, at=i * 1.3)
        y = H - h - 2
        g = g.replace('y="0"', f'y="{y:.1f}"')
        css += c
        body += g
    return svg_doc(doc, W, H, body, f"{num} {title}. {sub}", css)


# ------------------------------------------------------------------ stats
def stats(t):
    doc = Doc()
    k = t["key"]
    H = 132
    cols = [C["bubblegum"], C["sky"], C["tangerine"], C["mint"]]
    css = ("@keyframes sway{0%,100%{transform:rotate(-1.2deg)}50%{transform:rotate(1.2deg)}}"
           ".sw{transform-box:fill-box;transform-origin:50% 0;animation:sway 4s ease-in-out infinite}")
    body = ""
    cw = 270
    gap = (W - 4 * cw) / 5
    for i, (n, label) in enumerate(STATS):
        x = gap + i * (cw + gap)
        body += f'<g class="sw" style="animation-delay:{-i * 1.1:.1f}s">'
        if k == "c":
            body += (f'<g filter="url(#liftnight)"><rect x="{x}" y="14" width="{cw}" height="100" rx="16" fill="{t["card"]}"/></g>'
                     f'<circle cx="{x + cw / 2}" cy="14" r="5" fill="{C["lemon"]}"/>')
        else:
            body += (f'<g filter="url(#lift)"><path d="{torn(x, 14, cw, 100, 2.2, 10, seed=40 + i, edges="tb")}" fill="{t["card"]}"/></g>'
                     f'<path d="{torn(x, 14, cw, 100, 2.2, 10, seed=40 + i, edges="tb")}" fill="{t["card"]}" filter="url(#grain)"/>'
                     f'<rect x="{x}" y="14" width="{cw}" height="10" fill="{cols[i]}"/>')
            if k == "b":
                body += f'<rect x="{x + cw / 2 - 30}" y="6" width="60" height="18" fill="{cols[(i + 2) % 4]}" opacity=".8" transform="rotate({(-1) ** i * 4} {x + cw / 2} 15)"/>'
        nf = BALOO
        body += doc.text(n, nf, 50, x + cw / 2, 76, cols[i] if k == "c" else t["ink"], "middle")
        body += doc.text(label, NUNITO, 18, x + cw / 2, 102, t["sub"], "middle") + "</g>"
    return svg_doc(doc, W, H, body, "2 stores live, 7 app languages, 190+ pull requests merged upstream, 4.3k contributions a year.", css)


# ------------------------------------------------------------------ universe card
def card(t, i, title, desc, status, pose, col):
    doc = Doc()
    k = t["key"]
    w, h = 590, 268
    css = ""
    body = ""
    if k == "a":
        body += (f'<g filter="url(#lift)"><rect x="10" y="10" width="{w - 20}" height="{h - 24}" rx="18" fill="{C["paper"]}"/></g>'
                 f'<rect x="10" y="10" width="{w - 20}" height="{h - 24}" rx="18" fill="{C["paper"]}" filter="url(#grain)"/>'
                 f'<path d="M10 28 a18 18 0 0 1 18 -18 h{w - 56} a18 18 0 0 1 18 18 v22 h-{w - 20}z" fill="{col}"/>'
                 f'<line x1="{w / 2}" y1="50" x2="{w / 2}" y2="{h - 14}" stroke="{C["shadow"]}" stroke-opacity=".18" stroke-width="2"/>')
        ty = 98
    elif k == "b":
        rot = [-1.6, 1.3, 1.0, -1.2][i % 4]
        body += (f'<g transform="rotate({rot} {w / 2} {h / 2})"><g filter="url(#lift)"><rect x="18" y="18" width="{w - 36}" height="{h - 40}" fill="#fffdf7"/></g>'
                 f'<rect x="34" y="34" width="210" height="{h - 72}" fill="{col}" opacity=".55"/>'
                 f'<rect x="{w / 2 - 50}" y="8" width="100" height="24" fill="{[C["lilac"], C["mint"], C["lemon"], C["sky"]][i % 4]}" opacity=".85" transform="rotate({(-1) ** i * 3} {w / 2} 20)"/>')
        ty = 74
    else:
        body += (f'<g filter="url(#liftnight)"><rect x="10" y="10" width="{w - 20}" height="{h - 24}" rx="20" fill="{t["card"]}"/></g>'
                 f'<rect x="10" y="10" width="{w - 20}" height="{h - 24}" rx="20" fill="none" stroke="{col}" stroke-opacity=".7" stroke-width="2"/>'
                 f'<radialGradient id="glow{i}"><stop offset="0" stop-color="{col}" stop-opacity=".5"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></radialGradient>'
                 f'<circle cx="140" cy="{h / 2}" r="120" fill="url(#glow{i})"/>')
        css += "@keyframes glow{0%,100%{opacity:.6}50%{opacity:1}}"
        ty = 74
    # Foldy on the left
    fw = 136
    g, c, fh = foldy_blink(pose, 0, 0, fw, f"cb{i}", period=4.5 + i * 0.8, at=i)
    fx, fy = 64, h - 26 - fh - (8 if k == "b" else 0)
    if k != "b":
        fy = h - 22 - fh
    css += c + ("@keyframes hop{0%,82%,100%{transform:translateY(0)}88%{transform:translateY(-10px)}94%{transform:translateY(0)}}"
                f".hp{i}{{animation:hop 5s {-i * 1.2}s ease-out infinite}}")
    body += f'<g class="hp{i}" transform="translate({fx} {fy:.1f})">{g}</g>'
    tx = 268
    tf = HAND if k == "b" else BALOO
    body += doc.text(title, tf, 46 if k == "b" else 38, tx, ty, t["ink"] if k != "b" else "#3a2a20")
    lines = doc.wrap(desc, NUNITO, 22, w - tx - 26)
    body += text_block(doc, lines, NUNITO, 22, tx, ty + 38, 28, t["sub"] if k != "b" else "#6b5444")
    sw = font(NUNITO).width(status, 16) + 28
    sy = h - 64
    live = status.startswith("Live")
    pill = col
    body += (f'<rect x="{tx}" y="{sy}" width="{sw:.1f}" height="32" rx="16" fill="{pill}" opacity="{0.95 if k != "c" else 1}"/>'
             + doc.text(status, NUNITO, 16, tx + 14, sy + 22, C["ink"]))
    if live:
        css += "@keyframes ping{0%{r:4;opacity:1}100%{r:12;opacity:0}}.ping{animation:ping 1.8s ease-out infinite}"
        body += (f'<circle class="ping" cx="{tx + sw + 16:.1f}" cy="{sy + 16}" r="4" fill="{C["leaf"]}"/>'
                 f'<circle cx="{tx + sw + 16:.1f}" cy="{sy + 16}" r="4" fill="{C["leaf"]}"/>')
    if k == "b":
        body += "</g>"
    return svg_doc(doc, w, h, body, f"{title}: {desc} {status}.", css)


# ------------------------------------------------------------------ stack tags
def stack(t):
    doc = Doc()
    k = t["key"]
    cols = [C["bubblegum"], C["sky"], C["lemon"], C["mint"], C["lilac"], C["tangerine"], C["leaf"]]
    css = ("@keyframes tag{0%,100%{transform:rotate(-3deg)}50%{transform:rotate(3deg)}}"
           ".tg2{transform-box:fill-box;transform-origin:50% 0;animation:tag 3.6s ease-in-out infinite}")
    H = 150
    body = bg_rect(t, W, H)
    x, y = 30, 26
    if k != "c":
        body += f'<path d="M20 22 Q600 44 1180 22" stroke="{C["shadow"] if k == "a" else "#7a5238"}" stroke-width="2" fill="none" opacity=".6"/>'
    else:
        body += f'<path d="M20 22 Q600 44 1180 22" stroke="{C["lemon"]}" stroke-width="1.5" fill="none" opacity=".5"/>'
    tags = []
    fs = 20
    while sum(font(BALOO_S).width(s, fs) + 34 for s in STACK) + 10 * (len(STACK) - 1) > W - 40:
        fs -= 0.5
    total = sum(font(BALOO_S).width(s, fs) + 34 for s in STACK) + 10 * (len(STACK) - 1)
    x = (W - total) / 2
    for i, s in enumerate(STACK):
        tw_ = font(BALOO_S).width(s, fs) + 34
        cy = 22 + 22 * math.sin(math.pi * (x + tw_ / 2) / W) - 2
        fill = cols[i % 7] if k != "c" else t["card"]
        stroke = f' stroke="{cols[i % 7]}" stroke-width="2"' if k == "c" else ""
        ink = C["ink"] if k != "c" else C["cream"]
        tags.append(f'<g class="tg2" style="animation-delay:{-i * 0.37:.2f}s">'
                    f'<line x1="{x + tw_ / 2:.1f}" y1="{cy:.1f}" x2="{x + tw_ / 2:.1f}" y2="{cy + 22:.1f}" stroke="{ink}" stroke-opacity=".5" stroke-width="1.5"/>'
                    f'<g filter="url(#{t["filt"]})"><path d="M{x:.1f} {cy + 34:.1f} l12 -12 h{tw_ - 24:.1f} l12 12 v40 h-{tw_:.1f}z" fill="{fill}"{stroke}/></g>'
                    f'<circle cx="{x + tw_ / 2:.1f}" cy="{cy + 30:.1f}" r="3.5" fill="{t["bg"]}"/>'
                    + doc.text(s, BALOO_S, fs, x + tw_ / 2, cy + 64, ink, "middle") + "</g>")
        x += tw_ + 10
    body += "".join(tags)
    return svg_doc(doc, W, H, body, "Built with " + ", ".join(STACK) + ".", css)


# ------------------------------------------------------------------ upstream
def upstream(t):
    doc = Doc()
    k = t["key"]
    rows = UPSTREAM_TOP[:10]
    H = 120 + 34 * len(rows) // 2 + 70
    mx = max(r[1] for r in rows)
    css = ("@keyframes grow{0%{transform:scaleX(0)}100%{transform:scaleX(1)}}"
           ".gr{transform-box:fill-box;transform-origin:0 50%;animation:grow 1.6s cubic-bezier(.2,.8,.2,1) both}")
    body = ""
    if k == "b":
        # a receipt
        rw = 760
        rx = (W - rw) / 2
        H = 120 + 34 * len(rows) + 120
        body += (f'<g filter="url(#lift)"><path d="{torn(rx, 10, rw, H - 30, 5, 12, seed=77, edges="tb")}" fill="#fffdf7"/></g>'
                 + doc.text("UPSTREAM RECEIPT", NUNITO, 18, W / 2, 58, "#3a2a20", "middle", tracking=0.25)
                 + doc.text("pull requests merged into other people's projects", HAND, 22, W / 2, 86, "#8a6a55", "middle")
                 + f'<line x1="{rx + 40}" y1="104" x2="{rx + rw - 40}" y2="104" stroke="#3a2a20" stroke-dasharray="4 6" opacity=".5"/>')
        y = 136
        for name, n in rows:
            body += doc.text(name, NUNITO, 20, rx + 50, y, "#3a2a20")
            dots_x = rx + 60 + font(NUNITO).width(name, 20)
            body += f'<line x1="{dots_x:.1f}" y1="{y - 4}" x2="{rx + rw - 100}" y2="{y - 4}" stroke="#3a2a20" stroke-dasharray="1 6" stroke-linecap="round" opacity=".45"/>'
            body += doc.text(f"{n} PRs", NUNITO, 20, rx + rw - 50, y, "#3a2a20", "end")
            y += 34
        body += f'<line x1="{rx + 40}" y1="{y - 8}" x2="{rx + rw - 40}" y2="{y - 8}" stroke="#3a2a20" stroke-dasharray="4 6" opacity=".5"/>'
        body += doc.text("TOTAL", BALOO, 28, rx + 50, y + 30, "#3a2a20") + doc.text("190+ PRs · 60+ projects", BALOO, 28, rx + rw - 50, y + 30, "#d6456f", "end")
        body += doc.text("thank you, open source ♥", HAND, 22, W / 2, y + 64, "#8a6a55", "middle")
        return svg_doc(doc, W, H, body, "190+ pull requests merged into 60+ open-source projects; selected: " + ", ".join(r[0] for r in rows) + ".", css)
    H = 140 + 46 * math.ceil(len(rows) / 2)
    body += bg_rect(t, W, H)
    big = C["cream"] if k == "c" else C["ink"]
    body += doc.text("190+", BALOO, 64, 40, 78, C["lemon"] if k == "c" else "#e2577f")
    body += doc.text("PRs merged into 60+ open-source projects", BALOO_S, 26, 40 + font(BALOO).width("190+", 64) + 18, 70, big)
    cols = [C["bubblegum"], C["sky"], C["lemon"], C["mint"], C["lilac"], C["tangerine"]]
    for j, (name, n) in enumerate(rows):
        col_ = j % 2
        row = j // 2
        x = 40 + col_ * 570
        y = 120 + row * 46
        bw = 260 * n / mx
        body += doc.text(name, NUNITO, 20, x, y + 20, t["sub"])
        body += (f'<rect class="gr" style="animation-delay:{j * 0.08:.2f}s" x="{x + 220}" y="{y + 2}" width="{bw:.1f}" height="24" rx="6" fill="{cols[j % 6]}"/>'
                 + doc.text(str(n), BALOO_S, 20, x + 230 + bw, y + 21, big))
    return svg_doc(doc, W, H, body, "190+ pull requests merged into 60+ open-source projects; selected: " + ", ".join(r[0] for r in rows) + ".", css)


# ------------------------------------------------------------------ activity
def activity(t):
    doc = Doc()
    k = t["key"]
    total, weeks = contrib_weeks()
    weeks = weeks[-53:]
    cell, gap = 17, 4.4
    gw = len(weeks) * (cell + gap)
    x0 = (W - gw) / 2
    y0 = 70
    H = y0 + 7 * (cell + gap) + 46
    mx = sorted(c for w in weeks for c in w)[int(0.95 * sum(len(w) for w in weeks))] or 1
    if k == "c":
        ramp = ["#3a4480", "#5d5aa8", "#8d79d6", "#c4a8ff", C["lemon"]]
    elif k == "b":
        ramp = ["#ead2b8", "#ffc4d6", "#ff8fb1", "#e2577f", "#b83a62"]
    else:
        ramp = ["#f1e6d2", "#d9ccff", C["lilac"], "#8f6ff0", "#5b3fc4"]
    css = ("@keyframes wave{0%,86%,100%{transform:translateY(0)}91%{transform:translateY(-4px)}}"
           ".wv{animation:wave 7s ease-in-out infinite}")
    body = doc.text(f"{total:,} contributions in the last year", BALOO_S, 28, x0, 44, t["ink"] if k != "b" else "#3a2a20")
    body += doc.text("paper tiles, one per day", NUNITO if k != "b" else HAND, 15 if k != "b" else 20, x0 + gw, 42, t["sub"], "end")
    for wi, w in enumerate(weeks):
        body += f'<g class="wv" style="animation-delay:{wi * 0.06:.2f}s">'
        for di, c in enumerate(w):
            lvl = 0 if c == 0 else min(4, 1 + int(3 * c / mx))
            x = x0 + wi * (cell + gap)
            y = y0 + di * (cell + gap)
            body += f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell}" height="{cell}" rx="4" fill="{ramp[lvl]}"/>'
            if lvl >= 3:
                body += f'<path d="M{x + 2:.1f} {y + 2:.1f} l{cell - 6} 0 l-{cell - 6} {cell - 6}z" fill="#fff" opacity=".22"/>'
        body += "</g>"
    return svg_doc(doc, W, H, bg_rect(t, W, H) + f'<g filter="url(#{t["filt"]})">{body}</g>', f"{total} GitHub contributions in the last year, drawn as paper tiles.", css)


# ------------------------------------------------------------------ footer
def footer(t):
    doc = Doc()
    k = t["key"]
    H = 250
    css = ""
    body = ""
    if k == "c":
        body += f'<rect width="{W}" height="{H}" rx="22" fill="{C["night"]}"/>'
        tw, c1 = twinkles([(90, 50, 6), (300, 30, 5), (520, 70, 4), (880, 40, 6), (1100, 80, 5), (700, 24, 4)], C["lemon"], points=5)
        css += c1
        body += tw
        body += f'<path d="M1010 40 a44 44 0 1 0 50 62 a36 36 0 1 1 -50 -62z" fill="{C["lemon"]}"/>'
        body += f'<path d="M0 190 Q200 160 420 186 T860 178 T1200 184 V250 H0z" fill="#4b3f8f"/>'
        g, c, fh = foldy_blink("asleep", 780, 0, 150, "fz", period=99)
        body += g.replace('y="0"', f'y="{214 - fh:.1f}"')
        css += ("@keyframes z{0%{opacity:0;transform:translate(0,0) scale(.6)}20%{opacity:1}100%{opacity:0;transform:translate(28px,-60px) scale(1.2)}}"
                ".z{animation:z 3s ease-out infinite}")
        for i in range(3):
            body += f'<g class="z" style="animation-delay:{i}s">' + doc.text("z", BALOO, 28, 920, 96, C["cream"]) + "</g>"
        body += doc.text("Foldy's asleep. The next island is being folded.", BALOO_S, 30, 60, 110, C["cream"])
        body += doc.text("Made in Ho Chi Minh City · follow along on X @paulNguyenJS", NUNITO, 19, 60, 146, "#c9c6ec")
        return svg_doc(doc, W, H, body, "Foldy is asleep under the moon. Made in Ho Chi Minh City. Follow along on X @paulNguyenJS.", css)
    ground = H - 40
    if k == "a":
        body += f'<rect width="{W}" height="{H}" rx="22" fill="{C["cream"]}"/><rect width="{W}" height="{H}" rx="22" fill="{C["cream"]}" filter="url(#grain)"/>'
        body += f'<path d="{torn(0, ground - 4, W, 48, 3, 12, seed=9, edges="t")}" fill="{C["leaf"]}"/>'
        body += f'<path d="{torn(0, ground + 12, W, 30, 3, 12, seed=10, edges="t")}" fill="#6fbf62"/>'
        body += doc.text("Every fold is a game.", BALOO, 44, W / 2, 78, C["ink"], "middle")
        body += doc.text("Made in Ho Chi Minh City with paper, glue and a lot of patience · X @paulNguyenJS", NUNITO, 19, W / 2, 112, "#5b5e8c", "middle")
    else:
        body += (f'<rect width="{W}" height="{H}" rx="22" fill="{t["bg"]}"/><rect width="{W}" height="{H}" rx="22" fill="{t["bg"]}" filter="url(#grain)"/>'
                 f'<g filter="url(#lift)"><rect x="40" y="{ground}" width="{W - 80}" height="30" rx="4" fill="{C["lemon"]}"/></g>')
        for i in range(0, W - 100, 12):
            hh = 14 if i % 60 == 0 else 7
            body += f'<line x1="{60 + i}" y1="{ground}" x2="{60 + i}" y2="{ground + hh}" stroke="#3a2a20" stroke-width="1.5" opacity=".6"/>'
        body += doc.text("see you on the next page!", HAND, 46, W / 2, 80, "#3a2a20", "middle")
        body += doc.text("Made in Ho Chi Minh City · X @paulNguyenJS · hello@peekafold.com", NUNITO, 19, W / 2, 114, "#5a4636", "middle")
    wk, c2, ww = walker(-130, W + 10, ground + 6, 100, dur=15, cls="fw")
    css += c2
    body += wk
    return svg_doc(doc, W, H, f'<clipPath id="fc"><rect width="{W}" height="{H}" rx="22"/></clipPath><g clip-path="url(#fc)">{body}</g>',
                   "Foldy walks across the page. Made in Ho Chi Minh City. Follow on X @paulNguyenJS.", css)


# ------------------------------------------------------------------ readme
SECTIONS = [
    ("01", "Peekafold", "A pop-up activity book for little ones. Every fold is a game.", "peek"),
    ("02", "The Foldy universe", "One papercraft hippo, many worlds.", "wave"),
    ("03", "Built with", "The tools behind the paper.", "pencil"),
    ("04", "Upstream", "I fix the tools I build with.", "thumbsup"),
    ("05", "Activity", "Folding something every day.", "count"),
]


def build(name):
    t = theme(name)
    d = OUT / t["dir"]
    a = d / "assets"
    sizes = {}
    sizes["hero.svg"] = write(a / "hero.svg", hero(t))
    btns = []
    for i, (key, label, col) in enumerate(BUTTONS):
        s, w = button(t, label, col, i)
        write(a / f"btn-{key}.svg", s)
        btns.append(f'<a href="{LINKS[key]}"><img src="assets/btn-{key}.svg" height="44" alt="{esc(label)}"></a>')
    sizes["stats.svg"] = write(a / "stats.svg", stats(t))
    for i, (num, title, sub, pose) in enumerate(SECTIONS):
        sizes[f"h{num}.svg"] = write(a / f"h{num}.svg", header(t, num, title, sub, pose, i))
    for i, (title, desc, status, pose, col, link) in enumerate(UNIVERSE):
        sizes[f"card{i}.svg"] = write(a / f"card{i}.svg", card(t, i, title, desc, status, pose, col))
    sizes["stack.svg"] = write(a / "stack.svg", stack(t))
    sizes["upstream.svg"] = write(a / "upstream.svg", upstream(t))
    sizes["activity.svg"] = write(a / "activity.svg", activity(t))
    sizes["footer.svg"] = write(a / "footer.svg", footer(t))

    def h(i):
        num, title, sub, _ = SECTIONS[i]
        return f'<img src="assets/h{num}.svg" width="100%" alt="{num} {esc(title)}. {esc(sub)}">'

    cards = []
    for i, (title, desc, status, pose, col, link) in enumerate(UNIVERSE):
        cards.append(f'<a href="{LINKS[link]}"><img src="assets/card{i}.svg" width="49%" alt="{esc(title)}: {esc(desc)} {esc(status)}."></a>')
    md = f"""<!-- Mockup {name.upper()} ({t['dir']}). Artwork: SVGs built by tools/build.py, clips by tools/clips.sh. -->

<a href="{LINKS['site']}"><img src="assets/hero.svg" width="100%" alt="Paul Nguyen, founder of Peekafold and maker of the Foldy universe."></a>

<p align="center">
{chr(10).join(btns)}
</p>

<img src="assets/stats.svg" width="100%" alt="2 stores live, 7 app languages, 190+ pull requests merged upstream, 4.3k contributions a year.">

<br>

{h(0)}

<a href="{LINKS['site']}"><img src="assets/peekafold-clip.webp" width="100%" alt="Peekafold in motion: the pop-up book's spreads, from the duck pond to the letter stamps."></a>

<br><br>

{h(1)}

<p align="center">
{cards[0]}
{cards[1]}
{cards[2]}
{cards[3]}
</p>

<a href="{LINKS['youtube']}"><img src="assets/toons-clip.webp" width="100%" alt="A Foldy Toons short: Foldy and his paper friends."></a>

<br><br>

{h(2)}

<img src="assets/stack.svg" width="100%" alt="Built with {', '.join(STACK)}.">

<br>

{h(3)}

<a href="{LINKS['prs']}"><img src="assets/upstream.svg" width="100%" alt="190+ pull requests merged into 60+ open-source projects."></a>

<br><br>

{h(4)}

<img src="assets/activity.svg" width="100%" alt="GitHub contributions in the last year, as paper tiles.">

<br><br>

<a href="{LINKS['x']}"><img src="assets/footer.svg" width="100%" alt="Foldy walks across the page. Made in Ho Chi Minh City. Follow on X."></a>
"""
    (d / "README.md").write_text(md)
    tot = sum(sizes.values())
    print(name, t["dir"], f"{tot / 1e6:.2f} MB", {k: f"{v / 1e3:.0f}k" for k, v in sizes.items() if v > 150e3})


if __name__ == "__main__":
    for n in (sys.argv[1:] or ["a", "b", "c"]):
        build(n)
