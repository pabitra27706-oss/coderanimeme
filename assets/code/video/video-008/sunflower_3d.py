# 3D Sunflower in Python Turtle — now in COLOUR and IN MOTION
# Build the flower once as 3D points, then redraw it spinning:
# project + rotate_x + rotate_y do the 3D, coloursys paints the rainbow.

import colorsys
import math
import turtle

t = turtle.Turtle()
turtle.colormode(1.0)
t.speed(0)
t.hideturtle()
screen = turtle.Screen()
screen.setup(1100, 900)
screen.bgcolor("black")
turtle.tracer(0)

# --- Numbers you can remix --------------------------------------------
SCALE = 620          # camera zoom for the projection
DISTANCE = 620       # camera distance (bigger = flatter, less 3D)
SEED_COUNT = 340     # sunflower seeds
SEED_RADIUS = 118    # seed head radius
GOLDEN_ANGLE = 137.508  # nature's own seed spiral angle
OUTER_COUNT = 28     # thin sweeping petals
STEPS = 16           # points along one petal curve
FRAMES = 41          # animation frames (0..40, spin grows each frame)


# --- 3D maths: project 3D to the flat screen ---------------------------
def project(x, y, z, scale=SCALE, distance=DISTANCE):
    factor = scale / (z + distance)
    return x * factor, y * factor


def rotate_x(x, y, z, angle):
    r = math.radians(angle)
    new_y = y * math.cos(r) - z * math.sin(r)
    new_z = y * math.sin(r) + z * math.cos(r)
    return x, new_y, new_z


def rotate_y(x, y, z, angle):
    r = math.radians(angle)
    new_x = x * math.cos(r) + z * math.sin(r)
    new_z = -x * math.sin(r) + z * math.cos(r)
    return new_x, y, new_z


def spin_project(point, spin, tilt):
    x, y, z = rotate_y(point[0], point[1], point[2], spin)
    x, y, z = rotate_x(x, y, z, tilt)
    return project(x, y, z)


# --- Build every chain ONCE as 3D points, paint later -------------------
CHAINS = []       # (points3d, color, width)
SEED_LOOPS = []   # (points3d, fill color, outline color)


def petal_color(k, total, offset, saturation, brightness):
    return colorsys.hsv_to_rgb((offset + k / total) % 1.0,
                               saturation, brightness)


def shade(color, factor):
    return tuple(c * factor for c in color)


def draw_petal(angle, base, length, width, bend, color, line_width, hatch_lines):
    half = []
    for i in range(STEPS + 1):
        s = i / STEPS
        half.append(width * math.sin(math.pi * s ** 0.9) ** 0.75)
    a = math.radians(angle)

    def chain3d(fraction):
        points = []
        for i in range(STEPS + 1):
            s = i / STEPS
            u = base + s * length
            v = fraction * half[i]
            x = u * math.cos(a) - v * math.sin(a)
            y = u * math.sin(a) + v * math.cos(a)
            z = bend * math.sin(math.pi * s)
            points.append((x, y, z))
        return points

    for k in range(hatch_lines):
        f = -0.8 + 1.6 * k / max(1, hatch_lines - 1)
        CHAINS.append((chain3d(f), shade(color, 0.72), max(1, line_width - 1)))
    CHAINS.append((chain3d(1) + chain3d(-1)[::-1], color, line_width))


def add_circle_3d(radius, tilt_x, spin_y, color):
    points = []
    for i in range(73):
        a = math.radians(i * 5)
        x, y, z = rotate_y(radius * math.cos(a), radius * math.sin(a), 0, spin_y)
        x, y, z = rotate_x(x, y, z, tilt_x)
        points.append((x, y, z))
    CHAINS.append((points, color, 1))


# --- Build the flower data ----------------------------------------------
# 1) Faint tilted guide circles (the 3D construction)
add_circle_3d(280, 48, 16, (0.48, 0.44, 0.58))
add_circle_3d(310, 58, -20, (0.40, 0.36, 0.50))
add_circle_3d(340, 38, 30, (0.35, 0.32, 0.44))

# 2) Outer sweeping petals — rainbow ring, dimmer + thinner
for k in range(OUTER_COUNT):
    draw_petal(k * 360 / OUTER_COUNT, 70, 300, 34, 30,
               petal_color(k, OUTER_COUNT, 0.25, 0.55, 0.85), 2, 3)

# 3) Middle petal ring (offset half a step)
for k in range(10):
    draw_petal(18 + k * 36, 92, 260, 54, 18,
               petal_color(k, 10, 0.12, 0.75, 0.95), 1, 7)

# 4) Inner petal ring (brightest rainbow)
for k in range(10):
    draw_petal(k * 36, 84, 300, 62, 14,
               petal_color(k, 10, 0.0, 0.90, 1.0), 3, 9)

# 5) Seed head — golden-angle spiral of tiny filled petals.
#    Skip the first seeds so a black centre hole stays.
for i in range(18, SEED_COUNT):
    ratio = math.sqrt(i / SEED_COUNT)
    r = SEED_RADIUS * ratio
    a = math.radians(i * GOLDEN_ANGLE)
    dome = 16 * (1 - ratio ** 2)
    seed_len = 16 + 16 * ratio
    seed_w = seed_len * 0.5
    tone = 1 + ((i % 5) - 2) * 0.07
    red = (0.22 + 0.50 * ratio) * tone
    green = (0.10 + 0.30 * ratio) * tone
    blue = (0.03 + 0.12 * ratio) * tone
    loop = []
    for side in (1, -1):
        for j in range(11):
            s = j / 10
            if side < 0:
                s = 1 - s
            u = r + (s - 0.5) * seed_len
            v = side * seed_w * math.sin(math.pi * s) ** 0.8
            x = u * math.cos(a) - v * math.sin(a)
            y = u * math.sin(a) + v * math.cos(a)
            z = dome + 2 * math.sin(math.pi * s)
            loop.append((x, y, z))
    SEED_LOOPS.append((loop, (red, green, blue),
                       (red * 0.45, green * 0.45, blue * 0.45)))


# --- Draw one frame: spin the whole flower, then project ----------------
def draw_frame(spin, tilt):
    t.clear()
    for points3d, color, width in CHAINS:
        t.penup()
        x, y = spin_project(points3d[0], spin, tilt)
        t.goto(x, y)
        t.pendown()
        t.color(color)
        t.pensize(width)
        for point in points3d[1:]:
            x, y = spin_project(point, spin, tilt)
            t.goto(x, y)
        t.penup()
    for loop, fill, outline in SEED_LOOPS:
        t.fillcolor(fill)
        t.color(outline)
        t.pensize(2)
        t.penup()
        x, y = spin_project(loop[0], spin, tilt)
        t.goto(x, y)
        t.pendown()
        t.begin_fill()
        for point in loop[1:]:
            x, y = spin_project(point, spin, tilt)
            t.goto(x, y)
        t.end_fill()
        t.penup()


# --- First: one clear still frame -----------------------------------------
draw_frame(0, 6)
turtle.update()

# --- Then: animate — sway side to side in 3D, frame by frame -------------
# (Redrawing every frame can take a minute on a slow phone — normal!)
for frame in range(FRAMES):
    tilt = 6 + 10 * math.sin(math.radians(frame * 9))
    draw_frame(55 * math.sin(math.radians(frame * 6)), tilt)
    turtle.update()

turtle.done()
