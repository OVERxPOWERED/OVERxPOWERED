#!/usr/bin/env python3
"""
build_collage.py
Draws assets/collage.svg and README.md from assets/src/stats.json.
One cut-paper poster: a diver goes from the sky to the seabed, and the numbers set the scene.
  week total   -> how deep she has dived, and how many swallows break away
  streak       -> one torn sheet of paper around the eye per day in a row
  left band    -> the whole year as halftone, one row per week, newest at the bottom
  moon         -> fills as the last 30 days approach the best 30 days
  waves        -> one torn sheet per month, taller swell = busier month
  then languages, projects, weekdays and the record day, down to the seabed
Finished cut-outs live in assets/src/collage/art (credits in assets/src/collage/SOURCES.md).
"""
import base64
import datetime
import io
import json
import math
import os
import random

import numpy as np
from PIL import Image, ImageChops, ImageFilter, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets", "src", "collage")
ART, FONTS = os.path.join(SRC, "art"), os.path.join(SRC, "fonts")
STATS = json.load(open(os.path.join(ROOT, "assets", "src", "stats.json")))
END = datetime.date.fromisoformat(STATS["date"]) if STATS.get("date") else datetime.datetime.now(datetime.timezone.utc).date()

W, K = 1000, 1.7                             # viewBox width, and raster pixels per unit
BLUE, PERI, INK, PAPER = "#0A1FD6", "#A4AAF0", "#0B0B0D", "#F1F1EE"
SHEETS = [PERI, INK, "#FFFFFF", BLUE]
CONTACT = [("GitHub", "https://github.com/OVERxPOWERED"), ("LinkedIn", "https://www.linkedin.com/in/burhanuddin-bohra-629abb370/"),
           ("Email", "mailto:6burhanuddin6@gmail.com")]


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def css_fonts(*names):
    out = ""
    for n in names:
        b = base64.b64encode(open(os.path.join(FONTS, n + ".woff2"), "rb").read()).decode()
        out += f"@font-face{{font-family:{n};src:url(data:font/woff2;base64,{b}) format('woff2')}}.{n}{{font-family:{n},monospace}}"
    return out


def width(text, font, size):
    return ImageFont.truetype(os.path.join(FONTS, font + ".ttf"), 200).getlength(text) * size / 200


def href(im, **kw):
    buf = io.BytesIO()
    im.save(buf, "WEBP", method=6, **(kw or {"quality": 82}))
    return "data:image/webp;base64," + base64.b64encode(buf.getvalue()).decode()


def art(name, k=1.5):
    """A finished cut-out, embedded exactly as saved: (href, width, height) in units."""
    path = os.path.join(ART, name + ".webp")
    w, h = Image.open(path).size
    return "data:image/webp;base64," + base64.b64encode(open(path, "rb").read()).decode(), w / k, h / k


def axis(dv):
    """Fingertip position and diving direction, read from the cut-out."""
    a = np.asarray(dv.getchannel("A")) > 200
    ys = np.nonzero(a.any(1))[0]
    tip = (np.nonzero(a[ys[-1]])[0].mean() / K, ys[-1] / K)
    feet = (np.nonzero(a[ys[0]])[0].mean() / K, ys[0] / K)
    ln = math.hypot(tip[0] - feet[0], tip[1] - feet[1])
    return tip, ((tip[0] - feet[0]) / ln, (tip[1] - feet[1]) / ln)


def put(piece, x, y, cls=""):
    """Place a cut-out by its centre."""
    h, w, ht = piece
    return f'<g class="{cls}"><image x="{x-w/2:.0f}" y="{y-ht/2:.0f}" width="{w:.0f}" height="{ht:.0f}" href="{h}"/></g>'


def noise1(n, octaves, rng, loop=True):
    """Smooth 1-D noise, several scales summed; loops cleanly when asked."""
    out = np.zeros(n)
    for cells, amp in octaves:
        v = rng.uniform(-1, 1, cells)
        x = np.arange(n) * cells / n
        a = x.astype(int)
        f = x - a
        f = f * f * (3 - 2 * f)
        out += amp * (v[a % cells] * (1 - f) + v[(a + 1) % cells if loop else np.minimum(a + 1, cells - 1)] * f)
    return out


def shade(alpha, dx, dy, blur, strength):
    m = Image.fromarray((np.clip(alpha, 0, 1) * 255).astype(np.uint8))
    m = ImageChops.offset(m, round(dx * K), round(dy * K)).filter(ImageFilter.GaussianBlur(blur * K))
    return np.asarray(m, np.float32) / 255 * strength


def over(rgbimg, color, a):
    return rgbimg * (1 - a[..., None]) + np.asarray(color, np.float32) * a[..., None]


def fibre_tone(shape, rng):
    small = rng.normal(0, 1, (shape[0] // 3 + 1, shape[1] // 3 + 1)).astype(np.float32)
    soft = np.asarray(Image.fromarray(small).resize((shape[1], shape[0]), Image.Resampling.BICUBIC))
    return np.clip(250 + soft * 5 + rng.normal(0, 3, shape), 224, 255)


def torn_stack(eye, r0, pitch, layers):
    """Sheets with ragged holes stacked over the eye. Returns an image centred on the eye."""
    half = round((r0 + pitch * layers + 46) * K)
    n = 2 * half
    yy, xx = np.mgrid[:n, :n].astype(np.float32) - half
    dist, ang = np.hypot(xx, yy) / K, ((np.arctan2(yy, xx) / (2 * np.pi)) % 1)
    base = np.full((n, n, 3), rgb(PERI), np.float32)
    e = eye.resize((round(2 * (r0 + 24) * K),) * 2, Image.Resampling.LANCZOS)
    full = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    full.paste(e, ((n - e.width) // 2,) * 2)
    ea = np.asarray(full.getchannel("A"), np.float32) / 255
    img = over(base, rgb(BLUE), ea)
    m = 4096
    alpha = np.ones((n, n), np.float32)
    for i in range(layers + 1):
        rng = np.random.default_rng(40 + i * 7)
        top = i == layers                                  # the poster's own paper
        edge = r0 + pitch * i + noise1(m, [(5, 4.5), (13, 3.2), (41, 1.9), (150, 1.1), (600, .7)], rng)
        lip = np.clip(5 + noise1(m, [(7, 4), (23, 3), (90, 1.8), (420, 1.1)], rng), 1.2, 15)
        idx = (ang * m).astype(int) % m
        d = dist + rng.normal(0, .35, (n, n))
        sheet = np.clip((d - edge[idx]) * 1.5 + .5, 0, 1)
        ink = np.clip((d - edge[idx] - lip[idx]) * 1.3 + .5, 0, 1)
        img *= (1 - shade(sheet, 2.5, 6, 6, .42) * (1 - sheet))[..., None]
        img *= (1 - shade(sheet, .6, 1.4, 1.2, .35) * (1 - sheet))[..., None]
        img = over(img, (0, 0, 0), sheet) + (fibre_tone((n, n), rng) * sheet)[..., None]
        if top:
            alpha = 1 - ink
        else:
            c = np.asarray(rgb(SHEETS[i % 4]), np.float32) + rng.normal(0, 5, (n, n))[..., None]
            img = img * (1 - ink[..., None]) + np.clip(c, 0, 255) * ink[..., None]
    out = Image.fromarray(np.dstack([np.clip(img, 0, 255), alpha * 255]).astype(np.uint8), "RGBA")
    return out, half / K


def torn_edge(color, h=150, seed=5, slope=16):
    """Ragged top edge of a full-width sheet; solid below 128 units."""
    rng = np.random.default_rng(seed)
    w, hh = round(W * K), round(h * K)
    edge = 62 + np.linspace(slope, -slope, w) + noise1(w, [(4, 9), (11, 5), (37, 2.4), (140, 1.3), (520, .8)], rng, False)
    lip = np.clip(8 + noise1(w, [(6, 5), (21, 4), (80, 2.2), (400, 1.2)], rng, False), 1.5, 20)
    y = np.arange(hh)[:, None] / K + rng.normal(0, .35, (hh, w))
    sheet, ink = np.clip((y - edge) * 1.5 + .5, 0, 1), np.clip((y - edge - lip) * 1.3 + .5, 0, 1)
    sh = np.maximum(shade(sheet, 0, -4, 7, .34), shade(sheet, 0, -1, 1.2, .3)) * (1 - sheet)
    tone = fibre_tone((hh, w), rng)[..., None] * (1 - ink[..., None]) + np.asarray(rgb(color), np.float32) * ink[..., None]
    col = np.where(sheet[..., None] > .02, tone, 0)
    return Image.fromarray(np.dstack([col, np.maximum(sheet, sh) * 255]).astype(np.uint8), "RGBA")


def sheet(color, y, bottom, seed, slope):
    """A new full-width ground that starts with a torn edge at y."""
    return (f'<image x="0" y="{y-62}" width="{W}" height="150" preserveAspectRatio="none" href="{href(torn_edge(color, seed=seed, slope=slope), quality=86)}"/>'
            f'<rect y="{y+84}" width="{W}" height="{bottom-y-84}" fill="{color}"/>')


def moon(share, r, k=1.7):
    """Halftoned lunar photo; the shadow side stays solid black."""
    d = round(2 * r * k)
    im = Image.open(os.path.join(ART, "moon.jpg")).convert("L")
    a = np.asarray(im)
    ys, xs = np.nonzero(a > 28)
    im = im.crop((xs.min(), ys.min(), xs.max(), ys.max())).resize((d, d), Image.Resampling.LANCZOS)
    a = np.asarray(im, np.float32) / 255
    lo, hi = np.percentile(a, (6, 97))
    a = np.clip((a - lo) / (hi - lo), 0, 1)
    v, u = (np.mgrid[:d, :d].astype(np.float32) - d / 2 + .5) / (d / 2)
    rho = np.hypot(u, v)
    limb = np.sqrt(np.clip(1 - v * v, 0, 1))
    lit = np.clip((u - (1 - 2 * max(round(share * 20) / 20, .06)) * limb) * 9 + .5, 0, 1)
    a = (.12 + .88 * a) * lit
    yy, xx = np.mgrid[:d, :d]
    th, p = math.radians(28), 5.4
    s, t = (xx * math.cos(th) + yy * math.sin(th)) / p, (-xx * math.sin(th) + yy * math.cos(th)) / p
    cell = (np.cos(2 * math.pi * s) + np.cos(2 * math.pi * t)) / 4 + .5
    white = np.clip((a - cell) * 5 + .5, 0, 1)
    col = np.asarray(rgb(INK), np.float32) * (1 - white[..., None]) + 250 * white[..., None]
    alpha = np.clip((1 - rho) * d / 2, 0, 1) * 255
    return href(Image.fromarray(np.dstack([col, alpha]).astype(np.uint8), "RGBA"), quality=82), 2 * r, 2 * r


def waves(months, y0, step, k=1.5):
    """Twelve torn sheets, one per month; swell height follows that month's total."""
    top, w, h = 130, round(W * k), round((130 + step * 12 + 60) * k)
    yy = np.arange(h)[:, None] / k
    x = np.linspace(0, 1000, w)
    col, alpha = np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32)
    peak = max(n for _, n in months) or 1
    text = []
    for i, ((yr, mo), n) in enumerate(months):
        rng = np.random.default_rng(300 + i)
        amp = 5 + 118 * round(16 * math.sqrt(n / peak)) / 16
        lam, phase = 330 + 40 * math.sin(i * 2.1), 455 + 95 * math.sin(i * 1.7)
        crest = (1 - np.abs(np.sin(np.pi * (x - phase) / lam))) ** 1.25
        calm = np.clip((x - 235) / 190, 0, 1)                 # flat water at the left keeps labels clear
        base = top + i * step - amp * crest * calm * (1 - .25 * np.sin(x / 210 + i))
        edge = base + noise1(w, [(9, 3.2), (31, 2.0), (130, 1.2), (500, .8)], rng, False)
        lip = np.clip(5.5 + noise1(w, [(7, 4), (24, 3), (90, 1.8), (420, 1.1)], rng, False), 1.2, 15)
        yj = yy + rng.normal(0, .3, (h, w))
        sheet, ink = np.clip((yj - edge) * 1.5 + .5, 0, 1), np.clip((yj - edge - lip) * 1.3 + .5, 0, 1)
        sh = np.maximum(shade(sheet, 0, -5, 7, .36), shade(sheet, 0, -1, 1.2, .3)) * (1 - sheet)
        sh[:3] = 0
        col *= (1 - sh)[..., None]
        alpha = np.maximum(alpha, sh)
        c = np.asarray(rgb(SHEETS[i % 4]), np.float32)
        tone = fibre_tone((h, w), rng)[..., None] * (1 - ink[..., None]) + c * ink[..., None]
        col = col * (1 - sheet[..., None]) + tone * sheet[..., None]
        alpha = np.maximum(alpha, sheet)
        dark = SHEETS[i % 4] in (INK, BLUE)
        ty = y0 + i * step + step * .5 + 16
        tc = "#fff" if dark else INK
        text.append(f'<text x="42" y="{ty:.0f}" class="elite" font-size="34" fill="{tc}">{datetime.date(yr, mo, 1):%b}</text><text x="128" y="{ty:.0f}" class="elite" font-size="34" fill="{tc}">{n}</text>')
    im = Image.fromarray(np.dstack([np.clip(col, 0, 255), alpha * 255]).astype(np.uint8), "RGBA")
    return f'<image x="0" y="{y0-top}" width="{W}" height="{h/k:.1f}" href="{href(im, quality=80, alpha_quality=85)}"/>' + "".join(text)


def state(days):
    week = sum(days[-7:])
    weeks = sorted(x for x in (sum(days[i - 6:i + 1]) for i in range(6, len(days))) if x) or [1]
    busy = max(weeks[int(.9 * (len(weeks) - 1))], 1)       # one of this person's own busy weeks
    i = len(days) - 1
    if not days[i]:
        i -= 1                                             # today isn't over yet
    streak = 0
    while i >= 0 and days[i]:
        streak, i = streak + 1, i - 1
    best = run = 0
    for d in days:
        run = run + 1 if d else 0
        best = max(best, run)
    dates = [END - datetime.timedelta(days=len(days) - 1 - i) for i in range(len(days))]
    months, wk = {}, [0] * 7
    for d, n in zip(dates, days):
        months[(d.year, d.month)] = months.get((d.year, d.month), 0) + n
        wk[(d.weekday() + 1) % 7] += n
    thirty = [sum(days[i - 29:i + 1]) for i in range(29, len(days))]
    top = max(range(len(days)), key=lambda i: days[i])
    return {"days": days, "total": sum(days), "week": week, "level": min(1, math.sqrt(week / busy)), "streak": streak, "best": best,
            "months": sorted(months.items())[-12:], "weekdays": wk, "moon": thirty[-1] / max(max(thirty), 1),
            "record": days[top], "record_day": f"{dates[top].day} {dates[top]:%b}"}


def word(text, x, y, size, color, tall, cls="dela", bands=None, cid="", anim=""):
    """Tall poster type; optional knocked-out bands [(from, to, dx)] in fractions of cap height."""
    t = f'<text class="{cls}" font-size="{size:.1f}" fill="{color}">{esc(text)}</text>'
    head = f'<g transform="translate({x:.1f} {y:.1f}) scale(1 {tall})">'
    if not bands:
        return head + t + "</g>"
    cap, out = size * .745, []
    for i, (a, b, dx) in enumerate(bands):
        out.append(f'<clipPath id="{cid}{i}"><rect x="-40" y="{cap*(a-1)-.3:.1f}" width="1100" height="{cap*(b-a)+.6:.1f}"/></clipPath>'
                   f'<g class="{anim if dx else ""}"><g transform="translate({dx} 0)"><g clip-path="url(#{cid}{i})">{t}</g></g></g>')
    return head + "".join(out) + "</g>"


def year_band(days, w, h):
    """The year as halftone: a row per week, dot area = that day's contributions."""
    rows = math.ceil(len(days) / 7)
    top, step, peak = 34, (h - 60) / (rows - 1), max(days)
    out = []
    for i, n in enumerate(days):
        x, y = 20 + i % 7 * (w - 40) / 6, top + i // 7 * step
        r = 1.5 if n == 0 else 3.2 + 7.2 * math.sqrt(n / peak)
        out.append(f'M{x-r:.1f} {y:.1f}a{r:.1f} {r:.1f} 0 1 0 {2*r:.1f} 0a{r:.1f} {r:.1f} 0 1 0 {-2*r:.1f} 0')
    return f'<path d="{"".join(out)}" fill="#fff"/>'


def flock(n, start, end):
    """One flock leaving her back: big and close first, small and far last."""
    r, out, placed = random.Random(21), [], []
    ux, uy = end[0] - start[0], end[1] - start[1]
    ln = math.hypot(ux, uy)
    nx, ny = -uy / ln, ux / ln
    for i in range(n):
        t = (i + .15) / max(n - .7, 1)
        size = 128 - 84 * t
        for _ in range(400):
            q = r.uniform(-1, 1) * (40 + 120 * math.sin(math.pi * min(t + .12, 1)))
            tt = t + r.uniform(-.06, .06)
            x, y = start[0] + ux * tt + nx * q, start[1] + uy * tt + ny * q
            if x < 950 - size * .4 and y > 440 + size * .5 and all(math.hypot(x - a, y - c) > (size + z) * .6 for a, c, z in placed):
                break
        else:
            continue
        placed.append((x, y, size))
        out.append(f'<g transform="translate({x:.0f} {y:.0f}) rotate({r.uniform(-14, 8):.0f})"><use href="#b{i % 5}" class="f{i%3}" '
                   f'transform="scale({size/100:.2f})"/></g>')
    defs = ""
    for k in range(min(n, 5)):
        src, w, h = art(f"swallow{k}")
        defs += f'<g id="b{k}"><image x="-50" y="{-50*h/w:.1f}" width="100" height="{100*h/w:.1f}" href="{src}"/></g>'
    return f"<defs>{defs}</defs>" + "".join(out)


def lineup(items, y, name_color, note_color, tall=1.2, gap=26):
    """Project names as a justified block of poster type, each with its languages."""
    font = ImageFont.truetype(os.path.join(FONTS, "dela.ttf"), 1000)
    out, x0, full = [], 42, 916
    for it in items:
        size = min(full / (font.getlength(it["name"]) / 1000), 190)
        _, top, _, bot = font.getbbox(it["name"], anchor="ls")
        base = y - top / 1000 * size * tall
        out.append(word(it["name"], x0, base, size, name_color, tall))
        langs = ", ".join(it["langs"][:3])
        # keep the note clear of descenders by setting it flush right
        x = x0 + full - width(langs, "elite", 34)
        drop = max(bot, 0) / 1000 * size * tall
        ny = base + (drop + 34 if drop > 12 else 42)
        out.append(f'<text x="{x:.0f}" y="{ny:.0f}" class="elite" font-size="34" fill="{note_color}">{esc(langs)}</text>')
        y = ny + 10 + gap
    return "".join(out), y


def descent(st, y):
    """Everything below the eye. Returns svg and the final height."""
    s, p = STATS, []
    # ---- surface: twelve months
    step = 50
    sea = y + 12 * step
    p.append(f'<rect y="{sea}" width="{W}" height="1700" fill="{BLUE}"/>' + waves(st["months"], y, step))

    # ---- open water: languages
    langs = s["langs"]
    name, share = langs[0]
    y = sea + 190
    p.append(word(f"{share:g}%", 42, y, 128, "#fff", 1.35) + f'<text x="44" y="{y+56}" class="elite" font-size="40" fill="#fff">of my public code is</text>')
    size = 590 / width(name, "dela", 1)
    top = y + 100
    base = top + size * .755 * 1.32
    t = f'<text transform="translate(42 {base:.0f}) scale(1 1.32)" class="dela" font-size="{size:.0f}"'
    img, iw, ih = art("plate", 1.4)
    p.append(f'{t} fill="#fff" stroke="#fff" stroke-width="22" stroke-linejoin="round">{esc(name)}</text>{t} fill="{INK}">{esc(name)}</text>'
             f'<clipPath id="cc">{t}>{esc(name)}</text></clipPath><g clip-path="url(#cc)"><image x="8" y="{(top+base)/2-ih/2:.0f}" width="{iw}" height="{ih:.0f}" href="{img}"/></g>')
    ly = top + 330
    for i, (n, v) in enumerate(langs[1:5]):
        fs = min((150, 78, 66, 54)[i], 290 / width(n, "dela", 1))
        ly += fs * .8 * 1.25
        p.append(word(n, 672, ly, fs, "#fff" if i == 0 else PERI, 1.25) + f'<text x="962" y="{ly+(40 if i == 0 else 52):.0f}" text-anchor="end" class="elite" font-size="34" fill="#fff">{v:g}%</text>')
        _, _, _, bot = ImageFont.truetype(os.path.join(FONTS, "dela.ttf"), 1000).getbbox(n, anchor="ls")
        ly += 66 + (24 if bot > 40 else 0)
    p.append(put(art("jelly_curl"), 772, top - 5, "f1"))
    y = max(base, ly) + 130

    # ---- projects, with the octopus holding both halves
    mid_top = y
    own, y1 = lineup(s["work"][:4], y + 175, INK, BLUE)
    octo = art("octopus")
    oy = y1 + octo[2] / 2 - 26
    oss, y2 = lineup(s["oss"][:4], oy + octo[2] / 2 + 10, BLUE, INK)
    deep = y2 + 90
    p.append(sheet(PERI, mid_top, deep + 60, 11, -14) + put(art("medusa"), 196, mid_top - 88, "f2") + put(art("squid_mid"), 650, mid_top + 28, "f0") + own + oss)
    p.append(put(art("squid_right"), 172, oy - 60, "f0") + put(octo, 640, oy, "f2") + f'<text x="42" y="{oy+octo[2]/2-70:.0f}" class="elite" font-size="40" fill="{INK}">built with</text><text x="42" y="{oy+octo[2]/2-26:.0f}" class="elite" font-size="40" fill="{INK}">other people</text>')

    # ---- the deep: weekdays
    y = deep
    wk, peak = st["weekdays"], max(st["weekdays"]) or 1
    hang = y + 430
    floor = hang + 640 + 300
    p.append(sheet(INK, y, floor + 60, 17, 12))
    kinds = ["w_bell", "w_shroom", "w_skirt"]
    defs = {k: art(k) for k in kinds}
    p.append("<defs>" + "".join(f'<image id="{k}" x="-88" y="0" width="176" height="{v[2]:.0f}" href="{v[0]}"/>' for k, v in defs.items()) + "</defs>")
    for i, n in enumerate(wk):
        x, d, kind = 86 + i * 138, hang + 640 * n / peak, kinds[(i * 2) % 3]
        p.append(f'<path d="M{x} {y+40}V{d+8:.0f}" stroke="#fff" stroke-width="2" opacity=".55"/><g class="f{i%3}"><use href="#{kind}" transform="translate({x} {d:.0f}) scale(.86)"/></g>')
        ty = d + defs[kind][2] * .86 + 40
        p.append(f'<text x="{x}" y="{ty:.0f}" text-anchor="middle" class="elite" font-size="36" fill="{PERI}">{"Sun Mon Tue Wed Thu Fri Sat".split()[i]}</text>'
                 f'<text x="{x}" y="{ty+38:.0f}" text-anchor="middle" class="elite" font-size="36" fill="#fff">{n}</text>')
    for i, line in enumerate(("The deeper it", "hangs, the more", "I code that day.")):
        p.append(f'<text x="560" y="{y+210+i*58}" class="elite" font-size="46" fill="#fff" stroke="{INK}" stroke-width="14" paint-order="stroke">{line}</text>')
    p.append(put(art("jelly_big"), 262, y + 330, "f1"))

    # ---- seabed: the record day
    y = floor
    head = art("head")
    end = y + 900
    p.append(sheet(PAPER, y, end, 23, -18))
    p.append(word(str(st["record"]), 42, y + 330, 205, BLUE, 1.5))
    for i, line in enumerate(("contributions", "in one day,", f'{st["record_day"]}, my record')):
        p.append(f'<text x="46" y="{y+394+i*50}" class="elite" font-size="42" fill="{INK}">{line}</text>')
    p.append(put(head, 716, y + 400))
    p.append(put(art("octopus_up"), 230, y + 700, "f2"))
    p.append(sheet(PERI, y + 770, end + 100, 29, 14) + sheet(BLUE, y + 830, end + 200, 31, -10))
    y += 1010
    p.append(f'<text x="44" y="{y-26}" class="elite" font-size="37" fill="#fff">{s["commits"]:,} commits, {s["prs"]} pull requests, {s["repos"]} public repos</text>')
    return "".join(p), y + 30


def poster(st):
    eye = Image.open(os.path.join(ART, "eye.webp")).convert("RGBA")
    dv = Image.open(os.path.join(ART, "diver.webp")).convert("RGBA")
    tip, u = axis(dv)
    cx, cy, r0 = 800, 1400, 200
    band, tear = 150, 1660
    s = STATS
    shown = min(st["streak"], 18)
    pitch = min(22, 200 / max(shown, 1))

    css = css_fonts("dela", "elite")
    css += ("@keyframes j1{0%,71%,76%,100%{transform:translateX(0)}72%{transform:translateX(26px)}73%{transform:translateX(-14px)}74.5%{transform:translateX(9px)}}"
            "@keyframes j2{0%,31%,35%,100%{transform:translateX(0)}32%{transform:translateX(-34px)}33%{transform:translateX(18px)}34%{transform:translateX(-6px)}}"
            ".j1{animation:j1 6s steps(1) infinite}.j2{animation:j2 6s steps(1) infinite}.j3{animation:j1 9s steps(1) -4s infinite}"
            f"@keyframes sink{{0%,100%{{transform:translate(0,0)}}50%{{transform:translate({u[0]*12:.1f}px,{u[1]*12:.1f}px)}}}}.sink{{animation:sink 7s ease-in-out infinite}}"
            "@keyframes fly{0%,100%{translate:0 0}50%{translate:9px -13px}}"
            ".f0{animation:fly 5s ease-in-out infinite}.f1{animation:fly 7s ease-in-out -3s infinite}.f2{animation:fly 6s ease-in-out -1.5s infinite}"
            "@keyframes ring{0%{transform:scale(.25);opacity:.95}100%{transform:scale(1);opacity:0}}.rip{animation:ring 4.5s cubic-bezier(.2,.6,.4,1) infinite}"
            "@media (prefers-reduced-motion:reduce){*{animation:none!important}}")
    p = [f'<rect x="{band-2}" width="{W-band+2}" height="{tear+80}" fill="{PAPER}"/><rect width="{band}" height="{tear+80}" fill="{BLUE}"/>', year_band(st["days"], band, tear - 6)]

    # where the paper still reached on the best streak
    best = min(st["best"], int(200 / pitch))
    p.append(f'<clipPath id="pp"><rect x="{band}" width="{W-band}" height="{tear+80}"/></clipPath><g clip-path="url(#pp)" fill="none" stroke="{BLUE}" stroke-width="1.3">'
             + "".join(f'<circle cx="{cx}" cy="{cy}" r="{r0+pitch*i+9:.1f}"/>' for i in range(shown + 1, best + 1)) + "</g>")

    # name
    size = 778 / width("POWERED", "dela", 1)
    p.append(word("OVERx", 186, 214, size, INK, 1.75, bands=[(-.1, .52, 0), (.52, .68, 9), (.68, 1.1, 0)], cid="n", anim="j1"))
    p.append(word("POWERED", 186, 398, size, BLUE, 1.75, bands=[(-.1, .24, -8), (.24, .70, 0), (.70, .84, 12), (.84, 1.1, 0)], cid="m", anim="j2"))
    x1 = 186 + width("OVERx", "dela", size) + 30
    fs = (964 - x1) / width("Burhanuddin", "elite", 1)
    p.append(f'<text x="{x1:.0f}" y="{214-fs*1.12:.0f}" class="elite" font-size="{fs:.1f}" fill="{INK}">Burhanuddin</text><text x="{x1:.0f}" y="214" class="elite" font-size="{fs:.1f}" fill="{INK}">Bohra</text>')

    # torn sheets around the eye
    stack, half = torn_stack(eye, r0, pitch, shown)
    p.append(f'<image x="{cx-half:.1f}" y="{cy-half:.1f}" width="{2*half:.1f}" height="{2*half:.1f}" href="{href(stack, quality=74, alpha_quality=85)}"/>')

    # numbers that drive the picture
    for (n, t), y in zip([(f'{st["total"]:,}', "this year"), (f'{st["week"]:,}', "this week"), (st["streak"], "day streak")], (1240, 1394, 1548)):
        p.append(word(str(n), 186, y, 60, BLUE, 1.5) + f'<text x="188" y="{y+42}" class="elite" font-size="34" fill="{INK}">{t}</text>')

    # diver: sinks along her own axis, hands vanish through the pupil
    reach = -262 + 334 * st["level"]
    tx, ty = cx + u[0] * reach - tip[0], cy + u[1] * reach - tip[1]
    back = (cx + u[0] * (reach - 385), cy + u[1] * (reach - 385))
    p.append(put(moon(st["moon"], 196), 505, 640))
    p.append(flock(3 + round(11 * st["level"]), (back[0] + 185, back[1] - 165), (905, 480)))
    dw, dh = dv.width / K, dv.height / K
    deg = math.degrees(math.atan2(u[1], u[0])) - 90
    p.append(f'<defs><image id="dv" width="{dw:.1f}" height="{dh:.1f}" href="{art("diver")[0]}"/></defs>')
    if reach > -30:                                        # ripples only when she touches the surface
        p.append(f'<g transform="translate({cx} {cy}) rotate({deg:.1f}) scale(1 .5)" fill="none" stroke="#fff">'
                 + "".join(f'<circle class="rip" style="animation-delay:{-1.5*i}s" r="150" stroke-width="{4-i}" opacity="0"/>' for i in range(3)) + "</g>")
    p.append(f'<clipPath id="water"><path transform="translate({cx} {cy}) rotate({deg:.1f})" d="M-2500 0V-3000H2500V0H58A58 20 0 0 1 -58 0Z"/></clipPath>'
             f'<g clip-path="url(#water)"><g transform="translate({tx:.1f} {ty:.1f})"><g class="sink">')
    prev = 0
    for i, (a, c, cls) in enumerate([(.17, .21, "j2"), (.36, .39, "j3"), (.56, .62, "j1"), (1, 1, "")]):
        a, c = a * dh, c * dh
        p.append(f'<clipPath id="s{i}"><rect x="-60" y="{prev-.6:.1f}" width="1200" height="{a-prev+1.2:.1f}"/></clipPath><use href="#dv" clip-path="url(#s{i})"/>')
        if cls:
            p.append(f'<clipPath id="g{i}"><rect x="-60" y="{a:.1f}" width="1200" height="{c-a:.1f}"/></clipPath><g class="{cls}"><use href="#dv" clip-path="url(#g{i})"/></g>')
        prev = c
    p.append("</g></g></g>")

    below, H = descent(st, tear)
    H = round(H)
    p.append(below)
    work = ", ".join(i["name"] for i in s["work"][:4])
    oss = ", ".join(i["name"] for i in s["oss"][:4])
    label = (f'OVERxPOWERED, Burhanuddin Bohra. A diver plunges into an eye through torn paper. {st["total"]:,} contributions this year, '
             f'{st["week"]} this week, {st["streak"]} days in a row. Projects: {work}. Built with other people: {oss}.')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="{esc(label)}">'
            f'<style>{css}</style><clipPath id="page"><rect width="{W}" height="{H}"/></clipPath><g clip-path="url(#page)">{"".join(p)}</g></svg>'), label


def main():
    svg, alt = poster(state(STATS["days"]))
    open(os.path.join(ROOT, "assets", "collage.svg"), "w").write(svg)
    links = lambda items: " · ".join(f'<a href="{u}">{esc(t)}</a>' for t, u in items)
    repos = [(i["name"], "https://github.com/" + i["repo"]) for k in ("work", "oss") for i in STATS[k][:4]]
    open(os.path.join(ROOT, "README.md"), "w").write(
        f'<p align="center">\n  <a href="https://github.com/OVERxPOWERED?tab=repositories"><img src="assets/collage.svg" width="100%" alt="{esc(alt)}"/></a>\n</p>\n\n'
        f'<p align="center">{links(repos)}</p>\n\n<p align="center">{links(CONTACT)}</p>\n')
    print("collage.svg", len(svg) // 1024, "KB")


if __name__ == "__main__":
    main()
