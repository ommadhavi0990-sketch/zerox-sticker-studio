#!/usr/bin/env python3
"""
ZEROX Flat Pack Engine — 6 unique flat rectangular (512x148) animated Telegram stickers.
Supersampled at 1536x444 (3x), 87 frames @ 30fps (2.9s), VP9 with alpha (yuva420p).
"""
import json
import math
import os
import random
import subprocess
import sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, CY, N, FPS = 1536, 444, 222, 87, 30
LX, TX = 215, 938

ANTON = os.path.join(HERE, "fonts", "Anton-Regular.ttf")
POP = os.path.join(HERE, "fonts", "Poppins-Bold.ttf")

_FONT_CACHE = {}


def F(size, path=ANTON):
    key = (path, int(size))
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = ImageFont.truetype(path, int(size))
    return _FONT_CACHE[key]


def fit_font(text, max_size, max_w, path=ANTON, min_size=28):
    sz = int(max_size)
    while sz > min_size and F(sz, path).getlength(text) > max_w:
        sz -= 2
    return F(sz, path)


cl = lambda v: max(0.0, min(1.0, v))
pr = lambda t, a, d: cl((t - a) / d)
eo = lambda v: 1.0 - (1.0 - cl(v)) ** 3
eio = lambda v: 2 * v * v if v < 0.5 else 1 - (-2 * v + 2) ** 2 / 2


def back(v):
    x = cl(v) - 1.0
    return 1.0 + x * x * (2.6 * x + 1.6)


def new():
    return Image.new("RGBA", (W, H), (0, 0, 0, 0))


def make_vgrad(stops, w=W, h=H):
    y = np.linspace(0, 1, h)
    arr = np.stack(
        [np.interp(y, [s[0] for s in stops], [s[1][c] for s in stops]) for c in range(3)],
        axis=1,
    )
    arr = np.repeat(arr[:, None, :], w, axis=1).astype(np.uint8)
    alpha = np.full((h, w, 1), 255, dtype=np.uint8)
    return Image.fromarray(np.concatenate([arr, alpha], axis=2), "RGBA")


def make_hgrad(stops, w=W, h=H):
    x = np.linspace(0, 1, w)
    arr = np.stack(
        [np.interp(x, [s[0] for s in stops], [s[1][c] for s in stops]) for c in range(3)],
        axis=1,
    )
    arr = np.repeat(arr[None, :, :], h, axis=0).astype(np.uint8)
    alpha = np.full((h, w, 1), 255, dtype=np.uint8)
    return Image.fromarray(np.concatenate([arr, alpha], axis=2), "RGBA")


def glow(im, layer, col, r=32, k=1.0):
    a = layer.getchannel("A").resize((W // 4, H // 4), Image.BILINEAR)
    a = a.filter(ImageFilter.GaussianBlur(max(1.0, r / 4.0)))
    a = a.point(lambda v: min(255, int(v * k)))
    g = Image.new("RGBA", (W, H), col + (0,))
    g.putalpha(a.resize((W, H), Image.BILINEAR))
    im.alpha_composite(g)


def put(im, layer, col=None, r=32, k=1.0):
    if col is not None:
        glow(im, layer, col, r=r, k=k)
    im.alpha_composite(layer)


def move(layer, dx=0, dy=0):
    o = new()
    o.paste(layer, (int(dx), int(dy)))
    return o


def scale_layer(layer, s, cx, cy):
    if abs(s - 1.0) < 0.004:
        return layer
    s = max(0.03, s)
    return layer.transform(
        (W, H),
        Image.AFFINE,
        (1 / s, 0, cx - cx / s, 0, 1 / s, cy - cy / s),
        Image.BILINEAR,
    )


def fade(layer, a):
    a = cl(a)
    if a >= 0.999:
        return layer
    if a <= 0.001:
        return new()
    o = layer.copy()
    o.putalpha(layer.getchannel("A").point(lambda v: int(v * a)))
    return o


def clip_rect(layer, box):
    x0, y0, x1, y1 = [int(v) for v in box]
    if x1 <= x0 or y1 <= y0:
        return new()
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).rectangle((x0, y0, x1, y1), fill=255)
    o = layer.copy()
    o.putalpha(ImageChops.multiply(layer.getchannel("A"), m))
    return o


def poly_bar(pts, body, rim, inner_rim=(255, 255, 255, 175), rim_w=10):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    l = new()
    l.paste(body, (0, 0), m)
    d = ImageDraw.Draw(l)
    d.line(pts + pts[:2], fill=rim + (255,), width=rim_w, joint="curve")
    if inner_rim:
        d.line(pts + pts[:2], fill=inner_rim, width=3, joint="curve")
    return l


def rounded_bar(box, radius, body, rim, inner_rim=(255, 255, 255, 170), rim_w=10):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle(box, radius=radius, fill=255)
    l = new()
    l.paste(body, (0, 0), m)
    d = ImageDraw.Draw(l)
    d.rounded_rectangle(box, radius=radius, outline=rim + (255,), width=rim_w)
    if inner_rim:
        inset = (box[0] + rim_w // 2, box[1] + rim_w // 2, box[2] - rim_w // 2, box[3] - rim_w // 2)
        d.rounded_rectangle(inset, radius=max(8, radius - rim_w // 2), outline=inner_rim, width=2)
    return l


def shine_sweep(im, t, t0, dur=0.52, col=(255, 255, 255), strength=125):
    v = (t - t0) / dur
    if not (0.0 < v < 1.0):
        return
    x = -260 + 2100 * eio(v)
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    d.polygon([(x, 0), (x + 115, 0), (x - 45, H), (x - 160, H)], fill=strength)
    d.polygon([(x + 145, 0), (x + 178, 0), (x + 18, H), (x - 15, H)], fill=int(strength * 0.65))
    mask = ImageChops.multiply(m, im.getchannel("A").point(lambda a: 255 if a > 220 else 0))
    w_img = Image.new("RGBA", (W, H), col + (0,))
    w_img.putalpha(mask)
    im.alpha_composite(w_img)


def make_badge(logo_im, kind="round", D=380, rim=(255, 255, 255), core=(12, 10, 20), ring2=None):
    S = D * 2
    m = Image.new("L", (S, S), 0)
    o = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    od = ImageDraw.Draw(o)

    def shape(inset):
        if kind == "hex":
            return [
                (S / 2 + (S / 2 - inset) * math.cos(math.pi / 3 * k),
                 S / 2 + (S / 2 - inset) * math.sin(math.pi / 3 * k))
                for k in range(6)
            ]
        if kind == "oct":
            return [
                (S / 2 + (S / 2 - inset) * math.cos(math.pi / 4 * k + math.pi / 8),
                 S / 2 + (S / 2 - inset) * math.sin(math.pi / 4 * k + math.pi / 8))
                for k in range(8)
            ]
        return [
            (S / 2 + (S / 2 - inset) * math.cos(k / 90 * math.tau),
             S / 2 + (S / 2 - inset) * math.sin(k / 90 * math.tau))
            for k in range(90)
        ]

    od.polygon(shape(4), fill=rim + (255,))
    if ring2:
        od.polygon(shape(18), fill=ring2 + (255,))
        od.polygon(shape(26), fill=core + (255,))
        inner_i = 38
    else:
        od.polygon(shape(22), fill=core + (255,))
        inner_i = 34
    ImageDraw.Draw(m).polygon(shape(inner_i), fill=255)
    o.paste(logo_im.resize((S, S), Image.LANCZOS), (0, 0), m)
    return o.resize((D, D), Image.LANCZOS)


def stamp_img(im, img, cx, cy, sc=1.0, sx=1.0, rot=0.0, col=None, r=36, k=1.0):
    w = int(img.width * sc * sx)
    h = int(img.height * sc)
    if w < 4 or h < 4:
        return
    f = img.resize((w, h), Image.BILINEAR)
    if abs(rot) > 0.2:
        f = f.rotate(rot, Image.BICUBIC, expand=True)
    l = new()
    l.paste(f, (int(cx - f.width / 2), int(cy - f.height / 2)), f)
    put(im, l, col=col, r=r, k=k)


def draw_grad_letters(text, cx, cy, max_size, max_w, top_col, bot_col, shadow_col,
                      outline_col=(10, 6, 18), fn=None, font_path=ANTON, depth=9,
                      stroke_w=4, letter_spacing=0):
    if not text:
        return new()
    f = fit_font(text, max_size, max_w, font_path)
    widths = [f.getlength(ch) for ch in text]
    total_w = sum(widths) + letter_spacing * max(0, len(text) - 1)
    x = cx - total_w / 2.0
    layer = new()
    n = max(1, len(text) - 1)

    for i, ch in enumerate(text):
        w = widths[i]
        a, dx, dy, s = fn(i, i / n) if fn else (1.0, 0.0, 0.0, 1.0)
        if a > 0.01 and ch != " " and s > 0.05:
            gw = int(w + 76)
            gh = int(f.size * 1.75)
            g = Image.new("RGBA", (gw, gh), (0, 0, 0, 0))
            d = ImageDraw.Draw(g)
            gx, gy = gw / 2.0, gh / 2.0
            for off in (depth, int(depth * 0.65), int(depth * 0.35)):
                if off > 0:
                    d.text((gx + off * 0.42, gy + off), ch, font=f, anchor="mm",
                           fill=shadow_col + (255,), stroke_width=stroke_w + 2,
                           stroke_fill=shadow_col + (255,))
            # Outline base
            d.text((gx, gy), ch, font=f, anchor="mm",
                   fill=outline_col + (255,), stroke_width=stroke_w + 1,
                   stroke_fill=outline_col + (255,))
            # Vertical gradient face
            mask = Image.new("L", (gw, gh), 0)
            ImageDraw.Draw(mask).text((gx, gy), ch, font=f, anchor="mm", fill=255)
            grad_y = np.linspace(0, 1, gh)
            rgb = np.stack(
                [np.interp(grad_y, [0.0, 0.52, 1.0],
                           [top_col[c], (top_col[c] + bot_col[c]) * 0.58 + 20, bot_col[c]])
                 for c in range(3)],
                axis=1,
            ).clip(0, 255).astype(np.uint8)
            face = Image.fromarray(np.repeat(rgb[:, None, :], gw, axis=1), "RGB").convert("RGBA")
            face.putalpha(mask)
            g.alpha_composite(face)

            if abs(s - 1.0) > 0.01:
                nw = max(1, int(g.width * s))
                nh = max(1, int(g.height * s))
                g = g.resize((nw, nh), Image.BILINEAR)
            if a < 0.99:
                g = fade(g, a)
            layer.paste(g, (int(x + w / 2.0 + dx - g.width / 2.0), int(cy + dy - g.height / 2.0)), g)
        x += w + letter_spacing
    return layer


def draw_chip(im, text, cx, y, u, type_p=1.0, fill=(14, 10, 26), rim=(255, 255, 255),
              text_col=(255, 255, 255), max_w=820, font_size=46, glow_k=0.75):
    if u <= 0.01 or not text:
        return
    f = fit_font(text, font_size, max_w, POP, min_size=24)
    tw = f.getlength(text)
    hw = (tw / 2.0 + 44) * back(cl(u))
    if hw < 24:
        return
    l = new()
    d = ImageDraw.Draw(l)
    d.rounded_rectangle((cx - hw, y - 32, cx + hw, y + 32), 32,
                        fill=fill + (245,), outline=rim + (255,), width=5)
    shown = max(1, int(round(len(text) * cl(type_p * 1.35))))
    d.text((cx, y + 1), text[:shown], font=f, anchor="mm", fill=text_col + (255,))
    put(im, l, col=rim, r=18, k=glow_k)


def draw_tick(im, cx, cy, r, u, ring_p=1.0, col=(34, 225, 130), bg=(4, 42, 26)):
    if r < 6:
        return
    l = new()
    d = ImageDraw.Draw(l)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=bg + (int(255 * cl(ring_p * 1.5)),))
    d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * cl(ring_p),
          fill=col + (255,), width=max(4, int(r * 0.14)))
    pts = [(cx - r * 0.46, cy + r * 0.02), (cx - r * 0.12, cy + r * 0.36), (cx + r * 0.50, cy - r * 0.30)]

    def seg(a, b, k):
        if k <= 0:
            return
        e = (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
        w = max(4, int(r * 0.19))
        d.line([a, e], fill=(255, 255, 255, 255), width=w)
        for p in (a, e):
            d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=(255, 255, 255, 255))

    seg(pts[0], pts[1], cl(u * 2.4))
    seg(pts[1], pts[2], cl((u - 0.38) * 1.65))
    put(im, l, col=col, r=28, k=1.05)


def burst_particles(im, t, t0, x, y, seed, cols, n=28, dur=0.72, gravity=210, confetti=False):
    v = (t - t0) / dur
    if not (0.0 < v < 1.0):
        return
    R = random.Random(seed)
    l = new()
    d = ImageDraw.Draw(l)
    for i in range(n):
        a = R.uniform(0, math.tau)
        dist = R.uniform(90, 440) * eo(v)
        px = x + math.cos(a) * dist
        py = y + math.sin(a) * dist * 0.55 + gravity * v * v
        s = R.uniform(7, 15) * (1.0 - v * 0.85)
        c = cols[i % len(cols)] + (int(255 * math.sin(math.pi * v)),)
        if confetti:
            ang = a + v * 11.0 + i
            dx, dy = math.cos(ang) * s * 2.4, math.sin(ang) * s * 2.4
            d.line((px - dx * 0.5, py - dy * 0.5, px + dx * 0.5, py + dy * 0.5),
                   fill=c, width=max(3, int(s * 0.85)))
        else:
            d.ellipse((px - s, py - s, px + s, py + s), fill=c)
    put(im, l, col=cols[0], r=16, k=1.2)


def draw_star(d, cx, cy, s, col):
    d.polygon([
        (cx, cy - s), (cx + s * 0.28, cy - s * 0.28),
        (cx + s, cy), (cx + s * 0.28, cy + s * 0.28),
        (cx, cy + s), (cx - s * 0.28, cy + s * 0.28),
        (cx - s, cy), (cx - s * 0.28, cy - s * 0.28),
    ], fill=col)


# Load config & prepare shared assets
CFG = {}
LOGO_RAW = None


def init_context(cfg):
    global CFG, LOGO_RAW
    CFG = cfg
    logo_path = os.path.join(HERE, cfg.get("logo_file", "assets/logo.jpg"))
    im = Image.open(logo_path).convert("RGBA")
    crop = cfg.get("logo_crop")
    if crop and len(crop) == 4:
        im = im.crop(tuple(crop))
    LOGO_RAW = im


# ==============================================================================
# 1. BGMI TACTICAL RADAR (512x148) — Crimson Red + Molten Amber / Carbon Steel
# ==============================================================================
_CACHE = {}


def _get_cache(key, builder):
    if key not in _CACHE:
        _CACHE[key] = builder()
    return _CACHE[key]


def bgmi_airdrop(t):
    title = str(CFG.get("title", "ZEROX BGMI STORE")).upper()
    line2 = str(CFG.get("line2", "BGMI ACCOUNTS  •  @ONExZEROXX")).upper()

    RED = (255, 54, 48)
    AMBER = (255, 176, 36)
    DARK = (24, 10, 12)
    BAR_PTS = [(210, 82), (1465, 82), (1516, 134), (1516, 310), (1465, 362), (210, 362)]

    def make_bg():
        body = make_vgrad([(0, (46, 10, 14)), (0.28, (96, 20, 18)), (0.55, (28, 8, 12)), (1, (68, 16, 14))])
        # Subtle carbon diagonal stripes
        d = ImageDraw.Draw(body)
        for sx in range(-200, W + 200, 64):
            d.polygon([(sx, 0), (sx + 22, 0), (sx - 120, H), (sx - 142, H)], fill=(255, 255, 255, 12))
        return poly_bar(BAR_PTS, body, AMBER, inner_rim=(255, 90, 60, 180), rim_w=10)

    bar_base = _get_cache("bgmi_airdrop_bar", make_bg)
    badge = _get_cache("bgmi_airdrop_badge", lambda: make_badge(LOGO_RAW, "oct", 378, rim=AMBER, core=DARK, ring2=RED))

    im = new()

    # Expanding tactical shutter from center outward
    u_bar = eo(pr(t, 0.14, 0.42))
    if u_bar > 0.01:
        b = bar_base.copy()
        # Hazard chevron stripes sliding along right edge
        hz = new()
        hd = ImageDraw.Draw(hz)
        shift = (t * 210) % 72
        for k in range(-2, 5):
            xx = 1350 + k * 72 + shift
            hd.polygon([(xx, 92), (xx + 30, 92), (xx - 45, 352), (xx - 75, 352)],
                       fill=RED + (int(85 * cl(1 - abs(xx - 1410) / 170)),))
        b.alpha_composite(hz)
        # Clip hazard cleanly to bar alpha
        b.putalpha(bar_base.getchannel("A"))
        mid = 860
        half = 680 * u_bar
        put(im, clip_rect(b, (mid - half, 0, mid + half, H)), col=RED, r=28, k=0.78)

    # Corner tactical lock-on brackets on the bar
    if t > 0.45:
        bp = eo(pr(t, 0.45, 0.3))
        off = int(50 * (1 - bp))
        bl = new()
        bd = ImageDraw.Draw(bl)
        for (bx, by, sx, sy) in ((1440 + off, 108 - off, -1, 1), (1440 + off, 336 + off, -1, -1)):
            bd.line([(bx + sx * 42, by), (bx, by), (bx, by + sy * 42)], fill=AMBER + (int(255 * bp),), width=8)
        put(im, bl, col=AMBER, r=14, k=1.0)

    # Main title drops with recoil bounce
    if t > 0.48:
        def fn_t(i, q):
            v = pr(t, 0.48 + i * 0.032, 0.25)
            recoil = math.sin(max(0, t - (0.73 + i * 0.032)) * 28) * math.exp(-8 * max(0, t - (0.73 + i * 0.032))) * 14
            return (cl(v * 3.5), 0, -(1 - back(v)) * 120 + (recoil if v >= 1 else 0), 1.0 + (1 - v) * 0.32)

        txt = draw_grad_letters(title, TX - 26, 182, 168, 860,
                                top_col=(255, 250, 220), bot_col=(255, 118, 36),
                                shadow_col=(58, 8, 8), outline_col=(20, 4, 6),
                                fn=fn_t, depth=10)
        put(im, txt, col=RED, r=18, k=0.45)

    draw_chip(im, line2, TX - 26, 312, pr(t, 1.05, 0.32), pr(t, 1.12, 0.52),
              fill=(28, 8, 10), rim=RED, text_col=(255, 244, 210), max_w=790, font_size=44)

    # Floating rising embers
    R = random.Random(101)
    emb = new()
    ed = ImageDraw.Draw(emb)
    for i in range(18):
        ph = R.random()
        v = (t * (0.45 + R.random() * 0.55) + ph) % 1.0
        ex = 380 + R.random() * 1080 + math.sin(v * 9 + i) * 18
        ey = 405 - v * 370
        sz = (4 + R.random() * 7) * math.sin(math.pi * v)
        if sz > 1.0:
            ed.ellipse((ex - sz, ey - sz, ex + sz, ey + sz),
                       fill=(AMBER if i % 2 == 0 else RED) + (int(220 * math.sin(math.pi * v)),))
    put(im, emb, col=AMBER, r=12, k=0.9)

    # Rotating radar sweep + crosshair reticle over logo
    sc_l = back(pr(t, 0.0, 0.36))
    stamp_img(im, badge, LX, CY, sc=sc_l * (1 + 0.02 * math.sin(t * 10)), col=RED, r=38, k=0.95)
    rad = new()
    rd = ImageDraw.Draw(rad)
    ang = (t * 420) % 360
    rd.pieslice((LX - 196, CY - 196, LX + 196, CY + 196), ang, ang + 48, fill=AMBER + (70,))
    rd.arc((LX - 208, CY - 208, LX + 208, CY + 208), ang, ang + 95, fill=AMBER + (240,), width=11)
    rd.arc((LX - 208, CY - 208, LX + 208, CY + 208), ang + 180, ang + 250, fill=RED + (235,), width=9)
    # Crosshair lock flashes in first 1.2s
    lock_a = cl(1.0 - pr(t, 0.85, 0.45)) * cl(pr(t, 0.08, 0.15))
    if lock_a > 0.02:
        rr = 225 - 26 * eo(pr(t, 0.08, 0.45))
        c = AMBER + (int(255 * lock_a),)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            rd.line((LX + dx * (rr - 24), CY + dy * (rr - 24), LX + dx * (rr + 16), CY + dy * (rr + 16)), fill=c, width=8)
    put(im, rad, col=AMBER, r=16, k=1.2)

    burst_particles(im, t, 0.42, LX, CY, 31, (AMBER, RED, (255, 255, 255)), n=26, dur=0.58)
    if 0.36 < t < 0.62:
        sh = 18 * (1 - pr(t, 0.36, 0.26))
        rr = random.Random(int(t * 40))
        im = move(im, rr.uniform(-sh, sh), rr.uniform(-sh, sh))
    shine_sweep(im, t, 2.05, dur=0.5, col=(255, 235, 190))
    return im


# ==============================================================================
# 2. BGMI CYBER DROP (512x148) — Electric Ice Blue + Acid Lime / Gunmetal
# ==============================================================================
def bgmi_plasma(t):
    title = str(CFG.get("title", "ZEROX BGMI STORE")).upper()
    line2 = str(CFG.get("line2", "TRUSTED  •  @ONExZEROXX")).upper()

    ICE = (0, 224, 255)
    LIME = (148, 255, 58)
    SLATE = (10, 22, 34)
    SLANT_PTS = [(240, 80), (1516, 80), (1446, 364), (170, 364)]

    def make_bg():
        body = make_hgrad([(0, (8, 26, 44)), (0.48, (14, 48, 66)), (0.85, (10, 30, 42)), (1, (22, 62, 48))])
        # Subtle cyber hex/grid lines
        d = ImageDraw.Draw(body)
        for gx in range(180, W, 70):
            d.line((gx, 0, gx - 50, H), fill=(0, 224, 255, 22), width=2)
        for gy in range(90, H, 65):
            d.line((0, gy, W, gy), fill=(148, 255, 58, 18), width=2)
        return poly_bar(SLANT_PTS, body, ICE, inner_rim=(148, 255, 58, 185), rim_w=10)

    bar_base = _get_cache("bgmi_plasma_bar", make_bg)
    badge = _get_cache("bgmi_plasma_badge", lambda: make_badge(LOGO_RAW, "hex", 380, rim=LIME, core=SLATE, ring2=ICE))

    im = new()

    # Crate-drop slam motion on left logo
    drop_t = pr(t, 0.0, 0.34)
    logo_y = CY - (1 - eo(drop_t)) * 310
    bounce = math.sin(max(0, t - 0.34) * 26) * math.exp(-9 * max(0, t - 0.34)) * 24

    # Ground shockwave ring when crate lands
    sw_v = pr(t, 0.32, 0.45)
    if 0.0 < sw_v < 1.0:
        sw = new()
        sd = ImageDraw.Draw(sw)
        rx = 90 + 260 * eo(sw_v)
        ry = 24 + 52 * eo(sw_v)
        sd.ellipse((LX - rx, 378 - ry, LX + rx, 378 + ry),
                   outline=LIME + (int(240 * (1 - sw_v)),), width=10)
        put(im, sw, col=LIME, r=20, k=1.2)

    # Energy beam shoots right to unfold the bar
    u_bar = eo(pr(t, 0.28, 0.42))
    if u_bar > 0.01:
        b = bar_base.copy()
        # Animated equalizer / ammo ticks on right side
        eq = new()
        ed = ImageDraw.Draw(eq)
        for k in range(6):
            bx = 1388 + k * 14
            bh = 26 + 48 * abs(math.sin(t * 7.5 + k * 0.9))
            ed.rounded_rectangle((bx, CY - bh, bx + 8, CY + bh), 4,
                                 fill=(LIME if k % 2 == 0 else ICE) + (195,))
        b.alpha_composite(eq)
        b.putalpha(bar_base.getchannel("A"))
        end_x = int(200 + 1340 * u_bar)
        put(im, clip_rect(b, (150, 0, end_x, H)), col=ICE, r=28, k=0.8)
        if u_bar < 0.98:
            beam = new()
            ImageDraw.Draw(beam).line((end_x, 76, end_x - 36, 368), fill=(255, 255, 255, 240), width=14)
            put(im, beam, col=LIME, r=22, k=2.2)

    # Title enters with kill-feed chromatic glitch snap
    if t > 0.56:
        def fn_p(i, q):
            v = pr(t, 0.56 + i * 0.028, 0.22)
            return (cl(v * 4), (1 - eo(v)) * 110, 0, 1.0)

        glitch_amt = int(math.sin(t * 70) * 16) if (0.56 < t < 0.96 or 2.22 < t < 2.34) else 0
        if glitch_amt != 0:
            g1 = draw_grad_letters(title, TX - 52 - glitch_amt, 182, 166, 820,
                                   ICE, ICE, SLATE, outline_col=ICE, fn=fn_p, depth=0, stroke_w=2)
            g2 = draw_grad_letters(title, TX - 52 + glitch_amt, 182, 166, 820,
                                   LIME, LIME, SLATE, outline_col=LIME, fn=fn_p, depth=0, stroke_w=2)
            im.alpha_composite(fade(g1, 0.55))
            im.alpha_composite(fade(g2, 0.55))

        txt = draw_grad_letters(title, TX - 52, 182, 166, 820,
                                top_col=(245, 255, 255), bot_col=ICE,
                                shadow_col=(6, 30, 44), outline_col=(4, 14, 22),
                                fn=fn_p, depth=9)
        put(im, txt, col=ICE, r=16, k=0.4)

    draw_chip(im, line2, TX - 52, 312, pr(t, 1.02, 0.32), pr(t, 1.08, 0.5),
              fill=(8, 24, 34), rim=LIME, text_col=(236, 255, 224), max_w=760, font_size=44)

    # Logo hex drop + pulsing edge glow
    stamp_img(im, badge, LX, logo_y - abs(bounce) * 0.5, sc=1.0, col=ICE, r=36, k=0.95)
    hex_ring = new()
    hd = ImageDraw.Draw(hex_ring)
    r_hx = 204
    pts_hx = [(LX + r_hx * math.cos(math.pi / 3 * k + t * 1.4),
               logo_y - abs(bounce) * 0.5 + r_hx * math.sin(math.pi / 3 * k + t * 1.4))
              for k in range(6)]
    hd.line(pts_hx + [pts_hx[0]], fill=LIME + (int(200 * cl(pr(t, 0.3, 0.3))),), width=7)
    put(im, hex_ring, col=LIME, r=14, k=1.0)

    burst_particles(im, t, 0.34, LX, 330, 42, (LIME, ICE, (255, 255, 255)), n=24, dur=0.55)
    shine_sweep(im, t, 1.92, dur=0.5, col=(210, 255, 240))
    return im


# ==============================================================================
# 3. PAYMENT LASER VAULT (512x148) — Sapphire Blue + Platinum + Mint Verified
# ==============================================================================
def pay_vault(t):
    title = str(CFG.get("pay_title", "PAYMENT RECEIVED")).upper()
    line2 = str(CFG.get("pay_line2", "THANK YOU  •  ZEROX")).upper()

    BLUE = (56, 152, 255)
    MINT = (36, 242, 168)
    PLAT = (226, 240, 255)
    verified = t > 1.15
    BOX = (195, 82, 1502, 362)

    def make_bg_blue():
        body = make_vgrad([(0, (12, 34, 78)), (0.3, (22, 66, 134)), (0.65, (8, 22, 52)), (1, (16, 48, 98))])
        return rounded_bar(BOX, 42, body, BLUE, inner_rim=(190, 225, 255, 190), rim_w=10)

    def make_bg_mint():
        body = make_vgrad([(0, (8, 62, 58)), (0.32, (16, 114, 92)), (0.68, (5, 36, 36)), (1, (10, 74, 62))])
        return rounded_bar(BOX, 42, body, MINT, inner_rim=(210, 255, 236, 195), rim_w=10)

    bar_blue = _get_cache("pay_vault_blue", make_bg_blue)
    bar_mint = _get_cache("pay_vault_mint", make_bg_mint)
    badge_blue = _get_cache("pay_vault_bb", lambda: make_badge(LOGO_RAW, "round", 378, rim=BLUE, core=(8, 20, 44)))
    badge_mint = _get_cache("pay_vault_bm", lambda: make_badge(LOGO_RAW, "round", 378, rim=MINT, core=(6, 34, 28)))

    im = new()

    u_open = back(pr(t, 0.08, 0.4))
    bar_img = bar_mint if verified else bar_blue
    accent = MINT if verified else BLUE

    if u_open > 0.02:
        b = bar_img.copy()
        # Traveling neon border spark tracing top & bottom edges cleanly
        sp = new()
        sd = ImageDraw.Draw(sp)
        per = (t * 0.65) % 1.0
        if per < 0.5:
            sx = BOX[0] + 46 + (BOX[2] - BOX[0] - 92) * (per * 2.0)
            sy = BOX[1] + 5
        else:
            sx = BOX[2] - 46 - (BOX[2] - BOX[0] - 92) * ((per - 0.5) * 2.0)
            sy = BOX[3] - 5
        sd.rounded_rectangle((sx - 36, sy - 6, sx + 36, sy + 6), 6, fill=(255, 255, 255, 235))
        b.alpha_composite(sp)
        put(im, scale_layer(b, 0.25 + 0.75 * u_open, 850, CY), col=accent, r=30, k=0.82)

    # Split-shutter kinetic reveal for PAYMENT RECEIVED
    if t > 0.44:
        pv = eo(pr(t, 0.44, 0.34))
        txt_full = draw_grad_letters(
            title, TX - 10, 182, 162, 860,
            top_col=(255, 255, 255), bot_col=(MINT if verified else PLAT),
            shadow_col=(6, 36, 36) if verified else (8, 24, 62),
            outline_col=(4, 18, 22), depth=9,
        )
        top_half = clip_rect(move(txt_full, -(1 - pv) * 240, 0), (360, 0, W, 182))
        bot_half = clip_rect(move(txt_full, (1 - pv) * 240, 0), (360, 182, W, H))
        put(im, fade(top_half, pv), col=accent, r=16, k=0.45)
        put(im, fade(bot_half, pv), col=accent, r=16, k=0.45)

    draw_chip(im, line2, TX - 10, 312, pr(t, 0.98, 0.34), pr(t, 1.04, 0.5),
              fill=(5, 28, 32) if verified else (10, 20, 48),
              rim=MINT if verified else PLAT, text_col=(255, 255, 255), max_w=790, font_size=44)

    # Logo with vertical laser scan transforming blue -> mint verified
    sc_l = back(pr(t, 0.0, 0.36))
    stamp_img(im, badge_mint if verified else badge_blue, LX, CY, sc=sc_l, col=accent, r=36, k=0.95)
    if 0.35 < t < 1.15:
        lv = pr(t, 0.35, 0.8)
        ly = 42 + 360 * (0.5 - 0.5 * math.cos(lv * math.tau))
        las = new()
        ld = ImageDraw.Draw(las)
        ld.rounded_rectangle((LX - 196, ly - 9, LX + 196, ly + 9), 8, fill=(220, 255, 245, 240))
        put(im, las, col=MINT, r=22, k=2.0)

    # Sonar ring + checkmark badge on verification lock
    son = pr(t, 1.15, 0.55)
    if 0.0 < son < 1.0:
        sr = new()
        rr = 140 + 230 * eo(son)
        ImageDraw.Draw(sr).ellipse((LX - rr, CY - rr, LX + rr, CY + rr),
                                   outline=MINT + (int(240 * (1 - son)),), width=11)
        put(im, sr, col=MINT, r=20, k=1.2)
    if t > 1.16:
        draw_tick(im, LX + 132, CY + 112, 68 * back(pr(t, 1.16, 0.3)), pr(t, 1.24, 0.38), col=MINT)

    # Subtle diamond twinkles
    R = random.Random(55)
    tw = new()
    td = ImageDraw.Draw(tw)
    for i in range(8):
        tx_ = 450 + R.random() * 1010
        ty_ = 105 + R.random() * 235
        k = max(0.0, math.sin(t * 5.2 + i * 1.3)) ** 4
        if k > 0.15:
            draw_star(td, tx_, ty_, 16 * k, (255, 255, 255, int(240 * k)))
    put(im, tw, col=MINT if verified else BLUE, r=12, k=1.0)

    shine_sweep(im, t, 2.02, dur=0.52, col=(220, 255, 245))
    return im


# ==============================================================================
# 4. PAYMENT GOLD RIBBON (512x148) — Royal Gold + Obsidian + Emerald Confetti
# ==============================================================================
def pay_confetti(t):
    title = str(CFG.get("pay_title", "PAYMENT RECEIVED")).upper()
    line2 = str(CFG.get("pay_line2", "THANK YOU  •  ZEROX")).upper()

    GOLD = (255, 206, 62)
    GOLD_LT = (255, 244, 188)
    EMERALD = (32, 214, 126)
    RIB_PTS = [(210, 80), (1512, 80), (1446, 222), (1512, 364), (210, 364)]

    def make_bg():
        body = make_vgrad([(0, (44, 30, 8)), (0.28, (96, 66, 14)), (0.58, (22, 16, 6)), (1, (68, 44, 10))])
        return poly_bar(RIB_PTS, body, GOLD, inner_rim=(255, 248, 205, 190), rim_w=11)

    bar_base = _get_cache("pay_conf_bar", make_bg)
    badge = _get_cache("pay_conf_badge", lambda: make_badge(LOGO_RAW, "round", 380, rim=GOLD, core=(24, 16, 4), ring2=EMERALD))

    im = new()

    # Ribbon unfurls smoothly from left coin medallion to right
    u_rib = eo(pr(t, 0.14, 0.48))
    if u_rib > 0.01:
        end_x = int(200 + 1340 * u_rib)
        put(im, clip_rect(bar_base, (180, 0, end_x, H)), col=GOLD, r=30, k=0.82)

    # Wavy golden confetti celebration behind/around
    burst_particles(im, t, 0.62, TX - 60, CY, 73, (GOLD, EMERALD, (255, 255, 255), (255, 168, 48)),
                    n=46, dur=1.05, gravity=150, confetti=True)
    burst_particles(im, t, 1.48, LX + 40, CY, 88, (GOLD_LT, EMERALD, GOLD),
                    n=36, dur=1.05, gravity=125, confetti=True)

    # Staggered wave-bounce flip for PAYMENT RECEIVED
    if t > 0.44:
        def fn_g(i, q):
            v = pr(t, 0.44 + i * 0.025, 0.30)
            wave = math.sin(t * 7.5 - i * 0.55) * 6.0 if t > 1.35 else 0.0
            return (cl(v * 3.8), 0, (1 - back(v)) * 95 + wave, 1.0)

        txt = draw_grad_letters(title, TX - 42, 182, 160, 825,
                                top_col=GOLD_LT, bot_col=(240, 158, 22),
                                shadow_col=(48, 26, 4), outline_col=(18, 10, 2),
                                fn=fn_g, depth=10)
        put(im, txt, col=GOLD, r=18, k=0.52)

    draw_chip(im, line2, TX - 42, 312, pr(t, 1.08, 0.34), pr(t, 1.14, 0.52),
              fill=(18, 14, 4), rim=EMERALD, text_col=GOLD_LT, max_w=760, font_size=44)

    # Spinning embossed coin logo settling + emerald tick
    sc_l = back(pr(t, 0.0, 0.4))
    spin = math.cos(math.tau * eo(pr(t, 0.12, 0.52)))
    stamp_img(im, badge, LX, CY, sc=sc_l, sx=max(0.14, abs(spin)), col=GOLD, r=38, k=1.0)
    # Orbiting gold shimmer arc
    arc_l = new()
    ad = ImageDraw.Draw(arc_l)
    for k in range(2):
        ad.arc((LX - 205, CY - 205, LX + 205, CY + 205),
               t * 320 + k * 180, t * 320 + k * 180 + 78, fill=GOLD_LT + (235,), width=10)
    put(im, arc_l, col=GOLD, r=16, k=1.1)

    if t > 1.25:
        draw_tick(im, LX + 132, CY + 112, 68 * back(pr(t, 1.25, 0.3)), pr(t, 1.33, 0.38), col=EMERALD)

    shine_sweep(im, t, 2.08, dur=0.5, col=GOLD_LT)
    return im


# ==============================================================================
# 5. PROFILE AURORA PRISM (512x148) — ONLY LOGO + NAME (NO DM / NO TAGLINE!)
# ==============================================================================
def prof_aurora(t):
    title = str(CFG.get("title", "ZEROX GFX")).upper()

    TEAL = (20, 240, 222)
    VIOLET = (162, 92, 255)
    PINK = (255, 72, 186)
    BOX = (205, 78, 1502, 366)

    def make_aurora_strip():
        # Double-wide smooth iridescent gradient so we can slide it seamlessly
        stops = [
            (0.0, (12, 58, 86)),
            (0.22, (62, 24, 118)),
            (0.45, (118, 22, 86)),
            (0.68, (18, 76, 102)),
            (0.88, (72, 26, 128)),
            (1.0, (12, 58, 86)),
        ]
        return make_hgrad(stops, w=W * 2, h=H)

    strip = _get_cache("aurora_strip", make_aurora_strip)
    mask = _get_cache("aurora_mask", lambda: _round_mask(BOX, 144))
    badge = _get_cache("prof_aurora_badge", lambda: make_badge(LOGO_RAW, "round", 386, rim=TEAL, core=(14, 10, 32), ring2=PINK))

    im = new()

    u_open = back(pr(t, 0.08, 0.44))
    if u_open > 0.02:
        ox = int((t * 360) % W)
        cropped = strip.crop((ox, 0, ox + W, H))
        bar_l = new()
        bar_l.paste(cropped, (0, 0), mask)
        d = ImageDraw.Draw(bar_l)
        # Glass top highlight inside capsule
        hl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(hl).rounded_rectangle((260, 94, 1440, 178), 42, fill=(255, 255, 255, 36))
        bar_l.alpha_composite(hl)
        bar_l.putalpha(mask)
        # Animated dual-tone rim
        rim_col = (
            int(TEAL[0] + (PINK[0] - TEAL[0]) * (0.5 + 0.5 * math.sin(t * 2.8))),
            int(TEAL[1] + (PINK[1] - TEAL[1]) * (0.5 + 0.5 * math.sin(t * 2.8))),
            int(TEAL[2] + (PINK[2] - TEAL[2]) * (0.5 + 0.5 * math.sin(t * 2.8))),
        )
        d.rounded_rectangle(BOX, radius=144, outline=rim_col + (255,), width=11)
        d.rounded_rectangle((BOX[0] + 6, BOX[1] + 6, BOX[2] - 6, BOX[3] - 6), radius=138,
                            outline=(255, 255, 255, 195), width=2)
        put(im, scale_layer(bar_l, 0.2 + 0.8 * u_open, LX, CY), col=VIOLET, r=32, k=0.9)

    # Soft floating aurora bokeh lights inside the bar
    R = random.Random(123)
    bk = new()
    bd = ImageDraw.Draw(bk)
    for i in range(14):
        ph = R.random()
        bx = 420 + (R.random() * 1000 + math.sin(t * 1.8 + i) * 35)
        by = 120 + (R.random() * 200 + math.cos(t * 2.1 + ph * 6) * 20)
        br = 8 + R.random() * 16
        c = (TEAL if i % 3 == 0 else (PINK if i % 3 == 1 else (255, 255, 255)))
        bd.ellipse((bx - br, by - br, bx + br, by + br), fill=c + (int(70 + 50 * math.sin(t * 3 + i)),))
    im.alpha_composite(bk)

    # HUGE bold centered Name — ONLY Name + Logo!
    if t > 0.36:
        def fn_a(i, q):
            v = pr(t, 0.36 + i * 0.045, 0.34)
            float_y = math.sin(t * 4.5 - i * 0.55) * 6.5 if t > 1.05 else 0.0
            return (cl(v * 3.5), 0, (1 - back(v)) * 120 + float_y, 0.65 + 0.35 * back(v))

        txt = draw_grad_letters(title, 932, CY - 2, 224, 930,
                                top_col=(255, 255, 255), bot_col=(188, 245, 255),
                                shadow_col=(44, 10, 74), outline_col=(18, 6, 36),
                                fn=fn_a, depth=12, letter_spacing=3)
        put(im, txt, col=PINK, r=20, k=0.45)

    # Dual counter-rotating comet orbit rings around logo
    orb = new()
    od = ImageDraw.Draw(orb)
    a1 = t * 380
    a2 = -t * 310
    od.arc((LX - 208, CY - 208, LX + 208, CY + 208), a1, a1 + 115, fill=TEAL + (245,), width=11)
    od.arc((LX - 196, CY - 196, LX + 196, CY + 196), a2, a2 + 95, fill=PINK + (240,), width=9)
    for (r_, deg, col) in ((208, a1 + 115, (255, 255, 255)), (196, a2 + 95, (255, 230, 250))):
        rad = math.radians(deg)
        cx_ = LX + math.cos(rad) * r_
        cy_ = CY + math.sin(rad) * r_
        od.ellipse((cx_ - 13, cy_ - 13, cx_ + 13, cy_ + 13), fill=col + (255,))
    put(im, orb, col=TEAL, r=18, k=1.2)

    stamp_img(im, badge, LX, CY, sc=back(pr(t, 0.0, 0.38)) * (1 + 0.02 * math.sin(t * 7)), col=VIOLET, r=36, k=0.9)
    burst_particles(im, t, 0.38, LX, CY, 144, (TEAL, PINK, (255, 255, 255)), n=26, dur=0.65)
    shine_sweep(im, t, 1.85, dur=0.55, col=(230, 250, 255))
    return im


def _round_mask(box, radius):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).rounded_rectangle(box, radius=radius, fill=255)
    return m


# ==============================================================================
# 6. PROFILE GLITCH CHROME (512x148) — ONLY LOGO + NAME (NO DM / NO TAGLINE!)
# ==============================================================================
def prof_chrome(t):
    title = str(CFG.get("title", "ZEROX GFX")).upper()

    CYAN = (0, 244, 255)
    ROSE = (255, 48, 128)
    SILVER = (232, 238, 248)
    PTS = [(242, 82), (1492, 82), (1438, 362), (188, 362)]

    def make_bg():
        body = make_vgrad([(0, (24, 26, 36)), (0.36, (52, 58, 74)), (0.5, (14, 15, 22)), (0.8, (28, 30, 42)), (1, (62, 68, 86))])
        # Thin sleek metallic sheen band
        d = ImageDraw.Draw(body)
        d.line((0, 212, W, 212), fill=(255, 255, 255, 38), width=3)
        return poly_bar(PTS, body, SILVER, inner_rim=(255, 255, 255, 190), rim_w=9)

    bar_base = _get_cache("prof_chrome_bar", make_bg)
    badge = _get_cache("prof_chrome_badge", lambda: make_badge(LOGO_RAW, "oct", 384, rim=SILVER, core=(14, 14, 22), ring2=CYAN))

    im = new()

    # Opposing horizontal bevel slice entrance (top half from right, bottom half from left)
    u_s = eo(pr(t, 0.1, 0.44))
    if u_s > 0.01:
        dx = (1 - u_s) * 900
        b = bar_base.copy()
        # Subtle pulsing right chevrons
        ch = new()
        cd = ImageDraw.Draw(ch)
        for k in range(3):
            xx = 1326 + k * 28 + (t * 85) % 28
            al = int(185 * cl(1 - abs(xx - 1364) / 60))
            cd.line([(xx, 134), (xx + 32, 222), (xx, 310)], fill=(CYAN if k % 2 == 0 else ROSE) + (al,), width=10)
        b.alpha_composite(ch)
        b.putalpha(bar_base.getchannel("A"))
        top_b = clip_rect(move(b, dx, 0), (0, 0, W, CY))
        bot_b = clip_rect(move(b, -dx, 0), (0, CY, W, H))
        put(im, top_b, col=CYAN, r=24, k=0.65)
        put(im, bot_b, col=ROSE, r=24, k=0.65)

    # HUGE bold chrome Name — ONLY Name + Logo!
    if t > 0.42:
        def fn_c(i, q):
            v = pr(t, 0.42 + i * 0.038, 0.28)
            return (cl(v * 3.8), (1 - eo(v)) * 180, 0, 1.0 + (1 - v) * 0.2)

        # Occasional crisp RGB ghost burst
        gb = 0
        if 0.42 < t < 0.85 or 1.62 < t < 1.78:
            gb = int(math.sin(t * 78) * 14)
        if gb != 0:
            g1 = draw_grad_letters(title, 892 - gb, CY - 2, 224, 860,
                                   CYAN, CYAN, (0, 30, 40), outline_col=CYAN, fn=fn_c, depth=0, stroke_w=2, letter_spacing=3)
            g2 = draw_grad_letters(title, 892 + gb, CY - 2, 224, 860,
                                   ROSE, ROSE, (40, 0, 20), outline_col=ROSE, fn=fn_c, depth=0, stroke_w=2, letter_spacing=3)
            im.alpha_composite(fade(g1, 0.6))
            im.alpha_composite(fade(g2, 0.6))

        txt = draw_grad_letters(title, 892, CY - 2, 224, 860,
                                top_col=(255, 255, 255), bot_col=(156, 172, 198),
                                shadow_col=(18, 22, 34), outline_col=(8, 8, 14),
                                fn=fn_c, depth=12, letter_spacing=3)
        put(im, txt, col=SILVER, r=18, k=0.4)

    # Dual-accent geometric frame ticks rotating softly around logo
    sc_l = back(pr(t, 0.0, 0.36))
    stamp_img(im, badge, LX, CY, sc=sc_l, col=CYAN, r=32, k=0.82)
    tk = new()
    td = ImageDraw.Draw(tk)
    for k in range(4):
        ang = math.radians(t * 140 + k * 90 + 45)
        r0, r1 = 198, 214
        td.line(
            (LX + math.cos(ang) * r0, CY + math.sin(ang) * r0,
             LX + math.cos(ang) * r1, CY + math.sin(ang) * r1),
            fill=(CYAN if k % 2 == 0 else ROSE) + (245,), width=11,
        )
    put(im, tk, col=ROSE, r=14, k=1.0)

    burst_particles(im, t, 0.4, LX, CY, 199, (CYAN, ROSE, (255, 255, 255)), n=22, dur=0.55)
    shine_sweep(im, t, 1.48, dur=0.48, col=(255, 255, 255), strength=150)
    shine_sweep(im, t, 2.28, dur=0.48, col=(210, 250, 255), strength=135)
    return im


RENDERERS = {
    "flat_bgmi_airdrop": bgmi_airdrop,
    "flat_bgmi_plasma": bgmi_plasma,
    "flat_pay_vault": pay_vault,
    "flat_pay_confetti": pay_confetti,
    "flat_prof_aurora": prof_aurora,
    "flat_prof_chrome": prof_chrome,
}


def render_one(args):
    template_id, cfg_path, out_path = args
    with open(cfg_path, encoding="utf-8") as f:
        cfg = json.load(f)
    init_context(cfg)
    _CACHE.clear()

    fn = RENDERERS[template_id]
    fr_dir = os.path.join(os.path.dirname(os.path.abspath(out_path)), f"_frames_{template_id}")
    os.makedirs(fr_dir, exist_ok=True)
    for f_old in os.listdir(fr_dir):
        if f_old.endswith(".png"):
            os.remove(os.path.join(fr_dir, f_old))

    for i in range(N):
        frame = fn(i / FPS)
        small = frame.convert("RGBa").resize((512, 148), Image.LANCZOS).convert("RGBA")
        small.save(os.path.join(fr_dir, f"{i:03d}.png"))

    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    for br in (620, 520, 440, 360, 300, 240, 190, 150):
        subprocess.run(
            [
                "ffmpeg", "-v", "error", "-y",
                "-framerate", str(FPS),
                "-i", os.path.join(fr_dir, "%03d.png"),
                "-c:v", "libvpx-vp9",
                "-pix_fmt", "yuva420p",
                "-auto-alt-ref", "0",
                "-b:v", f"{br}k",
                "-deadline", "good",
                "-cpu-used", "2",
                "-row-mt", "1",
                "-an", out_path,
            ],
            check=True,
        )
        if os.path.getsize(out_path) <= 255 * 1024:
            break

    # Clean up frame pngs
    for f_old in os.listdir(fr_dir):
        os.remove(os.path.join(fr_dir, f_old))
    os.rmdir(fr_dir)
    print(f"Rendered {template_id}: {os.path.getsize(out_path)} bytes", flush=True)


if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: render.py <template_id> <config.json> <out.webm>", file=sys.stderr)
        sys.exit(2)
    render_one((sys.argv[1], sys.argv[2], sys.argv[3]))
