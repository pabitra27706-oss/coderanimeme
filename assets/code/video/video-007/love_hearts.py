"""Love Hearts with Python Turtle

One classic heart trick, reused again and again:
a big glowing heart, more little hearts,
falling mini hearts and a starry sky.

The heart(f, c) function is the whole secret:
forward, a 210-degree arc, a 138-degree turn, another
210-degree arc, forward - and the path closes perfectly
into a heart you can fill with any colour.

Change MESSAGE to write your own words - and change
any heart size, tilt or colour to remix the whole scene.

Code. Create. Grow. - CoderAnimeMe
"""

from turtle import Turtle, Screen, tracer, update
import random

random.seed(7)                      # same starry sky every run

# ---------------------------------------------------------------
# Stage settings (experiment with these!)
MESSAGE = "I Love You 🐱"              # the words under the hearts
SKY = (0.05, 0.04, 0.14)            # deep navy night sky
# ---------------------------------------------------------------

screen = Screen()
screen.colormode(1.0)
screen.bgcolor(SKY)
screen.title("Love Hearts")

pen = Turtle()
pen.hideturtle()
pen.speed(0)


def heart(t, f, c):
    """Draw one filled heart on turtle t.

    f is the straight side length, c is the radius of each
    round lobe. lt(40) + fd(f) climbs one side, circle(c, 210)
    draws the first lobe, rt(138) aims across the top dip,
    circle(c, 210) draws the second lobe, fd(f) comes home.
    """
    t.begin_fill()
    t.left(40)
    t.forward(f)
    t.circle(c, 210)
    t.right(138)
    t.circle(c, 210)
    t.forward(f)
    t.end_fill()


def place_heart(t, x, y, f, c, tilt=0):
    """Jump to (x, y), aim the turtle, draw a heart there."""
    t.penup()
    t.goto(x, y)
    t.setheading(tilt)
    t.pendown()
    heart(t, f, c)


def stars():
    """Sprinkle 90 tiny stars across the night sky."""
    pen.pencolor("white")
    for _ in range(90):
        x = random.randint(-380, 380)
        y = random.randint(-290, 330)
        pen.penup()
        pen.goto(x, y)
        pen.dot(random.randint(1, 3), "white")



def make_rain():
    """Create 18 tiny heart turtles that will fall like rain."""
    rain = []
    for _ in range(18):
        t = Turtle()
        t.hideturtle()
        t.speed(0)
        t.pensize(2)
        t.pencolor("white")
        t.fillcolor(random.choice(["#ff4d6d", "#ff8fab", "#ffb3c6"]))
        # fall in side bands, so they never hide the message
        x = random.choice([random.randint(-360, -175),
                           random.randint(175, 360)])
        rain.append({
            "t": t,
            "x": x,
            "y": random.randint(140, 330),
            "f": random.randint(20, 36),
            "c": random.randint(10, 18),
            "tilt": random.randint(-25, 25),
            "speed": random.uniform(2.0, 5.0),
        })
    return rain


def step_falling(rain):
    """Move every rain heart down a little; wrap it to the top."""
    for h in rain:
        h["y"] -= h["speed"]
        if h["y"] < -300:
            h["y"] = 330
            h["x"] = random.choice([random.randint(-360, -175),
                                    random.randint(175, 360)])
        h["t"].clear()
        place_heart(h["t"], h["x"], h["y"], h["f"], h["c"], h["tilt"])


def main():
    tracer(0)                       # draw in memory first...

    # 1. the starry sky
    stars()
    update()                        # ...then show it

    # 2. the big heart (the original trick, bigger!)
    pen.pencolor("white")
    pen.fillcolor("red")
    pen.pensize(5)
    place_heart(pen, -55, -95, 150, 75)
    update()

    # 3. more love: same function, new sizes, tilts and colours
    pen.fillcolor("#ff4d6d")
    place_heart(pen, 115, 85, 100, 50, 35)

    pen.fillcolor("#ff8fab")
    place_heart(pen, -215, 85, 75, 37, -30)
    place_heart(pen, 210, -60, 60, 30, 20)

    pen.fillcolor("#ffb3c6")
    place_heart(pen, -95, 165, 55, 27, -15)
    update()

    # 4. the message, underlined
    pen.pencolor("white")
    pen.pensize(5)
    pen.penup()
    pen.goto(0, -205)
    pen.pendown()
    pen.write(MESSAGE, align="center", font=("arial", 44, "bold"))
    pen.penup()
    pen.goto(-155, -228)
    pen.pendown()
    pen.goto(170, -228)
    update()

    # 5. now let the mini hearts rain down
    rain = make_rain()
    for frame in range(90):
        step_falling(rain)
        update()

    screen.mainloop()


if __name__ == "__main__":
    main()
