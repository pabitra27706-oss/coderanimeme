"""Rainbow Mandala with Python Turtle

150 rainbow arcs, placed one by one around a ring,
weave themselves into a glowing mandala.

Each step: jump to a point on the ring, point the turtle
along the ring, draw a big 270-degree arc, shift the hue.

Change the ring radius, arc radius, or turn angle and the
same loop grows a completely different pattern.

Code. Create. Grow. - CoderAnimeMe
"""

from turtle import *
from colorsys import hsv_to_rgb
from math import cos, sin, radians

# ---------------------------------------------------------------
# Settings (experiment with these!)
STEPS = 150          # how many arcs to draw
RING_RADIUS = 110    # the invisible ring the arcs start on
ARC_RADIUS = 90      # radius of each arc
ARC = 270            # how far each arc bends (try 90, 180)
START_HUE = 0.71     # 0.00 = red, 0.33 = green, 0.66 = blue
HUE_STEP = 0.004     # how fast the colour cycles through the rainbow
# ---------------------------------------------------------------


def draw_mandala():
    """Place 150 arcs around a ring, cycling through the rainbow."""
    hue = START_HUE
    step = 360 / STEPS       # spread the arcs evenly around the circle
    for i in range(STEPS):
        angle = i * step

        # 1. jump (pen up) to this arc's start point on the ring
        penup()
        setpos(RING_RADIUS * cos(radians(angle)),
               RING_RADIUS * sin(radians(angle)))

        # 2. point along the ring, pen down, pick the next rainbow colour
        setheading(angle + 270)
        pendown()
        color(hsv_to_rgb(hue, 1, 1))

        # 3. draw the arc, then move a little along the rainbow
        circle(ARC_RADIUS, ARC)
        hue += HUE_STEP


def main():
    colormode(1.0)              # colours as 0.0 - 1.0 numbers
    bgcolor(0.05, 0.06, 0.12)   # deep space navy background
    pensize(3)                  # nice thick glowing lines
    speed(0)                    # fastest drawing
    tracer(0)                   # draw in memory first...
    hideturtle()

    draw_mandala()
    update()                    # ...then show it all at once


if __name__ == "__main__":
    main()
