# Niche: real estate agency (invented brand "Larkmoor Homes")
import functools
from PIL import Image, ImageDraw, ImageFilter
from render import LORA, ANTON, POP_B, text_sprite
from icons import fit_box
LINES = {
 "p1": "Hey, I'm Prash! Most home listings get scrolled past. Watch me fix that.",
 "p2": "So, let's say you run a real estate agency. Here's an ad I'd make to bring you more sellers!",
 "a1": "Your home deserves attention.",
 "a2": "Meet Larkmoor Homes Seller Plan.",
 "a3": "Pro photos and video tours, plus a local agent who prices your home right.",
 "a4": "Get a free home valuation this week. Book your call today.",
 "p3": "Then I keep your listings in local feeds. I post for you every single day, with consistency, and quality.",
 "p4": "Want this for your agency? Check my profile, D M me, or email me, it's in the bio! Let's book a call and plan your content. Budget? We'll talk!",
}
NICHE_WORD, NICHE_WORD_SIZE = "REALTY", 190
BRAND, BRAND_FONT, BRAND_SIZE = "LARKMOOR", LORA, 120
PRODUCT_NAME = "Seller Plan"
HANDLE = "larkmoor.homes"
HOOK, HOOK_SIZE = ("Selling", "your home?"), 170
FEATURES = [("play", "VIDEO TOURS"), ("check", "LOCAL PRICING")]
PROGRESS_LABEL, PROGRESS_STEP = "LISTING LAUNCH", "DAY %d"
OFFER = ("FREE", "VALUATION", "for your home", "$250", "$0", "BOOK A CALL")
FEED_LIKES, FEED_COMMENTS, FEED_CAPTION = "36.8K", "942", "Just listed: light, space, a garden.  #realestate #justlisted"
BG_IN, BG_OUT = (238, 242, 236), (70, 104, 92)
GLOOM_IN, GLOOM_OUT = (110, 112, 118), (32, 34, 40)
OFFER_TOP, OFFER_BOTTOM = (54, 112, 96), (22, 56, 50)
INK, ACCENT = (28, 44, 40), (198, 150, 64)
GRID_LABELS = [("JUST LISTED", (198, 150, 64)), ("HOME TOUR", (210, 226, 218)), ("AREA GUIDE", (70, 104, 92)),
               ("SELLER TIPS", (240, 226, 200)), ("MEET THE AGENT", (28, 44, 40)), ("OPEN HOUSE", (238, 242, 236)), ("SOLD STORY", (54, 112, 96))]

@functools.lru_cache(maxsize=None)
def product():
    S = 2; w, h = 900, 1100
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def R(b, col): d.rectangle([v * S for v in b], fill=col)
    def RR(b, r, col): d.rounded_rectangle([v * S for v in b], radius=r * S, fill=col)
    def P(pts, col): d.polygon([(x * S, y * S) for x, y in pts], fill=col)
    WALL, WALL_D = (246, 238, 222), (214, 202, 180)
    ROOF, ROOF_D = (54, 70, 76), (34, 44, 48)
    GREEN, GREEN_D = (92, 150, 104), (60, 112, 76)
    GOLD = (198, 150, 64)
    # lawn
    d.ellipse([v * S for v in (20, 760, 880, 900)], fill=GREEN)
    # chimney
    R((560, 150, 630, 300), (150, 86, 70)); R((550, 136, 640, 160), (120, 66, 54))
    # walls
    R((150, 380, 750, 820), WALL)
    R((600, 380, 750, 820), WALL_D)
    # roof
    P([(100, 400), (450, 120), (800, 400)], ROOF)
    P([(450, 120), (800, 400), (720, 400), (450, 180)], ROOF_D)
    R((90, 396, 810, 420), ROOF_D)
    # attic round window
    d.ellipse([v * S for v in (405, 250, 495, 340)], fill=(255, 226, 150))
    d.ellipse([v * S for v in (405, 250, 495, 340)], outline=(255, 255, 255), width=8 * S)
    # windows with warm light
    for x in (200, 560):
        R((x, 470, x + 130, 600), (255, 224, 140))
        d.rectangle([v * S for v in (x, 470, x + 130, 600)], outline=(255, 255, 255), width=10 * S)
        R((x + 60, 470, x + 70, 600), (255, 255, 255)); R((x, 530, x + 130, 540), (255, 255, 255))
    # door
    RR((390, 600, 510, 820), 14, (64, 104, 92)); d.ellipse([v * S for v in (480, 705, 496, 721)], fill=GOLD)
    R((370, 810, 530, 830), WALL_D)
    # bushes
    for cx in (175, 300, 610, 730):
        d.ellipse([v * S for v in (cx - 60, 760, cx + 60, 850)], fill=GREEN_D)
    # soft light glow
    hl = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(hl).ellipse([v * S for v in (160, 420, 420, 640)], fill=(255, 255, 255, 50))
    im.alpha_composite(hl.filter(ImageFilter.GaussianBlur(40 * S)))
    d = ImageDraw.Draw(im)
    # yard sign
    R((760, 700, 776, 1060), (90, 70, 56))
    R((640, 720, 880, 740), (90, 70, 56))
    RR((640, 760, 880, 930), 16, (255, 255, 255))
    RR((650, 770, 870, 830), 10, GOLD)
    t = text_sprite("LARKMOOR", LORA, 40 * S, (255, 255, 255), wght=700)
    im.alpha_composite(t, (int(760 * S - t.width / 2), int(800 * S - t.height / 2)))
    t = text_sprite("FOR SALE", ANTON, 52 * S, (28, 44, 40))
    im.alpha_composite(t, (int(760 * S - t.width / 2), int(880 * S - t.height / 2)))
    im = im.resize((w, h), Image.LANCZOS)
    return fit_box(im, 480, 980)
