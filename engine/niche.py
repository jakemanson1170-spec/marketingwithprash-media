# Niche: burger restaurant (invented brand "Emberbun")
import functools
from PIL import Image, ImageDraw, ImageFilter
from render import LORA, ANTON, POP_B, text_sprite
from icons import fit_box
LINES = {
 "p1": "Hey, I'm Prash! Your burgers taste amazing. Your videos? Let's fix that.",
 "p2": "So, let's say you run a burger restaurant. Here's an ad I'd make to fill your tables!",
 "a1": "Craving something real?",
 "a2": "Meet the Emberbun Smash Combo.",
 "a3": "Fresh beef smashed on a hot grill, plus crispy fries made to order.",
 "a4": "Burger, fries and a drink, just ten dollars this week. Order now.",
 "p3": "Then I post for you every single day, with consistency, and quality, so locals think of you at dinner time.",
 "p4": "Want this for your restaurant? Check my profile, D M me, or email me, it's in the bio! Let's book a call and plan your content. Budget? We'll talk!",
}
NICHE_WORD, NICHE_WORD_SIZE = "BURGER", 190
BRAND, BRAND_FONT, BRAND_SIZE = "EMBERBUN", LORA, 120
PRODUCT_NAME = "Smash Combo"
HANDLE = "emberbun.eats"
HOOK, HOOK_SIZE = ("Hungry", "right now?"), 170
FEATURES = [("fire", "FLAME SMASHED"), ("leaf", "FRESH DAILY")]
PROGRESS_LABEL, PROGRESS_STEP = "BURGER WEEK", "DAY %d"
OFFER = ("$10", "COMBO", "burger + fries + drink", "$15", "$10", "ORDER NOW")
FEED_LIKES, FEED_COMMENTS, FEED_CAPTION = "41.5K", "1,087", "Smashed, stacked, still sizzling.  #burger #foodie"
BG_IN, BG_OUT = (255, 241, 222), (206, 88, 44)
GLOOM_IN, GLOOM_OUT = (118, 112, 108), (38, 34, 32)
OFFER_TOP, OFFER_BOTTOM = (230, 78, 40), (140, 34, 22)
INK, ACCENT = (62, 30, 18), (242, 172, 40)
GRID_LABELS = [("NEW SMASH", (242, 172, 40)), ("CHEESE PULL", (255, 222, 150)), ("ON THE GRILL", (62, 30, 18)),
               ("COMBO DEAL", (230, 78, 40)), ("MEET THE CHEF", (255, 241, 222)), ("FRIDAY NIGHT", (140, 34, 22)), ("REVIEWS", (250, 210, 170))]

@functools.lru_cache(maxsize=None)
def product():
    S = 2; w, h = 900, 1100
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def E(b, col): d.ellipse([v * S for v in b], fill=col)
    def RR(b, r, col): d.rounded_rectangle([v * S for v in b], radius=r * S, fill=col)
    def P(pts, col): d.polygon([(x * S, y * S) for x, y in pts], fill=col)
    BUN, BUN_D, BUN_L = (222, 140, 56), (184, 104, 36), (250, 196, 110)
    # bottom bun
    RR((120, 820, 780, 950), 50, BUN_D); RR((120, 810, 780, 900), 44, BUN)
    # lower patty + cheese
    RR((100, 730, 800, 835), 46, (92, 50, 30)); RR((110, 730, 790, 800), 40, (116, 64, 38))
    P([(110, 722), (790, 722), (760, 760), (700, 800), (650, 752), (520, 790), (440, 750), (300, 808), (250, 756), (140, 770)], (250, 192, 50))
    # upper patty + grill marks
    RR((100, 620, 800, 732), 46, (92, 50, 30)); RR((110, 620, 790, 700), 40, (116, 64, 38))
    for x in range(150, 760, 70):
        d.line([(x * S, 668 * S), ((x + 34) * S, 652 * S)], fill=(76, 40, 22), width=7 * S)
    # upper cheese
    P([(110, 612), (790, 612), (770, 650), (690, 700), (620, 646), (470, 692), (380, 644), (250, 700), (200, 650), (130, 662)], (255, 206, 64))
    # tomato
    RR((140, 565, 760, 616), 24, (214, 48, 40)); RR((160, 568, 740, 590), 14, (236, 82, 70))
    # lettuce wave
    pts = [(96, 535)]
    for i in range(15):
        pts.append((110 + i * 49, 588 if i % 2 else 570))
    pts += [(804, 560), (804, 535)]
    P(pts, (110, 182, 70))
    # top bun on its own layer (dome)
    top = Image.new("RGBA", im.size, (0, 0, 0, 0)); td = ImageDraw.Draw(top)
    td.ellipse([v * S for v in (110, 230, 790, 700)], fill=BUN)
    td.rectangle([0, 480 * S, w * S, h * S], fill=(0, 0, 0, 0))
    td.rounded_rectangle([v * S for v in (110, 440, 790, 550)], radius=44 * S, fill=BUN)
    td.rounded_rectangle([v * S for v in (110, 510, 790, 550)], radius=20 * S, fill=BUN_D)
    hl = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(hl).ellipse([v * S for v in (220, 280, 520, 410)], fill=BUN_L + (210,))
    hl = hl.filter(ImageFilter.GaussianBlur(30 * S))
    top.alpha_composite(Image.composite(hl, Image.new("RGBA", im.size, (0, 0, 0, 0)), top.split()[3]))
    for (x, y, a) in [(260, 380, 20), (360, 330, -15), (470, 300, 10), (580, 335, -25), (670, 400, 30),
                      (320, 440, -10), (440, 400, 25), (560, 430, -20), (210, 470, 15), (710, 470, -5), (450, 480, 0)]:
        seed = Image.new("RGBA", (40 * S, 22 * S), (0, 0, 0, 0))
        ImageDraw.Draw(seed).ellipse([0, 0, 40 * S - 1, 22 * S - 1], fill=(255, 244, 214))
        seed = seed.rotate(a, expand=True, resample=Image.BICUBIC)
        top.alpha_composite(seed, (int((x - 20) * S), int((y - 11) * S)))
    # flag pick behind the bun top
    d.line([(450 * S, 320 * S), (450 * S, 60 * S)], fill=(200, 170, 120), width=10 * S)
    P([(458, 60), (780, 60), (740, 125), (780, 190), (458, 190)], (62, 30, 18))
    t = text_sprite("EMBERBUN", LORA, 46 * S, (255, 241, 222), wght=700)
    im.alpha_composite(t, (int(600 * S - t.width / 2), int(125 * S - t.height / 2)))
    im.alpha_composite(top)
    im = im.resize((w, h), Image.LANCZOS)
    return fit_box(im, 480, 980)
