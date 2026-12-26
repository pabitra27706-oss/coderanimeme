import turtle
import math
import colorsys

WIDTH, HEIGHT = 900, 1200
BG = "#0f172a"


def ellipse(cx, cy, rx, ry, fill, outline=None, width=3):
    turtle.penup()
    turtle.goto(cx + rx, cy)
    turtle.pendown()
    turtle.pensize(width)
    turtle.pencolor(outline or fill)
    turtle.fillcolor(fill)
    turtle.begin_fill()
    for i in range(1, 181):
        angle = 2 * math.pi * i / 180
        turtle.goto(cx + rx * math.cos(angle), cy + ry * math.sin(angle))
    turtle.end_fill()


def polygon(points, fill, outline=None, width=3):
    turtle.penup()
    turtle.goto(*points[0])
    turtle.pendown()
    turtle.pensize(width)
    turtle.pencolor(outline or fill)
    turtle.fillcolor(fill)
    turtle.begin_fill()
    for point in points[1:]:
        turtle.goto(*point)
    turtle.goto(*points[0])
    turtle.end_fill()


def line(points, color, width=4):
    turtle.penup()
    turtle.goto(*points[0])
    turtle.pendown()
    turtle.pensize(width)
    turtle.pencolor(color)
    for point in points[1:]:
        turtle.goto(*point)


def arc(cx, cy, rx, ry, start, end, color, width=4):
    turtle.penup()
    turtle.goto(cx + rx * math.cos(start), cy + ry * math.sin(start))
    turtle.pendown()
    turtle.pensize(width)
    turtle.pencolor(color)
    for i in range(1, 41):
        angle = start + (end - start) * i / 40
        turtle.goto(cx + rx * math.cos(angle), cy + ry * math.sin(angle))


def star(cx, cy, radius, color):
    points = []
    for i in range(10):
        angle = math.pi / 2 + i * math.pi / 5
        r = radius if i % 2 == 0 else radius * 0.42
        points.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
    polygon(points, color)


def setup():
    screen = turtle.Screen()
    screen.setup(WIDTH, HEIGHT)
    screen.bgcolor(BG)
    screen.title("Anime Character | CoderAnimeMe")
    screen.tracer(0)
    turtle.speed(0)
    turtle.hideturtle()
    return screen


def draw_character(screen):
    # Neon backdrop and small deterministic sparkles.
    ellipse(0, 80, 365, 440, BG, "#164e63", 4)
    for i in range(14):
        x = -390 + (i * 73) % 780
        y = -520 + (i * 137) % 1040
        star(x, y, 5 + (i % 3) * 2, "#164e63")
    screen.update()

    # Hair behind the face and the shirt.
    ellipse(0, 170, 285, 325, "#312e81", "#7c3aed", 5)
    polygon([(-190, -190), (-300, -560), (300, -560), (190, -190)],
            "#1e1b4b", "#22d3ee", 5)
    screen.update()

    # Face, ears, and hair locks.
    ellipse(-235, 80, 35, 55, "#ffd7b5", "#f472b6", 3)
    ellipse(235, 80, 35, 55, "#ffd7b5", "#f472b6", 3)
    ellipse(0, 90, 235, 265, "#ffd7b5", "#f472b6", 4)
    polygon([(-250, 220), (-300, -100), (-210, -40), (-180, 180)],
            "#312e81", "#7c3aed", 4)
    polygon([(250, 220), (300, -100), (210, -40), (180, 180)],
            "#312e81", "#7c3aed", 4)
    polygon([(-245, 250), (-190, 390), (-80, 300), (0, 410),
             (80, 300), (190, 390), (245, 250), (170, 290),
             (80, 240), (0, 330), (-80, 240), (-170, 290)],
            "#4c1d95", "#a855f7", 4)
    screen.update()

    # Large anime eyes with colored irises and highlights.
    for x in (-95, 95):
        iris = "#22d3ee" if x < 0 else "#f472b6"
        ellipse(x, 80, 58, 76, "#ffffff", "#1e1b4b", 4)
        ellipse(x, 75, 32, 48, iris, "#1e1b4b", 2)
        ellipse(x, 70, 15, 28, "#1e1b4b")
        ellipse(x - 10, 100, 10, 14, "#ffffff")
    line([(-145, 175), (-95, 190), (-45, 175)], "#4c1d95", 5)
    line([(45, 175), (95, 190), (145, 175)], "#4c1d95", 5)
    line([(0, 45), (-8, 20), (8, 20)], "#d97706", 3)
    arc(0, -25, 70, 55, math.pi * 1.1, math.pi * 1.9, "#be185d", 4)
    ellipse(-165, -15, 45, 20, "#f9a8d4")
    ellipse(165, -15, 45, 20, "#f9a8d4")
    screen.update()

    # Shirt collar and rainbow accent stars.
    polygon([(-100, -150), (0, -250), (100, -150), (60, -140),
             (0, -190), (-60, -140)], "#f472b6", "#fbcfe8", 3)
    for i, (x, y) in enumerate([(-350, 350), (350, 350), (-350, -250),
                                (350, -250), (0, 500)]):
        color = colorsys.hsv_to_rgb(i / 5, 0.75, 1.0)
        star(x, y, 18, color)
    screen.update()


def main():
    screen = setup()
    draw_character(screen)
    turtle.done()


main()
