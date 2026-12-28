# Neon Petal Spiral in Python — one petal, drawn 72 times, glowing rainbow
# A single petal outline is pure maths: walk from the centre hole to the
# tip while the outline widens, then curves back. Rotate that outline by
# 5 degrees, 72 times, paint every copy a different hue, add a blurred
# glow layer — and the picture paints itself. No images, just Pillow.

import colorsys
import math

import imageio.v2 as imageio
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

# --- Numbers you can remix ---------------------------------------------
WIDTH = 720                # canvas width  (pixels)
HEIGHT = 1280              # canvas height (pixels)
FPS = 24                   # frames per second in the saved video
FRAMES = 240               # total frames (10 seconds at 24 fps)
PETAL_COUNT = 72          # how many rotated copies of the one petal
INNER_R = 55               # radius of the empty hole in the middle
OUTER_R = 280              # radius of the petal tips
PETAL_WIDTH = 52           # widest the outline gets, halfway out
CURVE = 0.65                # how much each tip hooks sideways (the swirl)
LINE_WIDTH = 3             # outline thickness
GLOW_BLUR = 8              # softness of the neon glow layer
FOOTER_LEFT = "Made with Python"
FOOTER_RIGHT = "CoderAnimeMe"
FOOTER_Y = 1185            # y position of the footer text

CX, CY = WIDTH // 2, HEIGHT // 2


# --- Colours: one hue step per petal ------------------------------------
def petal_color(index, total, hue_offset=0.0):
    """Rainbow colour for petal `index`: hue walks 0 -> 1 around the ring,
    then `hue_offset` spins the whole rainbow over time."""
    hue = (hue_offset + index / total) % 1.0
    r, g, b = colorsys.hsv_to_rgb(hue, 1.0, 1.0)
    return (round(r * 255), round(g * 255), round(b * 255))


def shade(color, factor):
    """Same colour, dimmer — used for the soft glow underneath."""
    return tuple(round(c * factor) for c in color)


# --- The one petal: a closed outline from pure maths --------------------
def petal_points(angle_deg, cx=CX, cy=CY, inner_r=INNER_R, outer_r=OUTER_R,
                 width=PETAL_WIDTH, curve=CURVE, fraction=1.0, steps=36):
    """Outline of one petal pointing at `angle_deg`.

    The centreline walks from the centre hole (s=0) to the tip (s=1)
    while drifting sideways (`curve` bends it into the swirl). The
    outline is the centreline offset by a width that swells in the
    middle and pinches to zero at both ends — out one side, back
    the other — so the loop always closes.
    """
    a = math.radians(angle_deg)
    ux, uy = math.cos(a), math.sin(a)          # along the petal
    vx, vy = -math.sin(a), math.cos(a)         # sideways to the petal
    reach = outer_r - inner_r

    centreline = []
    half_widths = []
    for i in range(steps + 1):
        s = i / steps
        r = inner_r + reach * s
        drift = curve * reach * 0.35 * s * s    # tip hooks sideways
        centreline.append((cx + ux * r + vx * drift,
                           cy + uy * r + vy * drift))
        half_widths.append(width * math.sin(math.pi * s ** 0.85) ** 0.8)

    left = [(x + vx * w, y + vy * w)
            for (x, y), w in zip(centreline, half_widths)]
    right = [(x - vx * w, y - vy * w)
             for (x, y), w in zip(centreline, half_widths)]

    outline = left + right[::-1]
    if fraction < 1.0:                          # partially drawn petal
        keep = max(2, int(len(outline) * fraction))
        outline = outline[:keep]
    return outline


# --- One finished frame --------------------------------------------------
def make_frame(frame_index):
    """Draw everything for one frame: black canvas, the rotated petals,
    a blurred glow copy blended with numpy, and the footer."""
    progress = frame_index / max(1, FRAMES - 1)

    # Petals appear one by one over the first half, then the rainbow
    # spins and the whole ring turns a little.
    count = min(PETAL_COUNT,
                1 + int(PETAL_COUNT * min(1.0, progress * 2)))
    hue_offset = max(0.0, progress * 2 - 1)
    spin = 30 * max(0.0, progress * 2 - 1)

    img = Image.new("RGB", (WIDTH, HEIGHT), (0, 0, 0))
    glow = Image.new("RGB", (WIDTH, HEIGHT), (0, 0, 0))
    draw = ImageDraw.Draw(img)
    glow_draw = ImageDraw.Draw(glow)
    step = 360 / PETAL_COUNT                    # 5 degrees for 72

    for i in range(count):
        pts = petal_points(i * step + spin)
        color = petal_color(i, PETAL_COUNT, hue_offset)
        glow_draw.line(pts, fill=shade(color, 0.55),
                       width=LINE_WIDTH + 2, joint="curve")
        draw.line(pts, fill=color, width=LINE_WIDTH, joint="curve")

    # Neon glow: blur a copy, then screen-blend it over the sharp lines.
    glow = glow.filter(ImageFilter.GaussianBlur(GLOW_BLUR))
    img = Image.fromarray(np.clip(
        np.asarray(img, dtype=np.int32) + np.asarray(glow, dtype=np.int32),
        0, 255).astype(np.uint8))
    draw = ImageDraw.Draw(img)

    # Footer text, bottom corners.
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 26)
    except OSError:
        font = ImageFont.load_default()
    draw.text((36, FOOTER_Y), FOOTER_LEFT, fill=(210, 210, 210), font=font)
    right_w = draw.textlength(FOOTER_RIGHT, font=font)
    draw.text((WIDTH - 36 - right_w, FOOTER_Y), FOOTER_RIGHT,
              fill=(210, 210, 210), font=font)
    return img


# --- Render the whole animation to a video file --------------------------
def main():
    writer = imageio.get_writer("neon_petal_animation.mp4", fps=FPS,
                                codec="libx264", quality=8)
    for frame in range(FRAMES):
        writer.append_data(np.asarray(make_frame(frame)))
        if frame % 24 == 0:
            print(f"frame {frame}/{FRAMES}")
    writer.close()
    print("Saved neon_petal_animation.mp4")


if __name__ == "__main__":
    main()
