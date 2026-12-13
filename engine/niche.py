# Niche: SaaS productivity app (invented brand "Tasklume")
import functools
from PIL import Image, ImageDraw, ImageFilter
from render import LORA, ANTON, POP_B, text_sprite
from icons import fit_box
LINES = {
 "p1": "Hey, I'm Prash! Great software, but nobody sees it? Watch this.",
 "p2": "Say you've built a productivity app. Screenshots don't sell it, a fifteen second story does. Here's the ad I'd make.",
 "a1": "Drowning in tasks?",
 "a2": "Meet Tasklume, the focus planner.",
 "a3": "Plan your whole day in one tap, and get smart reminders before deadlines.",
 "a4": "Thirty percent off the yearly plan. Start your free trial today.",
 "p3": "Then I post for you every single day, with consistency, and quality, so your app keeps showing up in the right feeds.",
 "p4": "Want this for your app? Check my profile, D M me, or email me, it's in the bio! Let's book a call and plan your launch content. Budget? We'll talk!",
}
NICHE_WORD, NICHE_WORD_SIZE = "SAAS APP", 190
BRAND, BRAND_FONT, BRAND_SIZE = "TASKLUME", LORA, 120
PRODUCT_NAME = "Focus Planner"
HANDLE = "tasklume.app"
HOOK, HOOK_SIZE = ("Too many", "tabs open?"), 170
FEATURES = [("cal", "ONE-TAP PLANS"), ("clock", "SMART REMINDERS")]
PROGRESS_LABEL, PROGRESS_STEP = "LAUNCH WEEK", "DAY %d"
OFFER = ("30%", "OFF", "yearly plan", "$96", "$67", "START FREE")
FEED_LIKES, FEED_COMMENTS, FEED_CAPTION = "18.2K", "642", "Your day, finally in one place.  #productivity #saas"
BG_IN, BG_OUT = (236, 240, 255), (84, 96, 230)
GLOOM_IN, GLOOM_OUT = (112, 114, 124), (32, 34, 42)
OFFER_TOP, OFFER_BOTTOM = (98, 86, 240), (40, 34, 140)
INK, ACCENT = (24, 26, 64), (22, 170, 132)
GRID_LABELS = [("NEW FEATURE", (60, 214, 170)), ("MORNING PLAN", (236, 240, 255)), ("FOUNDER TIP", (24, 26, 64)),
               ("FREE TRIAL", (98, 86, 240)), ("USER STORY", (200, 210, 255)), ("FOCUS MODE", (40, 34, 140)), ("HOW IT WORKS", (180, 240, 220))]

@functools.lru_cache(maxsize=None)
def product():
    S = 2; w, h = 640, 1200
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def RR(b, r, col): d.rounded_rectangle([v * S for v in b], radius=r * S, fill=col)
    def E(b, col): d.ellipse([v * S for v in b], fill=col)
    def T(s, font, size, col, x, y, wght=None, anchor="l"):
        t = text_sprite(s, font, size * S, col, wght=wght)
        px = x * S if anchor == "l" else x * S - t.width / 2
        im.alpha_composite(t, (int(px), int(y * S - t.height / 2)))
    # shadow
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle([v * S for v in (50, 60, 610, 1170)], radius=80 * S, fill=(10, 10, 40, 110))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(22 * S)))
    # phone body + screen
    RR((30, 30, 610, 1150), 84, (30, 32, 44))
    RR((44, 44, 596, 1136), 72, (58, 62, 80))
    RR((54, 54, 586, 1126), 64, (246, 247, 255))
    # header
    RR((54, 54, 586, 300), 64, (98, 86, 240)); d.rectangle([54 * S, 220 * S, 586 * S, 300 * S], fill=(98, 86, 240))
    RR((250, 74, 390, 104), 15, (30, 32, 44))  # notch
    T("TASKLUME", LORA, 40, (255, 255, 255), 320, 160, wght=700, anchor="c")
    T("Today  ·  6 tasks", POP_B, 28, (220, 222, 255), 320, 230, anchor="c")
    # progress ring
    E((440, 330, 560, 450), (220, 224, 250)); d.pieslice([440 * S, 330 * S, 560 * S, 450 * S], -90, 150, fill=(60, 214, 170))
    E((462, 352, 538, 428), (246, 247, 255))
    T("67%", POP_B, 24, (24, 26, 64), 500, 390, anchor="c")
    T("Focus score", POP_B, 30, (24, 26, 64), 90, 370)
    T("4 of 6 done", POP_B, 24, (120, 124, 160), 90, 412)
    # task cards
    tasks = [("Client call prep", True, (60, 214, 170)), ("Review launch copy", True, (98, 86, 240)),
             ("Send invoice", True, (255, 170, 60)), ("Team stand-up", True, (60, 214, 170)),
             ("Write blog draft", False, (98, 86, 240)), ("Plan next week", False, (255, 110, 120))]
    y = 480
    for name, done, col in tasks:
        RR((80, y, 560, y + 88), 22, (255, 255, 255))
        RR((80, y, 92, y + 88), 6, col)
        if done:
            E((110, y + 24, 150, y + 64), (60, 214, 170))
            d.line([(120 * S, (y + 44) * S), (128 * S, (y + 53) * S), (141 * S, (y + 35) * S)], fill=(255, 255, 255), width=5 * S)
        else:
            E((110, y + 24, 150, y + 64), (200, 204, 230)); E((115, y + 29, 145, y + 59), (255, 255, 255))
        T(name, POP_B, 27, (150, 154, 180) if done else (24, 26, 64), 172, y + 44)
        y += 102
    # glossy highlight
    hl = Image.new("RGBA", im.size, (0, 0, 0, 0))
    ImageDraw.Draw(hl).polygon([(60 * S, 60 * S), (330 * S, 60 * S), (60 * S, 600 * S)], fill=(255, 255, 255, 34))
    im.alpha_composite(hl.filter(ImageFilter.GaussianBlur(18 * S)))
    im = im.resize((w, h), Image.LANCZOS)
    return fit_box(im, 480, 980)
