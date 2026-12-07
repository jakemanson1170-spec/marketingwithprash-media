"""Talking-head explainer videos (formats: 'education' and 'services') with the same Prash character + voice.
Reads episode.py (BEATS etc.), writes $WORK/final.mp4 + cover.jpg.  Usage: WORK=... python3 talk.py [--stills]
"""
import os, sys, math, json, subprocess, functools
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw

ENG = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ENG)
WORK = os.environ.setdefault("WORK", "/home/claude/work")
MODELS = os.environ.get("MODELS", "/home/claude/models")
os.makedirs(WORK + "/audio", exist_ok=True)
import episode as EP
import render2 as R2
from render import (W, H, FPS, ANTON, POP_B, POP_M, POP_R, LORA, LORA_I, clamp, prog, ease_out, ease_in_out,
                    text_sprite, paste, blob, ring, chip, flash, pop, vgrad)
from icons import icon

PURPLE = (60, 30, 90); INK = (40, 30, 60)
COLS = [(233, 64, 140), (255, 138, 61), (24, 118, 130), (120, 90, 255), (214, 90, 70), (40, 150, 90)]

# ---------- audio ----------
def tts():
    from kokoro_onnx import Kokoro
    k = Kokoro(f"{MODELS}/kokoro-v1.0.onnx", f"{MODELS}/voices-v1.0.bin")
    lens = []
    for i, b in enumerate(EP.BEATS):
        a, sr = k.create(b["line"], voice="am_puck", speed=1.07, lang="en-us")
        sf.write(f"{WORK}/audio/b{i}.wav", a, sr); lens.append(len(a) / sr)
    return lens

LEAD = 0.35
def timeline(lens):
    durs = [round(LEAD + l + (0.9 if i == len(lens) - 1 else 0.45), 2) for i, l in enumerate(lens)]
    json.dump({"durs": durs}, open(WORK + "/talk_timeline.json", "w"))
    return durs

def load_durs():
    return json.load(open(WORK + "/talk_timeline.json"))["durs"]

# ---------- visuals ----------
def card(w, h, fill=(255, 255, 255, 238), r=34):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), radius=r, fill=fill); return im

@functools.lru_cache(maxsize=None)
def row_card(text, sub, col, num=None, kind=None, w=900, h=150):
    im = card(w, h); d = ImageDraw.Draw(im)
    x0 = 30
    if num is not None:
        d.ellipse((24, h / 2 - 48, 120, h / 2 + 48), fill=col)
        n = text_sprite(str(num), ANTON, 64, (255, 255, 255)); im.alpha_composite(n, (int(72 - n.width / 2), int(h / 2 - n.height / 2)))
        x0 = 140
    elif kind:
        ic = icon(kind, col, 110); im.alpha_composite(ic, (18, int(h / 2 - 55))); x0 = 140
    t = text_sprite(text, POP_B, 44, (30, 20, 40)); im.alpha_composite(t, (x0 - 40, (12 if sub else int(h / 2 - 28)) - 40 + 14))
    if sub:
        s = text_sprite(sub, POP_M, 31, (110, 100, 120)); im.alpha_composite(s, (x0 - 40, 78 - 40 + 8))
    return im

def items_reveal(n, t, dur, start=0.5):
    span = max(0.6, dur - start - 0.8)
    return [ease_out(prog(t, start + i * span / max(1, n), 0.45)) for i in range(n)]

def v_title(c, t, dur, v):
    s, a = pop(t, 0.1, 0.45)
    if v.get("tag"): paste(c, chip(v["tag"], (40, 30, 70), (255, 255, 255), 40), W / 2, 170, s, a)
    y = 330
    for i, ln in enumerate(v["lines"]):
        s, a = pop(t, 0.3 + i * 0.25, 0.45)
        col = PURPLE if i % 2 == 1 else (255, 255, 255)
        size = 150 if len(ln) <= 11 else 120 if len(ln) <= 14 else 96
        paste(c, text_sprite(ln.upper(), ANTON, size, col, shadow=12), W / 2, y, s, a); y += size + 30
    if v.get("sub"):
        p = ease_out(prog(t, 1.0, 0.5)); paste(c, text_sprite(v["sub"], POP_B, 44, (255, 255, 255), shadow=8), W / 2, y + 20, alpha=p)

def v_heading(c, t, text, y=150):
    s, a = pop(t, 0.05, 0.4)
    size = 100 if len(text) <= 16 else 84 if len(text) <= 20 else 70
    paste(c, text_sprite(text.upper(), ANTON, size, (255, 255, 255), shadow=10), W / 2, y, s, a)

def v_steps(c, t, dur, v, numbered=True):
    v_heading(c, t, v["title"])
    its = v["items"]; ps = items_reveal(len(its), t, dur)
    gap = 175 if len(its) <= 4 else 145
    for i, (it, p) in enumerate(zip(its, ps)):
        if p <= 0: continue
        txt, sub = (it if isinstance(it, (list, tuple)) else (it, ""))
        cd = row_card(txt, sub, COLS[i % 6], num=(i + 1) if numbered else None, kind=None if numbered else "check", h=150 if sub else 120)
        paste(c, cd, W / 2 + (1 - p) * 300, 330 + i * gap, alpha=p)

def v_funnel(c, t, dur, v):
    v_heading(c, t, v["title"])
    st = v["stages"]; ps = items_reveal(len(st), t, dur)
    n = len(st)
    for i, ((name, sub), p) in enumerate(zip(st, ps)):
        if p <= 0: continue
        wtop = 900 - i * (560 / n); wbot = 900 - (i + 1) * (560 / n); h = 175
        im = Image.new("RGBA", (W, h + 10), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.polygon([(W / 2 - wtop / 2, 0), (W / 2 + wtop / 2, 0), (W / 2 + wbot / 2, h), (W / 2 - wbot / 2, h)], fill=COLS[i % 6] + (240,))
        tt = text_sprite(name.upper(), ANTON, 64, (255, 255, 255)); im.alpha_composite(tt, (int(W / 2 - tt.width / 2), int(h / 2 - tt.height / 2 - 18)))
        ss = text_sprite(sub, POP_M, 28, (255, 255, 255)); im.alpha_composite(ss, (int(W / 2 - ss.width / 2), int(h / 2 - ss.height / 2 + 34)))
        paste(c, im, W / 2, 330 + i * 185 + (1 - p) * 40, alpha=p)

def v_compare(c, t, dur, v):
    v_heading(c, t, v["title"])
    L, Rr = v["left"], v["right"]
    for side, (head, rows, col, x) in enumerate([(L[0], L[1], (120, 120, 135), W / 2 - 245), (Rr[0], Rr[1], (40, 150, 90), W / 2 + 245)]):
        p0 = ease_out(prog(t, 0.3 + side * 0.4, 0.4))
        cd = card(460, 110, fill=col + (255,)); tt = text_sprite(head.upper(), ANTON, 54, (255, 255, 255)); cd.alpha_composite(tt, (int(230 - tt.width / 2), int(55 - tt.height / 2)))
        paste(c, cd, x, 300, alpha=p0)
        ps = items_reveal(len(rows), t, dur, start=0.8 + side * 0.3)
        for i, (r, p) in enumerate(zip(rows, ps)):
            if p <= 0: continue
            rc = card(460, 120); d = ImageDraw.Draw(rc)
            if side == 0: d.line((30, 40, 70, 80), fill=(220, 70, 70), width=9); d.line((30, 80, 70, 40), fill=(220, 70, 70), width=9)
            else: d.line((28, 62, 46, 82, 76, 40), fill=(40, 170, 90), width=10, joint="curve")
            tt = text_sprite(r, POP_B, 32, (40, 30, 50)); rc.alpha_composite(tt, (50, int(60 - tt.height / 2)))
            paste(c, rc, x, 440 + i * 140, alpha=p)

def v_grid(c, t, dur, v):
    v_heading(c, t, v["title"])
    its = v["items"]; ps = items_reveal(len(its), t, dur, start=0.4)
    for i, ((kind, a, b), p) in enumerate(zip(its, ps)):
        if p <= 0: continue
        cd = card(460, 230); cd.alpha_composite(icon(kind, COLS[i % 6], 96), (24, 22))
        tt = text_sprite(a, POP_B, 34, (30, 20, 40)); cd.alpha_composite(tt, (24 - 40, 128 - 40))
        ss = text_sprite(b, POP_M, 25, (110, 100, 120)); cd.alpha_composite(ss, (24 - 40, 176 - 40))
        x = W / 2 - 245 + (i % 2) * 490; y = 360 + (i // 2) * 250
        paste(c, cd, x, y, scale=0.85 + 0.15 * p, alpha=p)

def v_bars(c, t, dur, v):
    v_heading(c, t, v["title"])
    its = v["items"]; mx = max(x[1] for x in its)
    p = ease_in_out(prog(t, 0.5, max(1.0, dur - 1.5)))
    for i, (lab, val) in enumerate(its):
        y = 340 + i * 150
        bar = Image.new("RGBA", (W, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(bar)
        tt = text_sprite(lab.upper(), POP_B, 40, (255, 255, 255), shadow=4); bar.alpha_composite(tt, (100 - 40, -34))
        d.rounded_rectangle((100, 74, W - 100, 126), radius=26, fill=(255, 255, 255, 90))
        d.rounded_rectangle((100, 74, 100 + max(52, (W - 200) * val / mx * p), 126), radius=26, fill=COLS[i % 6])
        paste(c, bar, W / 2, y + 40)
    if v.get("note"): paste(c, text_sprite(v["note"], POP_M, 28, (255, 255, 255), shadow=4), W / 2, 340 + len(its) * 150 + 20)

def v_calendar(c, t, dur, v):
    v_heading(c, t, v["title"])
    days = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
    labels = v.get("labels", ["Reel", "Tips", "Ad", "BTS", "Reel", "Story", "Recap"])
    for i, dn in enumerate(days):
        s, a = pop(t, 0.4 + i * 0.18, 0.35)
        bx = Image.new("RGBA", (128, 230), (0, 0, 0, 0)); bd = ImageDraw.Draw(bx)
        bd.rounded_rectangle((2, 2, 126, 228), radius=22, fill=(255, 255, 255, 240))
        tt = text_sprite(dn, POP_B, 26, (150, 90, 90)); bx.alpha_composite(tt, (int(64 - tt.width / 2), -22))
        lb = text_sprite(labels[i % len(labels)], POP_M, 22, (90, 80, 110)); bx.alpha_composite(lb, (int(64 - lb.width / 2), 52))
        bd.line((36, 168, 56, 190, 94, 140), fill=(46, 190, 110), width=12, joint="curve")
        paste(c, bx, 120 + i * 140, 470, s, a)
    if v.get("sub"):
        p = ease_out(prog(t, 1.8, 0.5)); paste(c, text_sprite(v["sub"], ANTON, 96, PURPLE, shadow=6), W / 2, 720, alpha=p)

def v_phone(c, t, dur, v):
    v_heading(c, t, v["title"], y=120)
    posted_k = clamp((t - 0.6) / 1.4)
    ph = R2.phone_ui(t, posted_k, v.get("followers", "12.4K"))
    paste(c, ph, W / 2, 640, scale=0.58)

def v_cta(c, t, dur, v):
    s1, a1 = pop(t, 0.1); paste(c, text_sprite(v.get("l1", "WANT THIS FOR"), ANTON, 120, (255, 255, 255), shadow=12), W / 2, 170, s1, a1)
    s2, a2 = pop(t, 0.35); paste(c, text_sprite(v.get("l2", "YOUR BRAND?"), ANTON, 160, PURPLE, shadow=6), W / 2, 320, s2, a2)
    cards = [("CHECK MY PROFILE", "@marketingwithprash", (255, 138, 61)), ("DM ME  /  EMAIL ME", "jakemanson1170@gmail.com", (233, 64, 140)),
             ("BOOK A FREE CALL", "Plan your content  ·  Budget discussed", (120, 90, 255))]
    for i, (h1, h2, col) in enumerate(cards):
        p = ease_out(prog(t, 0.9 + i * 0.9, 0.5))
        if p > 0: paste(c, R2.card2(h1, h2, col), W / 2 + (1 - p) * 300, 520 + i * 190, alpha=p)

VIS = {"title": v_title, "steps": lambda c, t, d, v: v_steps(c, t, d, v, True), "checklist": lambda c, t, d, v: v_steps(c, t, d, v, False),
       "funnel": v_funnel, "compare": v_compare, "grid": v_grid, "bars": v_bars, "calendar": v_calendar, "phone": v_phone, "cta": v_cta}

def beat_frame(i, t):
    durs = load_durs(); dur = durs[i]; b = EP.BEATS[i]; v = b["visual"]
    c = R2.bright_scene(t + i * 7, seed=i)
    big = v["type"] == "title"
    key = f"b{i}"
    R2.TEXT[key] = b["line"]
    wv = math.sin(t * 2.6) * 10
    arm = R2.POSES["wave"] if (i == 0 and t < 1.6) else (R2.POSES["point"] if b.get("gesture") == "point" else R2.POSES["open"] if b.get("gesture") == "open" else R2.POSES["rest"])
    if i == 0 and t < 1.6: wv = math.sin(t * 14) * 26
    ch = R2.char_frame(t, key, LEAD, arm, wave=wv)
    sc = 0.9 if big else 0.62
    top = 1720 - 1180 * sc
    if big: paste(c, blob(270, (255, 255, 255, 110), 30), W / 2, top + 470)
    R2.char_shadow(c, W / 2, 1730, sc * 0.8)
    paste(c, ch, W / 2, top + R2.CH * sc / 2, scale=sc)
    VIS[v["type"]](c, t, dur, v)
    R2.caption(c, key, t, LEAD)
    if i > 0: flash(c, 0.6 * (1 - prog(t, 0, 0.2)))
    if i == len(durs) - 1: flash(c, prog(t, dur - 0.5, 0.5), (0, 0, 0))
    return c

def render_beat(i):
    dur = load_durs()[i]; n = int(round(dur * FPS))
    os.makedirs(WORK + "/scenes", exist_ok=True)
    tmp, out = f"{WORK}/scenes/b{i}.tmp.mp4", f"{WORK}/scenes/b{i}.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
    for f in range(n): p.stdin.write(beat_frame(i, f / FPS).convert("RGB").tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)

def mix(durs):
    SR = 44100; T = sum(durs); Nn = int(SR * T); rng = np.random.default_rng(2)
    mus = np.zeros(Nn); fx = np.zeros(Nn); vo = np.zeros(Nn)
    def tt(d): return np.arange(int(SR * d)) / SR
    def add(buf, sig, at, g=1.0):
        i = int(at * SR); j = min(Nn, i + len(sig))
        if j > i: buf[i:j] += sig[:j - i] * g
    beat = 60 / 104
    prog_ = [(220, 261.6, 329.6), (174.6, 220, 261.6), (261.6, 329.6, 392), (196, 246.9, 293.7)]
    def kick(): x = tt(0.3); f = 50 + 110 * np.exp(-x * 30); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 10)
    def hat(): x = tt(0.05); n = np.diff(rng.standard_normal(len(x)), prepend=0); return n * np.exp(-x * 80) * 0.2
    def pluck(f, d=0.5): x = tt(d); return (np.sin(2 * np.pi * f * x) + 0.3 * np.sin(4 * np.pi * f * x)) * np.exp(-x * 7)
    def pad(f, d): x = tt(d); s = sum(np.sin(2 * np.pi * f * m * x) for m in (1, 1.004, 2.0)) / 3; return s * np.minimum(1, x / 0.5) * np.minimum(1, (d - x) / 0.5)
    t = 0.0; i = 0
    while t < T:
        bar = int(t / (beat * 4)) % 4
        add(mus, kick(), t, 0.7 if i % 2 == 0 else 0.0); add(mus, hat(), t + beat / 2, 0.8)
        add(mus, pluck(prog_[bar][i % 3] * 2), t, 0.12)
        if i % 4 == 0:
            for f in prog_[bar]: add(mus, pad(f, beat * 4), t, 0.08)
        t += beat; i += 1
    def whoosh(d=0.5):
        x = tt(d); n = rng.standard_normal(len(x)); out = np.zeros_like(n); acc = 0
        for k in range(len(n)): acc = acc + (n[k] - acc) * (0.03 + 0.5 * k / len(n)); out[k] = acc
        return out * np.sin(np.pi * x / d) ** 2
    def tick(): x = tt(0.08); return np.sin(2 * np.pi * 1700 * x) * np.exp(-x * 60)
    st = 0.0; Wh = whoosh()
    for k, d in enumerate(durs):
        if k > 0: add(fx, Wh, st - 0.3, 0.5)
        v = EP.BEATS[k]["visual"]; n = len(v.get("items", v.get("stages", [])))
        if n:
            span = max(0.6, d - 0.5 - 0.8)
            for j in range(n): add(fx, tick(), st + 0.5 + j * span / n, 0.5)
        a, sr = sf.read(f"{WORK}/audio/b{k}.wav")
        if sr != SR: x = np.arange(len(a)) / sr; xn = np.arange(int(len(a) * SR / sr)) / SR; a = np.interp(xn, x, a)
        add(vo, a, st + LEAD); st += d
    vo = vo / np.max(np.abs(vo)) * 0.9; vo = np.tanh(vo * 1.6) / np.tanh(1.6)
    env = np.convolve(np.abs(vo), np.ones(2205) / 2205, "same"); env = np.convolve(env, np.ones(8820) / 8820, "same")
    duck = 1 - 0.5 * np.clip(env / (env.max() + 1e-9) * 3, 0, 1)
    mus = mus / np.max(np.abs(mus)) * 0.4 * duck; fx = fx / (np.max(np.abs(fx)) + 1e-9) * 0.35
    m = vo + mus + fx; k = int(0.6 * SR); m[-k:] *= np.linspace(1, 0, k); m = m / np.max(np.abs(m)) * 0.95
    sf.write(WORK + "/mix.wav", np.stack([m, m], 1), SR)

def mux(n):
    with open(WORK + "/list.txt", "w") as f:
        for i in range(n): f.write(f"file '{WORK}/scenes/b{i}.mp4'\n")
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", WORK + "/list.txt", "-c", "copy", WORK + "/video.mp4"])
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", WORK + "/video.mp4", "-i", WORK + "/mix.wav", "-map", "0:v", "-map", "1:a",
                           "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", WORK + "/final.mp4"])
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-ss", "1.8", "-i", WORK + "/final.mp4", "-frames:v", "1", "-q:v", "2", WORK + "/cover.jpg"])

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "beat":
        render_beat(int(sys.argv[2])); sys.exit(0)
    lens = tts(); durs = timeline(lens)
    print("beats", durs, "total", round(sum(durs), 1))
    if "--stills" in sys.argv:
        ims = [beat_frame(i, min(durs[i] - 0.3, max(1.2, durs[i] * 0.8))).convert("RGB").resize((360, 640)) for i in range(len(durs))]
        s = Image.new("RGB", (360 * len(ims), 640))
        for i, im in enumerate(ims): s.paste(im, (i * 360, 0))
        s.save(WORK + "/contact.jpg", quality=88); print("stills ->", WORK + "/contact.jpg"); sys.exit(0)
    procs = [subprocess.Popen([sys.executable, __file__, "beat", str(i)], cwd=ENG, env=dict(os.environ)) for i in range(len(durs))]
    for p in procs: p.wait()
    for i in range(len(durs)): assert os.path.exists(f"{WORK}/scenes/b{i}.mp4"), f"beat {i} failed"
    mix(durs); mux(len(durs)); print("DONE", WORK + "/final.mp4")
