import colorsys
import math

import imageio.v2 as imageio
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

WIDTH = 720
HEIGHT = 1280
FPS = 24
FRAMES = 360
PETAL_COUNT = 72
INNER_R = 55
OUTER_R = 280
PETAL_WIDTH = 52
CURVE = 0.65
LINE_WIDTH = 3
GLOW_BLUR = 8
FOOTER_LEFT = "Made with Python"
FOOTER_RIGHT = "CoderAnimeMe"
FOOTER_Y = 1185

CX, CY = WIDTH // 2, HEIGHT // 2


def petal_color(index, total, hue_offset=0.0):
    hue = (hue_offset + index / total) % 1.0
    r, g, b = colorsys.hsv_to_rgb(hue, 1.0, 1.0)
    return (round(r * 255), round(g * 255), round(b * 255))


def shade(color, factor):
    return tuple(round(c * factor) for c in color)


def petal_points(angle_deg, cx=CX, cy=CY, inner_r=INNER_R, outer_r=OUTER_R,
                 width=PETAL_WIDTH, curve=CURVE, fraction=1.0, steps=36):
    a = math.radians(angle_deg)
    ux, uy = math.cos(a), math.sin(a)
    vx, vy = -math.sin(a), math.cos(a)
    reach = outer_r - inner_r
    centreline = []
    half_widths = []
    for i in range(steps + 1):
        s = i / steps
        r = inner_r + reach * s
        drift = curve * reach * 0.35 * s * s
        centreline.append((cx + ux * r + vx * drift,
                           cy + uy * r + vy * drift))
        half_widths.append(width * math.sin(math.pi * s ** 0.85) ** 0.8)
    left = [(x + vx * w, y + vy * w)
            for (x, y), w in zip(centreline, half_widths)]
    right = [(x - vx * w, y - vy * w)
             for (x, y), w in zip(centreline, half_widths)]
    outline = left + right[::-1]
    if fraction < 1.0:
        keep = max(2, int(len(outline) * fraction))
        outline = outline[:keep]
    return outline


def make_frame(frame_index):
    p = frame_index / max(1, FRAMES - 1)
    if p < 0.4:
        count = 1 + int((PETAL_COUNT - 1) * (p / 0.4))
        hue_offset = 0.0
        spin = 0.0
    elif p < 0.85:
        count = PETAL_COUNT
        hue_offset = (p - 0.4) / 0.45
        spin = 30 * (p - 0.4) / 0.45
    else:
        q = (p - 0.85) / 0.15
        count = max(1, PETAL_COUNT - int((PETAL_COUNT - 1) * q))
        hue_offset = 1.0
        spin = 30.0

    img = Image.new("RGB", (WIDTH, HEIGHT), (0, 0, 0))
    glow = Image.new("RGB", (WIDTH, HEIGHT), (0, 0, 0))
    draw = ImageDraw.Draw(img)
    glow_draw = ImageDraw.Draw(glow)
    step = 360 / PETAL_COUNT
    for i in range(count):
        pts = petal_points(i * step + spin)
        color = petal_color(i, PETAL_COUNT, hue_offset)
        glow_draw.line(pts, fill=shade(color, 0.55),
                       width=LINE_WIDTH + 2, joint="curve")
        draw.line(pts, fill=color, width=LINE_WIDTH, joint="curve")
    glow = glow.filter(ImageFilter.GaussianBlur(GLOW_BLUR))
    img = Image.fromarray(np.clip(
        np.asarray(img, dtype=np.int32) + np.asarray(glow, dtype=np.int32),
        0, 255).astype(np.uint8))
    draw = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 26)
    except OSError:
        font = ImageFont.load_default()
    draw.text((36, FOOTER_Y), FOOTER_LEFT, fill=(210, 210, 210), font=font)
    right_w = draw.textlength(FOOTER_RIGHT, font=font)
    draw.text((WIDTH - 36 - right_w, FOOTER_Y), FOOTER_RIGHT,
              fill=(210, 210, 210), font=font)
    return img


def main():
    writer = imageio.get_writer("neon_petal_short.mp4", fps=FPS,
                                codec="libx264", quality=8)
    for frame in range(FRAMES):
        writer.append_data(np.asarray(make_frame(frame)))
        if frame % 24 == 0:
            print(f"frame {frame}/{FRAMES}")
    writer.close()
    print("Saved neon_petal_short.mp4")


if __name__ == "__main__":
    main()
