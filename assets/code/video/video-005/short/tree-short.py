import math
import random
import time
import turtle

MAX_DEPTH = 8
SHRINK = 0.75
ANGLE = 25
TRUNK = (101, 67, 33)
BLOSSOM = (255, 105, 180)
PETALS = 36

TIPS = []

t = turtle.Turtle()
t.speed(0)
t.hideturtle()


def mix(a, b, f):
    return tuple(int(x + (y - x) * f) for x, y in zip(a, b))


def blossom(tip_x, tip_y, count, r_min, r_max):
    for _ in range(count):
        x = tip_x + random.uniform(-14, 14)
        y = tip_y + random.uniform(-10, 14)
        t.penup()
        t.goto(x, y)
        t.pendown()
        t.fillcolor(mix(BLOSSOM, (255, 220, 240), random.random()))
        t.begin_fill()
        t.circle(random.uniform(r_min, r_max))
        t.end_fill()
        t.penup()
        t.goto(tip_x, tip_y)
        t.pendown()


def branch(length, depth, width):
    t.color(mix(TRUNK, BLOSSOM, (1 - depth / MAX_DEPTH) ** 1.3))
    t.pensize(max(1, width))
    t.forward(length)
    if depth == 0:
        TIPS.append((t.xcor(), t.ycor()))
        blossom(t.xcor(), t.ycor(), 3, 5, 10)
    elif depth == 1:
        blossom(t.xcor(), t.ycor(), 2, 4, 7)
    if depth > 0:
        turn = random.uniform(ANGLE - 7, ANGLE + 7)
        t.left(turn)
        branch(length * random.uniform(SHRINK - 0.05, SHRINK + 0.07), depth - 1, width * 0.7)
        t.right(turn)
        turn = random.uniform(ANGLE - 7, ANGLE + 7)
        t.right(turn)
        branch(length * random.uniform(SHRINK - 0.05, SHRINK + 0.07), depth - 1, width * 0.7)
        t.left(turn)
    t.backward(length)


def fall_petals():
    petals = []
    for x, y in random.sample(TIPS, min(PETALS, len(TIPS))):
        petal = turtle.Turtle()
        petal.shape("circle")
        petal.penup()
        petal.speed(0)
        if random.random() < 0.2:
            petal.color((170, 230, 160))
        else:
            petal.color(mix(BLOSSOM, (255, 220, 240), random.random()))
        petal.shapesize(random.uniform(0.35, 0.65))
        petal.goto(x, y)
        petals.append((petal, random.uniform(0, 6.28), random.uniform(1.2, 2.4)))
    for step in range(100):
        for petal, drift, speed in petals:
            if petal.ycor() > -300:
                sway = math.sin(step / 6 + drift) * 1.6
                petal.goto(petal.xcor() + sway, petal.ycor() - speed)
            else:
                petal.hideturtle()
        turtle.update()
        time.sleep(0.03)


random.seed(42)
screen = turtle.Screen()
screen.setup(900, 700)
screen.colormode(255)
screen.bgcolor((11, 16, 32))
t.penup()
t.goto(0, -215)
t.pendown()
t.left(90)
turtle.tracer(0)
branch(105, MAX_DEPTH, 14)
turtle.update()
fall_petals()
turtle.done()
