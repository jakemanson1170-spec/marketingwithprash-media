# Niche: Perfume (invented brand "Noctara")
import functools
from PIL import Image, ImageDraw, ImageFilter
from render import LORA, ANTON, POP_B, text_sprite
from icons import fit_box
LINES = {
 "p1": "Hey, I'm Prash! You can't smell a perfume through a screen. So how do you sell it?",
 "p2": "Say you run a perfume brand. You sell a feeling, not a bottle. Here's the ad I'd make for you.",
 "a1": "Forgettable scent?",
 "a2": "Meet Noctara Midnight Eau de Parfum.",
 "a3": "Warm amber and vanilla, made to last from evening into the next morning.",
 "a4": "Fifteen percent off your first bottle. Shop the scent now.",
 "p3": "Then I post for you every single day, with consistency, and quality, so your brand becomes the scent people remember.",
 "p4": "Want this for your brand? Check my profile, D M me, or email me, it's in the bio! Let's book a call and plan your content. Budget? We'll talk!",
}
NICHE_WORD, NICHE_WORD_SIZE = "PERFUME", 190
BRAND, BRAND_FONT, BRAND_SIZE = "NOCTARA", LORA, 130
PRODUCT_NAME = "Midnight Eau de Parfum"
HANDLE = "noctara.scent"
HOOK, HOOK_SIZE = ("Forgettable", "scent?"), 160
FEATURES = [("fire", "WARM AMBER"), ("clock", "LONG LASTING")]
PROGRESS_LABEL, PROGRESS_STEP = "SCENT DIARY", "DAY %d"
OFFER = ("15%", "OFF", "your first bottle", "$88", "$75", "SHOP NOW")
FEED_LIKES, FEED_COMMENTS, FEED_CAPTION = "22.4K", "731", "The scent they remember.  #perfume #fragrance"
BG_IN, BG_OUT = (252, 236, 214), (150, 92, 120)
GLOOM_IN, GLOOM_OUT = (118, 116, 128), (36, 34, 46)
OFFER_TOP, OFFER_BOTTOM = (196, 132, 70), (96, 46, 78)
INK, ACCENT = (64, 30, 52), (214, 150, 60)
GRID_LABELS = [("SCENT NOTES", (252, 226, 190)), ("DATE NIGHT", (96, 46, 78)), ("GIFT IDEA", (232, 190, 140)),
               ("UNBOXING", (240, 214, 220)), ("BEHIND IT", (64, 30, 52)), ("LAYERING TIP", (214, 150, 60)), ("NEW DROP", (200, 150, 180))]

@functools.lru_cache(maxsize=None)
def product():
    S = 2; w, h = 640, 1200
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def T(s, font, size, col, x, y, wght=None):
        t = text_sprite(s, font, size * S, col, wght=wght)
        im.alpha_composite(t, (int(x * S - t.width / 2), int(y * S - t.height / 2)))
    # soft shadow under bottle
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([v * S for v in (90, 1080, 550, 1160)], fill=(30, 10, 30, 130))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(20 * S)))
    # cap (gold, faceted)
    d.rounded_rectangle([v * S for v in (230, 60, 410, 300)], radius=26 * S, fill=(176, 126, 52))
    d.rounded_rectangle([v * S for v in (250, 70, 330, 290)], radius=20 * S, fill=(226, 180, 96))
    d.rounded_rectangle([v * S for v in (268, 80, 296, 280)], radius=12 * S, fill=(252, 226, 160))
    # neck / collar
    d.rectangle([v * S for v in (256, 300, 384, 360)], fill=(140, 96, 40))
    d.rectangle([v * S for v in (256, 300, 384, 316)], fill=(210, 164, 84))
    # glass body (gradient amber -> plum)
    mask = Image.new("L", im.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([v * S for v in (70, 350, 570, 1100)], radius=70 * S, fill=255)
    grad = Image.new("RGBA", im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(grad)
    for y in range(350 * S, 1100 * S):
        k = (y - 350 * S) / (750 * S)
        gd.line([(0, y), (w * S, y)], fill=(int(222 - 120 * k), int(150 - 100 * k), int(84 + 10 * k), 245))
    body = Image.new("RGBA", im.size, (0, 0, 0, 0)); body.paste(grad, (0, 0), mask)
    im.alpha_composite(body)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([v * S for v in (70, 350, 570, 1100)], radius=70 * S, outline=(255, 236, 200), width=6 * S)
    d.rounded_rectangle([v * S for v in (100, 440, 540, 1070)], radius=52 * S, outline=(255, 220, 170), width=2 * S)
    # label
    d.rounded_rectangle([v * S for v in (150, 620, 490, 860)], radius=18 * S, fill=(250, 242, 228))
    d.rounded_rectangle([v * S for v in (162, 632, 478, 848)], radius=12 * S, outline=(196, 150, 70), width=3 * S)
    T("NOCTARA", LORA, 56, (64, 30, 52), 320, 705, wght=700)
    T("MIDNIGHT", POP_B, 26, (176, 126, 52), 320, 772)
    T("EAU DE PARFUM", POP_B, 20, (120, 80, 100), 320, 812)
    # glossy highlights
    hl = Image.new("RGBA", im.size, (0, 0, 0, 0)); hd = ImageDraw.Draw(hl)
    hd.rounded_rectangle([v * S for v in (110, 390, 160, 1040)], radius=25 * S, fill=(255, 255, 255, 90))
    hd.rounded_rectangle([v * S for v in (500, 420, 520, 700)], radius=10 * S, fill=(255, 255, 255, 60))
    im.alpha_composite(hl.filter(ImageFilter.GaussianBlur(8 * S)))
    im = im.resize((w, h), Image.LANCZOS)
    return fit_box(im, 480, 980)
