# Niche: gym / fitness studio (invented brand "Forgelane")
import functools
from PIL import Image, ImageDraw, ImageFilter
from render import LORA, ANTON, POP_B, text_sprite
from icons import fit_box
LINES = {
 "p1": "Hey, I'm Prash! Your next gym members are scrolling Reels right now.",
 "p2": "So, let's say you own a fitness studio. Here's the kind of ad I'd make to bring them in!",
 "a1": "Gym feels intimidating?",
 "a2": "Meet Forgelane Starter Membership.",
 "a3": "Small group classes, and coaches who build a plan around your goals, from your very first session.",
 "a4": "Get half off your first month. Book your free intro class today.",
 "p3": "Then I keep your studio in their feed. I post for you every single day, with consistency, and quality.",
 "p4": "Want this for your gym? Check my profile, D M me, or email me, it's in the bio! Let's book a call and plan your content. Budget? We'll talk!",
}
NICHE_WORD, NICHE_WORD_SIZE = "FITNESS", 190
BRAND, BRAND_FONT, BRAND_SIZE = "FORGELANE", ANTON, 120
PRODUCT_NAME = "Starter Membership"
HANDLE = "forgelane.fit"
HOOK, HOOK_SIZE = ("Gym feels", "intimidating?"), 150
FEATURES = [("heart", "SMALL GROUPS"), ("check", "PERSONAL PLAN")]
PROGRESS_LABEL, PROGRESS_STEP = "FIRST WEEK", "DAY %d"
OFFER = ("50%", "OFF", "your first month", "$80", "$40", "BOOK FREE CLASS")
FEED_LIKES, FEED_COMMENTS, FEED_CAPTION = "41.2K", "1,312", "Your first class is on us.  #fitness #gymmotivation"
BG_IN, BG_OUT = (232, 240, 236), (60, 120, 110)
GLOOM_IN, GLOOM_OUT = (104, 106, 110), (30, 32, 36)
OFFER_TOP, OFFER_BOTTOM = (240, 96, 60), (160, 44, 30)
INK, ACCENT = (24, 34, 40), (236, 88, 50)
GRID_LABELS = [("CLASS DAY", (236, 88, 50)), ("COACH TIPS", (200, 226, 218)), ("FORM CHECK", (60, 120, 110)),
               ("MEMBER STORY", (240, 200, 170)), ("BEHIND THE GYM", (36, 46, 54)), ("WARM UP", (232, 240, 236)), ("NEW CLASS", (240, 96, 60))]

@functools.lru_cache(maxsize=None)
def product():
    S = 2; w, h = 820, 1100
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def RR(b, r, col): d.rounded_rectangle([v * S for v in b], radius=r * S, fill=col)
    def E(b, col): d.ellipse([v * S for v in b], fill=col)
    IRON, IRON_D, IRON_L = (44, 52, 58), (26, 30, 34), (92, 104, 112)
    ORANGE = (236, 88, 50)
    # kettlebell handle (thick ring)
    d.ellipse([v * S for v in (230, 60, 590, 470)], outline=IRON_D, width=78 * S)
    d.ellipse([v * S for v in (246, 76, 574, 454)], outline=IRON, width=50 * S)
    # body
    E((120, 300, 700, 900), IRON)
    E((140, 310, 690, 880), IRON)
    # flat base
    RR((240, 840, 580, 905), 20, IRON_D)
    # shading and highlight
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); sd = ImageDraw.Draw(sh)
    sd.ellipse([v * S for v in (430, 380, 720, 900)], fill=(0, 0, 0, 70))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(40 * S)))
    hl = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(hl).ellipse([v * S for v in (200, 360, 340, 640)], fill=(255, 255, 255, 70))
    im.alpha_composite(hl.filter(ImageFilter.GaussianBlur(30 * S)))
    d = ImageDraw.Draw(im)
    # brand band on the bell
    RR((200, 540, 620, 700), 24, ORANGE)
    t = text_sprite("FORGELANE", ANTON, 66 * S, (255, 255, 255))
    im.alpha_composite(t, (int(410 * S - t.width / 2), int(600 * S - t.height / 2)))
    t = text_sprite("STARTER  ·  16 KG", POP_B, 26 * S, (255, 236, 224))
    im.alpha_composite(t, (int(410 * S - t.width / 2), int(665 * S - t.height / 2)))
    # dumbbell lying at the base
    d.rounded_rectangle([v * S for v in (150, 985, 670, 1015)], radius=12 * S, fill=IRON_L)
    for x0, x1 in ((90, 150), (150, 200), (620, 670), (670, 730)):
        big = x0 in (90, 670)
        y0, y1 = (950, 1050) if not big else (965, 1035)
        d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=14 * S, fill=IRON if not big else IRON_D)
    d.rounded_rectangle([v * S for v in (300, 987, 520, 1013)], radius=10 * S, fill=(120, 132, 140))
    im = im.resize((w, h), Image.LANCZOS)
    return fit_box(im, 480, 980)
