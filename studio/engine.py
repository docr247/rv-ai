"""Small render engine: Kokoro narration + PIL frames piped to ffmpeg, one file per scene."""
import json, math, os, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.io import wavfile

SR = 24000
FPS = 30
FD = "/usr/share/fonts/opentype/inter/"
_fc = {}
def font(size, w="Bold"):
    k = (size, w)
    if k not in _fc:
        p = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf" if w == "Mono" else FD + f"Inter-{w}.otf"
        _fc[k] = ImageFont.truetype(p, size)
    return _fc[k]

# palette
BG1 = (9, 13, 28); BG2 = (18, 26, 54)
WHITE = (240, 244, 255); GREY = (140, 152, 185); DIM = (60, 72, 105)
C_AI = (64, 140, 255); C_ML = (32, 205, 170); C_DL = (165, 110, 255); C_GEN = (255, 150, 60)
RED = (255, 80, 90); GREEN = (70, 220, 120); YEL = (255, 210, 70)

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x):
    x = clamp(x); return 1 - (1 - x) ** 3
def back(x):
    x = clamp(x); c = 1.7; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
def prog(t, start, dur=0.5): return ease((t - start) / dur)
def mix(c1, c2, a): return tuple(int(c1[i] + (c2[i] - c1[i]) * a) for i in range(3))
def fade(c, a, bg=BG1): return mix(bg, c, clamp(a))

def make_bg(W, H):
    y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None, :]
    r = np.sqrt((x - 0.5) ** 2 + (y - 0.45) ** 2)
    a = clamp_arr(1 - r * 1.4)
    img = np.zeros((H, W, 3), np.float32)
    for i in range(3): img[..., i] = BG1[i] + (BG2[i] - BG1[i]) * a
    g = 60
    img[::g, :, :] += 6; img[:, ::g, :] += 6
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
def clamp_arr(a): return np.clip(a, 0, 1)

def text_c(d, xy, s, f, fill, anchor="mm"):
    d.text(xy, s, font=f, fill=fill, anchor=anchor)

def wrap(s, f, maxw):
    words, lines, cur = s.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if f.getlength(t) <= maxw or not cur: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines

def rrect(d, box, r, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=width)

# ---------------- narration ----------------
_k = None
def kokoro():
    global _k
    if _k is None:
        from kokoro_onnx import Kokoro
        kd = Path(__file__).resolve().parent / ".cache" / "kokoro"
        _k = Kokoro(str(kd / "kokoro-v1.0.onnx"), str(kd / "voices-v1.0.bin"))
    return _k

def trim(x, thr=0.008):
    idx = np.where(np.abs(x) > thr)[0]
    if not len(idx): return x
    return x[max(0, idx[0] - 240): min(len(x), idx[-1] + 720)]

def say(text, voice, speed):
    import hashlib
    cd = Path(__file__).resolve().parent / ".cache" / "tts"; cd.mkdir(parents=True, exist_ok=True)
    p = cd / (hashlib.md5(f"{voice}|{speed}|{text}".encode()).hexdigest() + ".npy")
    if p.exists(): return np.load(p)
    a, _ = kokoro().create(text, voice=voice, speed=speed, lang="en-us")
    a = trim(np.asarray(a, dtype=np.float32)); np.save(p, a); return a

def word_times(cap, start, dur):
    """approximate per-word times by character weight"""
    ws = cap.split()
    wt = [len(w) + 2 + (4 if w[-1] in ",.:;?!" else 0) for w in ws]
    tot = sum(wt); out, t = [], start
    for w, k in zip(ws, wt):
        d = dur * k / tot; out.append((w, t, t + d)); t += d
    return out

def build_audio(scenes, voice, speed, lead=0.45, tail=0.7, gap=0.38):
    """fills scene['dur'], scene['L'] (line start times, local), scene['words']; returns full wav array"""
    chunks = []
    for sc in scenes:
        t = sc.get("lead", lead); L, words = [], []
        parts = [np.zeros(int(t * SR), np.float32)]
        for i, ln in enumerate(sc["lines"]):
            spoken = ln["say"] if isinstance(ln, dict) else ln
            cap = ln.get("cap", spoken) if isinstance(ln, dict) else ln
            a = say(spoken, voice, speed); d = len(a) / SR
            L.append(t); words.append(word_times(cap, t, d))
            parts.append(a); t += d
            g = (ln.get("gap", gap) if isinstance(ln, dict) else gap) if i < len(sc["lines"]) - 1 else sc.get("tail", tail)
            parts.append(np.zeros(int(g * SR), np.float32)); t += g
        audio = np.concatenate(parts)
        n = int(round(len(audio) / SR * FPS)); sc["frames"] = n; sc["dur"] = n / FPS
        audio = np.pad(audio, (0, max(0, int(sc["dur"] * SR) - len(audio))))[: int(sc["dur"] * SR)]
        sc["L"] = L; sc["words"] = words; chunks.append(audio)
        print(f"  voiced {sc['name']}: {sc['dur']:.1f}s", flush=True)
    return np.concatenate(chunks)

def music_bed(dur, vol=0.05):
    """soft synth pad: slow chord changes, gentle pulse"""
    t = np.arange(int(dur * SR)) / SR
    chords = [[220.0, 277.18, 329.63], [196.0, 246.94, 293.66], [174.61, 220.0, 261.63], [196.0, 246.94, 329.63]]
    out = np.zeros_like(t)
    seg = 4.0
    for i, ch in enumerate(chords * int(dur / (seg * 4) + 2)):
        a, b = i * seg, (i + 1) * seg + 1.0
        m = (t >= a) & (t < b)
        if not m.any(): continue
        tt = t[m] - a
        env = np.minimum(1, tt / 1.0) * np.minimum(1, (b - a - tt) / 1.0)
        for f in ch:
            out[m] += env * (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * f * 2 * tt)) / 3
    out *= 0.7 + 0.3 * np.sin(2 * np.pi * t * 2.0) ** 2
    out /= np.abs(out).max() + 1e-9
    fo = np.minimum(1, t / 2) * np.minimum(1, (dur - t) / 2)
    return out * fo * vol

def write_audio(path, voice_wav, dur):
    mus = music_bed(dur)
    n = len(mus); v = np.pad(voice_wav, (0, max(0, n - len(voice_wav))))[:n]
    v = v / (np.abs(v).max() + 1e-9) * 0.85
    wavfile.write(path, SR, (np.clip(v + mus, -1, 1) * 32767).astype(np.int16))

# ---------------- video ----------------
def render_scene(sc, W, H, bg, out, overlay=None, ctx=None):
    tmp = str(out) + ".part.mp4"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
           "-pix_fmt", "yuv420p", tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(sc["frames"]):
        t = f / FPS
        img = bg.copy(); d = ImageDraw.Draw(img)
        sc["draw"](img, d, t, sc)
        if overlay: overlay(img, d, t, sc)
        p.stdin.write(img.tobytes())
    p.stdin.close(); p.wait()
    if p.returncode != 0: raise SystemExit(f"ffmpeg failed on {sc['name']}")
    os.replace(tmp, out)

def still(sc, W, H, bg, t, path, overlay=None):
    img = bg.copy(); d = ImageDraw.Draw(img); sc["draw"](img, d, t, sc)
    if overlay: overlay(img, d, t, sc)
    img.save(path)

def assemble(files, audio, out):
    lst = Path(out).with_suffix(".txt")
    lst.write_text("".join(f"file '{Path(f).resolve()}'\n" for f in files))
    silent = str(out) + ".v.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", silent], check=True)
    tmp = str(out) + ".part.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", silent, "-i", audio, "-map", "0:v", "-map", "1:a",
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", tmp], check=True)
    os.replace(tmp, out); os.remove(silent)

# ---------------- shared drawings ----------------
def nested(d, cx, cy, R, level, t_on, hi=None, scale=1.0, label_size=None):
    """AI > ML > DL > GenAI nested circles. level: how many rings (0-4, can be fractional for grow-in).
    hi: index to highlight (others dimmed)."""
    rings = [("Artificial Intelligence", C_AI, 1.0), ("Machine Learning", C_ML, 0.74),
             ("Deep Learning", C_DL, 0.50), ("Generative AI", C_GEN, 0.27)]
    ls = label_size or int(R * 0.085)
    for i, (name, col, k) in enumerate(rings):
        a = clamp(level - i)
        if a <= 0: break
        r = R * k * (0.6 + 0.4 * back(a)) * scale
        dimk = 1.0 if hi is None or hi == i else 0.35
        oy = cy + (R - R * k) * 0.55 * scale  # rings sit toward the bottom like nested dolls
        fill = fade(mix(BG1, col, 0.16), a * dimk)
        d.ellipse((cx - r, oy - r, cx + r, oy + r), fill=fill, outline=fade(col, a * dimk), width=max(3, int(R * 0.012)))
        fs = ls if i < 3 else int(ls * 0.9)
        f = font(fs, "ExtraBold")
        lines = wrap(name, f, r * 1.5) if i == 3 else [name]
        ty = oy - r + fs * 1.3 if i < 3 else oy - (len(lines) - 1) * fs * 0.55
        for j, s in enumerate(lines):
            text_c(d, (cx, ty + j * fs * 1.1), s, f, fade(col if i < 3 else WHITE, a * dimk))

def chip(d, cx, cy, s, col=GREY, a=1.0, label="MCU"):
    pin = s * 0.08
    for i in range(6):
        o = -s / 2 + s * (i + 0.5) / 6
        for (x0, y0, x1, y1) in [(cx + o - pin / 3, cy - s / 2 - pin * 1.6, cx + o + pin / 3, cy - s / 2),
                                 (cx + o - pin / 3, cy + s / 2, cx + o + pin / 3, cy + s / 2 + pin * 1.6),
                                 (cx - s / 2 - pin * 1.6, cy + o - pin / 3, cx - s / 2, cy + o + pin / 3),
                                 (cx + s / 2, cy + o - pin / 3, cx + s / 2 + pin * 1.6, cy + o + pin / 3)]:
            d.rectangle((x0, y0, x1, y1), fill=fade((190, 195, 210), a))
    rrect(d, (cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2), int(s * 0.08), fill=fade((30, 36, 52), a), outline=fade(col, a), width=4)
    if label: text_c(d, (cx, cy + s * 0.32), label, font(int(s * 0.11), "Bold"), fade(GREY, a))

def netdraw(d, x0, y0, x1, y1, layers, t, a=1.0, cols=None, pulse=True):
    cols = cols or [C_AI, C_ML, C_DL, C_GEN, C_GEN]
    n = len(layers); pts = []
    for i, k in enumerate(layers):
        x = x0 + (x1 - x0) * i / (n - 1)
        pts.append([(x, y0 + (y1 - y0) * (j + 0.5) / k) for j in range(k)])
    ph = (t * 0.6) % 1.0
    for i in range(n - 1):
        for p in pts[i]:
            for q in pts[i + 1]:
                act = pulse and abs(ph * (n - 1) - (i + 0.5)) < 0.5
                d.line((p, q), fill=fade(mix(DIM, cols[i + 1], 0.6 if act else 0.0), a), width=2)
    rr = min(26, (y1 - y0) / max(layers) * 0.28)
    for i, L in enumerate(pts):
        act = pulse and abs(ph * (n - 1) - i) < 0.5
        for (x, y) in L:
            d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=fade(cols[i] if act else mix(BG2, cols[i], 0.5), a),
                      outline=fade(cols[i], a), width=3)
    return pts

def brand_logo(d, cx, cy, size, a=1.0):
    """RV.AI wordmark: white RV, orange node dot, blue-teal AI"""
    f = font(size, "Black")
    w_rv, w_dot, w_a, w_i = f.getlength("RV"), f.getlength("."), f.getlength("A"), f.getlength("I")
    x = cx - (w_rv + w_dot + w_a + w_i) / 2
    d.text((x, cy), "RV", font=f, fill=fade(WHITE, a), anchor="lm")
    dx = x + w_rv + w_dot / 2; dy = cy + size * 0.26; rr = size * 0.10
    d.ellipse((dx - rr, dy - rr, dx + rr, dy + rr), fill=fade(C_GEN, a))
    d.text((x + w_rv + w_dot, cy), "A", font=f, fill=fade(C_AI, a), anchor="lm")
    d.text((x + w_rv + w_dot + w_a, cy), "I", font=f, fill=fade(C_ML, a), anchor="lm")
