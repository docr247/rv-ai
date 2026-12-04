"""RV.AI episode thumbnail (1280x720 JPEG, under 2 MB).

Usage:
  python thumbnail.py --ep 7 --track M --lines "Matrix" "Multiplication" "by hand" \
      --pill "The trick in 60 seconds" --out out/ep007_thumb.jpg

The last headline line is drawn in the track colour. Keep 2-3 short lines (max ~12 characters each).
The right side gets a motif for the track: T nested rings, M sigma, S curve, N/F network, H chip, P gears.
"""
import argparse, math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FD = "/usr/share/fonts/opentype/inter/"
def F(sz, w="Black"): return ImageFont.truetype(FD + f"Inter-{w}.otf", int(sz))
BG1 = (7, 10, 24); BG2 = (20, 28, 62)
WHITE = (242, 246, 255); YEL = (255, 210, 70)
C_AI = (64, 140, 255); C_ML = (32, 205, 170); C_DL = (165, 110, 255); C_GEN = (255, 150, 60)
TRACK = {"T": ("THEORY", C_AI), "M": ("MATHS BY HAND", C_ML), "S": ("SIMULATION", YEL), "N": ("FROM SCRATCH", C_DL),
         "F": ("PYTHON LIBRARIES", (95, 179, 255)), "H": ("ON REAL HARDWARE", C_GEN), "P": ("PROJECT BUILD", (255, 107, 129))}
S = 2

def tint(c, a): return tuple(int(BG1[i] + (c[i] - BG1[i]) * a) for i in range(3))

def background(W, H, glow):
    y = np.linspace(0, 1, H)[:, None]; x = np.linspace(0, 1, W)[None, :]
    r = np.sqrt(((x - 0.74) * W / H) ** 2 + (y - 0.5) ** 2)
    a = np.clip(1 - r * 1.1, 0, 1) ** 1.6
    img = np.zeros((H, W, 3), np.float32)
    for i in range(3): img[..., i] = BG1[i] + (BG2[i] - BG1[i]) * a + glow[i] * 0.12 * a ** 2
    g = H // 18; img[::g, :, :] += 5; img[:, ::g, :] += 5
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))

def logo(d, cx, cy, size):
    f = F(size)
    w_rv, w_dot, w_a, w_i = f.getlength("RV"), f.getlength("."), f.getlength("A"), f.getlength("I")
    x = cx - (w_rv + w_dot + w_a + w_i) / 2
    d.text((x, cy), "RV", font=f, fill=WHITE, anchor="lm")
    dx = x + w_rv + w_dot / 2; dy = cy + size * 0.26; rr = size * 0.10
    d.ellipse((dx - rr, dy - rr, dx + rr, dy + rr), fill=C_GEN)
    d.text((x + w_rv + w_dot, cy), "A", font=f, fill=C_AI, anchor="lm")
    d.text((x + w_rv + w_dot + w_a, cy), "I", font=f, fill=C_ML, anchor="lm")

def motif(d, track, col, cx, cy, R):
    lw = 7 * S
    if track == "T":
        for c, k in [(C_AI, 1.0), (C_ML, .74), (C_DL, .5), (C_GEN, .27)]:
            r = R * k; oy = cy + (R - r) * .55
            d.ellipse((cx - r, oy - r, cx + r, oy + r), fill=tint(c, .2), outline=c, width=lw)
    elif track == "M":
        d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=tint(col, .15), outline=col, width=lw)
        d.text((cx, cy - 10 * S), "Σ", font=F(R * 1.25), fill=WHITE, anchor="mm")
    elif track == "S":
        x0, x1, y0, y1 = cx - R, cx + R, cy - R * .8, cy + R * .8
        d.rounded_rectangle((x0, y0, x1, y1), 30 * S, fill=tint(col, .12), outline=col, width=lw // 2)
        pts = [(x0 + 30 * S + (x1 - x0 - 60 * S) * t / 60, cy + R * .45 * math.exp(-((t - 30) / 11) ** 2) * -1.4 + R * .3) for t in range(61)]
        d.line(pts, fill=col, width=lw, joint="curve")
    elif track == "H":
        s = R * 1.3; pin = s * .08
        for i in range(6):
            o = -s / 2 + s * (i + .5) / 6
            for box in [(cx + o - pin / 3, cy - s / 2 - pin * 1.6, cx + o + pin / 3, cy - s / 2), (cx + o - pin / 3, cy + s / 2, cx + o + pin / 3, cy + s / 2 + pin * 1.6),
                        (cx - s / 2 - pin * 1.6, cy + o - pin / 3, cx - s / 2, cy + o + pin / 3), (cx + s / 2, cy + o - pin / 3, cx + s / 2 + pin * 1.6, cy + o + pin / 3)]:
                d.rectangle(box, fill=(190, 195, 210))
        d.rounded_rectangle((cx - s / 2, cy - s / 2, cx + s / 2, cy + s / 2), int(s * .08), fill=(30, 36, 52), outline=col, width=lw)
        d.text((cx, cy), "AI", font=F(s * .32), fill=col, anchor="mm")
    elif track == "P":
        for (ox, oy, r, n) in [(-R * .3, -R * .2, R * .55, 10), (R * .45, R * .45, R * .38, 8)]:
            pts = []
            for k in range(n * 2):
                a = math.pi * k / n; rr = r if k % 2 == 0 else r * .78
                pts.append((cx + ox + rr * math.cos(a), cy + oy + rr * math.sin(a)))
            d.polygon(pts, fill=tint(col, .25), outline=col, width=lw // 2)
            d.ellipse((cx + ox - r * .3, cy + oy - r * .3, cx + ox + r * .3, cy + oy + r * .3), fill=BG1, outline=col, width=lw // 2)
    else:  # N, F: network
        random.seed(3); layers = [3, 5, 5, 2]; pts = []
        for i, k in enumerate(layers):
            x = cx - R + 2 * R * i / 3
            pts.append([(x, cy - R * .85 + 1.7 * R * (j + .5) / k) for j in range(k)])
        for i in range(3):
            for p in pts[i]:
                for q in pts[i + 1]:
                    d.line((p, q), fill=tint(col, .35 + .4 * (random.random() > .7)), width=3 * S)
        for L in pts:
            for (x, y) in L:
                d.ellipse((x - 20 * S, y - 20 * S, x + 20 * S, y + 20 * S), fill=tint(col, .4), outline=col, width=5 * S)

def make(ep, track, lines, pill, out):
    label, col = TRACK[track]
    W, H = 1280 * S, 720 * S
    img = background(W, H, col); d = ImageDraw.Draw(img)
    motif(d, track, col, 960 * S, 345 * S, 265 * S)
    n = len(lines); size = 128
    while size > 60 and max(F(size * S).getlength(l) for l in lines) > 600 * S:
        size -= 4
    y = 300 * S - (n - 1) * (size + 12) * S / 2
    for i, ln in enumerate(lines):
        d.text((60 * S, y), ln, font=F(size * S), fill=col if i == n - 1 else WHITE, anchor="lm", stroke_width=6 * S, stroke_fill=(0, 0, 0))
        y += (size + 12) * S
    if pill:
        f = F(40 * S, "ExtraBold"); w = f.getlength(pill) + 70 * S
        d.rounded_rectangle((60 * S, 525 * S, 60 * S + w, 612 * S), 44 * S, fill=YEL)
        d.text((60 * S + w / 2, 568 * S), pill, font=f, fill=BG1, anchor="mm")
    tag = f"EPISODE {ep}  ·  {label}"; f = F(24 * S, "ExtraBold"); w = f.getlength(tag) + 44 * S
    d.rounded_rectangle((60 * S, 645 * S, 60 * S + w, 695 * S), 25 * S, fill=(0, 0, 0), outline=col, width=3 * S)
    d.text((60 * S + w / 2, 670 * S), tag, font=f, fill=WHITE, anchor="mm")
    logo(d, 960 * S, 678 * S, 46 * S)
    img.resize((1280, 720), Image.LANCZOS).convert("RGB").save(out, quality=90)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ep", type=int, required=True); ap.add_argument("--track", required=True, choices=list(TRACK))
    ap.add_argument("--lines", nargs="+", required=True); ap.add_argument("--pill", default="")
    ap.add_argument("--out", required=True)
    a = ap.parse_args(); make(a.ep, a.track, a.lines, a.pill, a.out); print("saved", a.out)
