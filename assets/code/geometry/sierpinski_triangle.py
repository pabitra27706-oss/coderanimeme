import turtle


def midpoint(first, second):
    return ((first[0] + second[0]) / 2, (first[1] + second[1]) / 2)


def draw_triangle(points, color):
    turtle.penup()
    turtle.goto(*points[0])
    turtle.pendown()
    turtle.pencolor(color)
    turtle.goto(*points[1])
    turtle.goto(*points[2])
    turtle.goto(*points[0])


def sierpinski(points, depth):
    # Base case: draw the smallest triangle and stop subdividing.
    if depth == 0:
        draw_triangle(points, "#22d3ee")
        return

    first, second, third = points
    first_mid = midpoint(first, second)
    second_mid = midpoint(second, third)
    third_mid = midpoint(third, first)

    # Recursive case: reproduce the same triangle at three smaller scales.
    sierpinski((first, first_mid, third_mid), depth - 1)
    sierpinski((first_mid, second, second_mid), depth - 1)
    sierpinski((third_mid, second_mid, third), depth - 1)


def main():
    screen = turtle.Screen()
    screen.setup(width=900, height=1200)
    screen.setworldcoordinates(-450, -600, 450, 600)
    screen.bgcolor("#0f172a")
    screen.title("Sierpinski Triangle | Recursive Geometry")

    turtle.speed(3)
    turtle.pensize(2)
    turtle.hideturtle()

    triangle = [(0, 430), (-360, -300), (360, -300)]
    sierpinski(triangle, 5)
    turtle.done()


main()
