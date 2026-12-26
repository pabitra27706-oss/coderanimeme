import turtle


def recursive_branch(length, depth):
    # Base case: stop when there are no smaller branches left to draw.
    if depth == 0 or length < 3:
        return

    # Recursive case: draw one segment, then draw two smaller branches.
    turtle.forward(length)
    turtle.left(25)
    recursive_branch(length * 0.72, depth - 1)
    turtle.right(50)
    recursive_branch(length * 0.72, depth - 1)
    turtle.left(25)
    turtle.backward(length)


def main():
    screen = turtle.Screen()
    screen.setup(width=900, height=1200)
    screen.setworldcoordinates(-450, -600, 450, 600)
    screen.bgcolor("#0f172a")
    screen.title("Recursive Geometry | Fractal Mandala")

    turtle.speed(3)
    turtle.pensize(2)
    turtle.penup()
    turtle.goto(0, 0)
    turtle.setheading(90)
    turtle.pendown()
    turtle.hideturtle()

    colors = ["#22d3ee", "#f472b6", "#a78bfa", "#facc15"]

    # Rotating the same recursive branch creates a fractal mandala.
    for arm in range(12):
        turtle.pencolor(colors[arm % len(colors)])
        recursive_branch(135, 5)
        turtle.left(30)

    turtle.done()


main()
