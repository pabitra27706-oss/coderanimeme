import turtle
import colorsys


def draw_spiral_arm(arm):
    # Start each arm from the center at a different angle.
    turtle.penup()
    turtle.home()
    turtle.setheading(arm * 120)
    turtle.pendown()

    # Loops create the spiral; colors create the rainbow effect.
    for i in range(140):
        hue = (i / 140 + arm * 0.33) % 1
        color = colorsys.hsv_to_rgb(hue, 0.85, 1.0)
        turtle.color(color)
        turtle.forward(1 + i * 0.65)
        turtle.left(59)


def rainbow_spiral():
    # Set up a dark, beautiful canvas.
    screen = turtle.Screen()
    screen.setup(900, 900)
    screen.bgcolor("#0f172a")
    screen.title("Rainbow Spiral | CoderAnimeMe")

    turtle.speed(0)
    turtle.pensize(3)
    turtle.hideturtle()

    # Three arms make the pattern feel full and balanced.
    for arm in range(3):
        draw_spiral_arm(arm)

    turtle.done()


rainbow_spiral()
