from pathlib import Path
import math
import random

from PIL import Image, ImageDraw, ImageFilter


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "pbr"
OUT.mkdir(parents=True, exist_ok=True)


def clamp(v, lo=0, hi=255):
    return max(lo, min(hi, int(v)))


def add_noise(img, amount=18, seed=1):
    rnd = random.Random(seed)
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            n = rnd.randint(-amount, amount)
            r, g, b = px[x, y][:3]
            px[x, y] = (clamp(r + n), clamp(g + n), clamp(b + n))
    return img


def height_to_normal(height_img, strength=5.0):
    src = height_img.convert("L")
    w, h = src.size
    sp = src.load()
    out = Image.new("RGB", (w, h), (128, 128, 255))
    op = out.load()
    for y in range(h):
        ym = max(0, y - 1)
        yp = min(h - 1, y + 1)
        for x in range(w):
            xm = max(0, x - 1)
            xp = min(w - 1, x + 1)
            dx = (sp[xp, y] - sp[xm, y]) / 255.0
            dy = (sp[x, yp] - sp[x, ym]) / 255.0
            nx = -dx * strength
            ny = -dy * strength
            nz = 1.0
            ln = math.sqrt(nx * nx + ny * ny + nz * nz)
            op[x, y] = (
                clamp((nx / ln) * 127 + 128),
                clamp((ny / ln) * 127 + 128),
                clamp((nz / ln) * 127 + 128),
            )
    return out


def save_pack(name, base, height, roughness, metalness, emissive):
    base.save(OUT / f"{name}_basecolor.png")
    height_to_normal(height, strength=7.0).save(OUT / f"{name}_normal.png")
    roughness.save(OUT / f"{name}_roughness.png")
    metalness.save(OUT / f"{name}_metalness.png")
    emissive.save(OUT / f"{name}_emissive.png")


def make_ground(size=1024):
    rnd = random.Random(10)
    base = Image.new("RGB", (size, size), (7, 12, 18))
    height = Image.new("L", (size, size), 132)
    rough = Image.new("L", (size, size), 178)
    metal = Image.new("L", (size, size), 145)
    emit = Image.new("RGB", (size, size), (0, 0, 0))
    b = ImageDraw.Draw(base)
    h = ImageDraw.Draw(height)
    r = ImageDraw.Draw(rough)
    m = ImageDraw.Draw(metal)
    e = ImageDraw.Draw(emit)

    panel = 128
    for y in range(0, size, panel):
        for x in range(0, size, panel):
            tint = rnd.randint(-10, 16)
            fill = (clamp(13 + tint), clamp(20 + tint), clamp(28 + tint))
            b.rectangle((x + 3, y + 3, x + panel - 4, y + panel - 4), fill=fill)
            h.rectangle((x + 3, y + 3, x + panel - 4, y + panel - 4), fill=150 + rnd.randint(-8, 8))
            r.rectangle((x + 6, y + 6, x + panel - 7, y + panel - 7), fill=160 + rnd.randint(-20, 18))
            m.rectangle((x + 6, y + 6, x + panel - 7, y + panel - 7), fill=150 + rnd.randint(-16, 20))
            if rnd.random() < 0.35:
                yy = y + rnd.randint(22, panel - 22)
                e.line((x + 16, yy, x + panel - 16, yy), fill=(0, 180, 160), width=3)
                b.line((x + 16, yy, x + panel - 16, yy), fill=(0, 85, 78), width=2)

    for i in range(0, size, 64):
        b.line((i, 0, i, size), fill=(0, 45, 55), width=2)
        b.line((0, i, size, i), fill=(0, 45, 55), width=2)
        h.line((i, 0, i, size), fill=70, width=3)
        h.line((0, i, size, i), fill=70, width=3)

    for _ in range(180):
        x = rnd.randint(0, size - 1)
        y = rnd.randint(0, size - 1)
        length = rnd.randint(12, 80)
        col = rnd.choice([(255, 60, 80), (0, 220, 190), (255, 170, 40)])
        if rnd.random() < 0.5:
            e.line((x, y, min(size, x + length), y), fill=col, width=1)
        else:
            e.line((x, y, x, min(size, y + length)), fill=col, width=1)

    return add_noise(base, 10, 11), height.filter(ImageFilter.GaussianBlur(0.4)), rough, metal, emit.filter(ImageFilter.GaussianBlur(0.5))


def make_building(size=512):
    rnd = random.Random(20)
    base = Image.new("RGB", (size, size), (10, 16, 24))
    height = Image.new("L", (size, size), 118)
    rough = Image.new("L", (size, size), 150)
    metal = Image.new("L", (size, size), 185)
    emit = Image.new("RGB", (size, size), (0, 0, 0))
    b = ImageDraw.Draw(base)
    h = ImageDraw.Draw(height)
    e = ImageDraw.Draw(emit)

    for y in range(0, size, 48):
        b.rectangle((0, y, size, y + 2), fill=(0, 80, 95))
        h.rectangle((0, y, size, y + 3), fill=70)
    for x in range(0, size, 64):
        b.rectangle((x, 0, x + 2, size), fill=(0, 70, 88))
        h.rectangle((x, 0, x + 3, size), fill=76)

    for y in range(18, size - 24, 36):
        for x in range(14, size - 16, 32):
            if rnd.random() < 0.55:
                col = rnd.choice([(0, 210, 190), (255, 55, 95), (255, 170, 45)])
                e.rectangle((x, y, x + 10, y + 15), fill=col)
                b.rectangle((x, y, x + 10, y + 15), fill=tuple(clamp(c * 0.32) for c in col))
                h.rectangle((x, y, x + 10, y + 15), fill=168)

    for _ in range(80):
        x = rnd.randint(0, size - 40)
        y = rnd.randint(0, size - 6)
        b.line((x, y, x + rnd.randint(10, 48), y), fill=(70, 80, 88), width=1)
        h.line((x, y, x + 18, y), fill=190, width=1)

    return add_noise(base, 14, 21), height, rough, metal, emit.filter(ImageFilter.GaussianBlur(0.7))


def make_mech(size=512):
    rnd = random.Random(30)
    base = Image.new("RGB", (size, size), (84, 24, 24))
    height = Image.new("L", (size, size), 135)
    rough = Image.new("L", (size, size), 118)
    metal = Image.new("L", (size, size), 210)
    emit = Image.new("RGB", (size, size), (0, 0, 0))
    b = ImageDraw.Draw(base)
    h = ImageDraw.Draw(height)
    e = ImageDraw.Draw(emit)

    for y in range(0, size, 96):
        for x in range(0, size, 96):
            tint = rnd.randint(-18, 22)
            b.rectangle((x + 5, y + 5, x + 91, y + 91), fill=(clamp(92 + tint), clamp(26 + tint // 2), clamp(24 + tint // 3)))
            h.rectangle((x + 5, y + 5, x + 91, y + 91), fill=152 + rnd.randint(-8, 10))
            b.line((x + 5, y + 5, x + 91, y + 5), fill=(180, 70, 50), width=1)
            b.line((x + 5, y + 91, x + 91, y + 91), fill=(28, 18, 18), width=2)

    for _ in range(140):
        x = rnd.randint(0, size - 24)
        y = rnd.randint(0, size - 3)
        ln = rnd.randint(8, 34)
        b.line((x, y, x + ln, y + rnd.randint(-2, 2)), fill=(185, 165, 130), width=1)
        h.line((x, y, x + ln, y), fill=210, width=1)

    for _ in range(28):
        x = rnd.randint(0, size - 80)
        y = rnd.randint(0, size - 18)
        e.rectangle((x, y, x + rnd.randint(18, 72), y + 3), fill=(255, 170, 20))
        b.rectangle((x, y, x + 48, y + 3), fill=(110, 70, 20))

    return add_noise(base, 10, 31), height, rough, metal, emit.filter(ImageFilter.GaussianBlur(0.6))


def main():
    packs = {
        "ground": make_ground(),
        "building": make_building(),
        "mech": make_mech(),
    }
    for name, maps in packs.items():
        save_pack(name, *maps)
    print(f"Generated {len(packs) * 5} PBR texture maps in {OUT}")


if __name__ == "__main__":
    main()
