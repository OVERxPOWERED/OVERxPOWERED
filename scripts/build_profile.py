#!/usr/bin/env python3
"""
build_profile.py
Self-contained builder for OVERxPOWERED's GitHub profile README:
"Edition K — Living World, Alive" (1200 x 3460).

Outputs ONE single unbroken animated SVG (`assets/living-world-v2.svg`) so
GitHub renders ZERO horizontal or vertical seams and ZERO stale cached HUD
cards, followed by a clean, minimal clickable links directory in README.md.
"""
import base64
import datetime
import io
import json
import math
import os
import random
import numpy as np
from PIL import Image, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "assets", "src")
LW = os.path.join(SRC, "living-world")
FDIR = os.path.join(LW, "fonts")
OUT = os.path.join(ROOT, "assets")
STATS = json.load(open(os.path.join(SRC, "stats.json")))

W, H = 1200, 3460
XL, XC, XR = 76, 600, 1124

# Fresh unique filename busts GitHub CDN / browser stale caches completely
SVG_NAME = "living-world-v2.svg"

DISPLAY = "'LKSerif', Georgia, serif"
SANS = "'LKSans', sans-serif"
MONO_NUM = "'LKMono', ui-monospace, monospace"
HAND = "'LKHand', Georgia, serif"

FONT_FILES = [
    ("LKSerif", "normal", "400", "freeserif.woff2"),
    ("LKSerif", "italic", "400", "freeserif-italic.woff2"),
    ("LKSans", "normal", "400", "opensans-regular.woff2"),
    ("LKSans", "normal", "700", "opensans-bold.woff2"),
    ("LKHand", "normal", "400", "patrickhand.woff2"),
    ("LKMono", "normal", "400", "liberationmono.woff2"),
]


def all_font_css():
    rules = []
    for fam, style, weight, fname in FONT_FILES:
        b64 = base64.b64encode(open(os.path.join(FDIR, fname), "rb").read()).decode()
        rules.append(
            f"@font-face{{font-family:'{fam}';font-style:{style};font-weight:{weight};"
            f"src:url(data:font/woff2;base64,{b64}) format('woff2');}}"
        )
    return "".join(rules)


# Edition K palette (single saffron-amber accent #E5A952)
ACCENT = "#E5A952"
ACCENT_SOFT = "#F3CE8C"
INK_DARK = "#18282D"
WARM_HI = "#F3EDE2"
WARM_MID = "#D6CFC3"
WARM_LOW = "#B2AAA0"
OCEAN_HI = "#EAF2F1"
OCEAN_MID = "#C4D4D6"
OCEAN_LOW = "#9DB4B8"

WORK = STATS.get("work", [])
OSS = STATS.get("oss", [])
CONTRIB = STATS.get("contributions", 0)
COMMITS = STATS.get("commits", 0)
PRS = STATS.get("prs", 0)
STREAK = STATS.get("streak", 0)
LANGS = STATS.get("langs", [])
TODAY = STATS.get("updated") or datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")

URL_GITHUB = "https://github.com/OVERxPOWERED"
URL_LINKEDIN = "https://www.linkedin.com/in/burhanuddin-bohra-629abb370/"
URL_EMAIL = "mailto:6burhanuddin6@gmail.com"

P5_TOP = 460
P6_TOP = 1660
P4_TOP = 2320
D4_SHIFT = -420

STACK_ITEMS = [
    ("React", "react"), ("Next.js", "next"), ("TypeScript", "ts"), ("Tailwind", "tailwind"),
    ("Three.js", "three"), ("Node.js", "node"), ("Python", "python"), ("Django", "django"),
    ("PostgreSQL", "pg"), ("Express", "express"), ("Linux", "linux"), ("Wayland", "wayland"),
    ("C++", "cpp"), ("QML", "qml"), ("Docker", "docker"), ("Git", "git"),
]


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def resize_w(img, w=W):
    iw, ih = img.size
    return img.resize((w, int(round(ih * (w / iw)))), Image.Resampling.LANCZOS)


def blend_layer(canvas, layer, y_top, fade_top=280, fade_bot=280):
    ch, lh = canvas.shape[0], layer.shape[0]
    y0, y1 = max(0, y_top), min(ch, y_top + lh)
    if y1 <= y0:
        return canvas
    a = np.ones((lh, 1), dtype=np.float32)
    if fade_top > 0:
        ft = min(fade_top, lh)
        t = np.linspace(0.0, 1.0, ft, dtype=np.float32)
        a[:ft, 0] = 0.5 - 0.5 * np.cos(t * math.pi)
    if fade_bot > 0:
        fb = min(fade_bot, lh)
        t = np.linspace(0.0, 1.0, fb, dtype=np.float32)
        a[-fb:, 0] *= 0.5 + 0.5 * np.cos(t * math.pi)
    ly0 = y0 - y_top
    ly1 = ly0 + (y1 - y0)
    alpha = a[ly0:ly1, :, None]
    canvas[y0:y1] = canvas[y0:y1] * (1.0 - alpha) + layer[ly0:ly1] * alpha
    return canvas


def build_seamless_bg_uri():
    p1 = resize_w(Image.open(os.path.join(LW, "painted-1-sea-sky.jpg")).convert("RGB"))
    a1 = np.asarray(p1.crop((0, 0, W, 760)), dtype=np.float32)
    a5 = np.asarray(resize_w(Image.open(os.path.join(LW, "painted-5-deep-ocean.jpg")).convert("RGB")), dtype=np.float32)
    p6_full = resize_w(Image.open(os.path.join(LW, "painted-6-deep-space.jpg")).convert("RGB"))
    a6 = np.asarray(p6_full.crop((0, 0, W, 1140)), dtype=np.float32)
    p4_full = resize_w(Image.open(os.path.join(LW, "painted-4-desert-night.jpg")).convert("RGB"))
    a4 = np.asarray(p4_full.crop((0, 460, W, p4_full.size[1])), dtype=np.float32)

    a5 = np.clip(a5 + (a1[-110:].mean((0, 1)) - a5[:90].mean((0, 1))) * (np.linspace(0.55, 0.0, a5.shape[0], dtype=np.float32)[:, None, None] ** 1.5), 0, 255)
    a6 = np.clip(a6 + (a5[-90:].mean((0, 1)) - a6[:90].mean((0, 1))) * (np.linspace(0.75, 0.0, a6.shape[0], dtype=np.float32)[:, None, None] ** 1.6), 0, 255)
    a4 = np.clip(a4 + (a6[-120:].mean((0, 1)) - a4[:100].mean((0, 1))) * (np.linspace(0.62, 0.0, a4.shape[0], dtype=np.float32)[:, None, None] ** 1.5), 0, 255)

    h4 = a4.shape[0]
    glaze = np.zeros((h4, 1, 1), dtype=np.float32)
    span = 410
    t = np.linspace(0.0, 1.0, span, dtype=np.float32)
    eased = t * t * (3.0 - 2.0 * t)
    glaze[h4 - span:, 0, 0] = (eased ** 1.28) * 0.62
    a4 = a4 * (1.0 - glaze) + np.array([22.0, 21.0, 20.0], dtype=np.float32) * glaze

    canvas = np.zeros((H, W, 3), dtype=np.float32)
    stops = [
        (0.00, (186, 174, 146)), (0.16, (116, 144, 148)), (0.36, (46, 72, 86)),
        (0.52, (16, 22, 34)),   (0.66, (36, 48, 68)),    (0.76, (74, 88, 102)),
        (0.88, (118, 110, 96)), (1.00, (24, 22, 20)),
    ]
    ys = np.linspace(0.0, 1.0, H, dtype=np.float32)
    pos = np.array([s[0] for s in stops], dtype=np.float32)
    cols = np.array([s[1] for s in stops], dtype=np.float32)
    for c in range(3):
        canvas[:, :, c] = np.interp(ys, pos, cols[:, c])[:, None]

    canvas = blend_layer(canvas, a1, y_top=0, fade_top=0, fade_bot=280)
    canvas = blend_layer(canvas, a5, y_top=P5_TOP, fade_top=280, fade_bot=380)
    canvas = blend_layer(canvas, a6, y_top=P6_TOP, fade_top=360, fade_bot=420)
    canvas = blend_layer(canvas, a4, y_top=P4_TOP, fade_top=400, fade_bot=0)

    xs = np.linspace(-1.0, 1.0, W, dtype=np.float32)
    vig = (np.abs(xs) ** 3.2) * 0.16
    canvas = canvas * (1.0 - vig[None, :, None]) + np.array([18.0, 20.0, 24.0], dtype=np.float32) * vig[None, :, None]

    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    weave = (np.sin(xx * 0.88) * 0.5 + np.sin(yy * 0.88) * 0.5) * 1.15
    rng = np.random.default_rng(19)
    grain = rng.normal(0.0, 1.45, (H, W, 1)).astype(np.float32)
    canvas = np.clip(canvas + weave[:, :, None] + grain, 0, 255).astype(np.uint8)

    buf = io.BytesIO()
    Image.fromarray(canvas, mode="RGB").save(buf, "JPEG", quality=86, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def cutout_light_bg_uri(img_path, target_w, thr_lo=16.0, thr_hi=46.0, crop_box=None, tint_rgb=None, tint_amt=0.0):
    im = Image.open(img_path).convert("RGB")
    if crop_box is not None:
        iw, ih = im.size
        im = im.crop((int(crop_box[0] * iw), int(crop_box[1] * ih), int(crop_box[2] * iw), int(crop_box[3] * ih)))
    iw, ih = im.size
    target_h = int(round(ih * (target_w / iw)))
    im = im.resize((target_w, target_h), Image.Resampling.LANCZOS)
    arr = np.asarray(im, dtype=np.float32)
    b = max(8, min(target_w, target_h) // 16)
    edges = np.concatenate([
        arr[:b, :].reshape(-1, 3), arr[-b:, :].reshape(-1, 3),
        arr[:, :b].reshape(-1, 3), arr[:, -b:].reshape(-1, 3),
    ], axis=0)
    bg_rgb = np.median(edges, axis=0)
    dist = np.linalg.norm(arr - bg_rgb[None, None, :], axis=2)
    alpha = np.clip((dist - thr_lo) / (thr_hi - thr_lo), 0.0, 1.0) ** 0.78
    a_img = Image.fromarray((alpha * 255.0).astype(np.uint8), mode="L").filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(radius=0.8))
    alpha = np.maximum(np.clip((dist - (thr_hi * 0.92)) / 24.0, 0.0, 1.0), np.asarray(a_img, dtype=np.float32) / 255.0)
    if tint_rgb is not None and tint_amt > 0.0:
        arr = arr * (1.0 - tint_amt) + np.array(tint_rgb, dtype=np.float32)[None, None, :] * tint_amt
    fringe = (alpha > 0.02) & (alpha < 0.85)
    safe_a = np.maximum(alpha, 0.12)
    for c in range(3):
        arr[:, :, c] = np.where(fringe, np.clip((arr[:, :, c] - bg_rgb[c] * (1.0 - safe_a)) / safe_a, 0.0, 255.0), arr[:, :, c])
    rgba = np.dstack([np.clip(arr, 0, 255).astype(np.uint8), (np.clip(alpha, 0.0, 1.0) * 255.0).astype(np.uint8)])
    buf = io.BytesIO()
    Image.fromarray(rgba, mode="RGBA").save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode(), target_w, target_h


def tech_glyph(kind, cx, cy, s=10.5, color=INK_DARK):
    g = []
    if kind == "react":
        for ang in (0, 60, 120):
            g.append(f'<ellipse cx="0" cy="0" rx="{s}" ry="{s*0.39:.1f}" fill="none" stroke="{color}" stroke-width="1.35" transform="rotate({ang})"/>')
        g.append(f'<circle cx="0" cy="0" r="{s*0.18:.1f}" fill="{color}"/>')
    elif kind == "next":
        g.append(f'<circle cx="0" cy="0" r="{s*0.88:.1f}" fill="none" stroke="{color}" stroke-width="1.35"/>')
        g.append(f'<path d="M{-s*0.35:.1f},{s*0.42:.1f} L{-s*0.35:.1f},{-s*0.42:.1f} L{s*0.48:.1f},{s*0.56:.1f} M{s*0.34:.1f},{s*0.15:.1f} L{s*0.34:.1f},{-s*0.42:.1f}" fill="none" stroke="{color}" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"/>')
    elif kind == "ts":
        g.append(f'<rect x="{-s*0.82:.1f}" y="{-s*0.78:.1f}" width="{s*1.64:.1f}" height="{s*1.56:.1f}" rx="2.5" fill="none" stroke="{color}" stroke-width="1.3"/>')
        g.append(f'<text x="0" y="{s*0.38:.1f}" font-family="{SANS}" font-weight="700" font-size="{s*0.86:.1f}" fill="{color}" text-anchor="middle" letter-spacing="-0.4">TS</text>')
    elif kind == "tailwind":
        g.append(f'<path d="M{-s*0.85:.1f},{-s*0.1:.1f} Q{-s*0.45:.1f},{-s*0.75:.1f} 0,{-s*0.15:.1f} T{s*0.85:.1f},{-s*0.2:.1f} M{-s*0.85:.1f},{s*0.4:.1f} Q{-s*0.45:.1f},{-s*0.22:.1f} 0,{s*0.36:.1f} T{s*0.85:.1f},{s*0.3:.1f}" fill="none" stroke="{color}" stroke-width="1.5" stroke-linecap="round"/>')
    elif kind == "three":
        g.append(f'<polygon points="0,{-s*0.85:.1f} {s*0.82:.1f},{s*0.6:.1f} {-s*0.82:.1f},{s*0.6:.1f}" fill="none" stroke="{color}" stroke-width="1.3" stroke-linejoin="round"/>')
        g.append(f'<polygon points="0,{-s*0.15:.1f} {s*0.4:.1f},{s*0.6:.1f} {-s*0.4:.1f},{s*0.6:.1f}" fill="none" stroke="{color}" stroke-width="1.15" stroke-linejoin="round"/>')
        g.append(f'<line x1="0" y1="{-s*0.85:.1f}" x2="0" y2="{-s*0.15:.1f}" stroke="{color}" stroke-width="1.1"/>')
    elif kind == "node":
        pts = " ".join(f"{math.cos(math.radians(a))*s*0.88:.1f},{math.sin(math.radians(a))*s*0.88:.1f}" for a in range(-90, 270, 60))
        g.append(f'<polygon points="{pts}" fill="none" stroke="{color}" stroke-width="1.35" stroke-linejoin="round"/>')
        g.append(f'<circle cx="0" cy="0" r="{s*0.24:.1f}" fill="{color}"/>')
    elif kind == "python":
        g.append(f'<path d="M{-s*0.42:.1f},{-s*0.08:.1f} L{-s*0.42:.1f},{-s*0.58:.1f} Q{-s*0.42:.1f},{-s*0.84:.1f} 0,{-s*0.84:.1f} Q{s*0.42:.1f},{-s*0.84:.1f} {s*0.42:.1f},{-s*0.45:.1f} L{s*0.42:.1f},{-s*0.05:.1f} L{-s*0.52:.1f},{-s*0.05:.1f} Q{-s*0.82:.1f},{-s*0.05:.1f} {-s*0.82:.1f},{s*0.35:.1f} Q{-s*0.82:.1f},{s*0.6:.1f} {-s*0.45:.1f},{s*0.6:.1f}" fill="none" stroke="{color}" stroke-width="1.3" stroke-linecap="round"/>')
        g.append(f'<path d="M{s*0.42:.1f},{s*0.08:.1f} L{s*0.42:.1f},{s*0.58:.1f} Q{s*0.42:.1f},{s*0.84:.1f} 0,{s*0.84:.1f} Q{-s*0.42:.1f},{s*0.84:.1f} {-s*0.42:.1f},{s*0.45:.1f} L{-s*0.42:.1f},{s*0.05:.1f} L{s*0.52:.1f},{s*0.05:.1f} Q{s*0.82:.1f},{s*0.05:.1f} {s*0.82:.1f},{-s*0.35:.1f} Q{s*0.82:.1f},{-s*0.6:.1f} {s*0.45:.1f},{-s*0.6:.1f}" fill="none" stroke="{color}" stroke-width="1.3" stroke-linecap="round"/>')
        g.append(f'<circle cx="{-s*0.18:.1f}" cy="{-s*0.52:.1f}" r="1.2" fill="{color}"/>')
        g.append(f'<circle cx="{s*0.18:.1f}" cy="{s*0.52:.1f}" r="1.2" fill="{color}"/>')
    elif kind == "django":
        g.append(f'<text x="0" y="{s*0.36:.1f}" font-family="{SANS}" font-weight="700" font-size="{s*0.92:.1f}" fill="{color}" text-anchor="middle" letter-spacing="-0.6">dj</text>')
    elif kind == "pg":
        g.append(f'<ellipse cx="0" cy="{-s*0.48:.1f}" rx="{s*0.68:.1f}" ry="{s*0.26:.1f}" fill="none" stroke="{color}" stroke-width="1.3"/>')
        g.append(f'<path d="M{-s*0.68:.1f},{-s*0.48:.1f} L{-s*0.68:.1f},{s*0.48:.1f} Q0,{s*0.82:.1f} {s*0.68:.1f},{s*0.48:.1f} L{s*0.68:.1f},{-s*0.48:.1f}" fill="none" stroke="{color}" stroke-width="1.3"/>')
        g.append(f'<path d="M{-s*0.68:.1f},0 Q0,{s*0.34:.1f} {s*0.68:.1f},0" fill="none" stroke="{color}" stroke-width="1.15"/>')
    elif kind == "express":
        g.append(f'<text x="0" y="{s*0.35:.1f}" font-family="{MONO_NUM}" font-weight="600" font-size="{s*0.82:.1f}" fill="{color}" text-anchor="middle">ex</text>')
    elif kind == "linux":
        g.append(f'<path d="M{-s*0.62:.1f},{-s*0.45:.1f} L{-s*0.05:.1f},0 L{-s*0.62:.1f},{s*0.45:.1f}" fill="none" stroke="{color}" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>')
        g.append(f'<line x1="{s*0.1:.1f}" y1="{s*0.44:.1f}" x2="{s*0.72:.1f}" y2="{s*0.44:.1f}" stroke="{color}" stroke-width="1.5" stroke-linecap="round"/>')
    elif kind == "wayland":
        g.append(f'<circle cx="0" cy="0" r="{s*0.82:.1f}" fill="none" stroke="{color}" stroke-width="1.25"/>')
        g.append(f'<path d="M{-s*0.48:.1f},{-s*0.26:.1f} L{-s*0.24:.1f},{s*0.38:.1f} L0,{-s*0.1:.1f} L{s*0.24:.1f},{s*0.38:.1f} L{s*0.48:.1f},{-s*0.26:.1f}" fill="none" stroke="{color}" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>')
    elif kind == "cpp":
        g.append(f'<text x="0" y="{s*0.34:.1f}" font-family="{SANS}" font-weight="700" font-size="{s*0.74:.1f}" fill="{color}" text-anchor="middle" letter-spacing="-0.4">C++</text>')
    elif kind == "qml":
        g.append(f'<polygon points="0,{-s*0.8:.1f} {s*0.8:.1f},0 0,{s*0.8:.1f} {-s*0.8:.1f},0" fill="none" stroke="{color}" stroke-width="1.3"/>')
        g.append(f'<circle cx="0" cy="0" r="{s*0.22:.1f}" fill="{color}"/>')
    elif kind == "docker":
        for bx in (-0.54, -0.14, 0.26):
            g.append(f'<rect x="{bx*s:.1f}" y="{-s*0.1:.1f}" width="{s*0.32:.1f}" height="{s*0.28:.1f}" rx="0.8" fill="none" stroke="{color}" stroke-width="1.15"/>')
        g.append(f'<rect x="{-s*0.14:.1f}" y="{-s*0.46:.1f}" width="{s*0.32:.1f}" height="{s*0.28:.1f}" rx="0.8" fill="none" stroke="{color}" stroke-width="1.15"/>')
        g.append(f'<path d="M{-s*0.78:.1f},{s*0.26:.1f} L{s*0.78:.1f},{s*0.26:.1f} Q{s*0.58:.1f},{s*0.66:.1f} {-s*0.15:.1f},{s*0.66:.1f} Q{-s*0.72:.1f},{s*0.66:.1f} {-s*0.78:.1f},{s*0.26:.1f} Z" fill="none" stroke="{color}" stroke-width="1.2"/>')
    elif kind == "git":
        g.append(f'<line x1="{-s*0.35:.1f}" y1="{-s*0.58:.1f}" x2="{-s*0.35:.1f}" y2="{s*0.58:.1f}" stroke="{color}" stroke-width="1.35"/>')
        g.append(f'<path d="M{-s*0.35:.1f},{s*0.1:.1f} Q{s*0.38:.1f},{s*0.1:.1f} {s*0.38:.1f},{-s*0.36:.1f}" fill="none" stroke="{color}" stroke-width="1.35"/>')
    return f'<g transform="translate({cx:.1f} {cy:.1f})">{"".join(g)}</g>'


def animated_tide_foam():
    return '''
    <defs>
      <linearGradient id="tideSheet1" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stop-color="#FFFFFF" stop-opacity="0.52"/><stop offset="0.18" stop-color="#F2FAFC" stop-opacity="0.28"/>
        <stop offset="0.55" stop-color="#D4EEF2" stop-opacity="0.12"/><stop offset="1" stop-color="#9BD3DC" stop-opacity="0"/>
      </linearGradient>
      <linearGradient id="tideSheet2" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stop-color="#FFFFFF" stop-opacity="0.38"/><stop offset="0.24" stop-color="#EBF8FA" stop-opacity="0.18"/>
        <stop offset="1" stop-color="#A8DCE2" stop-opacity="0"/>
      </linearGradient>
      <clipPath id="shoreClip"><rect x="0" y="96" width="1200" height="440"/></clipPath>
    </defs>
    <g clip-path="url(#shoreClip)">
      <g>
        <animateTransform attributeName="transform" type="translate" values="0 36;0 -22;0 -14;0 28;0 36" keyTimes="0;0.34;0.48;0.84;1"
          calcMode="spline" keySplines="0.22 0.61 0.36 1;0.45 0 0.55 1;0.42 0 0.58 1;0.45 0 0.55 1" dur="9.5s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.32;0.92;0.78;0.24;0.32" keyTimes="0;0.32;0.48;0.86;1" dur="9.5s" repeatCount="indefinite"/>
        <path d="M-20,168 C110,148 215,192 340,162 C468,132 585,186 720,158 C860,128 975,184 1110,156 C1155,147 1190,158 1220,152 L1220,380 L-20,380 Z" fill="url(#tideSheet1)"/>
        <path d="M-20,168 C110,148 215,192 340,162 C468,132 585,186 720,158 C860,128 975,184 1110,156 C1155,147 1190,158 1220,152" fill="none" stroke="#FFFFFF" stroke-width="2.6" opacity="0.82" stroke-linecap="round"/>
      </g>
      <g>
        <animateTransform attributeName="transform" type="translate" values="0 52;0 -6;0 4;0 44;0 52" keyTimes="0;0.38;0.52;0.88;1"
          calcMode="spline" keySplines="0.22 0.61 0.36 1;0.45 0 0.55 1;0.42 0 0.58 1;0.45 0 0.55 1" dur="9.5s" begin="-1.6s" repeatCount="indefinite"/>
        <animate attributeName="opacity" values="0.20;0.74;0.56;0.18;0.20" keyTimes="0;0.38;0.54;0.88;1" dur="9.5s" begin="-1.6s" repeatCount="indefinite"/>
        <path d="M-20,264 C140,296 290,236 450,268 C610,300 760,238 920,270 C1045,295 1135,254 1220,268 L1220,460 L-20,460 Z" fill="url(#tideSheet2)"/>
        <path d="M-20,264 C140,296 290,236 450,268 C610,300 760,238 920,270 C1045,295 1135,254 1220,268" fill="none" stroke="#FFFFFF" stroke-width="1.9" opacity="0.68" stroke-dasharray="18 8 6 10" stroke-linecap="round"/>
      </g>
    </g>'''


def tide_pebble(label, kind, x, y, r=21, base_ang=0, row=0, idx=0):
    dur = 9.5
    phase_delay = -(idx * 0.24) if row == 0 else -(idx * 0.34 + 1.1)
    if row == 0:
        dy_up, dy_dn, dx_a, tilt_a = -15, 8, (6 if idx % 2 == 0 else -5), (4.5 if idx % 2 == 0 else -4.5)
    else:
        dy_up, dy_dn, dx_a, tilt_a = -30, 14, (-10 if idx % 2 == 0 else 11), (-7.5 if idx % 2 == 0 else 7.0)
    return (
        f'<g transform="translate({x:.1f} {y:.1f})"><g>'
        f'<animateTransform attributeName="transform" type="translate" values="0 {dy_dn};{dx_a} {dy_up};{dx_a*0.65:.1f} {dy_up+4};0 {dy_dn}" keyTimes="0;0.34;0.48;1" '
        f'calcMode="spline" keySplines="0.20 0.65 0.35 1;0.45 0 0.55 1;0.45 0 0.55 1" dur="{dur}s" begin="{phase_delay:.2f}s" repeatCount="indefinite"/><g>'
        f'<animateTransform attributeName="transform" type="rotate" values="{base_ang:.1f};{base_ang+tilt_a:.1f};{base_ang-tilt_a*0.4:.1f};{base_ang:.1f}" keyTimes="0;0.36;0.66;1" dur="{dur}s" begin="{phase_delay:.2f}s" repeatCount="indefinite"/>'
        f'<ellipse cx="1.5" cy="5" rx="{r+4:.1f}" ry="{r*0.72+3:.1f}" fill="#1E3438" opacity="0.24"/>'
        f'<ellipse cx="0" cy="0" rx="{r+3.5:.1f}" ry="{r*0.88+3.5:.1f}" fill="none" stroke="#F6F1E6" stroke-width="1.25">'
        f'<animate attributeName="rx" values="{r+2:.1f};{r+8:.1f};{r+4.5:.1f};{r+2:.1f}" keyTimes="0;0.36;0.62;1" dur="{dur}s" begin="{phase_delay:.2f}s" repeatCount="indefinite"/>'
        f'<animate attributeName="ry" values="{r*0.86+2:.1f};{r*0.86+6.5:.1f};{r*0.86+3.8:.1f};{r*0.86+2:.1f}" keyTimes="0;0.36;0.62;1" dur="{dur}s" begin="{phase_delay:.2f}s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0.30;0.82;0.44;0.30" keyTimes="0;0.36;0.62;1" dur="{dur}s" begin="{phase_delay:.2f}s" repeatCount="indefinite"/></ellipse>'
        f'<circle r="{r:.1f}" fill="#FBF8F1" fill-opacity="0.82" stroke="#FFFFFF" stroke-opacity="0.92" stroke-width="1.1"/>'
        f'<ellipse cx="{-r*0.22:.1f}" cy="{-r*0.28:.1f}" rx="{r*0.44:.1f}" ry="{r*0.20:.1f}" fill="#FFFFFF" opacity="0.56" transform="rotate(-22)"/>'
        f'{tech_glyph(kind, 0, 0, s=r*0.47, color=INK_DARK)}</g>'
        f'<text x="0" y="{r+14.5:.1f}" font-family="{SANS}" font-size="9.4" font-weight="700" fill="{INK_DARK}" opacity="0.92" text-anchor="middle" stroke="#F4EFE4" stroke-width="2.8" stroke-linejoin="round" paint-order="stroke">{label}</text>'
        f'</g></g>'
    )


def fish_svg(x, y, scale=1.0, flip=False, col="#6C8C98", hi="#A8C4CC", op=0.46, swim_dx=46, dur=18.0, delay=0.0):
    dir_s = -scale if flip else scale
    return (
        f'<g transform="translate({x} {y})"><g>'
        f'<animateTransform attributeName="transform" type="translate" values="0 0;{swim_dx if not flip else -swim_dx} -4;{swim_dx*0.4 if not flip else -swim_dx*0.4:.1f} 3;0 0" '
        f'calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1;0.45 0 0.55 1" dur="{dur:.1f}s" begin="{delay:.1f}s" repeatCount="indefinite"/>'
        f'<g transform="scale({dir_s:.2f} {scale:.2f})" opacity="{op:.2f}">'
        f'<g><animateTransform attributeName="transform" type="rotate" values="-7 -14 0;7 -14 0;-7 -14 0" dur="{1.9+scale*0.6:.2f}s" repeatCount="indefinite"/>'
        f'<path d="M-13,0 L-24,-6.5 Q-20,0 -24,6.5 Z" fill="{col}"/></g>'
        f'<path d="M-14,0 Q-6,-7.5 10,-5 Q18,-2 22,0 Q18,2 10,5 Q-6,7.5 -14,0 Z" fill="{col}"/>'
        f'<path d="M-2,-6 Q2,-11 7,-5.5 Z" fill="{col}" opacity="0.82"/>'
        f'<path d="M-6,-4.2 Q5,-5.8 16,-1.6" fill="none" stroke="{hi}" stroke-width="1.0" stroke-linecap="round" opacity="0.58"/>'
        f'</g></g></g>'
    )


def carved_sand(x, y, main_txt, sub_txt, rot=0.0, size=66, sub_size=24):
    return (
        f'<g transform="translate({x} {y}) rotate({rot:.1f})" text-anchor="middle">'
        f'<ellipse cx="0" cy="14" rx="{len(sub_txt)*7.8+46:.0f}" ry="48" fill="#E6D9BE" opacity="0.28" filter="url(#softGlowLg)"/>'
        f'<g filter="url(#sandCarve)">'
        f'<text x="2.2" y="2.6" font-family="{HAND}" font-size="{size}" fill="#F4EAD4" opacity="0.62" letter-spacing="0.5">{esc(main_txt)}</text>'
        f'<text x="1.8" y="33.0" font-family="{HAND}" font-size="{sub_size}" fill="#F4EAD4" opacity="0.56" letter-spacing="0.5">{esc(sub_txt)}</text>'
        f'<text x="0" y="0" font-family="{HAND}" font-size="{size}" fill="#3F3424" stroke="#3F3424" stroke-width="1.35" stroke-linejoin="round" paint-order="stroke" opacity="0.88" letter-spacing="0.5">{esc(main_txt)}</text>'
        f'<text x="0" y="31" font-family="{HAND}" font-size="{sub_size}" fill="#4A3D2A" stroke="#4A3D2A" stroke-width="0.65" stroke-linejoin="round" paint-order="stroke" opacity="0.84" letter-spacing="0.5">{esc(sub_txt)}</text>'
        f'</g></g>'
    )


def build_single_svg():
    bg_uri = build_seamless_bg_uri()
    font_styles = all_font_css()

    # ── 1. Seashore + tide + surfer
    row0 = [(96, 186, -6), (212, 206, 5), (328, 182, -4), (446, 200, 7), (564, 178, -5), (684, 202, 6), (804, 180, -7), (924, 200, 4), (1044, 182, -5)]
    row1 = [(164, 316, 6), (308, 336, -5), (456, 318, 4), (606, 338, -6), (756, 318, 7), (904, 336, -4), (1062, 314, 5)]
    pebs = "".join(tide_pebble(STACK_ITEMS[i][0], STACK_ITEMS[i][1], px, py, r=21, base_ang=ang, row=0, idx=i) for i, (px, py, ang) in enumerate(row0))
    pebs += "".join(tide_pebble(STACK_ITEMS[len(row0)+j][0], STACK_ITEMS[len(row0)+j][1], px, py, r=21, base_ang=ang, row=1, idx=j) for j, (px, py, ang) in enumerate(row1))
    s_uri, sw, sh = cutout_light_bg_uri(os.path.join(LW, "painted-11-surfer.jpg"), 92, thr_lo=13.0, thr_hi=36.0, crop_box=(0.24, 0.25, 0.78, 0.78), tint_rgb=(132, 152, 146), tint_amt=0.12)
    surfer = f'''
    <g transform="translate(744 424)"><g>
      <animateTransform attributeName="transform" type="translate" values="0 0;16 5;28 2;10 -3;0 0"
        calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1;0.45 0 0.55 1;0.45 0 0.55 1" dur="11.0s" repeatCount="indefinite"/>
      <path d="M18,64 Q4,60 -16,52 Q-2,63 14,70 Z" fill="#EFEAE0" opacity="0.54" filter="url(#softGlow)"><animate attributeName="opacity" values="0.34;0.66;0.34" dur="2.6s" repeatCount="indefinite"/></path>
      <path d="M24,69 Q42,76 62,79" fill="none" stroke="#EAE6DC" stroke-width="2.2" stroke-linecap="round" opacity="0.42"/>
      <ellipse cx="48" cy="74" rx="34" ry="7" transform="rotate(14 48 74)" fill="#1F3B42" opacity="0.36" filter="url(#softGlow)"/>
      <image href="{s_uri}" x="0" y="0" width="{sw}" height="{sh}" opacity="0.96"/>
      <path d="M16,66 Q44,75 76,80" fill="none" stroke="#F4EFE6" stroke-width="1.8" stroke-linecap="round" opacity="0.52"/>
    </g></g>'''
    shore = animated_tide_foam() + carved_sand(308, 86, f"{CONTRIB:,}", "contributions this year", rot=-2.0) + carved_sand(876, 84, f"{COMMITS:,}", "commits", rot=1.6) + pebs + surfer

    # ── 2. Deep ocean (hero + links + languages + jellyfish + 5 fish)
    depths = [(658, "0m", "Surface"), (964, "−200m", "Sunlight"), (1340, "−1,000m", "Twilight"), (1690, "−4,000m", "Abyss")]
    scale = "".join(
        f'<line x1="{XL}" y1="{y}" x2="{XL+10}" y2="{y}" stroke="{OCEAN_HI}" stroke-opacity="0.34" stroke-width="0.9"/>'
        f'<text x="{XL+18}" y="{y+3.5}" font-family="{MONO_NUM}" font-size="10.2" fill="{OCEAN_MID}" opacity="0.72" filter="url(#oceanShadow)">{d}<tspan dx="8" font-family="{SANS}" font-size="10.2" fill="{OCEAN_LOW}">{lbl}</tspan></text>'
        for y, d, lbl in depths
    )
    jelly_halo = '<circle cx="192" cy="1408" r="54" fill="#CBE2EE" opacity="0.06" filter="url(#softGlowLg)"><animate attributeName="opacity" values="0.04;0.13;0.04" dur="6.8s" repeatCount="indefinite"/></circle>'
    rng_b = random.Random(27)
    bubbles_back = "".join(
        f'<circle cx="{rng_b.uniform(76,1124):.1f}" cy="{rng_b.uniform(660,1740):.1f}" r="{rng_b.uniform(1.1,2.3):.2f}" fill="none" stroke="#CFE3E5" stroke-width="0.65" opacity="0.18">'
        f'<animateTransform attributeName="transform" type="translate" values="0 0;0 {-rng_b.uniform(26,58):.0f}" dur="{rng_b.uniform(10,16):.1f}s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0.06;0.24;0.06" dur="{rng_b.uniform(10,16):.1f}s" repeatCount="indefinite"/></circle>'
        for _ in range(14)
    )
    gh_icon = '<path d="M-7,1.5 C-7,-2.6 -3.9,-5.8 0,-5.8 C3.9,-5.8 7,-2.6 7,1.5 C7,4.7 4.9,7.4 2,8.4 C1.6,8.5 1.5,8.2 1.5,8 L1.5,6.4 C1.5,5.8 1.3,5.4 1.1,5.2 C3,5 5,4.3 5,1 C5,0.1 4.7,-0.7 4.1,-1.3 C4.2,-1.5 4.5,-2.4 4,-3.5 C4,-3.5 3.3,-3.7 1.6,-2.6 C1,-2.8 0.5,-2.9 0,-2.9 C-0.5,-2.9 -1,-2.8 -1.6,-2.6 C-3.3,-3.7 -4,-3.5 -4,-3.5 C-4.5,-2.4 -4.2,-1.5 -4.1,-1.3 C-4.7,-0.7 -5,0.1 -5,1 C-5,4.3 -3,5 -1.1,5.2 C-1.3,5.4 -1.4,5.7 -1.5,6.1 C-1.9,6.3 -2.9,6.6 -3.5,5.5 C-3.8,5 -4.2,4.9 -4.5,4.9 C-4.9,4.9 -4.5,5.2 -4.3,5.4 C-3.8,5.7 -3.5,6.5 -3.3,6.8 C-2.9,7.4 -2,7.3 -1.5,7.2 L-1.5,8 C-1.5,8.2 -1.6,8.5 -2,8.4 C-4.9,7.4 -7,4.7 -7,1.5 Z" fill="#C4D4D6" opacity="0.82"/>'
    li_icon = f'<rect x="-6.2" y="-6.2" width="12.4" height="12.4" rx="2.2" fill="none" stroke="{OCEAN_MID}" stroke-width="1.25" opacity="0.82"/><line x1="-2.8" y1="-1" x2="-2.8" y2="3.4" stroke="{OCEAN_MID}" stroke-width="1.3" stroke-linecap="round" opacity="0.82"/><circle cx="-2.8" cy="-3.2" r="0.85" fill="{OCEAN_MID}" opacity="0.82"/><path d="M0.3,3.4 L0.3,-1 M0.3,0.4 C0.8,-0.8 3.2,-1.0 3.2,0.7 L3.2,3.4" fill="none" stroke="{OCEAN_MID}" stroke-width="1.25" stroke-linecap="round" opacity="0.82"/>'
    mail_icon = f'<rect x="-6.8" y="-4.6" width="13.6" height="9.2" rx="1.6" fill="none" stroke="{ACCENT_SOFT}" stroke-width="1.25" opacity="0.92"/><path d="M-6.3,-4.0 L0,0.6 L6.3,-4.0" fill="none" stroke="{ACCENT_SOFT}" stroke-width="1.25" stroke-linejoin="round" opacity="0.92"/>'

    l_specs = [
        (456, 1364, 62, ACCENT_SOFT, 0.80, "submergedDeep0", 9.6, 5),
        (736, 1456, 40, OCEAN_HI,    0.70, "submergedDeep1", 11.4, -4),
        (518, 1554, 30, "#A7C1D6",   0.66, "submergedDeep2", 12.8, 4),
        (722, 1638, 26, "#9CC0B9",   0.60, "submergedDeep2", 14.0, -3),
    ]
    currents = "".join(
        f'<g transform="translate({lx} {ly})"><g><animateTransform attributeName="transform" type="translate" values="0 0;{dr} -4;0 0" dur="{du:.1f}s" repeatCount="indefinite"/>'
        f'<text x="0" y="0" font-family="{DISPLAY}" font-size="{fsz}" fill="{col}" opacity="{op:.2f}" text-anchor="middle" filter="url(#{flt})">{esc(LANGS[i][0])}'
        f'<tspan dx="{10 if i == 0 else 8}" font-family="{MONO_NUM}" font-size="{max(11.5, fsz*0.34):.1f}" opacity="0.80">{LANGS[i][1]:.1f}%</tspan></text></g></g>'
        for i, (lx, ly, fsz, col, op, flt, du, dr) in enumerate(l_specs) if i < len(LANGS)
    )
    fishes = (
        fish_svg(956, 1218, 0.92, True,  "#4A6B78", "#9BBAC3", 0.46, 48, 21.0, 0.0)
        + fish_svg(1002, 1244, 0.68, True, "#405E6C", "#8EAAB4", 0.40, 44, 19.5, -3.2)
        + fish_svg(264, 1608, 0.72, False, "#3B5668", "#89A8B8", 0.42, 54, 22.0, -1.8)
        + fish_svg(226, 1630, 0.56, False, "#344D5E", "#7C9BA9", 0.36, 50, 20.0, -4.5)
        + fish_svg(298, 1636, 0.50, False, "#31495A", "#7594A3", 0.34, 46, 23.5, -6.0)
    )
    bubbles_front = "".join(
        f'<circle cx="{bx}" cy="{by}" r="{br}" fill="#E4F2F2" fill-opacity="0.10" stroke="#EAF5F4" stroke-width="0.7" opacity="0.34">'
        f'<animateTransform attributeName="transform" type="translate" values="0 0;0 {-bd}" dur="{bdur}s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0.14;0.42;0.14" dur="{bdur}s" repeatCount="indefinite"/></circle>'
        for bx, by, br, bd, bdur in [(462, 924, 2.3, 44, 11.2), (736, 868, 1.8, 36, 9.8), (548, 1044, 2.6, 52, 13.4), (668, 990, 1.5, 32, 10.6), (392, 1004, 1.9, 40, 12.1)]
    )
    ocean = f'''
    {scale}{jelly_halo}{bubbles_back}
    <g text-anchor="middle" filter="url(#submergedTitle)">
      <text x="{XC}" y="912" font-family="{DISPLAY}" font-size="118" fill="#102932" opacity="0.34" letter-spacing="-1.6" filter="url(#softGlow)">Burhanuddin</text>
      <text x="{XC}" y="1038" font-family="{DISPLAY}" font-size="118" fill="#0C2029" opacity="0.36" letter-spacing="-1.6" filter="url(#softGlow)">Bohra</text>
      <text x="{XC+1.5}" y="906" font-family="{DISPLAY}" font-size="118" fill="#9ED0D4" opacity="0.15" letter-spacing="-1.6">Burhanuddin</text>
      <text x="{XC+1.5}" y="1032" font-family="{DISPLAY}" font-size="118" fill="#82B6BE" opacity="0.12" letter-spacing="-1.6">Bohra</text>
      <text x="{XC}" y="902" font-family="{DISPLAY}" font-size="118" fill="url(#subNameTop)" opacity="0.82" letter-spacing="-1.6">Burhanuddin</text>
      <text x="{XC}" y="1028" font-family="{DISPLAY}" font-size="118" fill="url(#subNameBot)" opacity="0.78" letter-spacing="-1.6">Bohra</text>
    </g>
    <g text-anchor="middle" filter="url(#submergedSub)">
      <text x="{XC}" y="1090" font-family="{SANS}" font-size="19.5" fill="url(#subLineGrad)" opacity="0.86">Full-stack web apps and Wayland desktop tools, built on Arch Linux.</text>
    </g>
    <line x1="418" y1="1126" x2="782" y2="1126" stroke="url(#causticRule)" stroke-width="0.9"/>
    <g transform="translate({XC} 1166)" filter="url(#oceanShadow)">
      <g transform="translate(-142 0)"><g transform="translate(-30 -1)">{gh_icon}</g><text x="-15" y="4.5" font-family="{SANS}" font-size="14.5" font-weight="700" fill="{OCEAN_MID}" opacity="0.88">GitHub</text></g>
      <g transform="translate(-6 0)"><g transform="translate(-35 0)">{li_icon}</g><text x="-20" y="4.5" font-family="{SANS}" font-size="14.5" font-weight="700" fill="{OCEAN_MID}" opacity="0.88">LinkedIn</text></g>
      <g transform="translate(132 0)"><circle cx="0" cy="0" r="30" fill="{ACCENT}" opacity="0.10" filter="url(#softGlowLg)"/><g transform="translate(-26 0)">{mail_icon}</g><text x="-11" y="4.5" font-family="{SANS}" font-size="14.5" font-weight="700" fill="{ACCENT_SOFT}" opacity="0.96">Email</text><line x1="-33" y1="12" x2="29" y2="12" stroke="{ACCENT}" stroke-opacity="0.60" stroke-width="1.0"/></g>
    </g>
    {currents}{fishes}
    <g pointer-events="none">
      <polygon points="355,680 432,680 398,1240 282,1240" fill="url(#fgRay)" opacity="0.09" filter="url(#softGlowLg)"/>
      <polygon points="520,660 638,660 644,1260 492,1260" fill="url(#fgRay)" opacity="0.11" filter="url(#softGlowLg)"/>
      <polygon points="710,680 792,680 946,1240 822,1240" fill="url(#fgRay)" opacity="0.08" filter="url(#softGlowLg)"/>
      <rect x="0" y="740" width="1200" height="540" fill="url(#depthVeil)" opacity="0.18"/>
    </g>
    {bubbles_front}'''

    # ── 3. Night sky: twinkling stars + 6 staggered meteors (1-2 visible at a time)
    rng_s = random.Random(108)
    stars = "".join(
        f'<circle cx="{rng_s.uniform(54,1146):.1f}" cy="{rng_s.uniform(1720,2650):.1f}" r="{rng_s.uniform(0.85,1.95):.2f}" fill="{ACCENT_SOFT if i%9==0 else WARM_HI}">'
        f'<animate attributeName="opacity" values="{rng_s.uniform(0.14,0.34):.2f};{rng_s.uniform(0.62,0.96):.2f};{rng_s.uniform(0.14,0.34):.2f}" dur="{rng_s.uniform(3.4,8.2):.1f}s" begin="{rng_s.uniform(-6.0,0.0):.1f}s" repeatCount="indefinite"/></circle>'
        for i in range(34)
    )
    meteor_specs = [
        (828, 1898, 150, 74, 112, ACCENT,  "#FFF2D0", 14.0, -0.8),
        (196, 1986, 128, 62,  86, WARM_HI, "#FFFFFF", 16.0, -1.6),
        (488, 1838, 136, 70,  96, WARM_HI, "#FFFFFF", 15.0,  3.8),
        (690, 2116, 118, 56,  78, "#C6D3E0", "#FFFFFF", 17.0, 7.2),
        (984, 2168, 108, 52,  72, ACCENT,  "#FFF2D0", 18.0, 10.4),
        (312, 2236, 124, 58,  82, WARM_HI, "#FFFFFF", 15.5, 12.1),
    ]
    mdefs, mbodies = [], []
    for i, (sx, sy, dx, dy, tlen, col, core, dur, beg) in enumerate(meteor_specs):
        nm = math.hypot(dx, dy)
        tx, ty = -(dx / nm) * tlen, -(dy / nm) * tlen
        gid = f"fm{i}"
        mdefs.append(f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="{tx:.1f}" y2="{ty:.1f}"><stop offset="0" stop-color="{col}" stop-opacity="0.96"/><stop offset="0.45" stop-color="{col}" stop-opacity="0.32"/><stop offset="1" stop-color="{col}" stop-opacity="0"/></linearGradient>')
        static_op = "0.94" if i in (0, 1) else "0"
        mbodies.append(
            f'<g transform="translate({sx} {sy})"><g opacity="{static_op}">'
            f'<animateTransform attributeName="transform" type="translate" values="0 0;{dx} {dy};{dx} {dy}" keyTimes="0;0.18;1" dur="{dur:.1f}s" begin="{beg:.1f}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="0;0.95;0.88;0;0" keyTimes="0;0.04;0.13;0.18;1" dur="{dur:.1f}s" begin="{beg:.1f}s" repeatCount="indefinite"/>'
            f'<line x1="0" y1="0" x2="{tx:.1f}" y2="{ty:.1f}" stroke="url(#{gid})" stroke-width="2.4" stroke-linecap="round"/>'
            f'<circle cx="0" cy="0" r="2.6" fill="{core}"/><circle cx="0" cy="0" r="7.5" fill="{col}" opacity="0.28" filter="url(#softGlow)"/></g></g>'
        )

    # ── 4. Desert night: constellations, OSS peaks, dry sand marks, camel, painted footer
    def sp(r, inn=0.16):
        i = r * inn
        return f"M0,{-r:.1f} C{i:.1f},{-i:.1f} {i:.1f},{-i:.1f} {r:.1f},0 C{i:.1f},{i:.1f} {i:.1f},{i:.1f} 0,{r:.1f} C{-i:.1f},{i:.1f} {-i:.1f},{i:.1f} {-r:.1f},0 C{-i:.1f},{-i:.1f} {-i:.1f},{-i:.1f} 0,{-r:.1f} Z"

    s = D4_SHIFT
    work_specs = [
        ([(86, 2906+s), (140, 2880+s), (186, 2914+s), (228, 2888+s), (204, 2940+s)], [(0,1),(1,2),(2,3),(2,4)], 2, 264, 2884+s, "start", 0.1),
        ([(994, 2888+s), (1046, 2866+s), (1104, 2894+s), (1080, 2940+s), (1020, 2930+s)], [(0,1),(1,2),(2,3),(3,4),(4,0)], 0, 936, 2884+s, "end", 0.8),
        ([(88, 3052+s), (138, 3020+s), (198, 3040+s), (162, 3088+s)], [(0,1),(1,2),(2,3),(3,0)], 2, 264, 3028+s, "start", 1.4),
        ([(1000, 3038+s), (1050, 3012+s), (1100, 3044+s), (1062, 3084+s), (1012, 3078+s)], [(0,1),(1,2),(2,3),(0,4)], 0, 936, 3028+s, "end", 2.1),
    ]
    repo_descs = {
        "Shortcuts": "Faster navigation for your phone",
        "QuizSolver": "An automation that solves quizzes",
        "Sticky-Notes-App": "Sticky notes in the browser",
        "Play-N-Learn": "Interactive learning app",
        "RollsRoyce-Web-clone": "A clone of the old Rolls-Royce site",
    }
    desert = []
    for idx, (pts, edges, ai, tx, ty, align, beg) in enumerate(work_specs):
        w = WORK[idx] if idx < len(WORK) else {"name": f"Project {idx+1}", "langs": ["Code"], "desc": ""}
        lead_lang = (w.get("langs") or ["Software"])[0]
        desc = repo_descs.get(w["name"]) or (w.get("desc") or "").strip().rstrip(".") or f"Recently active {lead_lang} project"
        if len(desc) > 40:
            desc = desc[:40].rsplit(" ", 1)[0].rstrip(".,;:") + "…"
        lang_str = "  ".join((w.get("langs") or ["Repo"])[:2])
        lines = "".join(f'<line x1="{pts[a][0]}" y1="{pts[a][1]}" x2="{pts[b][0]}" y2="{pts[b][1]}" stroke="{WARM_HI}" stroke-width="0.8" opacity="0.32"/>' for a, b in edges)
        cstars = "".join(
            (f'<circle cx="{sx}" cy="{sy}" r="11" fill="{ACCENT}" opacity="0.24" filter="url(#softGlow)"/>'
             f'<path d="{sp(7.6)}" transform="translate({sx} {sy})" fill="{ACCENT_SOFT}"><animate attributeName="opacity" values="0.72;1;0.72" dur="3.6s" begin="{beg:.1f}s" repeatCount="indefinite"/></path>')
            if si == ai else f'<circle cx="{sx}" cy="{sy}" r="1.9" fill="{WARM_HI}" opacity="0.82"/>'
            for si, (sx, sy) in enumerate(pts)
        )
        ax, ay = pts[ai]
        lx2 = tx - 14 if align == "start" else tx + 14
        desert.append(
            lines + f'<line x1="{ax}" y1="{ay}" x2="{lx2}" y2="{ty+14}" stroke="{ACCENT_SOFT}" stroke-width="0.75" opacity="0.46"/>' + cstars
            + f'<text x="{tx}" y="{ty+12}" font-family="{DISPLAY}" font-size="26" fill="{WARM_HI}" text-anchor="{align}">{esc(w["name"])}</text>'
            + f'<text x="{tx}" y="{ty+33}" font-family="{SANS}" font-size="12.6" fill="{WARM_MID}" text-anchor="{align}" opacity="0.90">{esc(desc)}</text>'
            + f'<text x="{tx}" y="{ty+52}" font-family="{SANS}" font-size="10.8" fill="{WARM_LOW}" text-anchor="{align}" opacity="0.80">{esc(lang_str)}</text>'
        )

    dy_off = 1040 + s
    for i, dx, dy, tx, ty in [(0, 316, 2208+dy_off, 316, 2148+dy_off), (1, 560, 2250+dy_off, 560, 2196+dy_off), (2, 876, 3261+s, 876, 3198+s), (3, 956, 2324+dy_off, 956, 2274+dy_off)]:
        o = OSS[i] if i < len(OSS) else {"name": f"OSS {i+1}", "mine": 0}
        desert.append(
            f'<line x1="{dx}" y1="{dy}" x2="{tx}" y2="{ty+16}" stroke="{WARM_HI}" stroke-width="0.85" opacity="0.48"/>'
            f'<circle cx="{dx}" cy="{dy}" r="2.8" fill="{WARM_HI}" opacity="0.94"/>'
            f'<g filter="url(#spaceShadow)"><text x="{tx}" y="{ty-2}" font-family="{DISPLAY}" font-size="17.5" fill="{WARM_HI}" text-anchor="middle">{esc(o["name"])}</text>'
            f'<text x="{tx}" y="{ty+13}" font-family="{MONO_NUM}" font-size="10.2" fill="{WARM_MID}" text-anchor="middle" opacity="0.90">{o.get("mine",0)}<tspan dx="4" font-family="{SANS}">commits</tspan></text></g>'
        )

    c_uri, cw, ch = cutout_light_bg_uri(os.path.join(LW, "painted-12-camel.jpg"), 86, thr_lo=16.0, thr_hi=48.0, crop_box=(0.20, 0.30, 0.80, 0.77), tint_rgb=(66, 62, 56), tint_amt=0.14)
    fy = 3278
    desert.append(f'''
    <g transform="translate(342 3076) rotate(2.6)" text-anchor="middle">
      <ellipse cx="0" cy="10" rx="116" ry="42" fill="#C9BC9E" opacity="0.20" filter="url(#softGlowLg)"/>
      <g filter="url(#sandCarve)">
        <text x="1.8" y="2.0" font-family="{HAND}" font-size="52" fill="#ECE0C6" opacity="0.40">{PRS}</text>
        <text x="1.4" y="28.6" font-family="{HAND}" font-size="22" fill="#ECE0C6" opacity="0.34">pull requests</text>
        <text x="0" y="0" font-family="{HAND}" font-size="52" fill="#1F1A14" stroke="#1F1A14" stroke-width="1.15" stroke-linejoin="round" paint-order="stroke" opacity="0.88">{PRS}</text>
        <text x="0" y="27" font-family="{HAND}" font-size="22" fill="#2A231B" stroke="#2A231B" stroke-width="0.6" stroke-linejoin="round" paint-order="stroke" opacity="0.84">pull requests</text>
      </g>
    </g>
    <g transform="translate(766 3022) rotate(-13.5)" text-anchor="middle">
      <ellipse cx="0" cy="8" rx="92" ry="38" fill="#DED1B6" opacity="0.22" filter="url(#softGlowLg)"/>
      <g filter="url(#sandCarve)">
        <text x="1.8" y="2.0" font-family="{HAND}" font-size="52" fill="#F2E7CF" opacity="0.46">{STREAK}d</text>
        <text x="1.4" y="27.6" font-family="{HAND}" font-size="22" fill="#F2E7CF" opacity="0.40">streak</text>
        <text x="0" y="0" font-family="{HAND}" font-size="52" fill="#2E261C" stroke="#2E261C" stroke-width="1.15" stroke-linejoin="round" paint-order="stroke" opacity="0.88">{STREAK}d</text>
        <text x="0" y="26" font-family="{HAND}" font-size="22" fill="#382E22" stroke="#382E22" stroke-width="0.6" stroke-linejoin="round" paint-order="stroke" opacity="0.84">streak</text>
      </g>
    </g>
    <g transform="translate(518 2982) rotate(-7.5)"><g>
      <animateTransform attributeName="transform" type="translate" values="0 0;-28 4;-52 8;-26 3;0 0"
        calcMode="spline" keySplines="0.45 0 0.55 1;0.45 0 0.55 1;0.45 0 0.55 1;0.45 0 0.55 1" dur="28.0s" repeatCount="indefinite"/>
      <ellipse cx="44" cy="{ch-5:.1f}" rx="30" ry="5.0" fill="#2B241C" opacity="0.34" filter="url(#softGlow)"/>
      <g><animateTransform attributeName="transform" type="translate" values="0 0;0 -1.6;0 0;0 -1.4;0 0" dur="3.4s" repeatCount="indefinite"/>
        <image href="{c_uri}" x="0" y="0" width="{cw}" height="{ch}" opacity="0.94"/></g>
    </g></g>
    <g filter="url(#paintedPigment)">
      <path d="M{XL},{fy-54} Q360,{fy-62} 620,{fy-52} T{XR},{fy-56}" fill="none" stroke="url(#sandStroke)" stroke-width="1.1"/>
      <text x="{XL}" y="{fy}" font-family="{DISPLAY}" font-style="italic" font-size="40" fill="#DACCB0" opacity="0.86" letter-spacing="-0.4">Burhanuddin Bohra</text>
      <text x="{XL}" y="{fy+30}" font-family="{DISPLAY}" font-size="16" fill="#B9AA92" opacity="0.78">Full-stack web apps and Wayland desktop tools, built on Arch Linux.</text>
      <text x="{XL}" y="{fy+56}" font-family="{MONO_NUM}" font-size="11.2" fill="#A0927C" opacity="0.68">Synced {TODAY} UTC</text>
      <g text-anchor="end">
        <text x="{XR-174}" y="{fy-4}" font-family="{DISPLAY}" font-size="18" fill="#C4B69D" opacity="0.82">GitHub</text>
        <text x="{XR-74}"  y="{fy-4}" font-family="{DISPLAY}" font-size="18" fill="#C4B69D" opacity="0.82">LinkedIn</text>
        <text x="{XR}"       y="{fy-4}" font-family="{DISPLAY}" font-style="italic" font-size="19" fill="#E4A952" opacity="0.90">Email</text>
        <path d="M{XR-50},{fy+3} Q{XR-24},{fy+5.5} {XR+2},{fy+2}" fill="none" stroke="#DF9F45" stroke-width="1.5" stroke-linecap="round" opacity="0.76"/>
      </g>
      <text x="{XR}" y="{fy+30}" font-family="{DISPLAY}" font-style="italic" font-size="16.5" fill="#B4A58E" text-anchor="end" opacity="0.74">Wet sand above, deep water between, dry sand below.</text>
      <text x="{XR}" y="{fy+56}" font-family="{HAND}" font-size="15.5" fill="#A0927C" text-anchor="end" opacity="0.70" letter-spacing="0.8">OVERxPOWERED</text>
    </g>''')

    defs = f'''
    <style>{font_styles}</style>
    <filter id="softGlow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="4.5"/></filter>
    <filter id="softGlowLg" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="18"/></filter>
    <filter id="sandCarve" x="-10%" y="-20%" width="120%" height="140%"><feTurbulence type="fractalNoise" baseFrequency="0.18" numOctaves="2" seed="5" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="1.4" xChannelSelector="R" yChannelSelector="G"/></filter>
    <filter id="paintedPigment" x="-4%" y="-12%" width="108%" height="124%"><feTurbulence type="fractalNoise" baseFrequency="0.24" numOctaves="2" seed="17" result="grain"/><feDisplacementMap in="SourceGraphic" in2="grain" scale="0.9" xChannelSelector="R" yChannelSelector="G"/></filter>
    <linearGradient id="sandStroke" gradientUnits="userSpaceOnUse" x1="{XL}" y1="0" x2="{XR}" y2="0"><stop offset="0" stop-color="#CBBCA0" stop-opacity="0"/><stop offset="0.18" stop-color="#CBBCA0" stop-opacity="0.34"/><stop offset="0.72" stop-color="#D8C4A0" stop-opacity="0.28"/><stop offset="1" stop-color="#CBBCA0" stop-opacity="0"/></linearGradient>
    <filter id="submergedTitle" x="-6%" y="-12%" width="112%" height="124%">
      <feTurbulence type="fractalNoise" baseFrequency="0.011 0.028" numOctaves="2" seed="9" result="warp"/>
      <feDisplacementMap in="SourceGraphic" in2="warp" scale="2.3" xChannelSelector="R" yChannelSelector="G" result="bent"/>
      <feGaussianBlur in="bent" stdDeviation="0.55" result="soft"/>
      <feTurbulence type="fractalNoise" baseFrequency="0.62" numOctaves="2" seed="3" result="tooth"/>
      <feColorMatrix in="tooth" type="matrix" values="0 0 0 0 0.85  0 0 0 0 0.91  0 0 0 0 0.90  0 0 0 0.14 0.84" result="toothMask"/>
      <feComposite in="soft" in2="toothMask" operator="arithmetic" k1="1.0" k2="0.16" k3="0" k4="0"/>
    </filter>
    <filter id="submergedSub" x="-4%" y="-20%" width="108%" height="140%"><feGaussianBlur stdDeviation="0.28"/></filter>
    <filter id="submergedDeep0" x="-10%" y="-25%" width="120%" height="150%"><feTurbulence type="fractalNoise" baseFrequency="0.014 0.032" numOctaves="2" seed="11" result="w"/><feDisplacementMap in="SourceGraphic" in2="w" scale="1.8" xChannelSelector="R" yChannelSelector="G" result="b"/><feGaussianBlur in="b" stdDeviation="0.45"/></filter>
    <filter id="submergedDeep1" x="-10%" y="-25%" width="120%" height="150%"><feTurbulence type="fractalNoise" baseFrequency="0.016 0.036" numOctaves="2" seed="13" result="w"/><feDisplacementMap in="SourceGraphic" in2="w" scale="2.0" xChannelSelector="R" yChannelSelector="G" result="b"/><feGaussianBlur in="b" stdDeviation="0.65"/></filter>
    <filter id="submergedDeep2" x="-10%" y="-25%" width="120%" height="150%"><feGaussianBlur stdDeviation="0.52"/></filter>
    <linearGradient id="subNameTop" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E4F0EE"/><stop offset="0.55" stop-color="#BFD5D6"/><stop offset="1" stop-color="#87ACB1"/></linearGradient>
    <linearGradient id="subNameBot" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#D2E4E3"/><stop offset="0.55" stop-color="#A6C4C8"/><stop offset="1" stop-color="#789EA4"/></linearGradient>
    <linearGradient id="subLineGrad" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#A5C1C6"/><stop offset="0.5" stop-color="#E7F2F1"/><stop offset="1" stop-color="#A5C1C6"/></linearGradient>
    <linearGradient id="causticRule" gradientUnits="userSpaceOnUse" x1="418" y1="1126" x2="782" y2="1126"><stop offset="0" stop-color="#B9D6D9" stop-opacity="0"/><stop offset="0.5" stop-color="#DCF0EE" stop-opacity="0.46"/><stop offset="1" stop-color="#B9D6D9" stop-opacity="0"/></linearGradient>
    <linearGradient id="fgRay" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#D8EBEB" stop-opacity="0.95"/><stop offset="0.55" stop-color="#A6C8CC" stop-opacity="0.55"/><stop offset="1" stop-color="#587C86" stop-opacity="0"/></linearGradient>
    <linearGradient id="depthVeil" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4A6D74" stop-opacity="0"/><stop offset="0.42" stop-color="#3C5E68" stop-opacity="0.52"/><stop offset="0.78" stop-color="#284654" stop-opacity="0.62"/><stop offset="1" stop-color="#1A3242" stop-opacity="0"/></linearGradient>
    <filter id="oceanShadow" x="-15%" y="-25%" width="130%" height="160%"><feDropShadow dx="0" dy="1" stdDeviation="3" flood-color="#0E2229" flood-opacity="0.72"/></filter>
    <filter id="spaceShadow" x="-15%" y="-25%" width="130%" height="160%"><feDropShadow dx="0" dy="1.5" stdDeviation="4" flood-color="#121A26" flood-opacity="0.76"/></filter>
    {"".join(mdefs)}'''

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">'
        f'<defs>{defs}</defs>'
        f'<image href="{bg_uri}" x="0" y="0" width="{W}" height="{H}" preserveAspectRatio="none"/>'
        f'{shore}{ocean}{stars}{"".join(mbodies)}{"".join(desert)}</svg>'
    )


def main():
    os.makedirs(OUT, exist_ok=True)
    # Remove any legacy sliced SVGs so assets/ stays spotless
    for fn in os.listdir(OUT):
        if fn.endswith(".svg") and fn != SVG_NAME:
            os.remove(os.path.join(OUT, fn))

    svg_p = os.path.join(OUT, SVG_NAME)
    with open(svg_p, "w") as f:
        f.write(build_single_svg())

    work_links = " &nbsp;·&nbsp; ".join(
        f'<a href="https://github.com/{w["repo"]}">{esc(w["name"])}</a>' for w in WORK[:4]
    )
    oss_links = " &nbsp;·&nbsp; ".join(
        f'<a href="https://github.com/{o["repo"]}">{esc(o["name"])}</a>' for o in OSS[:4]
    )
    readme = (
        f'<p align="center">\n'
        f'  <img src="assets/{SVG_NAME}" width="100%" alt="Burhanuddin Bohra — Living World: seashore, deep ocean, night sky, and desert dunes"/>\n'
        f'</p>\n\n'
        f'<p align="center">\n'
        f'  <a href="{URL_GITHUB}">GitHub</a> &nbsp;·&nbsp; '
        f'<a href="{URL_LINKEDIN}">LinkedIn</a> &nbsp;·&nbsp; '
        f'<a href="{URL_EMAIL}">Email</a>\n'
        f'</p>\n\n'
        f'<p align="center">\n'
        f'  <sub><strong>Selected work:</strong> &nbsp;{work_links}<br/>\n'
        f'  <strong>Open source:</strong> &nbsp;{oss_links}</sub>\n'
        f'</p>\n'
    )
    with open(os.path.join(ROOT, "README.md"), "w") as f:
        f.write(readme)

    print(f"Wrote assets/{SVG_NAME} ({os.path.getsize(svg_p)/1024:.1f} KB) + clean README.md")


if __name__ == "__main__":
    main()
