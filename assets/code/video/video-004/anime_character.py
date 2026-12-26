import math
import time
import turtle

WIDTH, HEIGHT = 900, 1200
BG = "#0f172a"
INK = "#172554"
SKIN = "#ffd7b5"
SKIN_LINE = "#9a3412"
PURPLE = "#4c1d95"
PURPLE_LIGHT = "#7c3aed"
CYAN = "#22d3ee"
PINK = "#f472b6"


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


def smooth_shape(points, fill, outline=None, width=3):
    """Closed Catmull-Rom curve for soft, organic shapes."""
    turtle.penup()
    turtle.goto(*points[0])
    turtle.pendown()
    turtle.pensize(width)
    turtle.pencolor(outline or fill)
    turtle.fillcolor(fill)
    turtle.begin_fill()
    count = len(points)
    for i in range(count):
        p0 = points[(i - 1) % count]
        p1 = points[i]
        p2 = points[(i + 1) % count]
        p3 = points[(i + 2) % count]
        for step in range(1, 9):
            t = step / 8
            x = 0.5 * (
                2 * p1[0]
                + (-p0[0] + p2[0]) * t
                + (2 * p0[0] - 5 * p1[0] + 4 * p2[0] - p3[0]) * t * t
                + (-p0[0] + 3 * p1[0] - 3 * p2[0] + p3[0]) * t * t * t
            )
            y = 0.5 * (
                2 * p1[1]
                + (-p0[1] + p2[1]) * t
                + (2 * p0[1] - 5 * p1[1] + 4 * p2[1] - p3[1]) * t * t
                + (-p0[1] + 3 * p1[1] - 3 * p2[1] + p3[1]) * t * t * t
            )
            turtle.goto(x, y)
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


def limb(points, color, width=42):
    line(points, INK, width + 10)
    line(points, color, width)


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


def show(screen):
    screen.update()
    time.sleep(0.06)


def setup():
    screen = turtle.Screen()
    screen.setup(width=WIDTH, height=HEIGHT)
    screen.setworldcoordinates(-WIDTH / 2, -HEIGHT / 2, WIDTH / 2, HEIGHT / 2)
    screen.bgcolor(BG)
    screen.title("Original Anime Ninja | Python Turtle")
    screen.tracer(0)
    turtle.speed(0)
    turtle.hideturtle()
    return screen


def draw_background(screen):
    ellipse(0, 150, 330, 360, "#111c3a", "#164e63", 2)
    for x, y, radius, color in [
        (-350, 390, 12, PINK), (350, 390, 10, "#facc15"),
        (-355, -240, 11, "#4ade80"), (355, -240, 12, "#60a5fa"),
        (-260, 510, 7, CYAN), (250, 510, 7, PINK),
        (-390, 40, 6, "#a78bfa"), (390, 40, 6, CYAN),
    ]:
        star(x, y, radius, color)
    show(screen)


def draw_character(screen):
    # Original star-ninja design: flowing scarf and headband ribbons.
    smooth_shape([
        (-70, 150), (-150, 125), (-230, 80), (-270, 20),
        (-220, 40), (-150, 85), (-80, 115),
    ], PINK, INK, 3)
    polygon([(-135, 375), (-220, 350), (-285, 365),
             (-250, 330), (-180, 325), (-130, 345)], CYAN, INK, 3)
    polygon([(135, 375), (220, 340), (285, 350),
             (250, 315), (180, 320), (135, 345)], PINK, INK, 3)
    show(screen)

    # Full-body stance with separate legs and shaped boots.
    limb([(-60, -100), (-100, -270), (-150, -440)], "#1e1b4b", 54)
    limb([(60, -100), (120, -250), (170, -400)], PURPLE, 54)
    line([(-80, -125), (-115, -275), (-165, -420)], CYAN, 5)
    line([(80, -125), (140, -260), (185, -390)], PINK, 5)
    smooth_shape([(-180, -420), (-125, -430), (-110, -470),
                  (-125, -505), (-220, -520), (-235, -490)],
                 "#0f172a", CYAN, 4)
    line([(-225, -505), (-130, -495)], "#e0f2fe", 4)
    smooth_shape([(140, -390), (195, -400), (225, -445),
                  (225, -485), (150, -500), (125, -460)],
                 "#0f172a", PINK, 4)
    line([(145, -485), (220, -475)], "#fce7f3", 4)
    show(screen)

    # Fitted jacket, belt, and an original star emblem.
    smooth_shape([
        (-110, 120), (-135, 40), (-90, -120), (-60, -150),
        (60, -150), (90, -120), (135, 40), (110, 120),
        (50, 145), (-50, 145),
    ], PURPLE, CYAN, 5)
    polygon([(-48, 110), (0, 75), (48, 110), (35, -105),
             (0, -135), (-35, -105)], "#1e1b4b")
    star(0, 15, 34, PINK)
    polygon([(-95, -105), (95, -105), (90, -75), (-90, -75)],
            "#0f172a", PINK, 3)
    ellipse(0, -90, 23, 17, "#facc15", INK, 2)
    show(screen)

    # A glowing sword is drawn before the hand so the grip sits on top.
    line([(255, 325), (320, 450)], "#fbbf24", 9)
    polygon([(320, 450), (342, 500), (330, 555),
             (308, 500)], "#e0f2fe", CYAN, 3)
    line([(330, 465), (330, 530)], "#ffffff", 3)
    star(320, 450, 15, "#facc15")

    # Raised and extended arms in a dynamic pose.
    limb([(-105, 90), (-200, 20), (-260, 100)], "#3730a3", 36)
    limb([(105, 90), (190, 170), (245, 300)], "#3730a3", 36)
    line([(-245, 85), (-265, 110)], CYAN, 38)
    line([(235, 285), (255, 310)], PINK, 38)
    ellipse(-275, 115, 25, 30, INK, CYAN, 3)
    ellipse(255, 325, 25, 30, INK, CYAN, 3)
    show(screen)

    # Hood, lower mask, and the exposed eye band.
    ellipse(0, 300, 165, 180, "#312e81", "#a855f7", 5)
    smooth_shape([
        (-120, 265), (-70, 245), (0, 240), (70, 245), (120, 265),
        (105, 190), (0, 145), (-105, 190),
    ], "#1e1b4b", CYAN, 4)
    smooth_shape([
        (-125, 335), (-70, 355), (0, 360), (70, 355), (125, 335),
        (115, 270), (70, 250), (0, 245), (-70, 250), (-115, 270),
    ], SKIN, SKIN_LINE, 3)
    show(screen)

    # Headband sits across the forehead and ties the design together.
    polygon([(-150, 355), (150, 355), (145, 392), (-145, 392)],
            PINK, INK, 4)
    ellipse(145, 374, 24, 24, PINK, INK, 3)
    for x in (-55, 55):
        smooth_shape([
            (x - 30, 295), (x - 20, 323), (x, 332),
            (x + 20, 323), (x + 30, 295), (x + 20, 267),
            (x, 258), (x - 20, 267),
        ], "#ffffff", INK, 3)
        ellipse(x, 292, 16, 25, CYAN, INK, 2)
        ellipse(x, 290, 7, 14, INK)
        ellipse(x - 6, 305, 5, 8, "#ffffff")
    line([(-80, 215), (0, 195), (80, 215)], "#38bdf8", 3)
    line([(-60, 180), (0, 165), (60, 180)], "#38bdf8", 3)
    show(screen)

    # Scarf knot and a few suit highlights finish the silhouette.
    smooth_shape([
        (-75, 145), (-40, 125), (0, 135), (40, 125),
        (75, 145), (55, 165), (0, 150), (-55, 165),
    ], PINK, INK, 3)
    line([(-100, 50), (-80, -50)], "#a78bfa", 4)
    line([(100, 50), (80, -50)], "#a78bfa", 4)
    show(screen)


def main():
    screen = setup()
    draw_background(screen)
    draw_character(screen)
    turtle.done()


main()
