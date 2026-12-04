import math, sys
from pathlib import Path
import sys as _s; from pathlib import Path as _P; _s.path.insert(0, str(_P(__file__).resolve().parent.parent))
from engine import *

W, H = 1080, 1920
OUT = Path(__file__).resolve().parent.parent / "out" / "ep001_short"; OUT.mkdir(parents=True, exist_ok=True)
VOICE, SPEED = "am_puck", 1.12

LINES = [
 {"say": "A.I. Machine learning. Deep learning. Generative A.I.", "cap": "AI. Machine learning. Deep learning. Generative AI.", "gap": 0.25},
 {"say": "Most people think they're the same thing. They're not.", "cap": "Most people think they're the same thing. They're not.", "gap": 0.3},
 {"say": "A.I. is the umbrella. Any machine doing something smart.", "cap": "AI is the umbrella. Any machine doing something smart."},
 {"say": "Machine learning is A.I. that learns the rules from data.", "cap": "Machine learning is AI that learns the rules from data."},
 {"say": "Deep learning is machine learning with many-layered neural networks.", "cap": "Deep learning is machine learning with many-layered neural networks."},
 {"say": "And generative A.I. is deep learning that creates. Text, images, even code.", "cap": "And generative AI is deep learning that creates. Text, images, even code."},
 {"say": "Like nesting dolls. Each one lives inside the last.", "cap": "Like nesting dolls. Each one lives inside the last."},
 {"say": "Full breakdown in R.V. dot A.I., episode one.", "cap": "Full breakdown in RV.AI, Episode 1."},
]

def draw(img, d, t, sc):
    L = sc["L"]
    cur = max([i for i, s in enumerate(L) if t >= s - 0.05] or [0])
    brand_logo(d, 540, 140, 60)
    # 0: four pills
    if cur <= 1:
        pills = [("AI", C_AI, (300, 520)), ("Machine Learning", C_ML, (640, 400)),
                 ("Deep Learning", C_DL, (380, 820)), ("Generative AI", C_GEN, (720, 940))]
        out = prog(t, L[2] - 0.3, 0.3) if len(L) > 2 else 0
        for i, (w, c, (x, y)) in enumerate(pills):
            st = L[0] + i * 0.5
            a = prog(t, st, 0.3) * (1 - out)
            if a <= 0: continue
            s = back((t - st) / 0.4); f = font(int(64 * (0.5 + 0.5 * s)), "ExtraBold"); tw = f.getlength(w)
            wob = math.sin(t * 2 + i) * 8
            rrect(d, (x - tw / 2 - 36, y - 56 + wob, x + tw / 2 + 36, y + 56 + wob), 56, fill=fade(mix(BG1, c, 0.2), a), outline=fade(c, a), width=5)
            text_c(d, (x, y + wob), w, f, fade(WHITE, a))
        a = prog(t, L[1] + 1.2, 0.3) * (1 - out)
        if a > 0:
            text_c(d, (540, 680), "≠", font(int(260 * back((t - L[1] - 1.2) / 0.4)) + 1, "Black"), fade(RED, a))
    # 2-6: nested circles grow
    if cur >= 2:
        lvl = 0.0
        for i in range(4):
            if t > L[2 + i]: lvl = i + prog(t, L[2 + i], 0.6)
        hi = min(cur - 2, 3) if cur <= 5 else None
        z = 1.0 + (0.04 * ease((t - L[6]) / 2) if len(L) > 6 and t > L[6] else 0)
        if cur < 7:
            nested(d, 540, 700, 460 * z, lvl, 0, hi=hi, label_size=50)
    # 5: outputs chips
    if cur == 5:
        for i, s in enumerate(["Text", "Images", "Code"]):
            b = prog(t, L[5] + 2.0 + i * 0.4, 0.3)
            if b <= 0: continue
            x = 540 + (i - 1) * 300
            rrect(d, (x - 120, 1200, x + 120, 1290), 45, fill=fade(mix(BG1, C_GEN, 0.25), b), outline=fade(C_GEN, b), width=4)
            text_c(d, (x, 1245), s, font(46, "Bold"), fade(WHITE, b))
    # 7: end card
    if cur == 7:
        a = prog(t, L[7], 0.4)
        text_c(d, (540, 560), "Full breakdown", font(70, "Bold"), fade(GREY, a))
        brand_logo(d, 540, 720, int(200 * back((t - L[7]) / 0.5)) + 1, a)
        text_c(d, (540, 880), "Episode 1", font(70, "ExtraBold"), fade(C_ML, a))
        text_c(d, (540, 1010), "on the channel", font(52, "SemiBold"), fade(GREY, a))
    # captions: 3-word chunks
    ws = sc["words"][cur]
    idx = 0
    for j, (w, a0, b0) in enumerate(ws):
        if t >= a0: idx = j
    if t > ws[-1][2] + 0.5: return
    c0 = (idx // 3) * 3; chunk = ws[c0:c0 + 3]
    f = font(86, "Black")
    lines = wrap(" ".join(w for w, _, _ in chunk), f, 940)
    y = 1480; k = c0
    for ln in lines:
        tw = f.getlength(ln); x = 540 - tw / 2
        for w in ln.split():
            col = YEL if k == idx else WHITE
            for dx, dy in ((-4, 0), (4, 0), (0, -4), (0, 4), (3, 3), (-3, 3), (3, -3), (-3, -3)):
                d.text((x + dx, y + dy), w, font=f, fill=(0, 0, 0), anchor="lm")
            d.text((x, y), w, font=f, fill=col, anchor="lm"); x += f.getlength(w + " "); k += 1
        y += 104

SC = [dict(name="short", draw=draw, lines=LINES, lead=0.15, tail=1.2, gap=0.3)]

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "full"
    wav = build_audio(SC, VOICE, SPEED)
    sc = SC[0]; bg = make_bg(W, H)
    if mode == "stills":
        for i, s in enumerate(sc["L"]):
            still(sc, W, H, bg, s + 1.6, OUT / f"st_{i}.png")
        sys.exit()
    write_audio(str(OUT / "audio.wav"), wav, sc["dur"])
    render_scene(sc, W, H, bg, OUT / "00.mp4")
    assemble([OUT / "00.mp4"], str(OUT / "audio.wav"), str(OUT / "AI-S001.mp4"))
    print("done", sc["dur"])
