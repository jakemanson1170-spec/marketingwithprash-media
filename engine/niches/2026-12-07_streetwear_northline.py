# Day 2 test niche: streetwear
import functools
from PIL import Image, ImageDraw, ImageFilter
from render import LORA, ANTON, POP_B, text_sprite
from icons import fit_box
LINES = {
 "p1": "Hey, it's Prash again! I make video ads that actually sell.",
 "p2": "Today, let's say you run a streetwear brand. Here's the ad I'd make for you!",
 "a1": "Same old, boring fits?",
 "a2": "Meet the Northline heavyweight hoodie.",
 "a3": "Four hundred G S M cotton, an oversized cut, and a limited drop.",
 "a4": "Get fifteen percent off your first order. Shop the drop.",
 "p3": "And I don't stop at one ad. I post for you every day, with consistency, and quality.",
 "p4": "Want this for your brand? Check my profile, D M me, or email me, it's in the bio! We'll book a quick call and plan your content. Budget? We'll talk!",
}
NICHE_WORD, NICHE_WORD_SIZE = "STREETWEAR", 160
BRAND, BRAND_FONT, BRAND_SIZE = "NORTHLINE", ANTON, 150
PRODUCT_NAME = "Heavyweight Hoodie"
HANDLE = "northline.wear"
HOOK, HOOK_SIZE = ("Same old,", "boring fits?"), 160
FEATURES = [("shield", "400GSM COTTON"), ("star", "OVERSIZED FIT")]
PROGRESS_LABEL, PROGRESS_STEP = "LIMITED DROP", "%d / 7 SIZES SOLD"
OFFER = ("15%", "OFF", "your first order", "$85", "$72", "SHOP THE DROP")
FEED_LIKES, FEED_COMMENTS, FEED_CAPTION = "61.7K", "2,318", "The drop you've been waiting for.  #streetwear #ootd"
BG_IN, BG_OUT = (236, 236, 240), (128, 132, 148)
GLOOM_IN, GLOOM_OUT = (90, 92, 100), (20, 20, 26)
OFFER_TOP, OFFER_BOTTOM = (255, 110, 50), (200, 50, 30)
INK, ACCENT = (28, 28, 34), (255, 90, 40)
AD_MUSIC = "beat"
GRID_LABELS = [("FIT CHECK", (200, 200, 210)), ("NEW DROP", (255, 140, 90)), ("STYLING", (230, 230, 236)),
               ("BEHIND THE SEAMS", (90, 90, 100)), ("RESTOCK", (240, 200, 180)), ("STREET STYLE", (170, 175, 190)), ("SOLD OUT", (40, 40, 48))]

@functools.lru_cache(maxsize=None)
def product():
    S = 2; w, h = 900, 1000
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def P(pts, col): d.polygon([(x * S, y * S) for x, y in pts], fill=col)
    def RR(b, r, col): d.rounded_rectangle([v * S for v in b], radius=r * S, fill=col)
    BODY, DARK, LIGHT = (34, 34, 40), (20, 20, 24), (58, 58, 66)
    # sleeves
    P([(190, 260), (60, 520), (40, 880), (150, 900), (210, 560), (250, 420)], BODY)
    P([(710, 260), (840, 520), (860, 880), (750, 900), (690, 560), (650, 420)], BODY)
    RR((30, 850, 160, 930), 20, DARK); RR((740, 850, 870, 930), 20, DARK)
    # body
    RR((180, 230, 720, 960), 90, BODY)
    RR((190, 900, 710, 985), 24, DARK)
    # hood
    d.ellipse([v * S for v in (280, 60, 620, 380)], fill=BODY)
    d.ellipse([v * S for v in (340, 130, 560, 360)], fill=DARK)
    # drawstrings
    d.line([(410 * S, 330 * S), (400 * S, 520 * S)], fill=(240, 240, 240), width=10 * S)
    d.line([(490 * S, 330 * S), (500 * S, 520 * S)], fill=(240, 240, 240), width=10 * S)
    d.ellipse([v * S for v in (390, 515, 410, 545)], fill=(240, 240, 240)); d.ellipse([v * S for v in (490, 515, 510, 545)], fill=(240, 240, 240))
    # pocket
    P([(300, 700), (600, 700), (640, 880), (260, 880)], LIGHT)
    # chest logo
    t = text_sprite("NORTHLINE", ANTON, 70 * S, (255, 90, 40))
    im.alpha_composite(t, (int(w * S / 2 - t.width / 2), int(560 * S - t.height / 2)))
    # soft highlight
    hl = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(hl).ellipse([v * S for v in (220, 260, 420, 700)], fill=(255, 255, 255, 30))
    im.alpha_composite(hl.filter(ImageFilter.GaussianBlur(40 * S)))
    im = im.resize((w, h), Image.LANCZOS)
    return fit_box(im, 480, 980)
