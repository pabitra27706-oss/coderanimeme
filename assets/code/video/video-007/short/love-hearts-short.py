from turtle import Turtle, Screen, tracer, update
import random
random.seed(7)
screen = Screen()
screen.colormode(1.0)
screen.bgcolor((0.05, 0.04, 0.14))
screen.title("Love Hearts")
pen = Turtle()
pen.hideturtle()
pen.speed(0)
tracer(0)
def heart(t, f, c):
    t.begin_fill()
    t.left(40)
    t.forward(f)
    t.circle(c, 210)
    t.right(138)
    t.circle(c, 210)
    t.forward(f)
    t.end_fill()
def place(t, x, y, f, c, tilt=0):
    t.penup()
    t.goto(x, y)
    t.setheading(tilt)
    t.pendown()
    heart(t, f, c)
for _ in range(90):
    pen.penup()
    pen.goto(random.randint(-380, 380), random.randint(-290, 330))
    pen.dot(random.randint(1, 3), "white")
pen.pencolor("white")
pen.pensize(5)
pen.fillcolor("red")
place(pen, -55, -95, 150, 75)
pen.fillcolor("#ff4d6d")
place(pen, 115, 85, 100, 50, 35)
pen.fillcolor("#ff8fab")
place(pen, -215, 85, 75, 37, -30)
place(pen, 210, -60, 60, 30, 20)
pen.fillcolor("#ffb3c6")
place(pen, -95, 165, 55, 27, -15)
pen.pencolor("white")
pen.pensize(5)
pen.penup()
pen.goto(0, -205)
pen.pendown()
pen.write("I Love You 🐱", align="center", font=("arial", 44, "bold"))
pen.penup()
pen.goto(-155, -228)
pen.pendown()
pen.goto(170, -228)
update()
rain = []
for _ in range(18):
    t = Turtle()
    t.hideturtle()
    t.speed(0)
    t.pensize(2)
    t.pencolor("white")
    t.fillcolor(random.choice(["#ff4d6d", "#ff8fab", "#ffb3c6"]))
    x = random.choice([random.randint(-360, -175), random.randint(175, 360)])
    rain.append({"t": t, "x": x,
                 "y": random.randint(140, 330), "f": random.randint(20, 36),
                 "c": random.randint(10, 18), "tilt": random.randint(-25, 25),
                 "speed": random.uniform(2.0, 5.0)})
for frame in range(90):
    for h in rain:
        h["y"] -= h["speed"]
        if h["y"] < -300:
            h["y"] = 330
            h["x"] = random.choice([random.randint(-360, -175),
                                    random.randint(175, 360)])
        h["t"].clear()
        place(h["t"], h["x"], h["y"], h["f"], h["c"], h["tilt"])
    update()
screen.mainloop()
