# Lotus with Turtle - CoderAnimeMe Video-004
import math, time, turtle
O = (0, -45)
def rot(x, y, a):
    r = math.radians(a)
    return (x * math.cos(r) + y * math.sin(r),
            -x * math.sin(r) + y * math.cos(r))
def petal(t, a, L, W, fill, vein, org=O):
    pts = []
    for i in range(21):
        s = i / 20
        pts.append((-W * math.sin(math.pi * s) ** 1.15, L * s))
    for i in range(19, 0, -1):
        s = i / 20
        pts.append((W * math.sin(math.pi * s) ** 1.15, L * s))
    bend = 22 * a / 60
    t.penup(); t.goto(org[0] + rot(pts[0][0], pts[0][1], a)[0],
                      org[1] + rot(pts[0][0], pts[0][1], a)[1])
    t.pendown(); t.fillcolor(fill); t.pencolor(vein); t.pensize(2)
    t.begin_fill()
    for x, y in pts[1:]:
        rx, ry = rot(x + bend * (y / L) ** 2, y, a)
        t.goto(org[0] + rx, org[1] + ry)
    t.end_fill()
    ex, ey = rot(bend * 0.72 ** 2, L * 0.72, a)
    t.penup(); t.goto(org); t.pendown(); t.pensize(1)
    t.goto(org[0] + ex, org[1] + ey)
def ellipse(t, cx, cy, rx, ry, c, fill=False):
    t.penup(); t.goto(cx + rx, cy); t.pencolor(c); t.fillcolor(c)
    t.pensize(3); t.pendown()
    if fill: t.begin_fill()
    for i in range(1, 41):
        a = 2 * math.pi * i / 40
        t.goto(cx + rx * math.cos(a), cy + ry * math.sin(a))
    if fill: t.end_fill()
def main():
    s = turtle.Screen()
    s.setup(480, 850); s.title("Lotus - CoderAnimeMe")
    s.colormode(255); s.bgcolor("#0f172a")
    t = turtle.Turtle(); t.speed(0); t.hideturtle(); turtle.tracer(0)
    for i in range(16):
        t.penup(); t.goto(-210 + (i * 131) % 420, 150 + (i * 89) % 230 - 3)
        c = ["#ffd166", "#00c2ff", "#ffffff"][i % 3]
        t.fillcolor(c); t.pencolor(c); t.pendown()
        t.begin_fill(); t.circle(2 + i % 3); t.end_fill()
    ellipse(t, 0, -240, 150, 15, "#00c2ff")
    ellipse(t, 0, -264, 185, 18, "#2a9db8")
    t.pencolor("#2d9d6b"); t.pensize(7); t.penup(); t.goto(0, -55); t.pendown()
    for i in range(1, 21):
        u = i / 20
        t.goto(2 * (1 - u) * u * -25 + u * u * 15,
               (1 - u) ** 2 * -55 + 2 * (1 - u) * u * -150 + u * u * -245)
    petal(t, -112, 125, 27, "#2f7d5b", "#1e5c40", (12, -238))
    petal(t, 112, 115, 25, "#35855e", "#1e5c40", (12, -238))
    layers = [
        ([-58, -39, -19, 0, 19, 39, 58], 228, 50,
         ["#ef476f", "#f45c7f", "#fa6f92", "#fb7f9c",
          "#fa6f92", "#f45c7f", "#ef476f"], "#c9184a"),
        ([-44, -22, 0, 22, 44], 188, 43,
         ["#ff7096", "#ff8fab", "#ffa4bb", "#ff8fab", "#ff7096"], "#d6336c"),
        ([-23, 0, 23], 148, 38,
         ["#ffb3c6", "#ffc9d6", "#ffb3c6"], "#e5385f")]
    for angles, L, W, colours, vein in layers:
        for a, c in zip(angles, colours):
            petal(t, a, L, W, c, vein)
        turtle.update(); time.sleep(0.35)
    ellipse(t, 0, -41, 48, 16, "#c9184a", True)
    turtle.update(); s.mainloop()
main()
