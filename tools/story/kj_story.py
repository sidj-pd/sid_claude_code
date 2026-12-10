"""Katha Junction story / thumbnail text renderer (house style).

Usage:  python3 -I kj_story.py spec.json
The spec is JSON (see examples/ next to this file). Paths in the spec are
relative to the spec file. Fonts are read from ../../fonts/ relative to
this script, so keep the repo layout.

House style
- Alfa Slab One for every banner and headline, dark (#28160A) stroke and a soft drop shadow.
- Teal (#1E6E76) banner, cream (#FAF0D7) text and outline, tilted +2 degrees, near the top.
- Headlines tilted -2 degrees: cream for set-up lines, yellow (#FFC828) for the key line
  (optional burst lines either side), red (#D62828) with a cream stroke for the punch line.
- Canvas 1080x1920. A soft dark gradient at the top and the bottom so text reads.
- Keep the RAMANNA signboard and every face uncovered. Keep text above y≈1700
  (Instagram's reply bar covers the bottom) and the banner below y≈150 (profile bar).
"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.normpath(os.path.join(HERE, "..", "..", "fonts"))
SLAB = os.path.join(FONTS, "AlfaSlabOne-Regular.woff")
TYPEW = os.path.join(FONTS, "SpecialElite-Regular.woff")
OSWALD = os.path.join(FONTS, "Oswald-SemiBold.woff")
INTER_S = os.path.join(FONTS, "Inter-SemiBold.otf")
INTER_B = os.path.join(FONTS, "Inter-Bold.otf")
EMOJI = os.path.join(FONTS, "NotoColorEmoji.ttf")

COLORS = {
    "teal": (30, 110, 118), "cream": (250, 240, 215), "yellow": (255, 200, 40),
    "red": (214, 40, 40), "dark": (40, 22, 10), "green": (70, 200, 110),
    "blue": (40, 110, 255), "white": (255, 255, 255), "black": (16, 16, 18),
}
def col(c):
    if isinstance(c, (list, tuple)): return tuple(c)
    if c.startswith("#"): return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
    return COLORS[c]

def fit_canvas(im, W=1080, H=1920):
    if im.size == (W, H): return im
    s = max(W / im.width, H / im.height)
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - W) // 2, (im.height - H) // 2
    return im.crop((x, y, x + W, y + H))

def text_layer(txt, size, fill, stroke, sw, shadow=True, maxw=960, font=SLAB):
    while True:
        f = ImageFont.truetype(font, size)
        l, t, r, b = f.getbbox(txt, stroke_width=sw)
        if r - l <= maxw or size <= 12: break
        size -= 2
    lay = Image.new("RGBA", (r - l + 40, b - t + 40), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", lay.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((28 - l, 30 - t), txt, font=f, fill=(0, 0, 0, 170), stroke_width=sw, stroke_fill=(0, 0, 0, 170))
        lay = Image.alpha_composite(lay, sh.filter(ImageFilter.GaussianBlur(4)))
    ImageDraw.Draw(lay).text((20 - l, 20 - t), txt, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke)
    return lay

def main(spec_path):
    spec = json.load(open(spec_path))
    root = os.path.dirname(os.path.abspath(spec_path))
    P = lambda p: p if os.path.isabs(p) else os.path.join(root, p)
    img = fit_canvas(Image.open(P(spec["base"])).convert("RGBA"))
    W, H = img.size

    # 1. shading: top fade + bottom fade
    sd = spec.get("shade", {})
    top, bot, start = sd.get("top", 120), sd.get("bottom", 175), sd.get("bottom_start", 1100)
    g = Image.new("L", (1, H))
    for y in range(H):
        g.putpixel((0, y), int(max(top * max(0, 1 - y / 330), bot * max(0, min(1, (y - start) / 300)))))
    shade = Image.new("RGBA", (W, H), (20, 10, 0, 255)); shade.putalpha(g.resize((W, H)))
    img = Image.alpha_composite(img, shade)

    def paste_center(layer, cy, angle=0, dx=0):
        if angle: layer = layer.rotate(angle, resample=Image.BICUBIC, expand=True)
        img.alpha_composite(layer, ((W - layer.width) // 2 + dx, int(cy - layer.height / 2)))
        return layer

    # 2. teal banner(s)
    for bn in spec.get("banners", []):
        bt = text_layer(bn["text"], bn.get("size", 58), col(bn.get("text_color", "cream")), col(bn.get("fill", "teal")), 0, shadow=False, maxw=bn.get("maxw", 900))
        bw, bh = bt.width + 80, bt.height + 30
        ban = Image.new("RGBA", (bw + 30, bh + 30), (0, 0, 0, 0)); bd = ImageDraw.Draw(ban)
        bd.rounded_rectangle((18, 22, bw + 18, bh + 22), 18, fill=(0, 0, 0, 140))
        ban = ban.filter(ImageFilter.GaussianBlur(5)); bd = ImageDraw.Draw(ban)
        bd.rounded_rectangle((10, 10, bw + 10, bh + 10), 18, fill=col(bn.get("fill", "teal")), outline=col(bn.get("outline", "cream")), width=5)
        ban.alpha_composite(bt, (10 + (bw - bt.width) // 2, 10 + (bh - bt.height) // 2))
        paste_center(ban, bn.get("y", 215), angle=bn.get("angle", 2))

    # 3. headline lines
    d = ImageDraw.Draw(img)
    for ln in spec.get("lines", []):
        font = {"slab": SLAB, "type": TYPEW}.get(ln.get("font", "slab"), SLAB)
        lay = text_layer(ln["text"], ln.get("size", 70), col(ln.get("color", "cream")), col(ln.get("stroke", "dark")),
                         ln.get("sw", 7), maxw=ln.get("maxw", 960), font=font)
        y, dx = ln["y"], ln.get("dx", 0)
        paste_center(lay, y, ln.get("angle", -2), dx)
        d = ImageDraw.Draw(img)
        if ln.get("burst"):
            c = col(ln.get("color", "yellow"))
            for side in (-1, 1):
                cx = W // 2 + dx + side * (lay.width // 2 - 6)
                for a in (-35, 0, 35):
                    ang = math.radians(a + (0 if side > 0 else 180))
                    p1 = (cx + math.cos(ang) * 14, y + math.sin(ang) * 14); p2 = (cx + math.cos(ang) * 42, y + math.sin(ang) * 42)
                    d.line((*p1, *p2), fill=col("dark"), width=14); d.line((*p1, *p2), fill=c, width=8)
        if ln.get("heart"):  # heart drawn after the line (emoji can't render in Alfa Slab)
            hx, hy, s = W // 2 + dx + lay.width // 2 + 30, y - 6, ln.get("heart_size", 34)
            def heart(sc):
                pts = []
                for i in range(80):
                    t = 2 * math.pi * i / 80
                    x = 16 * math.sin(t) ** 3
                    yy = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
                    pts.append((hx + x * sc / 16, hy + yy * sc / 16))
                return pts
            d.polygon(heart(s + 6), fill=col("dark")); d.polygon(heart(s), fill=col(ln["heart"]))

    # 4. Instagram-style poll results card
    if "poll" in spec:
        pl = spec["poll"]; emo = ImageFont.truetype(EMOJI, 109)
        def emoji(ch, size):
            e = Image.new("RGBA", (160, 160), (0, 0, 0, 0))
            ImageDraw.Draw(e).text((0, 0), ch, font=emo, embedded_color=True)
            e = e.crop(e.getbbox()); return e.resize((size, size), Image.LANCZOS)
        cw, hh, rh, pad = pl.get("width", 640), 170 if len(pl["question"]) > 1 else 110, 96, 22
        ch = hh + pad + len(pl["options"]) * rh + pad
        cx0, cy0, R = (W - cw) // 2, pl["y"], 44
        mask = Image.new("L", (cw, ch), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, cw - 1, ch - 1), R, fill=255)
        card = Image.new("RGBA", (cw, ch), (255, 255, 255, 255)); cd = ImageDraw.Draw(card)
        cd.rectangle((0, 0, cw, hh), fill=(16, 16, 18, 255))
        q = ImageFont.truetype(OSWALD, 58)
        for i, line in enumerate(pl["question"]):
            lw = cd.textlength(line, font=q); cd.text(((cw - lw) / 2, 18 + i * 66), line, font=q, fill=(255, 255, 255))
        lab, pf = ImageFont.truetype(INTER_S, 36), ImageFont.truetype(INTER_B, 52)
        for i, opt in enumerate(pl["options"]):
            t, em, pct = opt
            y0 = hh + pad + i * rh; x0, x1 = 24, cw - 24; h = rh - 16
            cd.rounded_rectangle((x0, y0, x1, y0 + h), h // 2, fill=(239, 239, 241, 255))
            cd.rounded_rectangle((x0, y0, x0 + max(h, int((x1 - x0) * pct / 100)), y0 + h), h // 2, fill=(16, 16, 18, 255))
            tx = x0 + 34; cd.text((tx, y0 + (h - 44) // 2), t, font=lab, fill=(255, 255, 255))
            if em: card.alpha_composite(emoji(em, 40), (int(tx + cd.textlength(t, font=lab) + 10), y0 + (h - 40) // 2))
            ps = f"{pct}%"; cd.text((x1 - 26 - cd.textlength(ps, font=pf), y0 + (h - 62) // 2), ps, font=pf, fill=(16, 16, 18))
        card.putalpha(mask)
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((cx0 + 6, cy0 + 12, cx0 + cw + 6, cy0 + ch + 12), R, fill=(0, 0, 0, 120))
        img = Image.alpha_composite(img, sh.filter(ImageFilter.GaussianBlur(10)))
        img.alpha_composite(card, (cx0, cy0))

    out = P(spec["out"])
    os.makedirs(os.path.dirname(out), exist_ok=True)
    img.convert("RGB").save(out, quality=93)
    print("saved", out)

if __name__ == "__main__":
    main(sys.argv[1])
