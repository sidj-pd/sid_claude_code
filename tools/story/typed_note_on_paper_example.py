import math, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D, FD = sys.argv[1], sys.argv[2]
SLAB = f"{FD}/package/files/alfa-slab-one-latin-400-normal.woff"
TYPE = f"{D}/package/files/special-elite-latin-400-normal.woff"
TEAL, CREAM, YEL, DARK = (30,110,118), (250,240,215), (255,200,40), (40,22,10)
img = Image.open(f"{D}/base.jpg").convert("RGBA"); W, H = img.size

# soft shade at the top so the headline reads over the buildings
g = Image.new("L", (1, H))
for y in range(H): g.putpixel((0, y), int(130 * max(0, 1 - y / 760)))
sh = Image.new("RGBA", (W, H), (15, 10, 5, 255)); sh.putalpha(g.resize((W, H))); img = Image.alpha_composite(img, sh)

def text_layer(txt, size, fill, stroke, sw, shadow=True, font=SLAB):
    f = ImageFont.truetype(font, size); l, t, r, b = f.getbbox(txt, stroke_width=sw)
    lay = Image.new("RGBA", (r - l + 40, b - t + 40), (0,0,0,0))
    if shadow:
        s = Image.new("RGBA", lay.size, (0,0,0,0))
        ImageDraw.Draw(s).text((28 - l, 31 - t), txt, font=f, fill=(0,0,0,170), stroke_width=sw, stroke_fill=(0,0,0,170))
        lay = Image.alpha_composite(lay, s.filter(ImageFilter.GaussianBlur(5)))
    ImageDraw.Draw(lay).text((20 - l, 20 - t), txt, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke)
    return lay

def paste_center(layer, cy, angle=0):
    if angle: layer = layer.rotate(angle, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(layer, ((W - layer.width) // 2, int(cy - layer.height / 2)))

# teal banner naming the episode
bt = text_layer("EPISODE 16 · CROCODILE'S REAL TEARS", 54, CREAM, TEAL, 0, shadow=False)
bw, bh = bt.width + 80, bt.height + 34
ban = Image.new("RGBA", (bw + 40, bh + 40), (0,0,0,0)); bd = ImageDraw.Draw(ban)
bd.rounded_rectangle((22, 28, bw + 22, bh + 28), 20, fill=(0,0,0,140)); ban = ban.filter(ImageFilter.GaussianBlur(6)); bd = ImageDraw.Draw(ban)
bd.rounded_rectangle((12, 12, bw + 12, bh + 12), 20, fill=TEAL, outline=CREAM, width=6)
ban.alpha_composite(bt, (12 + (bw - bt.width) // 2, 12 + (bh - bt.height) // 2))
paste_center(ban, 330, angle=2)

# yellow headline with burst lines
hl = text_layer("500K VIEWS", 160, YEL, DARK, 13)
paste_center(hl, 520, -2)
d = ImageDraw.Draw(img)
for side in (-1, 1):
    cx, cy = W // 2 + side * (hl.width // 2 - 4), 520
    for a in (-35, 0, 35):
        ang = math.radians(a + (0 if side > 0 else 180))
        p1 = (cx + math.cos(ang) * 22, cy + math.sin(ang) * 22); p2 = (cx + math.cos(ang) * 70, cy + math.sin(ang) * 70)
        d.line((*p1, *p2), fill=DARK, width=20); d.line((*p1, *p2), fill=YEL, width=11)

# typed note on the blank sheet, warped onto the paper's corners
PW, PH = 1000, 1180
sheet = Image.new("RGBA", (PW, PH), (0,0,0,0)); sd = ImageDraw.Draw(sheet)
f1 = ImageFont.truetype(TYPE, 122); f2 = ImageFont.truetype(TYPE, 80)
ink = (38, 32, 30, 235)
lines = [("Thank you.", f1, 80), ("Ramanna will keep", f2, 300), ("typing the complaints", f2, 410), ("nobody listens to.", f2, 520)]
for txt, f, y in lines:
    w = sd.textlength(txt, font=f); sd.text(((PW - w) / 2, y), txt, font=f, fill=ink)
sd.line((PW/2 - 170, 240, PW/2 + 170, 240), fill=(38,32,30,150), width=3)
# paper corners in the photo: TL, TR, BR, BL
quad = [(452, 1098), (946, 1106), (937, 1686), (504, 1688)]
src = [(0, 0), (PW, 0), (PW, PH), (0, PH)]
import numpy as np
A = []; B = []
for (x, y), (u, v) in zip(quad, src):
    A.append([x, y, 1, 0, 0, 0, -u*x, -u*y]); B.append(u)
    A.append([0, 0, 0, x, y, 1, -v*x, -v*y]); B.append(v)
coef = np.linalg.solve(np.array(A, float), np.array(B, float))
warped = sheet.transform((W, H), Image.PERSPECTIVE, tuple(coef), Image.BICUBIC)
img = Image.alpha_composite(img, warped)
img.convert("RGB").save(f"{D}/Ep16_500K_thank_you_story.jpg", quality=93)
