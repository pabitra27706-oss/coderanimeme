"""
Lotus Flower with Python Turtle
CoderAnimeMe — Video-004

Layers of pointed-oval petals fanned around a centre,
on a stem, over rippling water. Colours: channel pink -> cyan.
Run:  python lotus.py
"""
import math
import time
import turtle

ORIGIN = (0, -45)          # where all petals grow from


def rotate(x, y, angle):
    """Rotate point (x, y) clockwise by angle degrees (0 = up)."""
    rad = math.radians(angle)
    return (x * math.cos(rad) + y * math.sin(rad),
            -x * math.sin(rad) + y * math.cos(rad))


def petal_points(length, width, steps=20):
    """Pointed-oval petal outline: left edge up, right edge back down."""
    points = []
    for i in range(steps + 1):
        s = i / steps
        half = width * math.sin(math.pi * s) ** 1.15
        points.append((-half, length * s))
    for i in range(steps - 1, 0, -1):
        s = i / steps
        half = width * math.sin(math.pi * s) ** 1.15
        points.append((half, length * s))
    return points


def draw_petal(t, angle, length, width, fill, vein, origin=ORIGIN):
    # tips curl gently outward, more for the outer petals
    bend = 22 * abs(angle) / 60 if angle != 0 else 0
    if angle < 0:
        bend = -bend
    points = []
    for x, y in petal_points(length, width):
        s = y / length
        rx, ry = rotate(x + bend * s ** 2, y, angle)
        points.append((origin[0] + rx, origin[1] + ry))

    t.penup()
    t.goto(points[0])
    t.pendown()
    t.fillcolor(fill)
    t.pencolor(vein)
    t.pensize(2)
    t.begin_fill()
    for point in points[1:]:
        t.goto(point)
    t.end_fill()

    tip_x, tip_y = rotate(bend * 0.72 ** 2, length * 0.72, angle)
    t.penup()
    t.goto(origin)
    t.pendown()
    t.pensize(1)
    t.goto(origin[0] + tip_x, origin[1] + tip_y)


def ellipse_points(cx, cy, rx, ry, steps=40):
    return [(cx + rx * math.cos(2 * math.pi * i / steps),
             cy + ry * math.sin(2 * math.pi * i / steps))
            for i in range(steps)]


def draw_ellipse(t, cx, cy, rx, ry, color, filled=False):
    points = ellipse_points(cx, cy, rx, ry)
    t.penup()
    t.goto(points[0])
    t.pencolor(color)
    t.fillcolor(color)
    t.pensize(3)
    t.pendown()
    if filled:
        t.begin_fill()
    for point in points[1:]:
        t.goto(point)
    if filled:
        t.end_fill()


def dot(t, x, y, radius, color):
    t.penup()
    t.goto(x, y - radius)
    t.fillcolor(color)
    t.pencolor(color)
    t.pendown()
    t.begin_fill()
    t.circle(radius)
    t.end_fill()


def stem(t):
    """Curved stem: quadratic bezier from the flower down to the water."""
    p0, p1, p2 = (0, -55), (-25, -140), (15, -232)
    t.pencolor("#2d9d6b")
    t.pensize(7)
    t.penup()
    t.goto(p0)
    t.pendown()
    for i in range(1, 21):
        s = i / 20
        x = (1 - s) ** 2 * p0[0] + 2 * (1 - s) * s * p1[0] + s ** 2 * p2[0]
        y = (1 - s) ** 2 * p0[1] + 2 * (1 - s) * s * p1[1] + s ** 2 * p2[1]
        t.goto(x, y)


def main():
    screen = turtle.Screen()
    screen.setup(480, 850)                 # tall window for 9:16 Shorts
    screen.title("Lotus — CoderAnimeMe")
    screen.colormode(255)
    screen.bgcolor("#0f172a")

    t = turtle.Turtle()
    t.speed(0)
    t.hideturtle()
    turtle.tracer(0)

    # sparkles in the night sky
    for i in range(16):
        x = -210 + (i * 131) % 420
        y = 150 + (i * 89) % 230
        dot(t, x, y, 2 + i % 3, ["#ffd166", "#00c2ff", "#ffffff"][i % 3])

    # water ripples + leaves (behind the flower)
    draw_ellipse(t, 0, -240, 150, 15, "#00c2ff")
    draw_ellipse(t, 0, -264, 185, 18, "#2a9db8")
    stem(t)
    draw_petal(t, -112, 125, 27, "#2f7d5b", "#1e5c40", origin=(12, -238))
    draw_petal(t, 112, 115, 25, "#35855e", "#1e5c40", origin=(12, -238))

    # petal layers, back -> front: (angles, length, width, colours, vein)
    layers = [
        ([-58, -39, -19, 0, 19, 39, 58], 228, 50,
         ["#ef476f", "#f45c7f", "#fa6f92", "#fb7f9c",
          "#fa6f92", "#f45c7f", "#ef476f"], "#c9184a"),
        ([-44, -22, 0, 22, 44], 188, 43,
         ["#ff7096", "#ff8fab", "#ffa4bb", "#ff8fab", "#ff7096"], "#d6336c"),
        ([-23, 0, 23], 148, 38,
         ["#ffb3c6", "#ffc9d6", "#ffb3c6"], "#e5385f"),
    ]
    for angles, length, width, colours, vein in layers:
        for angle, colour in zip(angles, colours):
            draw_petal(t, angle, length, width, colour, vein)
        turtle.update()
        time.sleep(0.35)                   # a beat between layers (for video)

    # cup hiding the petal bases
    draw_ellipse(t, ORIGIN[0], ORIGIN[1] + 4, 56, 20, "#d6336c", filled=True)

    turtle.update()
    screen.mainloop()


if __name__ == "__main__":
    main()
