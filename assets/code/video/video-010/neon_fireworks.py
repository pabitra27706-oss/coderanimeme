# Video-010 - Neon Fireworks + HAPPY NEW YEAR 2027 particle reveal
# Pure Python: numpy + Pillow. Synthesised launch / pop / sparkle SFX via wave + numpy.
# Writes: fireworks_sfx.wav and neon_fireworks.rgb (raw frames, piped to ffmpeg)

import math
import random
import subprocess
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1920, 1080
FPS = 30
SR = 48000
GRAVITY = 420.0
DRAG = 0.985
TRAIL = 0.90
NEON = [(255, 60, 140), (60, 220, 255), (255, 220, 60),
        (120, 255, 120), (190, 110, 255), (255, 120, 40)]
REVEAL = "HAPPY NEW YEAR 2027"
try:                       # bundled ffmpeg (pip install imageio-ffmpeg), else system ffmpeg
    import imageio_ffmpeg
    FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
except ImportError:
    FFMPEG = "ffmpeg"


class Spark:
    def __init__(self, x, y, vx, vy, colour, life):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.colour, self.life, self.age = colour, life, 0.0

    def step(self, dt):
        self.vy += GRAVITY * dt          # gravity pulls sparks down
        self.vx *= DRAG                  # drag slows the burst
        self.vy *= DRAG
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.age += dt
        return self.age < self.life


def burst(x, y, rng, count=140):
    colour = rng.choice(NEON)
    out = []
    for _ in range(count):
        a = rng.uniform(0, 2 * math.pi)
        s = rng.uniform(120, 360)
        out.append(Spark(x, y, math.cos(a) * s, math.sin(a) * s,
                         colour, rng.uniform(1.2, 2.4)))
    return out


def sfx(path, rng_seed=7):
    # launch whistle, then a noisy pop with a short sparkle tail
    total = np.zeros(SR * 12, dtype=np.float32)
    noise = np.random.default_rng(rng_seed)
    for k in range(9):
        start = int(k * 1.1 * SR)
        n = int(0.9 * SR)
        t = np.arange(n) / SR
        sweep = 400 + 900 * t / 0.9
        whistle = np.sin(2 * np.pi * np.cumsum(sweep) / SR) * np.exp(-3 * t)
        pop_n = int(0.35 * SR)
        pop = noise.normal(size=pop_n) * np.exp(-np.arange(pop_n) / (0.02 * SR))
        total[start:start + n] += 0.4 * whistle
        p0 = start + n
        total[p0:p0 + pop_n] += 0.6 * pop
    pcm = np.clip(total / max(1e-6, np.abs(total).max()) * 0.8, -1, 1)
    with wave.open(path, "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(SR)
        f.writeframes((pcm * 32767).astype(np.int16).tobytes())


def make_sky(W, H, seed=2027):
    # night-sky backdrop: vertical gradient, twinkling stars, crescent moon
    rng = np.random.default_rng(seed)
    y = np.linspace(0, 1, H, dtype=np.float32)[:, None]
    top = np.array([3, 5, 22], np.float32)
    bot = np.array([20, 10, 52], np.float32)
    grad = (top * (1 - y) + bot * y)[:, None, :]
    base = Image.fromarray(np.clip(np.repeat(grad, W, axis=1), 0, 255).astype(np.uint8))
    # crescent moon: a full disc minus an offset disc
    cx, cy, R = int(W * 0.80), int(H * 0.18), int(W * 0.055)
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([cx - R, cy - R, cx + R, cy + R], fill=255)
    md.ellipse([cx - R + R // 2, cy - R - R // 4, cx + R + R // 2, cy + R - R // 4], fill=0)
    glow = mask.filter(ImageFilter.GaussianBlur(R // 2)).point(lambda v: int(v * 0.35))
    base = Image.composite(Image.new("RGB", (W, H), (255, 236, 190)), base, glow)
    base = Image.composite(Image.new("RGB", (W, H), (255, 244, 214)), base, mask)
    # stars: position, radius, colour, twinkle phase
    n = int(W * H / 9000)
    stars = [(rng.uniform(0, W), rng.uniform(0, H * 0.75), rng.choice([1, 1, 2]),
              rng.uniform(0, 6.28), rng.choice([(255, 255, 255), (200, 220, 255), (255, 230, 200)]))
             for _ in range(n)]
    return base, stars


def sky_frame(base, stars, t):
    img = base.copy()
    d = ImageDraw.Draw(img)
    for x, y, r, phase, colour in stars:
        b = 0.55 + 0.45 * math.sin(t * 2.2 + phase)     # slow twinkle
        d.ellipse([x - r, y - r, x + r, y + r], fill=tuple(int(c * b) for c in colour))
    return np.asarray(img, dtype=np.float32)


def text_targets(font):
    # sample pixel positions inside the REVEAL text; sparks fly to these
    mask = Image.new("L", (W, H), 0)
    ImageDraw.Draw(mask).text((W // 2, H // 2), REVEAL, font=font,
                              fill=255, anchor="mm")
    ys, xs = np.nonzero(np.asarray(mask) > 128)
    idx = np.linspace(0, len(xs) - 1, 4000).astype(int)
    return list(zip(xs[idx], ys[idx]))


def render(seconds=20.0):
    rng = random.Random(2027)
    try:
        font = ImageFont.truetype("DejaVuSans-Bold.ttf", 120)
    except OSError:
        font = ImageFont.load_default(size=120)   # Pillow >= 10.1 bundled font
    targets = text_targets(font)
    sparks, dots = [], []
    canvas = np.zeros((H, W, 3), dtype=np.float32)
    sky_base, stars = make_sky(W, H)
    ff = subprocess.Popen(
        [FFMPEG, "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
         "-pix_fmt", "yuv420p", "neon_fireworks.mp4"], stdin=subprocess.PIPE)
    for frame in range(int(seconds * FPS)):
        t = frame / FPS
        if frame % 24 == 0 and t < 12:            # a rocket every 0.8 s
            sparks += burst(rng.uniform(300, W - 300), rng.uniform(200, 600), rng)
        if t >= 12 and not dots:                  # gather sparks into the text
            for i, (tx, ty) in enumerate(targets):
                src = sparks[i % len(sparks)] if sparks else None
                x0, y0 = (src.x, src.y) if src else (W / 2, H / 2)
                dots.append([x0, y0, float(tx), float(ty), rng.choice(NEON)])
        layer = Image.new("RGB", (W, H), (0, 0, 0))
        draw = ImageDraw.Draw(layer)
        alive = []
        for s in sparks:
            if s.step(1 / FPS):
                alive.append(s)
                f = 1 - s.age / s.life
                draw.ellipse([s.x - 3, s.y - 3, s.x + 3, s.y + 3],
                             fill=tuple(int(c * f) for c in s.colour))
        sparks = alive
        canvas = canvas * TRAIL + np.asarray(layer, dtype=np.float32)
        halo = np.asarray(Image.fromarray(np.clip(canvas, 0, 255).astype(np.uint8))
                          .filter(ImageFilter.GaussianBlur(6)), dtype=np.float32)
        frame_rgb = np.clip(canvas + halo * 0.9 + sky_frame(sky_base, stars, t), 0, 255).astype(np.uint8)
        # letter dots: crisp, no trail, eased into place
        dot_img = Image.fromarray(frame_rgb)
        dd = ImageDraw.Draw(dot_img)
        for d in dots:
            d[0] += (d[2] - d[0]) * 0.08
            d[1] += (d[3] - d[1]) * 0.08
            dd.ellipse([d[0] - 3, d[1] - 3, d[0] + 3, d[1] + 3], fill=d[4])
        frame_rgb = np.asarray(dot_img)
        ff.stdin.write(frame_rgb.tobytes())
    ff.stdin.close()
    ff.wait()


if __name__ == "__main__":
    sfx("fireworks_sfx.wav")
    render()
