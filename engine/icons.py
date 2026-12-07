"""Generic feature icons (220x220 RGBA, white disc + coloured glyph). kinds:
play cut cal pen star chart bolt heart leaf drop shield clock check fire c(citrus) h(droplet)"""
import math
from PIL import Image, ImageDraw

def icon(kind, col=(235, 120, 80), s=220):
    S = 2; im = Image.new("RGBA", (s * S, s * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = s * S / 2; k = S
    d.ellipse((10 * k, 10 * k, (s - 10) * k, (s - 10) * k), fill=(255, 255, 255, 240))
    w = col
    def P(pts): d.polygon([(c + x * k, c + y * k) for x, y in pts], fill=w)
    def L(pts, wd=10): d.line([(c + x * k, c + y * k) for x, y in pts], fill=w, width=wd * k, joint="curve")
    def E(x0, y0, x1, y1, **kw): d.ellipse((c + x0 * k, c + y0 * k, c + x1 * k, c + y1 * k), **kw)
    if kind == "play":
        d.rounded_rectangle((c - 45 * k, c - 62 * k, c + 45 * k, c + 62 * k), radius=16 * k, outline=w, width=9 * k); P([(-15, -25), (-15, 25), (24, 0)])
    elif kind == "cut":
        E(-55, 10, -15, 50, outline=w, width=9 * k); E(-55, -50, -15, -10, outline=w, width=9 * k); L([(-20, -25), (55, 30)]); L([(-20, 25), (55, -30)])
    elif kind == "cal":
        d.rounded_rectangle((c - 55 * k, c - 45 * k, c + 55 * k, c + 55 * k), radius=12 * k, outline=w, width=9 * k); L([(-55, -15), (55, -15)]); L([(-25, 15), (-5, 35), (30, -2)])
    elif kind == "pen":
        P([(35, -58), (58, -35), (-28, 50), (-55, 56), (-50, 28)])
    elif kind == "star":
        P([(math.cos(-math.pi / 2 + i * math.pi / 5) * (60 if i % 2 == 0 else 26), math.sin(-math.pi / 2 + i * math.pi / 5) * (60 if i % 2 == 0 else 26)) for i in range(10)])
    elif kind == "chart":
        for i, h in enumerate((35, 62, 92)):
            x = -50 + i * 38; d.rounded_rectangle((c + x * k, c + (50 - h) * k, c + (x + 26) * k, c + 50 * k), radius=5 * k, fill=w)
    elif kind == "bolt":
        P([(12, -62), (-38, 8), (-4, 8), (-14, 62), (38, -10), (4, -10)])
    elif kind == "heart":
        E(-50, -40, 0, 10, fill=w); E(0, -40, 50, 10, fill=w); P([(-48, -5), (48, -5), (0, 52)])
    elif kind == "leaf":
        E(-45, -55, 45, 55, fill=w); L([(-30, 45), (30, -40)], 6)
        d.line([(c - 30 * k, c + 45 * k), (c + 30 * k, c - 40 * k)], fill=(255, 255, 255), width=6 * k)
    elif kind in ("drop", "h"):
        E(-40, -5, 40, 55, fill=w if kind == "drop" else (90, 170, 255)); P([(-35, 12), (0, -60), (35, 12)]) if kind == "drop" else d.polygon([(c - 35 * k, c + 12 * k), (c, c - 60 * k), (c + 35 * k, c + 12 * k)], fill=(90, 170, 255))
        E(-20, 15, -6, 35, fill=(230, 245, 255))
    elif kind == "shield":
        P([(0, -60), (50, -40), (45, 15), (0, 60), (-45, 15), (-50, -40)]); L([(-20, 0), (-4, 18), (24, -16)])
        d.line([(c - 20 * k, c), (c - 4 * k, c + 18 * k), (c + 24 * k, c - 16 * k)], fill=(255, 255, 255), width=9 * k, joint="curve")
    elif kind == "clock":
        E(-55, -55, 55, 55, outline=w, width=9 * k); L([(0, -32), (0, 0), (26, 14)])
    elif kind == "check":
        L([(-40, 0), (-10, 32), (42, -30)], 14)
    elif kind == "fire":
        P([(0, -62), (30, -20), (45, 20), (25, 55), (-25, 55), (-45, 20), (-25, -15), (-10, 5)])
        E(-18, 10, 18, 55, fill=(255, 220, 120))
    elif kind == "c":
        E(-50, -50, 50, 50, fill=(255, 160, 40)); E(-40, -40, 40, 40, fill=(255, 205, 90))
        for i in range(8):
            a = i * math.pi / 4; L([(0, 0), (math.cos(a) * 40, math.sin(a) * 40)], 4)
            d.line([(c, c), (c + math.cos(a) * 40 * k, c + math.sin(a) * 40 * k)], fill=(255, 160, 40), width=4 * k)
    return im.resize((s, s), Image.LANCZOS)

def fit_box(img, bw=480, bh=980):
    """Scale an RGBA product drawing to fit a bw x bh box, bottom-centred, transparent padding (+60px margin like the bottle sprite)."""
    sc = min(bw / img.width, bh / img.height)
    im = img.resize((max(1, int(img.width * sc)), max(1, int(img.height * sc))), Image.LANCZOS)
    out = Image.new("RGBA", (bw + 120, bh + 120), (0, 0, 0, 0))
    out.alpha_composite(im, (int((out.width - im.width) / 2), int(60 + bh - im.height)))
    return out
