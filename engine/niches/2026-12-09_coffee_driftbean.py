# Niche: coffee roaster (invented brand "Driftbean")
import functools
from PIL import Image, ImageDraw, ImageFilter
from render import LORA, ANTON, POP_B, text_sprite
from icons import fit_box
LINES = {
 "p1": "Hey, I'm Prash! Your coffee deserves better than another blurry latte photo.",
 "p2": "So, let's say you run a coffee roastery. Watch me turn one bag of beans into an ad!",
 "a1": "Bitter, boring brew?",
 "a2": "Meet Driftbean Morning Roast.",
 "a3": "Single origin beans, roasted fresh every week, with smooth notes of chocolate and caramel.",
 "a4": "Get twenty percent off your first bag. Order now.",
 "p3": "Then I keep your feed brewing. I post for you every single day, with consistency, and quality.",
 "p4": "Want this for your brand? Check my profile, D M me, or email me, it's in the bio! Let's book a call and plan your content. Budget? We'll talk!",
}
NICHE_WORD, NICHE_WORD_SIZE = "COFFEE", 190
BRAND, BRAND_FONT, BRAND_SIZE = "DRIFTBEAN", LORA, 120
PRODUCT_NAME = "Morning Roast"
HANDLE = "driftbean.coffee"
HOOK, HOOK_SIZE = ("Bitter,", "boring brew?"), 160
FEATURES = [("leaf", "SINGLE ORIGIN"), ("fire", "FRESH ROASTED")]
PROGRESS_LABEL, PROGRESS_STEP = "MORNING RITUAL", "DAY %d"
OFFER = ("20%", "OFF", "your first bag", "$22", "$18", "ORDER NOW")
FEED_LIKES, FEED_COMMENTS, FEED_CAPTION = "37.9K", "1,086", "Your new morning ritual.  #coffee #specialtycoffee"
BG_IN, BG_OUT = (246, 232, 214), (176, 124, 86)
GLOOM_IN, GLOOM_OUT = (110, 104, 100), (36, 32, 30)
OFFER_TOP, OFFER_BOTTOM = (214, 128, 60), (140, 70, 34)
INK, ACCENT = (70, 40, 24), (206, 110, 46)
GRID_LABELS = [("LATTE ART", (236, 212, 186)), ("ROAST DAY", (150, 96, 60)), ("BREW GUIDE", (246, 230, 210)),
               ("ORIGIN STORY", (200, 160, 120)), ("BEHIND THE BAR", (70, 46, 34)), ("TASTING NOTES", (230, 196, 160)), ("NEW ROAST", (214, 128, 60))]

@functools.lru_cache(maxsize=None)
def product():
    S = 2; w, h = 820, 1100
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def RR(b, r, col): d.rounded_rectangle([v * S for v in b], radius=r * S, fill=col)
    def P(pts, col): d.polygon([(x * S, y * S) for x, y in pts], fill=col)
    KRAFT, KDARK, KLIGHT = (196, 150, 104), (160, 116, 76), (220, 182, 140)
    # bag body (stand-up pouch, slightly wider at bottom)
    P([(150, 150), (670, 150), (700, 980), (120, 980)], KRAFT)
    RR((112, 940, 708, 1010), 30, KDARK)
    # crimped top seal
    RR((140, 90, 680, 170), 14, KDARK)
    for x in range(150, 680, 26):
        d.line([(x * S, 96 * S), (x * S, 164 * S)], fill=(140, 100, 64), width=4 * S)
    # side gusset shading
    P([(150, 170), (205, 170), (190, 960), (124, 960)], KDARK)
    P([(615, 170), (670, 170), (696, 960), (630, 960)], KDARK)
    # degassing valve
    d.ellipse([v * S for v in (380, 220, 440, 280)], fill=(60, 50, 44)); d.ellipse([v * S for v in (396, 236, 424, 264)], fill=(110, 96, 86))
    # label
    RR((215, 380, 605, 820), 26, (250, 244, 234))
    RR((215, 380, 605, 470), 26, (70, 40, 24)); d.rectangle([215 * S, 440 * S, 605 * S, 470 * S], fill=(70, 40, 24))
    t = text_sprite("DRIFTBEAN", ANTON, 62 * S, (246, 232, 214))
    im.alpha_composite(t, (int(410 * S - t.width / 2), int(425 * S - t.height / 2)))
    t = text_sprite("MORNING", POP_B, 52 * S, (70, 40, 24))
    im.alpha_composite(t, (int(410 * S - t.width / 2), int(545 * S - t.height / 2)))
    t = text_sprite("ROAST", POP_B, 52 * S, (206, 110, 46))
    im.alpha_composite(t, (int(410 * S - t.width / 2), int(610 * S - t.height / 2)))
    t = text_sprite("SINGLE ORIGIN  ·  250 g", POP_B, 24 * S, (120, 90, 70))
    im.alpha_composite(t, (int(410 * S - t.width / 2), int(700 * S - t.height / 2)))
    # bean icon on label
    for bx, by, ang in ((360, 765, 20), (460, 765, -20)):
        b = Image.new("RGBA", (80 * S, 54 * S), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
        bd.ellipse((0, 0, 80 * S, 54 * S), fill=(96, 56, 32))
        bd.arc((14 * S, 8 * S, 66 * S, 46 * S), 200, 340, fill=(200, 150, 110), width=5 * S)
        b = b.rotate(ang, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(b, (int(bx * S - b.width / 2), int(by * S - b.height / 2)))
    # loose beans at the base
    for bx, by, ang in ((90, 1040, 30), (180, 1065, -15), (650, 1050, 10), (740, 1030, -35), (560, 1075, 45)):
        b = Image.new("RGBA", (90 * S, 60 * S), (0, 0, 0, 0)); bd = ImageDraw.Draw(b)
        bd.ellipse((0, 0, 90 * S, 60 * S), fill=(84, 48, 28))
        bd.arc((16 * S, 10 * S, 74 * S, 50 * S), 200, 340, fill=(160, 110, 76), width=6 * S)
        b = b.rotate(ang, expand=True, resample=Image.BICUBIC)
        im.alpha_composite(b, (int(bx * S - b.width / 2), int(by * S - b.height / 2)))
    # soft highlight
    hl = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(hl).ellipse([v * S for v in (230, 180, 360, 900)], fill=(255, 255, 255, 40))
    im.alpha_composite(hl.filter(ImageFilter.GaussianBlur(40 * S)))
    im = im.resize((w, h), Image.LANCZOS)
    return fit_box(im, 480, 980)
