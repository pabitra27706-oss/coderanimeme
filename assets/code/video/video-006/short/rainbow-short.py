from turtle import *
from colorsys import hsv_to_rgb
from math import cos, sin, radians
colormode(1.0)
bgcolor(0.05, 0.06, 0.12)
pensize(3)
speed(0)
tracer(0)
hideturtle()
h = 0.71
for i in range(150):
    a = i * 2.4
    penup()
    setpos(110 * cos(radians(a)), 110 * sin(radians(a)))
    setheading(a + 270)
    pendown()
    color(hsv_to_rgb(h, 1, 1))
    circle(90, 270)
    h += 0.004
update()
