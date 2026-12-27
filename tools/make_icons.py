#!/usr/bin/env python3
"""Generate retro camera PWA icons for 올드폰 카메라 Live (no external assets)."""
from PIL import Image, ImageDraw, ImageFilter
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
S = 1024

def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def make_master():
    img = Image.new("RGBA", (S, S), (0, 0, 0, 255))
    px = img.load()
    # Warm dark background: radial amber glow top-left -> deep charcoal bottom-right
    c1 = (58, 40, 24)   # warm brown
    c2 = (18, 17, 16)   # charcoal
    glow = (255, 140, 66)
    for y in range(S):
        for x in range(S):
            t = (x * 0.45 + y * 0.55) / S
            base = lerp(c1, c2, min(1.0, t))
            dx = x - S * 0.22
            dy = y - S * 0.16
            d = (dx * dx + dy * dy) ** 0.5 / (S * 1.1)
            g = max(0.0, 1.0 - d) ** 2 * 0.34
            px[x, y] = (
                min(255, int(base[0] + glow[0] * g)),
                min(255, int(base[1] + glow[1] * g)),
                min(255, int(base[2] + glow[2] * g)),
                255,
            )
    d = ImageDraw.Draw(img, "RGBA")

    # subtle frame like a film border
    d.rounded_rectangle((72, 72, S - 72, S - 72), radius=96, outline=(255, 140, 66, 70), width=8)

    # Camera body
    bx0, by0, bx1, by1 = 168, 318, 856, 760
    shadow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.rounded_rectangle((bx0 - 6, by0 + 18, bx1 + 6, by1 + 34), radius=74, fill=(0, 0, 0, 150))
    shadow = shadow.filter(ImageFilter.GaussianBlur(26))
    img.alpha_composite(shadow)
    d = ImageDraw.Draw(img, "RGBA")

    # body base (cream vintage plastic)
    d.rounded_rectangle((bx0, by0, bx1, by1), radius=64, fill=(240, 228, 204, 255))
    # body top highlight stripe
    d.rounded_rectangle((bx0 + 10, by0 + 10, bx1 - 10, by0 + 92), radius=54, fill=(250, 242, 224, 255))
    # lower leather-like band (amber brown)
    d.rounded_rectangle((bx0 + 14, by1 - 150, bx1 - 14, by1 - 14), radius=48, fill=(122, 76, 44, 255))
    d.rounded_rectangle((bx0 + 14, by1 - 150, bx1 - 14, by1 - 118), radius=24, fill=(255, 140, 66, 255))

    # Top hump (viewfinder housing)
    d.rounded_rectangle((330, 250, 660, 350), radius=36, fill=(230, 214, 186, 255))
    d.rounded_rectangle((342, 262, 648, 340), radius=28, fill=(250, 242, 224, 255))
    # viewfinder window
    d.rounded_rectangle((368, 274, 468, 330), radius=14, fill=(32, 30, 28, 255))
    d.rounded_rectangle((382, 284, 420, 298), radius=8, fill=(120, 150, 170, 90))
    # flash
    d.rounded_rectangle((560, 272, 632, 332), radius=16, fill=(255, 196, 110, 255))
    d.rounded_rectangle((572, 282, 620, 302), radius=8, fill=(255, 240, 205, 160))

    # Lens outer ring
    cx, cy = 512, 536
    d.ellipse((cx - 178, cy - 178, cx + 178, cy + 178), fill=(44, 38, 33, 255))
    d.ellipse((cx - 164, cy - 164, cx + 164, cy + 164), fill=(255, 140, 66, 255))
    d.ellipse((cx - 150, cy - 150, cx + 150, cy + 150), fill=(32, 28, 25, 255))
    d.ellipse((cx - 118, cy - 118, cx + 118, cy + 118), fill=(16, 22, 30, 255))
    # lens inner rings
    d.ellipse((cx - 88, cy - 88, cx + 88, cy + 88), outline=(70, 110, 130, 210), width=10)
    d.ellipse((cx - 52, cy - 52, cx + 52, cy + 52), fill=(22, 44, 62, 255))
    d.ellipse((cx - 26, cy - 26, cx + 26, cy + 26), fill=(8, 14, 20, 255))
    # glass highlight
    d.ellipse((cx - 100, cy - 106, cx - 30, cy - 36), fill=(220, 238, 245, 110))
    d.ellipse((cx + 42, cy + 34, cx + 74, cy + 66), fill=(255, 170, 90, 120))

    # small indicator dot
    d.ellipse((bx0 + 78, by0 + 52, bx0 + 108, by0 + 82), fill=(224, 83, 60, 255))
    # shutter button on top
    d.rounded_rectangle((690, 276, 780, 322), radius=18, fill=(240, 228, 204, 255))
    d.rounded_rectangle((700, 284, 770, 302), radius=10, fill=(255, 140, 66, 255))

    # Date stamp hint (orange quartz digits) bottom right
    stamp_layer = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    st = ImageDraw.Draw(stamp_layer)
    try:
        from PIL import ImageFont
        font = None
        for cand in (
            "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
        ):
            if os.path.exists(cand):
                font = ImageFont.truetype(cand, 86)
                break
        if font is None:
            font = ImageFont.load_default()
        st.text((S - 178, S - 210), "'10", font=font, fill=(255, 140, 46, 255), anchor="ra")
    except Exception:
        pass
    glow_layer = stamp_layer.filter(ImageFilter.GaussianBlur(14))
    img.alpha_composite(glow_layer)
    img.alpha_composite(glow_layer)
    img.alpha_composite(stamp_layer)

    return img.convert("RGB")

def main():
    master = make_master()
    master.save(os.path.join(OUT, "icon-1024.png"), optimize=True)
    for size in (512, 192, 180):
        im = master.resize((size, size), Image.LANCZOS)
        im.save(os.path.join(OUT, f"icon-{size}.png"), optimize=True)
    print("icons written:", sorted(f for f in os.listdir(OUT) if f.startswith("icon-")))

if __name__ == "__main__":
    main()
