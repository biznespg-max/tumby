"""Дорисовує ручки Bravo Beak FX-037 (інокс, 192) на фасади тумби у візуалізаціях Gemini."""
from PIL import Image, ImageDraw, ImageFilter


def handle(im, cx, cy, length, th):
    """Металева планка-ручка: тінь + градієнт «шліфованої нержавійки» + блик."""
    x0, x1 = int(cx - length / 2), int(cx + length / 2)
    sh = Image.new("L", im.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((x0 + 2, cy + th // 2, x1 + 2, cy + th // 2 + th), radius=th // 2, fill=110)
    sh = sh.filter(ImageFilter.GaussianBlur(th * 0.8))
    im.paste((40, 34, 30), (0, 0), sh)
    d = ImageDraw.Draw(im)
    top = cy - th // 2
    for i in range(th):
        k = i / max(th - 1, 1)
        v = int(228 - 95 * k) if k > 0.35 else int(200 + 40 * (k / 0.35))
        d.line((x0 + 1, top + i, x1 - 1, top + i), fill=(v, v + 2, v + 6))
    d.rounded_rectangle((x0, top, x1, top + th), radius=max(th // 2, 1), outline=(110, 112, 116))
    d.line((x0 + 3, top + 1, x1 - 3, top + 1), fill=(250, 250, 252))


for fn, out, spots, length, th in (
        ("vizual_gemini_2.jpg", "vizual_gemini_2_ruchki.jpg", [(173, 584), (173, 674)], 116, 6),
        ("vizual_gemini.jpg", "vizual_gemini_ruchki.jpg", [(212, 449), (212, 544)], 112, 6)):
    im = Image.open(fn).convert("RGB")
    for cx, cy in spots:
        handle(im, cx, cy, length, th)
    im.save(out, quality=93)
print("ok")
