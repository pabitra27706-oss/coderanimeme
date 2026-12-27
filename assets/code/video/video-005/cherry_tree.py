"""Grow a cherry blossom tree with recursion.

One branch function calls itself twice -- left and right, smaller each
time -- until only blossom tips remain. Change the numbers at the top
to grow autumn, winter or neon-night trees instead.

Run:  python3 cherry_tree.py
Code. Create. Grow. -- CoderAnimeMe
"""

import math
import random
import time
import turtle

# --- Try these numbers ---------------------------------------------------
MAX_DEPTH = 8                      # deeper = more branches (5 = sapling, 11 = explosion)
SHRINK = 0.75                      # each child branch is 75% of its parent
ANGLE = 25                         # how wide the tree spreads, in degrees
TRUNK = (101, 67, 33)              # brown
BLOSSOM = (255, 105, 180)          # spring pink  -> autumn: (255, 140, 40)
PETALS = 36                        # blossoms that drift down at the end

TIPS = []                          # branch-tip positions, saved while growing

t = turtle.Turtle()
t.speed(0)
t.hideturtle()


def mix(col_a, col_b, fraction):
    """Blend two (r, g, b) colours. fraction 0 = col_a, 1 = col_b."""
    return tuple(int(a + (b - a) * fraction) for a, b in zip(col_a, col_b))


def blossom(tip_x, tip_y, count, radius_min, radius_max):
    """Stamp a few soft pink dots around a branch tip."""
    for _ in range(count):
        x = tip_x + random.uniform(-14, 14)
        y = tip_y + random.uniform(-10, 14)
        radius = random.uniform(radius_min, radius_max)
        shade = mix(BLOSSOM, (255, 220, 240), random.random())
        t.penup()
        t.goto(x, y)
        t.pendown()
        t.fillcolor(shade)
        t.begin_fill()
        t.circle(radius)
        t.end_fill()
        t.penup()
        t.goto(tip_x, tip_y)  # come back to the branch tip
        t.pendown()


def branch(length, depth, width):
    """Draw one branch, then grow two smaller branches from its tip."""
    progress = 1 - depth / MAX_DEPTH          # 0 at trunk, 1 at tips
    colour = mix(TRUNK, BLOSSOM, progress ** 1.3)
    t.color(colour)
    t.pensize(max(1, width))

    t.forward(length)

    if depth == 0:
        TIPS.append((t.xcor(), t.ycor()))  # remember this tip for falling petals
        blossom(t.xcor(), t.ycor(), 3, 5, 10)
    elif depth == 1:
        blossom(t.xcor(), t.ycor(), 2, 4, 7)
    if depth > 0:
        # Left child: the SAME function, calling itself smaller.
        turn = random.uniform(ANGLE - 7, ANGLE + 7)
        t.left(turn)
        branch(length * random.uniform(SHRINK - 0.05, SHRINK + 0.07), depth - 1, width * 0.7)
        t.right(turn)

        # Right child: same trick, other side.
        turn = random.uniform(ANGLE - 7, ANGLE + 7)
        t.right(turn)
        branch(length * random.uniform(SHRINK - 0.05, SHRINK + 0.07), depth - 1, width * 0.7)
        t.left(turn)

    t.backward(length)


def fall_petals():
    """Let blossoms and a few leaves drift down from the tips, swaying."""
    petals = []
    for x, y in random.sample(TIPS, min(PETALS, len(TIPS))):
        petal = turtle.Turtle()
        petal.shape("circle")
        petal.penup()
        petal.speed(0)
        if random.random() < 0.2:  # a few green leaves among the pink
            petal.color((170, 230, 160))
        else:
            petal.color(mix(BLOSSOM, (255, 220, 240), random.random()))
        petal.shapesize(random.uniform(0.35, 0.65))
        petal.goto(x, y)
        drift = random.uniform(0, 6.28)      # each petal sways differently
        speed = random.uniform(1.2, 2.4)     # ... and falls at its own pace
        petals.append((petal, drift, speed))

    for step in range(100):
        for petal, drift, speed in petals:
            if petal.ycor() > -300:
                sway = math.sin(step / 6 + drift) * 1.6
                petal.goto(petal.xcor() + sway, petal.ycor() - speed)
            else:
                petal.hideturtle()           # landed: stop moving it
        turtle.update()
        time.sleep(0.03)


def main():
    random.seed(42)  # same seed = same tree every run. Change it for a new tree.
    screen = turtle.Screen()
    screen.setup(900, 700)
    screen.colormode(255)
    screen.bgcolor((11, 16, 32))  # channel navy

    t.penup()
    t.goto(0, -215)
    t.pendown()
    t.left(90)  # point straight up

    turtle.tracer(0)  # draw nothing until update() -- the tree blooms at once
    branch(105, MAX_DEPTH, 14)
    turtle.update()

    fall_petals()  # ... then the blossoms let go and drift down

    turtle.done()


if __name__ == "__main__":
    main()
