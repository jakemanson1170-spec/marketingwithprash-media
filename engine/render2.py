import sys, os, math, random, subprocess, functools
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import render as R
from render import (W, H, FPS, ANTON, POP_B, POP_M, POP_R, LORA, LORA_I, clamp, prog, ease_out, ease_in_out,
                    back_out, text_sprite, paste, vgrad, radial, blob, ring, chip, bottle, bottle_glow, drop_sprite,
                    sparkle, particles, rays, flash, pop, envelope)

try:
    import niche as N
except ImportError:
    import niche_skincare as N
WORK = os.environ.get("WORK", "/home/claude/work")
AUD = WORK + "/audio/"
import json as _json
SC = [tuple(x) for x in _json.load(open(WORK + "/timeline.json"))["scenes"]] if os.path.exists(WORK + "/timeline.json") else [("S1", 5.0), ("S2", 4.2), ("S3", 2.0), ("S4", 2.6), ("S5", 5.5), ("S6", 3.5), ("S7", 6.2), ("S8", 10.5)]
VO = {"S1": ("p1", 0.6), "S2": ("p2", 0.2), "S3": ("a1", 0.3), "S4": ("a2", 0.2), "S5": ("a3", 0.2),
      "S6": ("a4", 0.3), "S7": ("p3", 0.6), "S8": ("p4", 0.3)}
TEXT = {k: N.LINES[k] for k in ("p1", "p2", "p3", "p4")}

_env = {}
def envl(name):
    if name not in _env:
        import soundfile as sf
        a, sr = sf.read(AUD + name + ".wav")
        hop = sr // FPS
        e = np.array([np.sqrt(np.mean(a[i:i + hop] ** 2)) for i in range(0, len(a), hop)])
        e = e / (e.max() or 1)
        _env[name] = (e, len(a) / sr)
    return _env[name]

def talk(name, t, start):
    e, d = envl(name)
    i = int((t - start) * FPS)
    return float(e[i]) if 0 <= i < len(e) else 0.0

# ---------------- character ----------------
SKIN = (222, 165, 124); SKIN_D = (196, 136, 98); SKIN_L = (236, 186, 148); HAIR = (34, 26, 30); HAIR_L = (84, 66, 74)
BEARD = (60, 42, 36); JK = (24, 118, 130); JK_D = (16, 88, 98); JK_L = (44, 146, 158); TEE = (252, 252, 250)
CS = 2
CW, CH = 800, 1200

def lerp(a, b, k): return a + (b - a) * k

POSES = {
    "rest": (93, 90),
    "wave": (-50, -100),
    "point": (-72, -52),
    "open": (55, -80),
}

def pose_blend(p1, p2, k):
    a, b = POSES[p1], POSES[p2]
    return (lerp(a[0], b[0], k), lerp(a[1], b[1], k))

def _arm(d, S, sx, sy, a1, a2, L1=175, L2=160, mirror=False):
    def E(box, **kw): d.ellipse([v * S for v in box], **kw)
    def L(pts, w, **kw): d.line([(x * S, y * S) for x, y in pts], width=int(w * S), **kw)
    ex, ey = sx + math.cos(math.radians(a1)) * L1, sy + math.sin(math.radians(a1)) * L1
    hx, hy = ex + math.cos(math.radians(a2)) * L2, ey + math.sin(math.radians(a2)) * L2
    L([(sx, sy), (ex, ey)], 88, fill=JK); E((sx - 44, sy - 44, sx + 44, sy + 44), fill=JK); E((ex - 42, ey - 42, ex + 42, ey + 42), fill=JK)
    L([(ex, ey), (hx, hy)], 80, fill=JK)
    cx, cy = ex + math.cos(math.radians(a2)) * (L2 - 22), ey + math.sin(math.radians(a2)) * (L2 - 22)
    E((cx - 40, cy - 40, cx + 40, cy + 40), fill=JK_D)
    fa = math.radians(a2)
    E((hx - 42, hy - 42, hx + 42, hy + 42), fill=SKIN)
    for k in (-22, 0, 22):
        fx = hx + math.cos(fa) * 38 + math.cos(fa + math.pi / 2) * k
        fy = hy + math.sin(fa) * 38 + math.sin(fa + math.pi / 2) * k
        E((fx - 15, fy - 15, fx + 15, fy + 15), fill=SKIN)
    side = 1.6 if not mirror else -1.6
    tx, ty = hx + math.cos(fa - side) * 44, hy + math.sin(fa - side) * 44
    E((tx - 16, ty - 16, tx + 16, ty + 16), fill=SKIN)

def draw_char(mouth=0.0, blink=0.0, arm=(72, 150), wave=0.0, brow=0.0, look=0.0, bob=0.0):
    S = CS
    img = Image.new("RGBA", (CW * S, CH * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    def E(box, **kw): d.ellipse([v * S for v in box], **kw)
    def RR(box, r, **kw): d.rounded_rectangle([v * S for v in box], radius=r * S, **kw)
    def L(pts, w, **kw): d.line([(x * S, y * S) for x, y in pts], width=int(w * S), **kw)
    def P(pts, **kw): d.polygon([(x * S, y * S) for x, y in pts], **kw)
    hx, hy = look * 5, bob
    # neck
    RR((358 + hx * .5, 620 + hy, 442 + hx * .5, 820), 34, fill=SKIN_D)
    # torso (bust, fully inside canvas)
    RR((150, 790, 650, 1180), 150, fill=JK)
    P([(338, 792), (462, 792), (500, 1180), (300, 1180)], fill=TEE)
    E((350, 768, 450, 836), fill=TEE)
    E((364, 772, 436, 812), fill=SKIN_D)
    # lapels
    P([(330, 795), (300, 800), (285, 1000), (335, 960)], fill=JK_L)
    P([(470, 795), (500, 800), (515, 1000), (465, 960)], fill=JK_L)
    # jacket shading + pocket
    RR((520, 1000, 600, 1012), 5, fill=JK_D)
    # left arm (viewer) resting
    _arm(d, S, 190, 870, 95, 88, mirror=True)
    # ears
    for exx in (240, 520):
        E((exx + hx, 448 + hy, exx + 42 + hx, 548 + hy), fill=SKIN)
        E((exx + 12 + hx, 470 + hy, exx + 30 + hx, 526 + hy), fill=SKIN_D)
    # face
    face = Image.new("L", img.size, 0); fd = ImageDraw.Draw(face)
    fd.ellipse([v * S for v in (262 + hx, 285 + hy, 538 + hx, 650 + hy)], fill=255)
    fd.ellipse([v * S for v in (296 + hx, 470 + hy, 504 + hx, 690 + hy)], fill=255)
    img.paste(Image.new("RGBA", img.size, SKIN + (255,)), (0, 0), face)
    # shading on right side + jaw stubble + blush (masked to face)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
    ld.ellipse([v * S for v in (420 + hx, 300 + hy, 640 + hx, 720 + hy)], fill=SKIN_D + (120,))
    ld.ellipse([v * S for v in (262 + hx, 470 + hy, 538 + hx, 700 + hy)], fill=BEARD + (150,))
    ld.ellipse([v * S for v in (300 + hx, 390 + hy, 500 + hx, 600 + hy)], fill=(0, 0, 0, 0))
    ld.ellipse([v * S for v in (355 + hx, 588 + hy, 445 + hx, 612 + hy)], fill=BEARD + (180,))
    ld.ellipse([v * S for v in (290 + hx, 548 + hy, 338 + hx, 574 + hy)], fill=(240, 120, 120, 70))
    ld.ellipse([v * S for v in (462 + hx, 548 + hy, 510 + hx, 574 + hy)], fill=(240, 120, 120, 70))
    a = ImageChops.multiply(lay.split()[3], face)
    lay.putalpha(a)
    img.alpha_composite(lay)
    # hair: sides (fade) + top volume + quiff
    d = ImageDraw.Draw(img)
    E((258 + hx, 330 + hy, 300 + hx, 470 + hy), fill=HAIR); E((500 + hx, 330 + hy, 542 + hx, 470 + hy), fill=HAIR)
    d.chord([(256 + hx) * S, (238 + hy) * S, (544 + hx) * S, (480 + hy) * S], 180, 360, fill=HAIR)
    E((262 + hx, 300 + hy, 330 + hx, 400 + hy), fill=HAIR)
    P([(268 + hx, 330 + hy), (290 + hx, 235 + hy), (360 + hx, 185 + hy), (460 + hx, 178 + hy), (540 + hx, 215 + hy),
       (566 + hx, 290 + hy), (540 + hx, 345 + hy), (500 + hx, 312 + hy), (420 + hx, 300 + hy), (340 + hx, 318 + hy)], fill=HAIR)
    for (p0, p1, p2) in (((320, 250), (380, 205), (460, 200)), ((350, 280), (420, 238), (510, 240)), ((470, 205), (520, 222), (548, 270))):
        L([(p0[0] + hx, p0[1] + hy), (p1[0] + hx, p1[1] + hy), (p2[0] + hx, p2[1] + hy)], 7, fill=HAIR_L, joint="curve")
    # brows
    by = 440 + hy - brow * 12
    L([(298 + hx, by + 8), (330 + hx, by - 6), (378 + hx, by + 2)], 15, fill=HAIR, joint="curve")
    L([(422 + hx, by + 2), (470 + hx, by - 6), (502 + hx, by + 8)], 15, fill=HAIR, joint="curve")
    # eyes
    for ex in (340, 460):
        eh = max(2.5, 22 * (1 - blink))
        E((ex - 25 + hx, 500 - eh + hy, ex + 25 + hx, 500 + eh + hy), fill=(255, 255, 255))
        if blink < 0.6:
            ix = ex + hx + look * 7
            r = min(15, eh)
            E((ix - 15, 500 - r + hy, ix + 15, 500 + r + hy), fill=(104, 64, 40))
            E((ix - 8, 500 - min(8, eh) + hy, ix + 8, 500 + min(8, eh) + hy), fill=(20, 14, 12))
            E((ix + 2, 490 + hy, ix + 9, 497 + hy), fill=(255, 255, 255))
        else:
            L([(ex - 22 + hx, 500 + hy), (ex + 22 + hx, 500 + hy)], 6, fill=(60, 40, 30))
    # nose
    E((386 + hx, 540 + hy, 418 + hx, 572 + hy), fill=SKIN_D)
    E((392 + hx, 540 + hy, 412 + hx, 562 + hy), fill=SKIN_L)
    # glasses
    for gx in (288, 412):
        RR((gx + hx, 462 + hy, gx + 100 + hx, 536 + hy), 28, outline=(28, 26, 32), width=9 * S)
        L([(gx + 18 + hx, 522 + hy), (gx + 36 + hx, 480 + hy)], 5, fill=(255, 255, 255, 140))
    L([(388 + hx, 486 + hy), (412 + hx, 486 + hy)], 8, fill=(28, 26, 32))
    L([(288 + hx, 482 + hy), (256 + hx, 476 + hy)], 8, fill=(28, 26, 32)); L([(512 + hx, 482 + hy), (544 + hx, 476 + hy)], 8, fill=(28, 26, 32))
    # mouth: friendly smile, opens with voice
    mo = clamp(mouth)
    mw = 50 + mo * 6
    mh = 18 + mo * 44
    top = 606 + hy
    d.chord([(400 - mw + hx) * S, (top - mh * 0.15) * S, (400 + mw + hx) * S, (top + mh) * S], 0, 180, fill=(110, 34, 46))
    d.chord([(400 - mw * 0.86 + hx) * S, (top - mh * 0.1) * S, (400 + mw * 0.86 + hx) * S, (top + mh * 0.42) * S], 0, 180, fill=(255, 255, 255))
    if mo > 0.25:
        E((400 - mw * 0.45 + hx, top + mh * 0.5, 400 + mw * 0.45 + hx, top + mh * 0.95), fill=(226, 110, 120))
    # right arm (gesturing)
    a1, a2 = arm
    _arm(d, S, 610, 870, a1, a2 + wave)
    d.rectangle((0, 1180 * S, CW * S, CH * S), fill=(0, 0, 0, 0))
    out = img.resize((CW, CH), Image.LANCZOS)
    # white sticker outline for a clean, polished look
    al = out.split()[3]
    ol = al.point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.MaxFilter(11)).filter(ImageFilter.GaussianBlur(1.2))
    base = Image.new("RGBA", out.size, (255, 255, 255, 0)); base.putalpha(ol)
    base.alpha_composite(out)
    return base

def blink_at(t):
    for b in (1.3, 3.9, 6.6, 8.8):
        k = abs(t - b)
        if k < 0.09: return 1 - k / 0.09
    return 0.0

def char_frame(t, voice, vstart, arm, wave=0.0, look=0.0):
    m = talk(voice, t, vstart) if voice else 0.0
    m = m ** 0.7
    bob = math.sin(t * 2.2) * 4 - m * 6
    return draw_char(mouth=m * 1.1, blink=blink_at(t), arm=arm, wave=wave, brow=0.4 + m * 0.6, look=look, bob=bob)

# ---------------- captions ----------------
def caption(c, name, t, start, y=1770):
    e, dur = envl(name)
    words = TEXT[name].split()
    if t < start or t > start + dur + 0.25: return
    lens = [len(w) + 2 for w in words]
    tot = sum(lens)
    acc, idx = 0, len(words) - 1
    rel = (t - start) / dur * tot
    for i, l in enumerate(lens):
        if rel < acc + l: idx = i; break
        acc += l
    chunk = idx // 3
    ws = words[chunk * 3: chunk * 3 + 3]
    sprs = [text_sprite(w.upper(), POP_B, 62, (255, 224, 72) if chunk * 3 + j == idx else (255, 255, 255), stroke=7, stroke_color=(20, 20, 30))
            for j, w in enumerate(ws)]
    gap = -64
    total = sum(s.width for s in sprs) + gap * (len(sprs) - 1)
    x = W / 2 - total / 2
    for s in sprs:
        paste(c, s, x + s.width / 2, y)
        x += s.width + gap

# ---------------- backgrounds ----------------
@functools.lru_cache(maxsize=None)
def bright_bg():
    return vgrad((255, 205, 96), (255, 112, 128))

def bright_scene(t, seed=0):
    c = bright_bg().copy()
    for i, (col, r, bx, by, sp) in enumerate([((255, 255, 255, 90), 300, 0.2, 0.2, 0.8), ((255, 90, 160, 110), 360, 0.85, 0.55, 1.1),
                                                ((255, 240, 150, 120), 260, 0.75, 0.12, 0.6), ((140, 90, 255, 70), 300, 0.15, 0.8, 0.9)]):
        paste(c, blob(r, col, 120), bx * W + math.sin(t * sp + i + seed) * 80, by * H + math.cos(t * sp + i * 2 + seed) * 100)
    # floor
    d = ImageDraw.Draw(c)
    return c

def char_shadow(c, cx, y, s):
    paste(c, blob(int(260 * s), (90, 20, 40, 90), 40), cx, y)

def place_char(c, ch, cx, top, scale=1.0, alpha=1.0):
    paste(c, ch, cx, top + ch.height * scale / 2, scale=scale, alpha=alpha)

# ---------------- feed overlay ----------------
@functools.lru_cache(maxsize=None)
def heart(sz=70, col=(255, 255, 255)):
    s = sz * 2
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    r = s * 0.26
    d.ellipse((s * 0.5 - 2 * r, s * 0.25, s * 0.5, s * 0.25 + 2 * r), fill=col)
    d.ellipse((s * 0.5, s * 0.25, s * 0.5 + 2 * r, s * 0.25 + 2 * r), fill=col)
    d.polygon([(s * 0.5 - 2 * r + 4, s * 0.25 + r * 1.35), (s * 0.5 + 2 * r - 4, s * 0.25 + r * 1.35), (s * 0.5, s * 0.92)], fill=col)
    return img.resize((sz, sz), Image.LANCZOS)

@functools.lru_cache(maxsize=None)
def feed_overlay(shop_pressed=False):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    # bottom gradient
    g = np.zeros((700, W, 4), np.uint8); g[..., 3] = (np.linspace(0, 150, 700)[:, None]).astype(np.uint8)
    img.alpha_composite(Image.fromarray(g, "RGBA"), (0, H - 700))
    # right rail
    x = 985
    img.alpha_composite(heart(84), (x - 42, 1020))
    t = text_sprite(N.FEED_LIKES, POP_B, 30, (255, 255, 255), shadow=4); img.alpha_composite(t, (int(x - t.width / 2), 1090))
    d.ellipse((x - 40, 1190, x + 40, 1260), fill=(255, 255, 255)); d.polygon([(x - 20, 1250), (x - 34, 1280), (x + 2, 1258)], fill=(255, 255, 255))
    t = text_sprite(N.FEED_COMMENTS, POP_B, 30, (255, 255, 255), shadow=4); img.alpha_composite(t, (int(x - t.width / 2), 1265))
    d.polygon([(x - 38, 1400), (x + 10, 1360), (x + 10, 1382), (x + 40, 1382), (x + 40, 1418), (x + 10, 1418), (x + 10, 1440)], fill=(255, 255, 255))
    t = text_sprite("Share", POP_B, 30, (255, 255, 255), shadow=4); img.alpha_composite(t, (int(x - t.width / 2), 1440))
    # account + caption
    d.ellipse((50, 1560, 130, 1640), fill=(240, 176, 160))
    t = text_sprite(N.BRAND[0], LORA, 48, (110, 55, 50), wght=700); img.alpha_composite(t, (int(90 - t.width / 2), int(1600 - t.height / 2)))
    t = text_sprite(N.HANDLE, POP_B, 40, (255, 255, 255), shadow=4); img.alpha_composite(t, (110, 1512))
    d.rounded_rectangle((150, 1618, 320, 1660), radius=8, fill=(255, 255, 255, 60))
    t = text_sprite("Sponsored", POP_M, 26, (255, 255, 255)); img.alpha_composite(t, (124, 1582))
    t = text_sprite(N.FEED_CAPTION, POP_R, 32, (255, 255, 255), shadow=4); img.alpha_composite(t, (10, 1650))
    # shop bar
    base = getattr(N, 'SHOP_BAR', N.OFFER_TOP)
    col = tuple(max(0, v - 30) for v in base) if shop_pressed else base
    d.rounded_rectangle((40, 1760, W - 40, 1870), radius=22, fill=col)
    t = text_sprite("Shop now", POP_B, 46, (255, 255, 255)); img.alpha_composite(t, (80 - 40, int(1815 - t.height / 2)))
    d.line((W - 110, 1795, W - 85, 1815, W - 110, 1835), fill=(255, 255, 255), width=8, joint="curve")
    # sample tag
    tag = chip("SAMPLE AD BY @MARKETINGWITHPRASH", (0, 0, 0, 120), (255, 255, 255), 26, padx=24, pady=10)
    img.alpha_composite(tag, (30, 60))
    return img

# ---------------- ad scenes ----------------
@functools.lru_cache(maxsize=None)
def pink_bg(): return radial(N.BG_IN, N.BG_OUT, cx=0.5, cy=0.45, r=0.95)

@functools.lru_cache(maxsize=None)
def gloom_bg(): return radial(N.GLOOM_IN, N.GLOOM_OUT, cx=0.5, cy=0.4, r=1.0)

@functools.lru_cache(maxsize=None)
def podium():
    w, h = 620, 260
    img = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    body = vgrad((250, 240, 236), (220, 200, 196), w, h - 60)
    m = Image.new("L", (w, h - 60), 255)
    img.paste(body, (20, 60), m)
    d.ellipse((20, h - 60 - 10, 20 + w, h + 30), fill=(222, 202, 198))
    d.ellipse((20, 0 + 10, 20 + w, 120), fill=(255, 250, 248))
    # marble veins
    rnd = random.Random(2)
    for _ in range(6):
        x = rnd.randint(60, w - 40); pts = [(x + rnd.randint(-30, 30), 80 + k * 40) for k in range(5)]
        d.line(pts, fill=(200, 190, 196), width=2)
    return img

def bottle_on_podium(c, t, cx, base_y, drop_in=0.0, s=0.9):
    paste(c, bottle_glow(), cx, base_y - 380, scale=1.0)
    paste(c, podium(), cx, base_y + 110)
    paste(c, blob(120, (120, 60, 60, 60), 20), cx, base_y + 10)
    b = N.product()
    by = base_y - b.height * s / 2 + 40 - (1 - drop_in) * 1400
    paste(c, b, cx, by, scale=s)

def scene_S3(t):
    c = gloom_bg().copy()
    # rain-ish grain
    rnd = random.Random(int(t * 10))
    gray = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(gray)
    for _ in range(120):
        x, y = rnd.randint(0, W), rnd.randint(0, H); d.point((x, y), fill=(255, 255, 255, 40))
    c.alpha_composite(gray)
    sh = math.sin(t * 40) * 6 * clamp(1 - abs(t - 0.6) * 3)
    s1, a1 = pop(t, 0.15, 0.4)
    paste(c, text_sprite(N.HOOK[0], LORA_I, N.HOOK_SIZE, (235, 235, 240), wght=500, shadow=14), W / 2 + sh, 720, s1, a1)
    s2, a2 = pop(t, 0.5, 0.4)
    paste(c, text_sprite(N.HOOK[1], LORA_I, N.HOOK_SIZE, (235, 235, 240), wght=500, shadow=14), W / 2 - sh, 920, s2, a2)
    c.alpha_composite(feed_overlay())
    flash(c, 1 - prog(t, 0, 0.25))
    flash(c, prog(t, DUR['S3'] - 0.25, 0.25))
    return c

def scene_S4(t):
    c = pink_bg().copy()
    particles(c, t, 24, 7, (255, 225, 160, 180), 6, 18, 30)
    pin = ease_out(prog(t, 0.05, 0.7))
    bottle_on_podium(c, t, W / 2, 1330, drop_in=pin)
    k = t - 0.75
    if k > 0:
        for i in range(3):
            kk = k - i * 0.12
            if kk > 0: ring(c, W / 2, 1400, 120 + kk * 600, 5, (255, 215, 150), clamp(1 - kk * 1.3))
    pt = ease_out(prog(t, 0.7, 0.8))
    paste(c, text_sprite(N.BRAND, N.BRAND_FONT, N.BRAND_SIZE, N.INK, spacing=int(10 + (1 - pt) * 30), wght=600), W / 2, 300, alpha=pt)
    pt2 = ease_out(prog(t, 1.1, 0.6))
    paste(c, text_sprite(N.PRODUCT_NAME, LORA_I, 66, N.INK, wght=500), W / 2, 430, alpha=pt2)
    c.alpha_composite(feed_overlay())
    flash(c, 1 - prog(t, 0, 0.3))
    return c

@functools.lru_cache(maxsize=None)
def ingredient(kind):
    if hasattr(N, 'feature_icon'):
        r = N.feature_icon(kind)
        if r is not None: return r
    if kind not in ('c', 'h'):
        import icons
        return icons.icon(kind, N.ACCENT)
    s = 220
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.ellipse((10, 10, s - 10, s - 10), fill=(255, 255, 255, 235))
    if kind == "c":
        d.ellipse((40, 40, s - 40, s - 40), fill=(255, 160, 40)); d.ellipse((52, 52, s - 52, s - 52), fill=(255, 205, 90))
        for k in range(8):
            a = k * math.pi / 4; d.line((s / 2, s / 2, s / 2 + math.cos(a) * 58, s / 2 + math.sin(a) * 58), fill=(255, 160, 40), width=5)
    else:
        d.ellipse((60, 85, s - 60, s - 35), fill=(90, 170, 255))
        d.polygon([(66, 128), (s / 2, 35), (s - 66, 128)], fill=(90, 170, 255))
        d.ellipse((85, 115, 105, 145), fill=(220, 240, 255))
    return img

def scene_S5(t):
    c = pink_bg().copy()
    r = rays().rotate(t * 10, resample=Image.BILINEAR)
    paste(c, r, W / 2, 620)
    particles(c, t + 2, 26, 11, (255, 230, 170, 200), 5, 14, 40)
    paste(c, bottle_glow(), W / 2, 560, scale=0.9)
    paste(c, N.product(), W / 2, 560, scale=0.66 + t * 0.01)
    for i, (kind, lab, s, x) in enumerate([(N.FEATURES[0][0], N.FEATURES[0][1], 0.2, 260), (N.FEATURES[1][0], N.FEATURES[1][1], 1.0, 700)]):
        sc, al = pop(t, s, 0.5)
        paste(c, ingredient(kind), x, 1020, sc * 0.9, al)
        paste(c, text_sprite(lab, POP_B, 40, N.INK), x, 1145, alpha=al)
    sc, al = pop(t, 0.6, 0.4)
    paste(c, text_sprite("+", ANTON, 120, (200, 120, 100)), W / 2, 1020, sc, al)
    # glow in 7 days bar
    p = ease_in_out(prog(t, 2.4, 2.0))
    al = prog(t, 2.2, 0.3)
    if al > 0:
        bar = Image.new("RGBA", (W, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(bar)
        d.rounded_rectangle((140, 120, W - 140, 160), radius=20, fill=(255, 255, 255, 150))
        d.rounded_rectangle((140, 120, 140 + max(40, (W - 280) * p), 160), radius=20, fill=N.ACCENT)
        for k in range(7):
            x = 140 + (W - 280) * k / 6
            d.ellipse((x - 14, 126, x + 14, 154), fill=N.ACCENT if p * 6 >= k - 0.01 else (255, 255, 255))
        t1 = text_sprite(N.PROGRESS_LABEL, POP_B, 44, N.INK); bar.alpha_composite(t1, (int(W / 2 - t1.width / 2), -30))
        t2 = text_sprite(N.PROGRESS_STEP % (1 + int(p * 6)), ANTON, 70, N.ACCENT); bar.alpha_composite(t2, (int(W / 2 - t2.width / 2), 140))
        paste(c, bar, W / 2, 1360, alpha=al)
    c.alpha_composite(feed_overlay())
    flash(c, 1 - prog(t, 0, 0.25))
    return c

def scene_S6(t):
    c = radial((255, 226, 214), (214, 120, 130), cx=0.5, cy=0.4, r=0.9) if False else offer_bg().copy()
    particles(c, t + 5, 30, 13, (255, 235, 180, 200), 6, 16, 50)
    paste(c, bottle_glow(), 300, 760, scale=0.8)
    paste(c, N.product(), 300, 760, scale=0.6, rot=-8)
    s1, a1 = pop(t, 0.15, 0.5)
    paste(c, text_sprite(N.OFFER[0], ANTON, 260, (255, 255, 255), shadow=16), 740, 560, s1, a1)
    s2, a2 = pop(t, 0.35, 0.5)
    paste(c, text_sprite(N.OFFER[1], ANTON, 150, (255, 230, 160), shadow=12), 740, 760, s2, a2)
    p3 = ease_out(prog(t, 0.6, 0.5))
    paste(c, text_sprite(N.OFFER[2], POP_B, 50, (255, 255, 255), shadow=8), 740, 880, alpha=p3)
    p4 = ease_out(prog(t, 0.9, 0.5))
    pr = text_sprite(N.OFFER[3], POP_M, 60, (255, 230, 230)); pr = pr.copy(); ImageDraw.Draw(pr).line((40, pr.height / 2 + 4, pr.width - 40, pr.height / 2 + 4), fill=(255, 230, 230), width=5)
    paste(c, pr, 640, 1010, alpha=p4)
    paste(c, text_sprite(N.OFFER[4], ANTON, 110, (255, 255, 255), shadow=10), 820, 1010, alpha=p4)
    # big CTA with tap
    pressed = 1.9 < t < 2.2
    sc, al = pop(t, 1.2, 0.45)
    btn = chip(N.OFFER[5], (255, 255, 255), N.OFFER_BOTTOM, 70, padx=90, pady=34)
    paste(c, btn, W / 2, 1300, sc * (0.94 if pressed else 1), al)
    if t > 1.6:
        k = t - 1.6
        fy = 1400 - min(1, k / 0.3) * 80
        paste(c, blob(46, (255, 255, 255, 200), 3), W / 2 + 120, fy, alpha=clamp(1 - max(0, k - 1.0) * 2))
        if t > 1.9:
            ring(c, W / 2 + 120, 1320, 40 + (t - 1.9) * 300, 6, (255, 255, 255), clamp(1 - (t - 1.9) * 2))
    c.alpha_composite(feed_overlay(pressed))
    flash(c, 1 - prog(t, 0, 0.25))
    flash(c, prog(t, DUR['S6'] - 0.3, 0.3))
    return c

@functools.lru_cache(maxsize=None)
def offer_bg(): return vgrad(N.OFFER_TOP, N.OFFER_BOTTOM)

# ---------------- phone grid ----------------
@functools.lru_cache(maxsize=None)
def thumbs():
    out = []
    for fn, tt in ((scene_S4, 2.0), (scene_S5, 1.6), (scene_S6, 1.2), (scene_S5, 4.0), (scene_S3, 1.2)):
        im = fn(tt).convert("RGB").resize((216, 384), Image.LANCZOS); out.append(im)
    labels = N.GRID_LABELS
    _unused = [("GRWM", (244, 214, 200)), ("BEFORE / AFTER", (230, 190, 190)), ("ROUTINE", (250, 230, 220)),
              ("REVIEW", (236, 200, 206)), ("NIGHT CARE", (120, 80, 100)), ("TIPS", (250, 220, 200)), ("NEW DROP", (232, 170, 180))]
    for i, (lab, col) in enumerate(labels):
        im = vgrad(col, tuple(max(0, v - 40) for v in col), 216, 384).convert("RGB")
        _p = N.product(); b = _p.resize((int(_p.width * 0.28), int(_p.height * 0.28)))
        im.paste(b, (int(108 - b.width / 2), 120), b)
        t = text_sprite(lab, POP_B, 26, (255, 255, 255), stroke=3, stroke_color=(60, 30, 30))
        im.paste(t, (int(108 - t.width / 2), 30), t)
        out.append(im)
    return out

def phone_ui(t, posted_k, followers):
    PW, PH = 760, 1540
    img = Image.new("RGBA", (PW + 40, PH + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle((20, 20, 20 + PW, 20 + PH), radius=90, fill=(16, 16, 20))
    sx, sy, sw, sh = 40, 40, PW - 40, PH - 40
    scr = Image.new("RGBA", (sw, sh), (255, 255, 255, 255)); s = ImageDraw.Draw(scr)
    # header
    s.text((sw / 2 - 80, 50), N.HANDLE, font=R.font(POP_B, 34), fill=(20, 20, 20))
    s.ellipse((sw / 2 - 80, 120, sw / 2 + 80, 280), fill=(240, 176, 160))
    g = text_sprite(N.BRAND[0], LORA, 100, (110, 55, 50), wght=700); scr.alpha_composite(g, (int(sw / 2 - g.width / 2), int(200 - g.height / 2)))
    t1 = text_sprite("@" + N.HANDLE, POP_M, 32, (30, 30, 30)); scr.alpha_composite(t1, (int(sw / 2 - t1.width / 2), 270))
    for i, (v, l) in enumerate([("86", "Following"), (followers, "Followers"), ("210K", "Likes")]):
        x = sw / 2 + (i - 1) * 210
        a = text_sprite(v, POP_B, 40, (20, 20, 20)); scr.alpha_composite(a, (int(x - a.width / 2), 330))
        b = text_sprite(l, POP_R, 26, (120, 120, 120)); scr.alpha_composite(b, (int(x - b.width / 2), 385))
    s.rounded_rectangle((sw / 2 - 250, 460, sw / 2 - 10, 530), radius=10, fill=(240, 70, 110))
    a = text_sprite("Follow", POP_B, 32, (255, 255, 255)); scr.alpha_composite(a, (int(sw / 2 - 130 - a.width / 2), int(495 - a.height / 2)))
    s.rounded_rectangle((sw / 2 + 10, 460, sw / 2 + 250, 530), radius=10, fill=(236, 236, 240))
    a = text_sprite("Message", POP_B, 32, (30, 30, 30)); scr.alpha_composite(a, (int(sw / 2 + 130 - a.width / 2), int(495 - a.height / 2)))
    s.line((0, 590, sw, 590), fill=(225, 225, 228), width=2)
    s.rectangle((sw / 6 - 50, 584, sw / 6 + 50, 590), fill=(20, 20, 20))
    # grid
    th = thumbs()
    tw, thh, gap = (sw - 8) // 3, int((sw - 8) / 3 * 16 / 9), 4
    gy0 = 600
    order = [0] + list(range(1, len(th)))  # thumb 0 is the new post
    for slot in range(9):
        # before posting, grid shows old items starting at index 1; after, everything shifts by one
        shift = ease_in_out(clamp(posted_k * 1.6))
        idx_old = slot + 1
        x_old = (slot % 3) * (tw + gap); y_old = gy0 + (slot // 3) * (thh + gap)
        nslot = slot + 1
        x_new = (nslot % 3) * (tw + gap); y_new = gy0 + (nslot // 3) * (thh + gap)
        if idx_old < len(th):
            im = th[idx_old].resize((tw, thh))
            x = lerp(x_old, x_new, shift); y = lerp(y_old, y_new, shift)
            scr.paste(im, (int(x), int(y)))
            views = text_sprite("> %s" % ["12.1K", "8.4K", "22K", "5.9K", "31K", "9.2K", "14K", "7.7K", "18K"][slot], POP_B, 24, (255, 255, 255), stroke=2, stroke_color=(0, 0, 0))
            scr.alpha_composite(views, (int(x) - 30, int(y + thh - 70)))
    if posted_k > 0.35:
        k = ease_out(clamp((posted_k - 0.35) / 0.4))
        im = th[0].resize((max(1, int(tw * k)), max(1, int(thh * k))))
        scr.paste(im, (int(tw / 2 - im.width / 2), int(gy0 + thh / 2 - im.height / 2)))
        if k > 0.95:
            s.rectangle((0, gy0, tw, gy0 + thh), outline=(240, 70, 110), width=6)
            v = text_sprite("> 1.2K", POP_B, 24, (255, 255, 255), stroke=2, stroke_color=(0, 0, 0))
            scr.alpha_composite(v, (-30, int(gy0 + thh - 70)))
    m = Image.new("L", (sw, sh), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, sw - 1, sh - 1), radius=70, fill=255)
    img.paste(scr, (sx, sy), m)
    d.rounded_rectangle((PW / 2 - 70, 52, PW / 2 + 110, 92), radius=20, fill=(16, 16, 20))
    return img

def toast(text):
    return chip(text, (24, 24, 30), (255, 255, 255), 40, padx=40, pady=20)

def scene_S7(t):
    c = bright_scene(t + 30, seed=5)
    # phone
    pin = ease_out(prog(t, 0, 0.5))
    up = ease_in_out(prog(t, 3.4, 0.6))
    posted_k = clamp((t - 0.8) / 1.4)
    fol = 48.2 + 0.7 * ease_out(clamp((t - 1.8) / 2.0))
    ph = phone_ui(t, posted_k, "%.1fK" % fol)
    scale = lerp(0.9, 0.62, up)
    cy = lerp(1000 + (1 - pin) * 1200, 720, up)
    paste(c, blob(380, (90, 20, 40, 70), 60), W / 2, cy + 40, scale=scale * 1.6)
    paste(c, ph, W / 2, cy, scale=scale)
    if 1.6 < t < 3.4:
        sc, al = pop(t, 1.6, 0.35)
        tst = toast("Posted on @" + N.HANDLE)
        paste(c, tst, W / 2, 160, sc, al * clamp((3.4 - t) * 4))
        paste(c, blob(16, (60, 220, 120, 255), 2), W / 2 - tst.width / 2 + 34, 160, alpha=al)
    # consistency block
    if t > 3.6:
        days = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
        for i, dname in enumerate(days):
            sc, al = pop(t, 3.7 + i * 0.13, 0.3)
            x = 120 + i * 140
            box = Image.new("RGBA", (124, 150), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
            bd.rounded_rectangle((2, 2, 122, 148), radius=22, fill=(255, 255, 255, 235))
            tt = text_sprite(dname, POP_B, 26, (150, 90, 90)); box.alpha_composite(tt, (int(62 - tt.width / 2), -20))
            bd.line((32, 92, 54, 116, 94, 66), fill=(46, 190, 110), width=12, joint="curve")
            paste(c, box, x, 1320, sc, al)
        s1, a1 = pop(t, 4.4, 0.45)
        paste(c, text_sprite("CONSISTENCY", ANTON, 150, (255, 255, 255), shadow=12), W / 2, 1490, s1, a1)
        s2, a2 = pop(t, 4.8, 0.45)
        paste(c, text_sprite("+ QUALITY", ANTON, 150, (60, 30, 90), shadow=6), W / 2, 1640, s2, a2)
    # mini prash in corner talking
    ch = char_frame(t, "p3", 0.6, POSES["open"], wave=math.sin(t * 3) * 8)
    if t < 3.6:
        paste(c, ch, 875, 1690 - 1180 * 0.42 + CH * 0.42 / 2, scale=0.42)
    caption(c, "p3", t, 0.6, y=1810)
    flash(c, prog(t, DUR['S7'] - 0.3, 0.3), (255, 220, 120))
    return c

# ---------------- char scenes ----------------
def scene_S1(t):
    c = bright_scene(t)
    walk = ease_out(prog(t, 0.0, 1.0))
    sc = lerp(0.62, 1.0, walk)
    step = abs(math.sin(t * 9)) * 18 * (1 - walk)
    w = clamp((t - 0.5) / 0.3) * (1 - clamp((t - 2.4) / 0.4))
    arm = pose_blend("rest", "wave", w)
    ch = char_frame(t, "p1", 0.6, arm, wave=math.sin(t * 14) * 28 * w)
    top = 1720 - 1180 * sc - step
    paste(c, blob(int(300 * sc), (255, 255, 255, 110), 30), W / 2, top + 520 * sc, scale=1.0)
    char_shadow(c, W / 2, 1730, sc * 0.8)
    paste(c, ch, W / 2, top + CH * sc / 2, scale=sc)
    s1, a1 = pop(t, 0.6, 0.4)
    paste(c, text_sprite("HEY, I'M", POP_B, 70, (255, 255, 255), spacing=6, shadow=10), W / 2, 230, s1, a1)
    s2, a2 = pop(t, 0.85, 0.5)
    paste(c, text_sprite("PRASH", ANTON, 250, (255, 255, 255), shadow=16), W / 2, 400, s2, a2)
    p = ease_out(prog(t, 2.2, 0.5))
    paste(c, chip("SCROLL-STOPPING VIDEO ADS", (40, 30, 70), (255, 255, 255), 44), W / 2, 590 + (1 - p) * 40, alpha=p)
    caption(c, "p1", t, 0.6)
    return c

def scene_S2(t):
    c = bright_scene(t + 5)
    k = ease_in_out(prog(t, 0.2, 0.5))
    arm = pose_blend("rest", "point", k)
    ch = char_frame(t, "p2", 0.2, arm, look=k)
    sc = 1.0
    sc = 0.9
    top = 1720 - 1180 * sc
    paste(c, blob(270, (255, 255, 255, 110), 30), W / 2 - 60, top + 470)
    char_shadow(c, W / 2 - 60, 1730, 0.72)
    paste(c, ch, W / 2 - 60, top + CH * sc / 2, scale=sc)
    for i, (txt, col, sz) in enumerate([("GOT A", (255, 255, 255), 130), (N.NICHE_WORD, (90, 30, 90), N.NICHE_WORD_SIZE), ("BRAND?", (255, 255, 255), 190)]):
        s, a = pop(t, 0.3 + i * 0.25, 0.4)
        paste(c, text_sprite(txt, ANTON, sz, col, shadow=12), W / 2 + 40, 170 + [0, 150, 320][i], s, a)
    s, a = pop(t, 2.1, 0.4)
    blink = 1 if int(t * 3) % 2 == 0 else 0.4
    b = chip("     SAMPLE AD INCOMING", (20, 20, 30), (255, 255, 255), 44, outline=(255, 80, 80))
    paste(c, b, W / 2 + 40, 690, s, a)
    if a > 0: paste(c, blob(13, (255, 60, 60, 255), 2), W / 2 + 40 - b.width / 2 + 60, 690, alpha=blink * a)
    caption(c, "p2", t, 0.2)
    flash(c, prog(t, DUR['S2'] - 0.3, 0.3))
    return c

def scene_S8(t):
    c = bright_scene(t + 40, seed=9)
    flash(c, 1 - prog(t, 0, 0.3), (255, 220, 120))
    k = ease_in_out(prog(t, 0.1, 0.4))
    late = clamp((t - 8.3) / 0.3)
    base = pose_blend("rest", "open", k)
    arm = (lerp(base[0], POSES["wave"][0], late), lerp(base[1], POSES["wave"][1], late))
    wv = math.sin(t * 2.6) * 10 + math.sin(t * 14) * 26 * late
    ch = char_frame(t, "p4", 0.3, arm, wave=wv)
    sc = 0.7
    top = 1720 - 1180 * sc
    char_shadow(c, W / 2, 1730, 0.56)
    paste(c, ch, W / 2, top + CH * sc / 2, scale=sc)
    s1, a1 = pop(t, 0.2)
    paste(c, text_sprite("WANT THIS FOR", ANTON, 120, (255, 255, 255), shadow=12), W / 2, 170, s1, a1)
    s2, a2 = pop(t, 0.45)
    paste(c, text_sprite("YOUR BRAND?", ANTON, 160, (60, 30, 90), shadow=6), W / 2, 320, s2, a2)
    cards = [("CHECK MY PROFILE", "@marketingwithprash", 1.3, (255, 138, 61)),
             ("DM ME  /  EMAIL ME", "jakemanson1170@gmail.com", 2.2, (233, 64, 140)),
             ("BOOK A FREE CALL", "Plan your content  ·  Budget discussed", 4.4, (120, 90, 255))]
    for i, (h1, h2, s, col) in enumerate(cards):
        p = ease_out(prog(t, s, 0.5))
        if p > 0: paste(c, card2(h1, h2, col), W / 2 + (1 - p) * 300, 520 + i * 190, alpha=p)
    caption(c, "p4", t, 0.3)
    flash(c, prog(t, DUR['S8'] - 0.5, 0.5), (0, 0, 0))
    return c

@functools.lru_cache(maxsize=None)
def card2(h1, h2, col):
    w, h = 920, 165
    img = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(img)
    d.rounded_rectangle((10, 10, 10 + w, 10 + h), radius=34, fill=(255, 255, 255, 235))
    d.rounded_rectangle((10, 10, 36, 10 + h), radius=12, fill=col)
    t1 = text_sprite(h1, POP_B, 44, col); img.alpha_composite(t1, (24, 0))
    t2 = text_sprite(h2, POP_M, 40, (50, 40, 70)); img.alpha_composite(t2, (24, 66))
    return img

FUNCS = {"S1": scene_S1, "S2": scene_S2, "S3": scene_S3, "S4": scene_S4, "S5": scene_S5, "S6": scene_S6, "S7": scene_S7, "S8": scene_S8}
DUR = dict(SC)

def render_scene(name):
    n = int(round(DUR[name] * FPS))
    os.makedirs(WORK + "/scenes", exist_ok=True)
    tmp, out = f"{WORK}/scenes/{name}.tmp.mp4", f"{WORK}/scenes/{name}.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(FUNCS[name](i / FPS).convert("RGB").tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out); print("done", name)

if __name__ == "__main__":
    if sys.argv[1] == "still":
        ims = []
        for spec in sys.argv[2:]:
            nm, tt = spec.split("@")
            ims.append(FUNCS[nm](float(tt)).convert("RGB").resize((360, 640)))
        s = Image.new("RGB", (360 * len(ims), 640))
        for i, im in enumerate(ims): s.paste(im, (i * 360, 0))
        s.save(WORK + "/contact.jpg", quality=88)
    else:
        render_scene(sys.argv[1])
