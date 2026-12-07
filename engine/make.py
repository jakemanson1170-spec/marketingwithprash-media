"""Build one finished promo video from niche.py.
Usage: WORK=/home/claude/work python3 make.py [--stills]
Needs: kokoro models in $MODELS (default /home/claude/models), niche.py importable (same dir or PYTHONPATH).
Outputs: $WORK/final.mp4, $WORK/cover.jpg, $WORK/contact.jpg
"""
import os, sys, json, subprocess
import numpy as np, soundfile as sf

ENG = os.path.dirname(os.path.abspath(__file__))
WORK = os.environ.setdefault("WORK", "/home/claude/work")
MODELS = os.environ.get("MODELS", "/home/claude/models")
os.makedirs(WORK + "/audio", exist_ok=True)
sys.path.insert(0, ENG)
import niche as N

PRASH_VOICE = getattr(N, "PRASH_VOICE", "am_puck")
AD_VOICE = getattr(N, "AD_VOICE", "af_heart")

def tts():
    from kokoro_onnx import Kokoro
    k = Kokoro(f"{MODELS}/kokoro-v1.0.onnx", f"{MODELS}/voices-v1.0.bin")
    lens = {}
    for key, text in N.LINES.items():
        voice, speed = (PRASH_VOICE, 1.07) if key.startswith("p") else (AD_VOICE, 0.98)
        a, sr = k.create(text, voice=voice, speed=speed, lang="en-us")
        sf.write(f"{WORK}/audio/{key}.wav", a, sr)
        lens[key] = len(a) / sr
    return lens

VOSTART = {"S1": ("p1", 0.6), "S2": ("p2", 0.2), "S3": ("a1", 0.3), "S4": ("a2", 0.2), "S5": ("a3", 0.2),
           "S6": ("a4", 0.3), "S7": ("p3", 0.6), "S8": ("p4", 0.3)}
BASE = {"S1": 5.0, "S2": 4.2, "S3": 2.0, "S4": 2.6, "S5": 5.5, "S6": 3.5, "S7": 6.2, "S8": 10.5}
TAIL = {"S1": 0.3, "S2": 0.5, "S3": 0.25, "S4": 0.2, "S5": 0.3, "S6": 0.4, "S7": 0.5, "S8": 0.8}

def timeline(lens):
    scenes, t = [], 0.0
    for s in ["S1", "S2", "S3", "S4", "S5", "S6", "S7", "S8"]:
        key, st = VOSTART[s]
        d = round(max(BASE[s], st + lens[key] + TAIL[s]), 2)
        scenes.append([s, d]); t += d
    json.dump({"scenes": scenes}, open(WORK + "/timeline.json", "w"))
    return scenes

def render(scenes):
    procs = [subprocess.Popen([sys.executable, os.path.join(ENG, "render2.py"), s], cwd=ENG, env=dict(os.environ)) for s, _ in scenes]
    for p in procs: p.wait()
    for s, _ in scenes:
        assert os.path.exists(f"{WORK}/scenes/{s}.mp4"), "scene failed: " + s

def mix(scenes):
    SR = 44100
    starts, t = {}, 0.0
    for s, d in scenes: starts[s] = t; t += d
    T = t; Nn = int(SR * T)
    rng = np.random.default_rng(1)
    mus = np.zeros(Nn); fx = np.zeros(Nn); vo = np.zeros(Nn)
    def tt(d): return np.arange(int(SR * d)) / SR
    def add(buf, sig, at, g=1.0):
        i = int(at * SR); j = min(Nn, i + len(sig))
        if j > i: buf[i:j] += sig[:j - i] * g
    beat = 60 / 112
    def kick(): x = tt(0.35); f = 50 + 120 * np.exp(-x * 30); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 9)
    def clap(): x = tt(0.2); return rng.standard_normal(len(x)) * np.exp(-x * 25) * 0.5
    def hat(): x = tt(0.06); n = np.diff(rng.standard_normal(len(x)), prepend=0); return n * np.exp(-x * 70) * 0.25
    def note(f, d, kind="saw", dec=3.0):
        x = tt(d)
        if kind == "saw": s = sum(np.sin(2 * np.pi * f * k * x) / k for k in range(1, 8)) * 0.5
        elif kind == "pad":
            s = sum(np.sin(2 * np.pi * f * m * x + np.sin(x * 0.7 * m)) for m in (1, 1.003, 0.997, 2.0)) / 4
            return s * np.minimum(1, x / 0.6) * np.minimum(1, (d - x) / 0.6)
        else: s = np.sin(2 * np.pi * f * x) + 0.3 * np.sin(4 * np.pi * f * x)
        return s * np.exp(-x * dec)
    prog = getattr(N, "CHORDS", [(220, 261.6, 329.6), (174.6, 220, 261.6), (261.6, 329.6, 392), (196, 246.9, 293.7)])
    roots = [c[0] / 4 for c in prog]
    def energetic(a, b):
        t = a; i = 0
        while t < b - 0.01:
            add(mus, kick(), t, 0.9)
            if i % 2 == 1: add(mus, clap(), t, 0.5)
            add(mus, hat(), t + beat / 2, 0.8)
            bar = int(t / (beat * 4)) % 4
            add(mus, note(roots[bar] * 2, beat * 0.9, "saw", 4), t + beat / 2, 0.22)
            t += beat; i += 1
        t = a
        while t < b - 0.01:
            bar = int(t / (beat * 4)) % 4
            for f in prog[bar]: add(mus, note(f, beat * 1.5, "saw", 5), t, 0.05)
            t += beat * 2
    def ad_bed(a, b):
        t = a; bar = 0
        while t < b - 0.01:
            d = min(beat * 4, b - t)
            for f in prog[bar % 4]: add(mus, note(f, d + 0.5, "pad"), t, 0.12)
            for k in range(8): add(mus, note(prog[bar % 4][k % 3] * 2, 0.6, "sine", 6), t + k * beat / 2, 0.07)
            if getattr(N, "AD_MUSIC", "soft") == "beat":
                for k in range(4): add(mus, kick(), t + k * beat, 0.6)
            t += beat * 4; bar += 1
    energetic(0, starts["S3"]); ad_bed(starts["S3"], starts["S7"]); energetic(starts["S7"], T)
    def whoosh(d=0.6):
        x = tt(d); n = rng.standard_normal(len(x)); out = np.zeros_like(n); acc = 0
        for k in range(len(n)):
            acc = acc + (n[k] - acc) * (0.02 + 0.5 * (k / len(n))); out[k] = acc
        return out * np.sin(np.pi * x / d) ** 2 * 1.2
    def impact(): x = tt(1.2); return np.sin(2 * np.pi * 45 * x) * np.exp(-x * 4) + rng.standard_normal(len(x)) * np.exp(-x * 12) * 0.3
    def chime(): x = tt(1.5); return sum(np.sin(2 * np.pi * f * x) * np.exp(-x * 3) for f in (1318, 1760, 2637)) / 3
    def tick(): x = tt(0.08); return np.sin(2 * np.pi * 1800 * x) * np.exp(-x * 60)
    def popfx(): x = tt(0.25); f = 300 + 900 * x / 0.25; return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 14)
    W = whoosh()
    for s in ["S2", "S3", "S4", "S5", "S6", "S7", "S8"]: add(fx, W, starts[s] - 0.4, 0.5)
    add(fx, impact(), starts["S4"] + 0.75, 0.5); add(fx, chime(), starts["S4"] + 0.8, 0.2)
    add(fx, tick(), starts["S6"] + 1.9, 0.6)
    add(fx, popfx(), starts["S7"] + 1.15, 0.7); add(fx, chime(), starts["S7"] + 1.6, 0.25)
    for i in range(7): add(fx, tick(), starts["S7"] + 3.7 + i * 0.13, 0.45)
    add(fx, impact(), starts["S7"] + 4.4, 0.35)
    for s in scenes:
        key, st = VOSTART[s[0]]
        a, sr = sf.read(f"{WORK}/audio/{key}.wav")
        if sr != SR:
            x = np.arange(len(a)) / sr; xn = np.arange(int(len(a) * SR / sr)) / SR; a = np.interp(xn, x, a)
        add(vo, a, starts[s[0]] + st)
    vo = vo / np.max(np.abs(vo)) * 0.9; vo = np.tanh(vo * 1.6) / np.tanh(1.6)
    env = np.convolve(np.abs(vo), np.ones(2205) / 2205, "same"); env = np.convolve(env, np.ones(8820) / 8820, "same")
    duck = 1 - 0.55 * np.clip(env / (env.max() + 1e-9) * 3, 0, 1)
    mus = mus / np.max(np.abs(mus)) * 0.55 * duck; fx = fx / np.max(np.abs(fx)) * 0.45
    mixd = vo + mus + fx
    k = int(0.6 * SR); mixd[-k:] *= np.linspace(1, 0, k)
    mixd = mixd / np.max(np.abs(mixd)) * 0.95
    sf.write(WORK + "/mix.wav", np.stack([mixd, mixd], 1), SR)

def mux(scenes):
    with open(WORK + "/list.txt", "w") as f:
        for s, _ in scenes: f.write(f"file '{WORK}/scenes/{s}.mp4'\n")
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", WORK + "/list.txt", "-c", "copy", WORK + "/video.mp4"])
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-i", WORK + "/video.mp4", "-i", WORK + "/mix.wav", "-map", "0:v", "-map", "1:a",
                           "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", WORK + "/final.mp4"])
    # cover: frame from the S1 title moment
    subprocess.check_call(["ffmpeg", "-y", "-loglevel", "error", "-ss", "2.6", "-i", WORK + "/final.mp4", "-frames:v", "1", "-q:v", "2", WORK + "/cover.jpg"])

if __name__ == "__main__":
    lens = tts()
    scenes = timeline(lens)
    print("timeline", scenes, "total", round(sum(d for _, d in scenes), 2))
    if "--stills" in sys.argv:
        subprocess.check_call([sys.executable, os.path.join(ENG, "render2.py"), "still", "S1@3.0", "S2@3.0", "S3@1.2", "S4@2.0", "S5@4.0", "S6@2.2", "S7@2.5", "S8@6"], cwd=ENG)
        print("stills ->", WORK + "/contact.jpg"); sys.exit(0)
    render(scenes); mix(scenes); mux(scenes)
    print("DONE", WORK + "/final.mp4")
