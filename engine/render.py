import sys, os, math, random, subprocess, functools
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops

W, H, FPS = 1080, 1920, 30
GF = "/usr/share/fonts/truetype/google-fonts/"
ANTON = GF + "ofl/anton/Anton-Regular.ttf"
POP_B = GF + "Poppins-Bold.ttf"
POP_M = GF + "Poppins-Medium.ttf"
POP_R = GF + "Poppins-Regular.ttf"
LORA = GF + "Lora-Variable.ttf"
LORA_I = GF + "Lora-Italic-Variable.ttf"

SCENES = {  # name: duration
    "A": 5.0, "B": 4.5, "C": 4.5, "D": 5.5, "E": 12.5,
}
VO = {"A": ("l1", 0.3), "B": ("l2", 0.2), "C": ("l3", 0.5), "D": ("l4", 0.3), "E": ("l5", 0.3)}

# ---------- helpers ----------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def prog(t, s, d): return clamp((t - s) / d)
def ease_out(x): return 1 - (1 - x) ** 3
def ease_in_out(x): return 3 * x * x - 2 * x * x * x
def back_out(x, s=1.7):
    x -= 1
    return x * x * ((s + 1) * x + s) + 1

@functools.lru_cache(maxsize=None)
def font(path, size, wght=None):
    f = ImageFont.truetype(path, size)
    if wght:
        try: f.set_variation_by_axes([wght])
        except Exception: pass
    return f

@functools.lru_cache(maxsize=None)
def text_sprite(text, path, size, color, spacing=0, wght=None, shadow=0, stroke=0, stroke_color=(0, 0, 0)):
    f = font(path, size, wght)
    # measure
    if spacing:
        widths = [f.getbbox(c)[2] - f.getbbox(c)[0] if c != " " else size // 3 for c in text]
        tw = sum(widths) + spacing * (len(text) - 1)
    else:
        bb = f.getbbox(text, stroke_width=stroke)
        tw = bb[2] - bb[0]
    asc, desc = f.getmetrics()
    th = asc + desc
    pad = 40 + shadow * 3
    img = Image.new("RGBA", (tw + pad * 2, th + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    if spacing:
        x = pad
        for c, w in zip(text, widths):
            bx = f.getbbox(c)[0] if c != " " else 0
            d.text((x - bx, pad), c, font=f, fill=color)
            x += w + spacing
    else:
        bb = f.getbbox(text, stroke_width=stroke)
        d.text((pad - bb[0], pad), text, font=f, fill=color, stroke_width=stroke, stroke_fill=stroke_color)
    if shadow:
        a = img.split()[3]
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        sh.putalpha(a.filter(ImageFilter.GaussianBlur(shadow)).point(lambda v: int(v * 0.55)))
        out = Image.new("RGBA", img.size, (0, 0, 0, 0))
        out.alpha_composite(sh, (0, 8))
        out.alpha_composite(img)
        img = out
    return img

def paste(canvas, spr, cx, cy, scale=1.0, alpha=1.0, rot=0):
    if alpha <= 0.003 or scale <= 0.01: return
    s = spr
    if abs(scale - 1) > 0.002:
        s = s.resize((max(1, int(s.width * scale)), max(1, int(s.height * scale))), Image.BICUBIC)
    if rot:
        s = s.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 0.999:
        a = s.split()[3].point(lambda v: int(v * alpha))
        s = s.copy(); s.putalpha(a)
    canvas.alpha_composite(s, (int(cx - s.width / 2), int(cy - s.height / 2))) if (0 <= int(cx - s.width / 2) and 0 <= int(cy - s.height / 2) and int(cx + s.width / 2) <= W and int(cy + s.height / 2) <= H) else _safe(canvas, s, int(cx - s.width / 2), int(cy - s.height / 2))

def _safe(canvas, s, x, y):
    # crop sprite to canvas bounds
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + s.width), min(H, y + s.height)
    if x1 <= x0 or y1 <= y0: return
    canvas.alpha_composite(s.crop((x0 - x, y0 - y, x1 - x, y1 - y)), (x0, y0))

def vgrad(c1, c2, w=W, h=H):
    a = np.linspace(0, 1, h)[:, None, None]
    arr = (np.array(c1)[None, None, :] * (1 - a) + np.array(c2)[None, None, :] * a)
    arr = np.repeat(arr, w, axis=1)
    return Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")

def radial(c_in, c_out, cx=0.5, cy=0.45, r=1.0):
    y, x = np.mgrid[0:H, 0:W]
    d = np.sqrt(((x - cx * W) / W) ** 2 + ((y - cy * H) / W) ** 2) / r
    d = np.clip(d, 0, 1)[..., None]
    arr = np.array(c_in) * (1 - d) + np.array(c_out) * d
    return Image.fromarray(arr.astype(np.uint8), "RGB").convert("RGBA")

@functools.lru_cache(maxsize=None)
def blob(radius, color, blur):
    s = radius * 2 + blur * 4
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = s // 2
    d.ellipse((c - radius, c - radius, c + radius, c + radius), fill=color)
    return img.filter(ImageFilter.GaussianBlur(blur))

def envelope(name):
    a, sr = sf.read(f"/home/claude/vid/audio/{name}.wav")
    hop = sr // FPS
    env = [float(np.sqrt(np.mean(a[i:i + hop] ** 2))) for i in range(0, len(a), hop)]
    m = max(env) or 1
    return [e / m for e in env]

def env_at(env, t, start):
    i = int((t - start) * FPS)
    if 0 <= i < len(env): return env[i]
    return 0.0

# ---------- reusable art ----------
@functools.lru_cache(maxsize=None)
def dark_bg():
    return vgrad((10, 12, 28), (24, 18, 48))

def dark_scene(t, seed=0):
    c = dark_bg().copy()
    blobs = [((233, 64, 140, 150), 340, 0.18, 0.22, 0.9), ((60, 140, 255, 130), 380, 0.82, 0.70, 1.2),
             ((255, 150, 60, 110), 300, 0.75, 0.15, 0.7), ((150, 80, 255, 120), 320, 0.2, 0.85, 1.0)]
    for i, (col, r, bx, by, sp) in enumerate(blobs):
        x = bx * W + math.sin(t * sp + i + seed) * 90
        y = by * H + math.cos(t * sp * 0.8 + i * 2 + seed) * 120
        paste(c, blob(r, col, 120), x, y)
    return c

@functools.lru_cache(maxsize=None)
def avatar(size):
    s = size
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    g = vgrad((255, 138, 61), (233, 64, 140), s, s)
    mask = Image.new("L", (s, s), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, s - 1, s - 1), fill=255)
    img.paste(g, (0, 0), mask)
    t = text_sprite("P", ANTON, int(s * 0.62), (255, 255, 255))
    img.alpha_composite(t, ((s - t.width) // 2, (s - t.height) // 2 - int(s * 0.02)))
    return img

def ring(canvas, cx, cy, r, width, color, alpha):
    if alpha <= 0: return
    s = int(r * 2 + width * 2 + 4)
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = s / 2
    d.ellipse((c - r, c - r, c + r, c + r), outline=color + (int(255 * alpha),), width=width)
    paste(canvas, img, cx, cy)

@functools.lru_cache(maxsize=None)
def chip(text, bg, fg, size=46, padx=44, pady=22, path=POP_B, outline=None):
    f = font(path, size)
    bb = f.getbbox(text)
    tw, th = bb[2] - bb[0], size
    w, h = tw + padx * 2, th + pady * 2 + 8
    img = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((10, 10, 10 + w, 10 + h), radius=h // 2, fill=bg, outline=outline, width=3 if outline else 0)
    d.text((10 + padx - bb[0], 10 + (h - th) / 2 - bb[1] + 2), text, font=f, fill=fg)
    return img

@functools.lru_cache(maxsize=None)
def bottle(scale=1.0):
    # frosted serum bottle with gold dropper cap
    BW, BH = 360, 860
    img = Image.new("RGBA", (BW + 120, BH + 120), (0, 0, 0, 0))
    ox, oy = 60, 60
    d = ImageDraw.Draw(img)
    # dropper bulb
    bulb = (ox + 130, oy + 0, ox + 230, oy + 190)
    d.rounded_rectangle(bulb, radius=50, fill=(36, 28, 30))
    d.rounded_rectangle((ox + 145, oy + 20, ox + 165, oy + 160), radius=10, fill=(90, 80, 82))
    # gold collar
    gold = vgrad((246, 214, 140), (176, 128, 52), 200, 140)
    gm = Image.new("L", (200, 140), 0)
    ImageDraw.Draw(gm).rounded_rectangle((0, 0, 199, 139), radius=18, fill=255)
    img.paste(gold, (ox + 80, oy + 170), gm)
    for i in range(6):
        d.line((ox + 84, oy + 190 + i * 20, ox + 276, oy + 190 + i * 20), fill=(150, 108, 40, 120), width=2)
    # glass body
    body_top = oy + 300
    gw, gh = BW, BH - 300
    glass = Image.new("RGBA", (gw, gh), (0, 0, 0, 0))
    x = np.linspace(0, 1, gw)
    shade = 0.75 + 0.25 * np.sin(x * math.pi)
    base = np.array([248, 205, 196])
    arr = np.zeros((gh, gw, 4), np.uint8)
    col = (base[None, :] * shade[:, None]).clip(0, 255)
    arr[..., :3] = col[None, :, :]
    arr[..., 3] = 245
    glass = Image.fromarray(arr, "RGBA")
    gmask = Image.new("L", (gw, gh), 0)
    ImageDraw.Draw(gmask).rounded_rectangle((0, 0, gw - 1, gh - 1), radius=70, fill=255)
    # shoulder
    img.paste(glass, (ox, body_top), gmask)
    # serum liquid line
    liq = Image.new("RGBA", (gw, gh), (0, 0, 0, 0))
    ImageDraw.Draw(liq).rectangle((0, int(gh * 0.18), gw, gh), fill=(235, 160, 70, 70))
    lm = Image.new("L", (gw, gh), 0)
    ImageDraw.Draw(lm).rounded_rectangle((0, 0, gw - 1, gh - 1), radius=70, fill=255)
    img.paste(Image.alpha_composite(Image.new("RGBA", (gw, gh)), liq), (ox, body_top), ImageChops.multiply(lm, liq.split()[3].point(lambda v: 255 if v else 0)))
    d = ImageDraw.Draw(img)
    # highlight
    hl = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(hl).rounded_rectangle((ox + 40, body_top + 40, ox + 75, body_top + gh - 80), radius=18, fill=(255, 255, 255, 150))
    hl = hl.filter(ImageFilter.GaussianBlur(6))
    img.alpha_composite(hl)
    # label
    lab = (ox + 50, body_top + 170, ox + gw - 50, body_top + 430)
    d.rounded_rectangle(lab, radius=16, fill=(255, 250, 246, 235))
    t1 = text_sprite("GLOWVEA", LORA, 46, (120, 70, 60), spacing=8, wght=600)
    img.alpha_composite(t1, (int((img.width - t1.width) / 2), body_top + 185))
    d.line((ox + 110, body_top + 300, ox + gw - 110, body_top + 300), fill=(196, 150, 80), width=2)
    t2 = text_sprite("RADIANCE SERUM", POP_M, 24, (150, 100, 90), spacing=4)
    img.alpha_composite(t2, (int((img.width - t2.width) / 2), body_top + 310))
    t3 = text_sprite("30 ml  ·  1 fl oz", POP_R, 22, (170, 130, 120))
    img.alpha_composite(t3, (int((img.width - t3.width) / 2), body_top + 360))
    if scale != 1.0:
        img = img.resize((int(img.width * scale), int(img.height * scale)), Image.LANCZOS)
    return img

@functools.lru_cache(maxsize=None)
def bottle_glow():
    return blob(330, (255, 236, 200, 200), 110)

@functools.lru_cache(maxsize=None)
def drop_sprite(r=46):
    s = r * 4
    img = Image.new("RGBA", (s, int(s * 1.4)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx, cy = s // 2, int(s * 0.85)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(240, 176, 60, 255))
    d.polygon([(cx - r * 0.86, cy - r * 0.5), (cx, cy - r * 2.6), (cx + r * 0.86, cy - r * 0.5)], fill=(240, 176, 60, 255))
    d.ellipse((cx - r * 0.45, cy - r * 0.55, cx - r * 0.05, cy - r * 0.05), fill=(255, 245, 210, 230))
    glow = img.filter(ImageFilter.GaussianBlur(18))
    out = Image.new("RGBA", img.size, (0, 0, 0, 0))
    out.alpha_composite(glow); out.alpha_composite(glow); out.alpha_composite(img)
    return out

@functools.lru_cache(maxsize=None)
def sparkle(size, color=(255, 240, 200)):
    s = size * 2
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = s / 2
    d.polygon([(c, 0), (c + size * 0.16, c - size * 0.16), (s, c), (c + size * 0.16, c + size * 0.16), (c, s),
               (c - size * 0.16, c + size * 0.16), (0, c), (c - size * 0.16, c - size * 0.16)], fill=color + (255,))
    g = img.filter(ImageFilter.GaussianBlur(size * 0.15))
    img.alpha_composite(g)
    return img

def particles(canvas, t, n, seed, col, rmin, rmax, speed=40):
    rnd = random.Random(seed)
    for i in range(n):
        x0, y0 = rnd.random() * W, rnd.random() * H
        r = rnd.randint(rmin, rmax)
        ph = rnd.random() * 6.28
        y = (y0 - t * speed * (0.5 + rnd.random())) % (H + 200) - 100
        x = x0 + math.sin(t * 0.8 + ph) * 30
        a = 0.35 + 0.35 * math.sin(t * 2 + ph)
        paste(canvas, blob(r, col, max(2, r // 2)), x, y, alpha=a)

@functools.lru_cache(maxsize=None)
def rays():
    s = 2400
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = s / 2
    for i in range(18):
        a0 = i * 20
        a1 = a0 + 7
        p = [(c, c)] + [(c + math.cos(math.radians(a)) * s, c + math.sin(math.radians(a)) * s) for a in (a0, a1)]
        d.polygon(p, fill=(255, 240, 215, 46))
    img = img.filter(ImageFilter.GaussianBlur(14))
    # radial fade
    y, x = np.mgrid[0:s, 0:s]
    dd = np.sqrt((x - c) ** 2 + (y - c) ** 2) / (s / 2)
    fade = (np.clip(1 - dd, 0, 1) ** 1.2 * 255).astype(np.uint8)
    a = np.array(img.split()[3]).astype(np.float32) * fade / 255
    img.putalpha(Image.fromarray(a.astype(np.uint8)))
    return img

def flash(canvas, a, col=(255, 255, 255)):
    if a <= 0: return
    ov = Image.new("RGBA", (W, H), col + (int(255 * clamp(a)),))
    canvas.alpha_composite(ov)

def pop(t, s, d=0.45):
    p = prog(t, s, d)
    return (back_out(p) if p > 0 else 0), clamp(p * 2.5)

# ---------- scenes ----------
ENV = {}
def env(n):
    if n not in ENV: ENV[n] = envelope(n)
    return ENV[n]

def scene_A(t):
    c = dark_scene(t)
    e = env_at(env("l1"), t, 0.3)
    # avatar
    sc, al = pop(t, 0.0, 0.6)
    ay = 560
    for k in range(3):
        rr = 210 + k * 34 + e * 40 * (1 + k * 0.5) + math.sin(t * 3 + k) * 4
        ring(c, W / 2, ay, rr, 6, (255, 170, 120), al * (0.55 - k * 0.15) * (0.5 + e))
    paste(c, avatar(380), W / 2, ay, scale=sc, alpha=al)
    sc, al = pop(t, 0.35)
    paste(c, text_sprite("HEY, I'M", POP_B, 64, (255, 255, 255), spacing=6, shadow=10), W / 2, 880, sc, al)
    sc, al = pop(t, 0.6, 0.55)
    paste(c, text_sprite("PRASH", ANTON, 300, (255, 255, 255), shadow=16), W / 2, 1060, sc, al)
    # chips slide
    p1 = ease_out(prog(t, 1.4, 0.5)); p2 = ease_out(prog(t, 2.2, 0.5))
    paste(c, chip("DIGITAL MARKETER", (255, 138, 61), (255, 255, 255), 50), W / 2 - (1 - p1) * 900, 1290, alpha=p1)
    paste(c, chip("+ VIDEO EDITOR", (233, 64, 140), (255, 255, 255), 50), W / 2 + (1 - p2) * 900, 1420, alpha=p2)
    p3 = ease_out(prog(t, 3.1, 0.5))
    paste(c, text_sprite("for brands that want to stand out", POP_M, 44, (215, 215, 235)), W / 2, 1560 + (1 - p3) * 40, alpha=p3)
    # handle
    paste(c, text_sprite("@marketingwithprash", POP_M, 40, (255, 255, 255)), W / 2, 1760, alpha=0.75 * prog(t, 0.5, 0.6))
    # whip out
    po = prog(t, 4.75, 0.25)
    flash(c, po * 0.9, (233, 64, 140))
    return c

def scene_B(t):
    c = dark_scene(t + 5, seed=3)
    flash(c, 0.9 * (1 - prog(t, 0, 0.3)), (233, 64, 140))
    y0 = 560
    for i, (txt, col, sz) in enumerate([("GOT A", (255, 255, 255), 170), ("SKINCARE", (255, 160, 190), 230), ("BRAND?", (255, 255, 255), 230)]):
        sc, al = pop(t, 0.15 + i * 0.3, 0.45)
        paste(c, text_sprite(txt, ANTON, sz, col, shadow=14), W / 2, y0 + [0, 210, 450][i], sc, al)
    p = ease_out(prog(t, 1.7, 0.5))
    paste(c, text_sprite("Here's an ad I'd make for you", POP_B, 58, (255, 255, 255), shadow=10), W / 2, 1190 + (1 - p) * 50, alpha=p)
    # bouncing arrow
    pa = prog(t, 2.2, 0.3)
    if pa > 0:
        ay = 1330 + math.sin(t * 8) * 18
        arr = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
        ImageDraw.Draw(arr).polygon([(20, 40), (120, 40), (70, 110)], fill=(255, 200, 80, 255))
        paste(c, arr, W / 2, ay, alpha=pa)
    # sample ad badge
    sc, al = pop(t, 2.8, 0.4)
    blink = 1 if int(t * 3) % 2 == 0 else 0.35
    b = chip("●  SAMPLE AD", (20, 20, 30), (255, 255, 255), 52, outline=(255, 80, 80))
    paste(c, b, W / 2, 1530, sc, al)
    if al > 0:
        paste(c, blob(14, (255, 60, 60, 255), 2), W / 2 - b.width / 2 + 72, 1530, alpha=blink * al)
    flash(c, prog(t, 4.2, 0.3))
    return c

@functools.lru_cache(maxsize=None)
def pink_bg():
    return radial((255, 236, 236), (226, 160, 166), cx=0.5, cy=0.48, r=0.95)

@functools.lru_cache(maxsize=None)
def rose_bg():
    return radial((250, 214, 200), (150, 80, 90), cx=0.5, cy=0.42, r=1.0)

def scene_C(t):
    c = pink_bg().copy()
    particles(c, t, 26, 7, (255, 225, 160, 180), 6, 18, 30)
    p = ease_out(prog(t, 0.0, 1.3))
    by = 1040 + (1 - p) * 1000 + math.sin(t * 1.6) * 10
    paste(c, bottle_glow(), W / 2, by, alpha=0.9 * p)
    # golden drop falling, lands on top of bottle at 2.1s
    land = 2.1
    if t < land:
        pd = prog(t, 1.0, land - 1.0)
        dy = -200 + (by - 440 + 200) * (pd ** 2)
        if pd > 0: paste(c, drop_sprite(), W / 2, dy, scale=0.9)
    else:
        k = t - land
        for i in range(3):
            kk = k - i * 0.15
            if kk > 0:
                ring(c, W / 2, by - 330, 60 + kk * 520, 5, (255, 215, 140), clamp(1 - kk * 1.1))
        rnd = random.Random(3)
        for i in range(14):
            ang = rnd.random() * 6.28; sp = 300 + rnd.random() * 500
            r = k * sp
            if k < 1.2:
                paste(c, sparkle(rnd.randint(16, 34)), W / 2 + math.cos(ang) * r, by - 330 + math.sin(ang) * r, alpha=clamp(1 - k / 1.2), rot=k * 90)
    paste(c, bottle(1.0), W / 2, by)
    flash(c, 0.25 * clamp(1 - abs(t - land) * 6), (255, 245, 220))
    # brand text
    pt = ease_out(prog(t, 2.2, 0.8))
    paste(c, text_sprite("GLOWVEA", LORA, 120, (110, 55, 50), spacing=int(10 + (1 - pt) * 30), wght=600), W / 2, 330, alpha=pt)
    pt2 = ease_out(prog(t, 2.8, 0.7))
    paste(c, text_sprite("Skin that glows from within", LORA_I, 62, (120, 65, 60), wght=500), W / 2, 1740 + (1 - pt2) * 30, alpha=pt2)
    flash(c, 1 - prog(t, 0, 0.35))
    flash(c, prog(t, 4.2, 0.3), (255, 240, 230))
    return c

def scene_D(t):
    c = rose_bg().copy()
    r = rays().rotate(t * 12, resample=Image.BILINEAR)
    paste(c, r, W / 2, 700)
    particles(c, t + 3, 30, 11, (255, 230, 170, 200), 5, 14, 50)
    zoom = 1.0 + t * 0.025
    paste(c, bottle_glow(), W / 2, 760, scale=1.1)
    paste(c, bottle(1.0), W / 2, 760, scale=0.82 * zoom)
    # sparkles twinkle
    rnd = random.Random(5)
    for i in range(9):
        x = W / 2 + (rnd.random() - 0.5) * 700; y = 420 + rnd.random() * 700; ph = rnd.random() * 6
        a = clamp(math.sin(t * 3 + ph))
        paste(c, sparkle(rnd.randint(14, 28)), x, y, alpha=a)
    feats = [("LIGHTWEIGHT", 0.3), ("DEEP HYDRATION", 1.15), ("ALL-DAY RADIANCE", 2.05)]
    fade_out = 1 - prog(t, 3.0, 0.35)
    for i, (txt, s) in enumerate(feats):
        p = ease_out(prog(t, s, 0.45))
        x = W / 2 + (1 - p) * (600 if i % 2 == 0 else -600)
        paste(c, chip("✓  " + txt if False else txt, (255, 250, 245), (130, 70, 60), 54, outline=(214, 170, 90)), x, 1360 + i * 150, alpha=p * fade_out)
    s1, a1 = pop(t, 3.25, 0.5)
    paste(c, text_sprite("YOUR SKIN,", LORA_I, 110, (255, 250, 240), wght=500, shadow=12), W / 2, 1430, s1, a1)
    s2, a2 = pop(t, 3.75, 0.5)
    paste(c, text_sprite("UPGRADED.", ANTON, 200, (255, 215, 140), shadow=14), W / 2, 1600, s2, a2)
    flash(c, 1 - prog(t, 0, 0.3), (255, 240, 230))
    flash(c, prog(t, 5.15, 0.35), (10, 12, 28))
    return c

def scene_E(t):
    c = dark_scene(t + 20, seed=8)
    e = env_at(env("l5"), t, 0.3)
    flash(c, 1 - prog(t, 0, 0.35), (10, 12, 28))
    # avatar top-left with talking pulse
    sc, al = pop(t, 0.1, 0.5)
    for k in range(2):
        ring(c, W / 2, 300, 130 + k * 26 + e * 34, 5, (255, 170, 120), al * (0.5 - k * 0.2) * (0.4 + e))
    paste(c, avatar(220), W / 2, 300, sc, al)
    s1, a1 = pop(t, 0.3)
    paste(c, text_sprite("WANT THIS FOR", ANTON, 140, (255, 255, 255), shadow=12), W / 2, 540, s1, a1)
    s2, a2 = pop(t, 0.6)
    paste(c, text_sprite("YOUR BRAND?", ANTON, 170, (255, 160, 190), shadow=12), W / 2, 710, s2, a2)
    cards = [("CHECK MY PROFILE", "@marketingwithprash", 1.6, (255, 138, 61)),
             ("DM ME  /  EMAIL ME", "jakemanson1170@gmail.com", 2.6, (233, 64, 140)),
             ("FREE STRATEGY CALL", "Plan your content · Budget discussed", 4.6, (120, 90, 255))]
    for i, (h1, h2, s, col) in enumerate(cards):
        p = ease_out(prog(t, s, 0.5))
        if p <= 0: continue
        card = card_sprite(h1, h2, col)
        paste(c, card, W / 2 + (1 - p) * 300, 980 + i * 245, alpha=p)
    # final
    s3, a3 = pop(t, 8.6, 0.5)
    pul = 1 + 0.04 * math.sin(t * 6) if t > 9.2 else 1
    paste(c, chip("NEW AD EVERY DAY · FOLLOW", (255, 255, 255), (20, 20, 40), 46), W / 2, 1720, s3 * pul, a3)
    pp = prog(t, 9.4, 0.6)
    paste(c, text_sprite("TikTok  ·  Instagram  ·  YouTube  ·  Facebook", POP_M, 34, (200, 200, 225)), W / 2, 1830, alpha=pp)
    flash(c, prog(t, 12.0, 0.5), (0, 0, 0))
    return c

@functools.lru_cache(maxsize=None)
def card_sprite(h1, h2, col):
    w, h = 900, 200
    img = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((10, 10, 10 + w, 10 + h), radius=36, fill=(255, 255, 255, 28), outline=(255, 255, 255, 70), width=2)
    d.rounded_rectangle((10, 10, 34, 10 + h), radius=12, fill=col)
    t1 = text_sprite(h1, POP_B, 46, col if sum(col) > 400 else (255, 255, 255))
    t1 = text_sprite(h1, POP_B, 46, (255, 255, 255))
    t2 = text_sprite(h2, POP_M, 40, (255, 210, 225) if col == (233, 64, 140) else (215, 215, 240))
    img.alpha_composite(t1, (60 - 40, 30 - 40 + 10))
    img.alpha_composite(t2, (60 - 40, 105 - 40 + 10))
    return img

FUNCS = {"A": scene_A, "B": scene_B, "C": scene_C, "D": scene_D, "E": scene_E}

def render_scene(name):
    dur = SCENES[name]
    n = int(round(dur * FPS))
    tmp = f"/home/claude/vid/scenes/{name}.tmp.mp4"
    out = f"/home/claude/vid/scenes/{name}.mp4"
    os.makedirs("/home/claude/vid/scenes", exist_ok=True)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
    for i in range(n):
        img = FUNCS[name](i / FPS).convert("RGB")
        p.stdin.write(img.tobytes())
    p.stdin.close()
    if p.wait() == 0:
        os.replace(tmp, out)
        print("done", name)

if __name__ == "__main__":
    if sys.argv[1] == "still":
        for spec in sys.argv[2:]:
            name, t = spec.split("@")
            FUNCS[name](float(t)).convert("RGB").save(f"/home/claude/vid/still_{name}_{t}.jpg", quality=88)
    else:
        render_scene(sys.argv[1])
