import math, sys, random
from pathlib import Path
import sys as _s; from pathlib import Path as _P; _s.path.insert(0, str(_P(__file__).resolve().parent.parent))
from engine import *

W, H = 1920, 1080
OUT = Path(__file__).resolve().parent.parent / "out" / "ep001_long"; OUT.mkdir(parents=True, exist_ok=True)
VOICE, SPEED = "am_puck", 1.05

# ---------- scene drawings (img, d, t, sc) ; sc['L'] = line start times ----------
def s_hook(img, d, t, sc):
    L = sc["L"]
    words = [("AI", C_AI, (520, 330)), ("Machine Learning", C_ML, (1400, 300)),
             ("Deep Learning", C_DL, (560, 640)), ("Generative AI", C_GEN, (1380, 660))]
    for i, (w, c, (x, y)) in enumerate(words):
        st = L[0] + i * 0.55
        a = prog(t, st, 0.4); s = back((t - st) / 0.5)
        if a <= 0: continue
        f = font(int(70 * (0.5 + 0.5 * s)), "ExtraBold")
        wob = math.sin(t * 1.5 + i) * 6
        tw = f.getlength(w)
        rrect(d, (x - tw / 2 - 40, y - 60 + wob, x + tw / 2 + 40, y + 60 + wob), 60, fill=fade(mix(BG1, c, 0.2), a), outline=fade(c, a), width=4)
        text_c(d, (x, y + wob), w, f, fade(WHITE, a))
    a = prog(t, L[1], 0.4)
    if a > 0:
        f = font(int(150 * back((t - L[1]) / 0.5) + 1), "Black")
        text_c(d, (960, 480), "≠", f, fade(RED, a))
    a = prog(t, L[2], 0.5)
    if a > 0:
        text_c(d, (960, 860), "One picture explains it all", font(54, "Bold"), fade(YEL, a))

def s_title(img, d, t, sc):
    a = prog(t, 0.1, 0.6); s = back((t - 0.1) / 0.7)
    brand_logo(d, 960, 420, int(220 * (0.6 + 0.4 * s)), a)
    w = 700 * prog(t, 0.5, 0.6)
    d.rectangle((960 - w / 2, 545, 960 + w / 2, 553), fill=C_AI)
    text_c(d, (960, 630), "Episode 1", font(56, "SemiBold"), fade(GREY, prog(t, 0.8)))
    text_c(d, (960, 730), "AI vs ML vs Deep Learning vs GenAI", font(72, "ExtraBold"), fade(C_ML, prog(t, 1.1)))

def card(d, x, y, w, h, title, col, a):
    rrect(d, (x, y, x + w, y + h), 28, fill=fade(mix(BG1, col, 0.12), a), outline=fade(col, a), width=3)
    text_c(d, (x + w / 2, y + h - 50), title, font(40, "Bold"), fade(WHITE, a))

def s_ai(img, d, t, sc):
    L = sc["L"]
    a = prog(t, L[0], 0.6); r = 330 * back((t - L[0]) / 0.7)
    if a > 0:
        d.ellipse((560 - r, 540 - r, 560 + r, 540 + r), fill=fade(mix(BG1, C_AI, 0.16), a), outline=fade(C_AI, a), width=5)
        text_c(d, (560, 500), "Artificial", font(78, "ExtraBold"), fade(C_AI, a))
        text_c(d, (560, 590), "Intelligence", font(78, "ExtraBold"), fade(C_AI, a))
    ex = ["Route planning", "Playing chess", "Understanding speech"]
    for i, e in enumerate(ex):
        st = L[1] + 0.9 + i * 0.7
        a = prog(t, st, 0.45)
        if a <= 0: continue
        x, y = 1060 + 40 * (1 - a), 200 + i * 240
        card(d, x, y, 680, 200, "", C_AI, a)
        text_c(d, (x + 440, y + 100), e, font(40, "Bold"), fade(WHITE, a))
        cx, cy = x + 110, y + 100
        if i == 0:
            pts = [(cx - 60, cy + 40), (cx - 20, cy - 10), (cx + 20, cy + 20), (cx + 60, cy - 40)]
            d.line(pts, fill=fade(C_ML, a), width=8, joint="curve")
            for p in (pts[0], pts[-1]): d.ellipse((p[0] - 12, p[1] - 12, p[0] + 12, p[1] + 12), fill=fade(YEL, a))
        elif i == 1:
            for r_ in range(4):
                for c_ in range(4):
                    col = (220, 225, 235) if (r_ + c_) % 2 == 0 else (60, 70, 95)
                    d.rectangle((cx - 60 + c_ * 30, cy - 60 + r_ * 30, cx - 30 + c_ * 30, cy - 30 + r_ * 30), fill=fade(col, a))
        else:
            for k in range(9):
                hgt = 20 + 60 * abs(math.sin(t * 6 + k * 0.9))
                d.rounded_rectangle((cx - 72 + k * 16, cy - hgt / 2, cx - 62 + k * 16, cy + hgt / 2), 4, fill=fade(C_GEN, a))

CODE = ["# Hand-written rules (1990s chess AI)", "for move in legal_moves(board):",
        "    score = material(board, move)", "    if gives_check(move):", "        score += 50",
        "    if hangs_queen(move):", "        score -= 900", "best = max(scores)"]
def s_rules(img, d, t, sc):
    L = sc["L"]
    a = prog(t, 0.2, 0.5)
    rrect(d, (260, 170, 1660, 800), 30, fill=fade((14, 19, 38), a), outline=fade(DIM, a), width=3)
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse((300 + i * 40, 200, 324 + i * 40, 224), fill=fade(c, a))
    chars = int(max(0, t - 0.6) * 38); n = 0
    f = font(40, "Mono")
    for i, line in enumerate(CODE):
        vis = line[: max(0, min(len(line), chars - n))]; n += len(line)
        col = GREY if line.startswith("#") else (C_ML if "if" in line[:8] else WHITE)
        d.text((320, 270 + i * 62), vis, font=f, fill=fade(col, a))
    a2 = prog(t, L[-1], 0.5)
    if a2 > 0:
        text_c(d, (960, 862), "Humans write the rules", font(60, "ExtraBold"), fade(YEL, a2))

def s_fail(img, d, t, sc):
    L = sc["L"]
    a = prog(t, L[0], 0.5)
    text_c(d, (960, 170), "Cat or dog? Write the rules...", font(66, "ExtraBold"), fade(WHITE, a))
    rules = [("Pointy ears → cat", "huskies have them"), ("Whiskers → cat", "so do dogs"), ("Small → cat", "chihuahuas exist")]
    for i, (r, why) in enumerate(rules):
        st = L[1] + i * 1.1
        a = prog(t, st, 0.4)
        if a <= 0: continue
        y = 330 + i * 190
        rrect(d, (360, y, 1560, y + 140), 24, fill=fade((20, 27, 52), a), outline=fade(DIM, a), width=3)
        d.text((410, y + 70), r, font=font(50, "Bold"), fill=fade(WHITE, a), anchor="lm")
        b = prog(t, st + 0.5, 0.3)
        if b > 0:
            x = 1420; s = 34 * back((t - st - 0.5) / 0.4)
            d.line((x - s, y + 70 - s, x + s, y + 70 + s), fill=fade(RED, b), width=10)
            d.line((x - s, y + 70 + s, x + s, y + 70 - s), fill=fade(RED, b), width=10)
            d.text((1000, y + 70), why, font=font(38, "Medium"), fill=fade(GREY, b), anchor="lm")

def flowrow(d, y, items, cols, a, label, lc):
    text_c(d, (960, y - 110), label, font(48, "ExtraBold"), fade(lc, a))
    boxes = [(380, items[0], cols[0]), (760, items[2], cols[2]), (1540, items[4], cols[4])]
    text_c(d, (570, y), "+", font(80, "Black"), fade(GREY, a))
    text_c(d, (1150, y), "→", font(90, "Black"), fade(GREY, a))
    for x, s, c in boxes:
        rrect(d, (x - 150, y - 65, x + 150, y + 65), 22, fill=fade(mix(BG1, c, 0.2), a), outline=fade(c, a), width=4)
        text_c(d, (x, y), s, font(50, "Bold"), fade(WHITE, a))

def s_ml(img, d, t, sc):
    L = sc["L"]
    a = prog(t, L[0], 0.5)

    flowrow(d, 340, ["Rules", "+", "Data", "→", "Answers"], [YEL, 0, C_AI, 0, GREY], a, "Traditional programming", GREY)
    b = prog(t, L[1], 0.6)
    if b > 0:
        flowrow(d, 760, ["Data", "+", "Answers", "→", "Rules"], [C_AI, 0, GREY, 0, C_ML], b, "Machine learning", C_ML)
    c = prog(t, L[2] + 0.4, 0.4)
    if c > 0:
        x = 1540; r = 200 + 10 * math.sin(t * 4)
        d.rounded_rectangle((x - 175, 760 - 90, x + 175, 760 + 90), 30, outline=fade(YEL, c), width=6)

random.seed(4)
PTS = [(x, 0.55 * x + 0.15 + random.uniform(-0.12, 0.12)) for x in [random.uniform(0.05, 0.95) for _ in range(26)]]
def s_reg(img, d, t, sc):
    L = sc["L"]
    x0, y0, x1, y1 = 360, 180, 1280, 880
    a = prog(t, 0.1, 0.5)
    d.line((x0, y1, x1, y1), fill=fade(GREY, a), width=4); d.line((x0, y0, x0, y1), fill=fade(GREY, a), width=4)
    text_c(d, ((x0 + x1) / 2, y1 + 60), "House size", font(40, "SemiBold"), fade(GREY, a))
    d.text((x0 - 40, y0 - 20), "Price", font=font(40, "SemiBold"), fill=fade(GREY, a), anchor="rm")
    for i, (px, py) in enumerate(PTS):
        b = prog(t, L[0] + 0.5 + i * 0.08, 0.3)
        if b <= 0: continue
        X = x0 + px * (x1 - x0); Y = y1 - py * (y1 - y0); r = 12 * back((t - L[0] - 0.5 - i * 0.08) / 0.35)
        d.ellipse((X - r, Y - r, X + r, Y + r), fill=fade(C_AI, b))
    f = ease((t - L[1]) / 2.5)
    if t > L[1]:
        m = 0.0 + 0.55 * f + 0.25 * math.sin(f * 6) * (1 - f); c0 = 0.45 * (1 - f) + 0.15 * f
        p0 = (x0, y1 - c0 * (y1 - y0)); p1 = (x1, y1 - (m + c0) * (y1 - y0))
        d.line((p0, p1), fill=C_ML, width=8)
        err = sum((py - (m * px + c0)) ** 2 for px, py in PTS) / len(PTS)
        rrect(d, (1380, 300, 1760, 520), 26, fill=(18, 26, 50), outline=DIM, width=3)
        text_c(d, (1570, 360), "error", font(40, "SemiBold"), GREY)
        text_c(d, (1570, 450), f"{err:.3f}", font(80, "ExtraBold"), mix(RED, GREEN, f))
    g = prog(t, L[-1], 0.5)
    if g > 0:
        rrect(d, (1380, 600, 1760, 760), 26, fill=fade(mix(BG1, C_ML, 0.2), g), outline=fade(C_ML, g), width=4)
        text_c(d, (1570, 680), "= the model", font(52, "ExtraBold"), fade(WHITE, g))

def s_dl(img, d, t, sc):
    L = sc["L"]
    a = prog(t, 0.1, 0.5)
    netdraw(d, 300, 200, 1620, 760, [3, 6, 6, 6, 2], t if t > L[0] else 0, a, cols=[C_AI, C_DL, C_DL, C_DL, C_GEN], pulse=t > L[1])
    labels = ["Edges", "Shapes", "Objects"]
    for i, s in enumerate(labels):
        b = prog(t, L[1] + 1.2 + i * 0.6, 0.4)
        if b > 0:
            x = 300 + (1320) * (i + 1) / 4
            rrect(d, (x - 130, 820, x + 130, 900), 40, fill=fade(mix(BG1, C_DL, 0.25), b), outline=fade(C_DL, b), width=3)
            text_c(d, (x, 860), s, font(42, "Bold"), fade(WHITE, b))
    b = prog(t, L[0] + 0.5, 0.5)
    text_c(d, (960, 120), "Deep learning = many-layered neural networks", font(54, "ExtraBold"), fade(C_DL, b))

def s_why(img, d, t, sc):
    L = sc["L"]
    a = prog(t, 0.1, 0.5)
    chip(d, 560, 500, 340, C_GEN, a, label="GPU")
    b = prog(t, L[0] + 1.0, 0.5)
    for i in range(5):
        for j in range(6):
            bb = prog(t, L[0] + 1.0 + (i * 6 + j) * 0.04, 0.3)
            if bb > 0:
                d.rectangle((1150 + j * 70, 300 + i * 70, 1200 + j * 70, 350 + i * 70), fill=fade(mix(C_AI, C_ML, (i + j) / 10), bb))
    text_c(d, (560, 830), "Compute", font(52, "Bold"), fade(WHITE, a))
    text_c(d, (1325, 830), "Big data", font(52, "Bold"), fade(WHITE, b))
    c = prog(t, L[-1] + 0.2, 0.5)
    if c > 0:
        text_c(d, (960, 160), "2012: deep learning takes off", font(66, "ExtraBold"), fade(YEL, c))

def s_gen(img, d, t, sc):
    L = sc["L"]
    b = prog(t, L[0] + 0.3, 0.5)
    if b > 0:
        text_c(d, (960, 150), "Predict  →  Create", font(64, "ExtraBold"), fade(C_GEN, b))
    outs = [("Text", (420, 330)), ("Images", (1500, 330)), ("Audio", (420, 760)), ("Code", (1500, 760))]
    for i, (s, (x, y)) in enumerate(outs):
        st = L[1] + 0.6 + i * 0.5
        c = prog(t, st, 0.4)
        if c <= 0: continue
        d.line(((960, 540), (960 + (x - 960) * c * 0.62, 540 + (y - 540) * c * 0.62)), fill=fade(C_GEN, c), width=5)
        rrect(d, (x - 160, y - 70, x + 160, y + 70), 30, fill=fade((24, 30, 56), c), outline=fade(C_GEN, c), width=3)
        text_c(d, (x, y), s, font(52, "Bold"), fade(WHITE, c))
    a = prog(t, L[0], 0.5)
    rrect(d, (760, 440, 1160, 640), 40, fill=fade(mix(BG1, C_GEN, 0.22), a), outline=fade(C_GEN, a), width=5)
    text_c(d, (960, 510), "Generative", font(54, "ExtraBold"), fade(WHITE, a))
    text_c(d, (960, 575), "model", font(54, "ExtraBold"), fade(WHITE, a))

def s_recap(img, d, t, sc):
    L = sc["L"]
    lvl = 0.0
    for i in range(4):
        if t > L[i + 1]: lvl = i + prog(t, L[i + 1], 0.6)
    hi = None
    for i in range(4):
        if t > L[i + 1]: hi = i
    if t > L[-1] - 0.1 and len(L) > 5: hi = None
    a = prog(t, L[0], 0.4) * (1 - prog(t, L[1] - 0.3, 0.3))
    if a > 0:
        text_c(d, (960, 470), "The one picture", font(int(120 * back((t - L[0]) / 0.5)) + 1, "Black"), fade(YEL, a))
    nested(d, 960, 470, 400, lvl, 0, hi=hi)

def s_edge(img, d, t, sc):
    L = sc["L"]
    a = prog(t, 0.1, 0.5)
    chip(d, 760, 520, 440, C_ML, a, label="STM32")
    if t > L[0] + 1.0:
        b = prog(t, L[0] + 1.0, 0.5)
        netdraw(d, 640, 400, 880, 590, [3, 4, 2], t, b, cols=[C_AI, C_DL, C_GEN])
    c = prog(t, L[1], 0.5)
    if c > 0:
        text_c(d, (1400, 420), "$5", font(int(190 * back((t - L[1]) / 0.5) + 1), "Black"), fade(GREEN, c))
        text_c(d, (1400, 590), "AI on a microcontroller", font(48, "Bold"), fade(WHITE, c))
    e = prog(t, L[-1], 0.5)
    if e > 0:
        text_c(d, (960, 900), "We'll build one later in this series", font(50, "SemiBold"), fade(YEL, e))

def s_outro(img, d, t, sc):
    L = sc["L"]
    a = prog(t, 0.1, 0.5)
    text_c(d, (960, 250), "Next episode", font(52, "SemiBold"), fade(GREY, a))
    text_c(d, (960, 360), "Types of Learning", font(110, "Black"), fade(WHITE, a))
    for i, (s, c) in enumerate([("Supervised", C_AI), ("Unsupervised", C_ML), ("Reinforcement", C_GEN)]):
        b = prog(t, L[0] + 1.3 + i * 0.5, 0.4)
        if b <= 0: continue
        x = 960 + (i - 1) * 520
        rrect(d, (x - 230, 500, x + 230, 600), 50, fill=fade(mix(BG1, c, 0.2), b), outline=fade(c, b), width=4)
        text_c(d, (x, 550), s, font(50, "Bold"), fade(WHITE, b))
    e = prog(t, L[-1], 0.5)
    if e > 0:
        s = 1 + 0.04 * math.sin(t * 6)
        w, h = 260 * s, 60 * s
        rrect(d, (960 - w, 760 - h, 960 + w, 760 + h), int(h), fill=fade((230, 40, 50), e))
        text_c(d, (960, 760), "SUBSCRIBE", font(62, "Black"), fade(WHITE, e))


def s_narrow(img, d, t, sc):
    L = sc["L"]
    a = prog(t, L[0], 0.5)
    rrect(d, (180, 200, 900, 820), 36, fill=fade(mix(BG1, C_AI, 0.12), a), outline=fade(C_AI, a), width=4)
    text_c(d, (540, 280), "Narrow AI", font(76, "ExtraBold"), fade(C_AI, a))
    text_c(d, (540, 360), "One job, done brilliantly", font(40, "Medium"), fade(GREY, a))
    for i, s_ in enumerate(["Translating text", "Face unlock", "Playing chess"]):
        b = prog(t, L[1] + 0.8 + i * 0.6, 0.4)
        if b <= 0: continue
        y = 450 + i * 115
        rrect(d, (290, y, 790, y + 90), 45, fill=fade((22, 30, 58), b), outline=fade(C_AI, b), width=3)
        text_c(d, (540, y + 45), s_, font(42, "Bold"), fade(WHITE, b))
    c = prog(t, L[2], 0.5)
    if c > 0:
        rrect(d, (1020, 200, 1740, 820), 36, fill=fade((16, 20, 40), c), outline=fade(DIM, c), width=4)
        text_c(d, (1380, 280), "General AI", font(76, "ExtraBold"), fade(GREY, c))
        text_c(d, (1380, 360), "Any task a human can do", font(40, "Medium"), fade(GREY, c))
        q = 1 + 0.06 * math.sin(t * 4)
        text_c(d, (1380, 560), "?", font(int(220 * q), "Black"), fade(DIM, c))
        e = prog(t, L[2] + 2.0, 0.4)
        if e > 0:
            rrect(d, (1190, 700, 1570, 780), 40, fill=fade(mix(BG1, RED, 0.25), e), outline=fade(RED, e), width=3)
            text_c(d, (1380, 740), "Not here yet", font(42, "Bold"), fade(WHITE, e))

SEVEN = ["........", ".######.", "......#.", ".....#..", "....#...", "...#....", "...#....", "........"]
def s_digits(img, d, t, sc):
    L = sc["L"]
    a = prog(t, L[0], 0.5); cs = 52; gx, gy = 140, 290
    for r in range(8):
        for c in range(8):
            on = SEVEN[r][c] == "#"
            v = (235 if on else 30) if a > 0 else 0
            b = prog(t, L[0] + 0.3 + (r * 8 + c) * 0.015, 0.2)
            d.rectangle((gx + c * cs, gy + r * cs, gx + c * cs + cs - 4, gy + r * cs + cs - 4), fill=fade((v, v, v), b))
            if t > L[0] + 2.5 and on:
                text_c(d, (gx + c * cs + cs / 2 - 2, gy + r * cs + cs / 2 - 2), "1", font(22, "Bold"), fade((20, 20, 20), prog(t, L[0] + 2.5)))
    text_c(d, (gx + 4 * cs, gy - 60), "Pixel grid (simplified)", font(36, "SemiBold"), fade(GREY, a))
    b = prog(t, L[1], 0.5)
    if b > 0:
        netdraw(d, 640, 280, 1160, 700, [6, 7, 6], t, b, cols=[C_AI, C_DL, C_GEN])
        d.line(((gx + 8 * cs + 10, 490), (620, 490)), fill=fade(GREY, b), width=5)
    scores = [0.02, 0.05, 0.08, 0.03, 0.06, 0.04, 0.02, 0.91, 0.1, 0.07]
    for i, sv in enumerate(scores):
        c = prog(t, L[1] + 1.5 + i * 0.12, 0.4)
        if c <= 0: continue
        y = 230 + i * 55; w = 400 * sv * c
        win = i == 7 and t > L[2]
        d.text((1250, y + 22), str(i), font=font(40, "Bold"), fill=fade(YEL if win else WHITE, c), anchor="mm")
        rrect(d, (1290, y + 4, 1290 + max(8, w), y + 42), 8, fill=fade(GREEN if win else C_DL, c))
    e = prog(t, L[2] + 0.4, 0.5)
    if e > 0:
        text_c(d, (960, 860), "Nobody wrote a rule for \"7\"", font(56, "ExtraBold"), fade(YEL, e))

def s_examples(img, d, t, sc):
    L = sc["L"]
    a = prog(t, L[0], 0.5)
    text_c(d, (960, 140), "Real things in each box", font(64, "ExtraBold"), fade(WHITE, a))
    rows = [("AI", C_AI, "Sat-nav finding the fastest route", "search, no learning"),
            ("Machine Learning", C_ML, "Email spam filter", "trained on labelled emails"),
            ("Deep Learning", C_DL, "Face unlock on your phone", "convolutional neural network"),
            ("Generative AI", C_GEN, "Chatbot writing an essay", "creates new text")]
    for i, (tag, col, ex, why) in enumerate(rows):
        b = prog(t, L[i + 1], 0.45)
        if b <= 0: continue
        y = 250 + i * 175; x = 200 + 60 * (1 - b)
        rrect(d, (x, y, x + 420, y + 130), 65, fill=fade(mix(BG1, col, 0.25), b), outline=fade(col, b), width=4)
        text_c(d, (x + 210, y + 65), tag, font(40, "ExtraBold"), fade(WHITE, b))
        d.text((x + 480, y + 45), ex, font=font(50, "Bold"), fill=fade(WHITE, b), anchor="lm")
        d.text((x + 480, y + 100), why, font=font(36, "Medium"), fill=fade(GREY, b), anchor="lm")

QUIZ = [(1, 2, "Thermostat: heating on below 20°C", "Not really AI: one fixed rule", RED),
        (3, 3, "Music app recommending songs", "Machine learning", C_ML),
        (4, 4, "App that turns a sketch into a photo", "Generative AI", C_GEN)]
def s_quiz(img, d, t, sc):
    L = sc["L"]
    a = prog(t, L[0], 0.4)
    s = back((t - L[0]) / 0.5)
    text_c(d, (960, 150), "QUICK QUIZ", font(int(90 * (0.6 + 0.4 * s)), "Black"), fade(YEL, a))
    if t < L[1]:
        text_c(d, (960, 500), "Pause and guess!", font(80, "ExtraBold"), fade(WHITE, prog(t, L[0] + 0.8)))
    for i, (ql, al, q, ans, col) in enumerate(QUIZ):
        b = prog(t, L[ql], 0.4)
        if b <= 0: continue
        y = 280 + i * 210
        rrect(d, (200, y, 1720, y + 170), 30, fill=fade((18, 25, 50), b), outline=fade(DIM, b), width=3)
        d.text((260, y + 55), f"{i + 1}.  {q}", font=font(48, "Bold"), fill=fade(WHITE, b), anchor="lm")
        reveal = L[al] + (2.6 if al == ql else 0.2)
        c = prog(t, reveal, 0.4)
        if c > 0:
            d.text((310, y + 120), "→ " + ans, font=font(44, "ExtraBold"), fill=fade(col, c), anchor="lm")
        else:
            d.text((310, y + 120), "→ ?", font=font(44, "ExtraBold"), fill=fade(DIM, b), anchor="lm")
    e = prog(t, L[-1], 0.4)
    if e > 0:
        rrect(d, (560, 930 - 70, 1360, 930 - 10), 30, fill=fade(mix(BG1, C_ML, 0.3), e), outline=fade(C_ML, e), width=3)
        text_c(d, (960, 890), "Comment your score!", font(42, "Bold"), fade(WHITE, e))

def s_myth(img, d, t, sc):
    L = sc["L"]
    a = prog(t, L[0], 0.5)
    rrect(d, (160, 220, 860, 760), 36, fill=fade((30, 18, 30), a), outline=fade(RED, a), width=4)
    text_c(d, (510, 300), "MYTH", font(64, "Black"), fade(RED, a))
    text_c(d, (510, 470), "AI thinks", font(70, "ExtraBold"), fade(WHITE, a))
    text_c(d, (510, 560), "like a human", font(70, "ExtraBold"), fade(WHITE, a))
    x_ = prog(t, L[0] + 2.0, 0.3)
    if x_ > 0:
        d.line((260, 380, 760, 680), fill=fade(RED, x_), width=12); d.line((260, 680, 760, 380), fill=fade(RED, x_), width=12)
    b = prog(t, L[1], 0.5)
    if b > 0:
        rrect(d, (1060, 220, 1760, 760), 36, fill=fade(mix(BG1, C_ML, 0.12), b), outline=fade(C_ML, b), width=4)
        text_c(d, (1410, 300), "REALITY", font(64, "Black"), fade(C_ML, b))
        text_c(d, (1410, 470), "y = Wx + b", font(96, "Black"), fade(WHITE, b))
        ops = ["multiply", "add", "adjust to reduce error"]
        for i, o in enumerate(ops):
            c = prog(t, L[1] + 1.4 + i * 0.7, 0.4)
            if c > 0: text_c(d, (1410, 580 + i * 55), o, font(42, "Bold"), fade(GREY, c))
    e = prog(t, L[2] + 1.0, 0.5)
    if e > 0:
        text_c(d, (960, 835), "That's why this series starts with the maths", font(52, "ExtraBold"), fade(YEL, e))

# ---------- script ----------
SCENES = [
 dict(name="hook", draw=s_hook, lines=[
   {"say": "A.I. Machine learning. Deep learning. Generative A.I.", "cap": "AI. Machine learning. Deep learning. Generative AI."},
   {"say": "People use these words like they mean the same thing. They don't.", "cap": "People use these words like they mean the same thing. They don't."},
   {"say": "By the end of this video, you'll see exactly how they fit together, with one simple picture.",
    "cap": "By the end of this video, you'll see exactly how they fit together, with one simple picture."}]),
 dict(name="title", draw=s_title, lines=[{"say": "Welcome to R.V. dot A.I. Episode one.", "cap": "Welcome to RV.AI. Episode 1."}]),
 dict(name="ai", draw=s_ai, lines=[
   {"say": "Let's start with the biggest idea. Artificial intelligence is the umbrella.", "cap": "Let's start with the biggest idea. Artificial intelligence is the umbrella."},
   {"say": "It's any technique that lets a machine do something we'd call intelligent: planning a route, playing chess, or understanding speech.",
    "cap": "It's any technique that lets a machine do something we'd call intelligent: planning a route, playing chess, or understanding speech."}]),
 dict(name="narrow", draw=s_narrow, lines=[
   {"say": "One more idea before we go deeper. Every A.I. you've ever used is what we call narrow A.I.", "cap": "One more idea before we go deeper. Every AI you've ever used is what we call narrow AI"},
   {"say": "It's brilliant at one job, like translating text, unlocking your phone with your face, or playing chess, and useless at everything else.", "cap": "It's brilliant at one job, like translating text, unlocking your phone with your face, or playing chess, and useless at everything else."},
   {"say": "General A.I., a machine that could learn any task a human can, doesn't exist yet. It's still a research goal.", "cap": "General AI, a machine that could learn any task a human can, doesn't exist yet. It's still a research goal."}]),
 dict(name="rules", draw=s_rules, lines=[
   {"say": "Early A.I. was written by hand. Engineers typed in the rules: if this happens, do that.", "cap": "Early AI was written by hand. Engineers typed in the rules: if this happens, do that."},
   {"say": "The chess computers of the nineteen nineties searched millions of moves, scored by rules that people designed.", "cap": "The chess computers of the 1990s searched millions of moves, scored by rules that people designed."}]),
 dict(name="fail", draw=s_fail, lines=[
   {"say": "But some problems are almost impossible to write rules for.", "cap": "But some problems are almost impossible to write rules for."},
   {"say": "Try writing rules that tell a cat from a dog. Pointy ears? Whiskers? Small size? Every rule breaks.", "cap": "Try writing rules that tell a cat from a dog. Pointy ears? Whiskers? Small size? Every rule breaks."}]),
 dict(name="ml", draw=s_ml, lines=[
   {"say": "In normal programming, we give the computer rules and data, and it gives us answers.", "cap": "In normal programming, we give the computer rules and data, and it gives us answers."},
   {"say": "Machine learning flips that around. We give it data and the answers,", "cap": "Machine learning flips that around. We give it data and the answers,"},
   {"say": "and it works out the rules by itself.", "cap": "and it works out the rules by itself."}]),
 dict(name="reg", draw=s_reg, lines=[
   {"say": "Here's a simple example. Show it lots of houses, with their sizes and prices.", "cap": "Here's a simple example. Show it lots of houses, with their sizes and prices."},
   {"say": "It adjusts a line, step by step, until the error is as small as it can get.", "cap": "It adjusts a line, step by step, until the error is as small as it can get."},
   {"say": "That learned line is the model. Now it can predict the price of a house it has never seen.", "cap": "That learned line is the model. Now it can predict the price of a house it has never seen."}]),
 dict(name="dl", draw=s_dl, lines=[
   {"say": "Deep learning is a kind of machine learning that uses neural networks with many layers.", "cap": "Deep learning is a kind of machine learning that uses neural networks with many layers."},
   {"say": "Each layer learns something a little more abstract than the last. First edges, then shapes, then whole objects, like a cat's face.", "cap": "Each layer learns something a little more abstract than the last. First edges, then shapes, then whole objects, like a cat's face."}]),
 dict(name="digits", draw=s_digits, lines=[
   {"say": "Here's a classic example. To a computer, a handwritten digit is just a grid of numbers, one for each pixel's brightness.", "cap": "Here's a classic example. To a computer, a handwritten digit is just a grid of numbers, one for each pixel's brightness."},
   {"say": 'Feed those numbers into the network, layer by layer, and the output gives a score for every digit, from zero to nine.', "cap": 'Feed those numbers into the network, layer by layer, and the output gives a score for every digit, from 0 to 9.'},
   {"say": 'The highest score wins. Nobody ever wrote a rule for what a seven looks like. The network learned it from thousands of examples.', "cap": 'The highest score wins. Nobody ever wrote a rule for what a seven looks like. The network learned it from thousands of examples.'}]),
 dict(name="why", draw=s_why, lines=[
   {"say": "Deep networks are hungry. They need huge amounts of data, and serious computing power.", "cap": "Deep networks are hungry. They need huge amounts of data, and serious computing power."},
   {"say": "That's why deep learning exploded around twenty twelve, when fast graphics cards and big datasets finally came together.", "cap": "That's why deep learning exploded around 2012, when fast graphics cards and big datasets finally came together."}]),
 dict(name="gen", draw=s_gen, lines=[
   {"say": "Generative A.I. lives inside deep learning. Most models predict or classify. Generative models create.", "cap": "Generative AI lives inside deep learning. Most models predict or classify. Generative models create."},
   {"say": "They produce brand new text, images, audio, and even code. Chatbots and image generators are generative A.I.", "cap": "They produce brand new text, images, audio, and even code. Chatbots and image generators are generative AI."}]),
 dict(name="examples", draw=s_examples, lines=[
   {"say": "Let's put real things into each box.", "cap": "Let's put real things into each box."},
   {"say": "A sat-nav finding the fastest route? That's classic A.I. search. No learning needed.", "cap": "A sat-nav finding the fastest route? That's classic AI search. No learning needed."},
   {"say": "Your email spam filter? That's machine learning, trained on millions of labelled emails.", "cap": "Your email spam filter? That's machine learning, trained on millions of labelled emails."},
   {"say": 'Face unlock on your phone? Deep learning, using a convolutional neural network.', "cap": 'Face unlock on your phone? Deep learning, using a convolutional neural network.'},
   {"say": "A chatbot writing an essay for you? That's generative A.I.", "cap": "A chatbot writing an essay for you? That's generative AI"}]),
 dict(name="recap", draw=s_recap, lines=[
   {"say": "So here's the one picture you need.", "cap": "So here's the one picture you need."},
   {"say": "A.I. is the umbrella: machines doing smart things.", "cap": "AI is the umbrella: machines doing smart things."},
   {"say": "Machine learning is A.I. that learns from data.", "cap": "Machine learning is AI that learns from data."},
   {"say": "Deep learning is machine learning with deep neural networks.", "cap": "Deep learning is machine learning with deep neural networks."},
   {"say": "And generative A.I. is deep learning that creates.", "cap": "And generative AI is deep learning that creates."},
   {"say": "Each one sits inside the last, like nesting dolls.", "cap": "Each one sits inside the last, like nesting dolls."}]),
 dict(name="quiz", draw=s_quiz, lines=[
   {"say": 'Now, a quick quiz. Pause the video and guess before I reveal the answer.', "cap": 'Now, a quick quiz. Pause the video and guess before I reveal the answer.'},
   {"say": 'Number one. A thermostat that switches the heating on when it drops below twenty degrees. Is that A.I.?', "cap": 'Number one. A thermostat that switches the heating on when it drops below 20 degrees. Is that AI?'},
   {"say": "Not really. It's one fixed rule. No search, and no learning.", "cap": "Not really. It's one fixed rule. No search, and no learning."},
   {"say": "Number two. A music app that recommends songs based on what you've played. That's machine learning.", "cap": "Number two. A music app that recommends songs based on what you've played. That's machine learning."},
   {"say": "Number three. An app that turns your rough sketch into a realistic photo. That's generative A.I.", "cap": "Number three. An app that turns your rough sketch into a realistic photo. That's generative AI"},
   {"say": 'How many did you get right? Tell me in the comments.', "cap": 'How many did you get right? Tell me in the comments.'}]),
 dict(name="myth", draw=s_myth, lines=[
   {"say": "And let's bust one common myth. A.I. doesn't think or understand the way we do.", "cap": "And let's bust one common myth. AI doesn't think or understand the way we do."},
   {"say": "Under the hood, it's maths. Multiplying numbers, adding them up, and adjusting them, again and again, to reduce the error.", "cap": "Under the hood, it's maths. Multiplying numbers, adding them up, and adjusting them, again and again, to reduce the error."},
   {"say": "That's exactly why this series starts with the maths. Once you see it, the magic disappears, and you can build it yourself.", "cap": "That's exactly why this series starts with the maths. Once you see it, the magic disappears, and you can build it yourself."}]),
 dict(name="edge", draw=s_edge, lines=[
   {"say": "And here's the exciting part for engineers. These models don't only live in giant data centres.", "cap": "And here's the exciting part for engineers. These models don't only live in giant data centres."},
   {"say": "A tiny neural network can run on a five dollar microcontroller.", "cap": "A tiny neural network can run on a $5 microcontroller."},
   {"say": "We'll build one, step by step, later in this series.", "cap": "We'll build one, step by step, later in this series."}]),
 dict(name="outro", draw=s_outro, lines=[
   {"say": "Next up: the types of learning. Supervised, unsupervised, and reinforcement learning.", "cap": "Next up: the types of learning. Supervised, unsupervised, and reinforcement learning."},
   {"say": "Subscribe, so you don't miss it.", "cap": "Subscribe, so you don't miss it."}], tail=1.6),
]

# ---------- overlay: captions + episode tag ----------
def overlay(img, d, t, sc):
    brand_logo(d, 125, 55, 36, 0.8)
    d.text((215, 55), "·  Episode 1", font=font(30, "Bold"), fill=GREY, anchor="lm")
    cur = None
    for i, st in enumerate(sc["L"]):
        if t >= st - 0.05: cur = i
    if cur is None: return
    ws = sc["words"][cur]
    if t > ws[-1][2] + 0.6: return
    f = font(40, "SemiBold")
    lines = wrap(" ".join(w for w, _, _ in ws), f, 1500)
    k = 0; y = 990 - (len(lines) - 1) * 52
    for ln in lines[-2:] if len(lines) > 2 else lines:
        pass
    # show at most two lines: choose the pair containing the current word
    idx = 0
    for j, (w, a, b) in enumerate(ws):
        if t >= a: idx = j
    flat = []; li = 0
    for ln in lines:
        n = len(ln.split()); flat.append((li, li + n)); li += n
    cl = next((j for j, (a, b) in enumerate(flat) if a <= idx < b), len(flat) - 1)
    first = cl - (cl % 2); show = list(range(first, min(first + 2, len(lines))))
    y = 1000 - (len(show) - 1) * 54
    for j in show:
        a, b = flat[j]; words = ws[a:b]
        tw = f.getlength(" ".join(w for w, _, _ in words)); x = 960 - tw / 2
        rrect(d, (x - 24, y - 32, x + tw + 24, y + 30), 14, fill=(5, 8, 18))
        for w, s0, s1 in words:
            col = YEL if s0 <= t < s1 + 0.05 else WHITE
            d.text((x, y), w, font=f, fill=col, anchor="lm"); x += f.getlength(w + " ")
        y += 54

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "full"
    print("voicing...", flush=True)
    wav = build_audio(SCENES, VOICE, SPEED)
    total = sum(s["dur"] for s in SCENES); print(f"total {total:.1f}s", flush=True)
    bg = make_bg(W, H)
    if mode == "stills":
        for sc in SCENES:
            still(sc, W, H, bg, sc["dur"] * 0.8, OUT / f"still_{sc['name']}.png", overlay)
        sys.exit()
    write_audio(str(OUT / "audio.wav"), wav, total)
    files = []
    for i, sc in enumerate(SCENES):
        p = OUT / f"{i:02d}_{sc['name']}.mp4"; render_scene(sc, W, H, bg, p, overlay); files.append(p)
        print("rendered", sc["name"], flush=True)
    assemble(files, str(OUT / "audio.wav"), str(OUT / "AI-L001.mp4"))
    print("done")
