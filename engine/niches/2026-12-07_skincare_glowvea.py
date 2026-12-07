# Reference niche (Day 1). Copy this file to niche.py and change everything for a new niche.
from render import LORA, ANTON, bottle
LINES = {
 "p1": "Hey! I'm Prash! I make scroll-stopping video ads for brands like yours.",
 "p2": "So, let's say you run a skincare brand. Here's an ad I'd make for you!",
 "a1": "Dull, tired skin?",
 "a2": "Meet Glowvea Radiance Serum.",
 "a3": "Vitamin C, plus hyaluronic acid, for a real glow in just seven days.",
 "a4": "Get twenty percent off your first order. Shop now.",
 "p3": "Then, I post it on your page. Every single day. With consistency, and quality.",
 "p4": "Want this for your brand? Check my profile, D M me, or email me, it's in the bio! Let's book a call, plan your content, and start growing. Budget? We'll talk!",
}
NICHE_WORD, NICHE_WORD_SIZE = "SKINCARE", 190
BRAND, BRAND_FONT, BRAND_SIZE = "GLOWVEA", LORA, 130
PRODUCT_NAME = "Radiance Serum"
HANDLE = "glowvea.skin"
HOOK, HOOK_SIZE = ("Dull,", "tired skin?"), 170
FEATURES = [("c", "VITAMIN C"), ("h", "HYALURONIC ACID")]
PROGRESS_LABEL, PROGRESS_STEP = "REAL GLOW IN", "DAY %d"
OFFER = ("20%", "OFF", "your first order", "$36", "$29", "SHOP NOW")
FEED_LIKES, FEED_COMMENTS, FEED_CAPTION = "48.2K", "1,204", "Your glow-up starts here.  #skincare #glow"
BG_IN, BG_OUT = (255, 238, 236), (224, 156, 164)
GLOOM_IN, GLOOM_OUT = (120, 126, 140), (40, 44, 56)
OFFER_TOP, OFFER_BOTTOM = (240, 120, 150), (190, 70, 110)
INK, ACCENT = (120, 60, 56), (214, 90, 70)
GRID_LABELS = [("GRWM", (244, 214, 200)), ("BEFORE / AFTER", (230, 190, 190)), ("ROUTINE", (250, 230, 220)),
               ("REVIEW", (236, 200, 206)), ("NIGHT CARE", (120, 80, 100)), ("TIPS", (250, 220, 200)), ("NEW DROP", (232, 170, 180))]
def product():
    return bottle(1.0)
