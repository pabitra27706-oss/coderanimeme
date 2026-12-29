"""Headless turtle shim for Gate 2/3/4 checks (harness only, NOT shipped).

Implements the turtle subset used by CoderAnimeMe codes: Screen setup /
bgcolor, Turtle goto/line/fill/dot/circle/write/clear, tracer+update.
Each Turtle gets its own RGBA layer (creation order = stacking order,
mirroring Tk canvas stacking); update() composites a snapshot only for
frames the runner asked for (sample thumbs or named proof frames).
Config comes from env vars read by shim_run.py:
  SHIM_MODE=sample  -> save thumb frames every SHIM_SAMPLE_EVERY updates
  SHIM_MODE=proofs  -> save full PNGs for frames in SHIM_PROOF_MAP (json)
"""
import json
import math
import os

from PIL import Image, ImageDraw, ImageFont, ImageColor

CANVAS = {"w": 800, "h": 600, "bg": (0, 0, 0), "colormode": 1.0}
STATE = {"frame": 0, "turtles": [], "tracer_n": 1}
FONT_CACHE = {}
_NAMED = {"white": (255, 255, 255), "black": (0, 0, 0)}


def _rgb(colour):
    if colour is None:
        return (0, 0, 0)
    if isinstance(colour, str):
        if colour in _NAMED:
            return _NAMED[colour]
        return ImageColor.getrgb(colour)[:3]
    vals = tuple(colour)
    if len(vals) == 3 and all(isinstance(v, float) or (0.0 <= v <= 1.0)
                              for v in vals) and CANVAS["colormode"] == 1.0:
        return tuple(max(0, min(255, int(round(v * 255)))) for v in vals)
    return tuple(int(v) for v in vals[:3])


def _xy(x, y):
    return (x + CANVAS["w"] / 2.0, CANVAS["h"] / 2.0 - y)


def _font(size, bold):
    key = (int(size), bold)
    if key not in FONT_CACHE:
        path = ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
                if bold else
                "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
        try:
            FONT_CACHE[key] = ImageFont.truetype(path, int(size))
        except OSError:
            FONT_CACHE[key] = ImageFont.load_default()
    return FONT_CACHE[key]


def _mode():
    return os.environ.get("SHIM_MODE", "")


def _wanted(frame):
    mode = _mode()
    if mode == "sample":
        return frame % int(os.environ.get("SHIM_SAMPLE_EVERY", "12")) == 0
    if mode == "proofs":
        try:
            return str(frame) in json.loads(
                os.environ.get("SHIM_PROOF_MAP", "{}"))
        except Exception:
            return False
    return False


def _snapshot(frame):
    img = Image.new("RGB", (CANVAS["w"], CANVAS["h"]), CANVAS["bg"])
    for t in STATE["turtles"]:
        if t.layer is not None:
            img.paste(t.layer, (0, 0), t.layer)
    outdir = os.environ.get("SHIM_OUTDIR", ".")
    os.makedirs(outdir, exist_ok=True)
    if _mode() == "sample":
        img.resize((320, int(320 * CANVAS["h"] / CANVAS["w"]))).save(
            os.path.join(outdir, "thumb_%05d.png" % frame))
    else:
        mapping = json.loads(os.environ.get("SHIM_PROOF_MAP", "{}"))
        img.save(os.path.join(outdir, mapping[str(frame)]))


def _bump_frame():
    frame = STATE["frame"]
    STATE["frame"] = frame + 1
    if _wanted(frame):
        _snapshot(frame)


class Screen:
    def setup(self, width=None, height=None, startx=None, starty=None):
        if width:
            CANVAS["w"] = int(width)
        if height:
            CANVAS["h"] = int(height)
        for t in STATE["turtles"]:
            t._new_layer()
        return self

    def bgcolor(self, *args):
        if args:
            CANVAS["bg"] = _rgb(args[0] if len(args) == 1 else args)
        return CANVAS["bg"]

    def bgpic(self, *a, **k):
        return None

    def title(self, *a, **k):
        return None

    def tracer(self, n=1, delay=10):
        STATE["tracer_n"] = n

    def update(self):
        _bump_frame()

    def delay(self, *a, **k):
        return None

    def mainloop(self):
        return None

    def exitonclick(self):
        return None

    def colormode(self, cmode=None):
        if cmode is not None:
            CANVAS["colormode"] = cmode
        return CANVAS["colormode"]

    def window_width(self):
        return CANVAS["w"]

    def window_height(self):
        return CANVAS["h"]


class Turtle:
    def __init__(self):
        self.x, self.y = 0.0, 0.0
        self.heading = 0.0
        self.pen = True
        self.pen_col = (255, 255, 255)
        self.fill_col = (255, 255, 255)
        self.pen_size = 1
        self.visible = True
        self._fill = None
        self._new_layer()
        STATE["turtles"].append(self)

    def _new_layer(self):
        self.layer = Image.new(
            "RGBA", (CANVAS["w"], CANVAS["h"]), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.layer)

    # -- state ---------------------------------------------------------
    def speed(self, *a, **k):
        return None

    def hideturtle(self):
        self.visible = False

    def showturtle(self):
        self.visible = True

    def isvisible(self):
        return self.visible

    def penup(self):
        self.pen = False

    def pendown(self):
        self.pen = True

    up = penup
    down = pendown

    def pensize(self, w=None):
        if w is not None:
            self.pen_size = max(1, int(w))
        return self.pen_size

    width = pensize

    def pencolor(self, *args):
        if args:
            self.pen_col = _rgb(args[0] if len(args) == 1 else args)
        return self.pen_col

    def fillcolor(self, *args):
        if args:
            self.fill_col = _rgb(args[0] if len(args) == 1 else args)
        return self.fill_col

    def color(self, *args):
        if len(args) == 1:
            self.pen_col = self.fill_col = _rgb(args[0])
        elif len(args) >= 2:
            self.pen_col = _rgb(args[0])
            self.fill_col = _rgb(args[1])
        return self.pen_col, self.fill_col

    def position(self):
        return (self.x, self.y)

    pos = position

    def xcor(self):
        return self.x

    def ycor(self):
        return self.y

    def heading_fn(self):
        return self.heading

    def setheading(self, deg):
        self.heading = float(deg) % 360.0

    def left(self, deg):
        self.heading = (self.heading + float(deg)) % 360.0

    def right(self, deg):
        self.heading = (self.heading - float(deg)) % 360.0

    def home(self):
        self.penup()
        self.x, self.y = 0.0, 0.0
        self.heading = 0.0

    def clear(self):
        self._new_layer()
        self._fill = None

    def reset(self):
        self.clear()
        self.home()

    # -- movement / drawing ---------------------------------------------
    def goto(self, x, y=None):
        if y is None:
            x, y = x
        nx, ny = float(x), float(y)
        if self._fill is not None:
            self._fill.append((nx, ny))
        elif self.pen:
            self.draw.line([_xy(self.x, self.y), _xy(nx, ny)],
                           fill=self.pen_col + (255,),
                           width=self.pen_size, joint="curve")
        self.x, self.y = nx, ny

    setpos = goto
    setposition = goto

    def forward(self, dist):
        a = math.radians(self.heading)
        self.goto(self.x + dist * math.cos(a), self.y + dist * math.sin(a))

    backward = lambda self, d: self.forward(-d)  # noqa: E731

    def begin_fill(self):
        self._fill = [(self.x, self.y)]

    def end_fill(self):
        if self._fill is None:
            return
        pts = [_xy(x, y) for x, y in self._fill]
        if len(pts) >= 3:
            self.draw.polygon(pts, fill=self.fill_col + (255,),
                              outline=self.pen_col + (255,),
                              width=max(1, self.pen_size))
        self._fill = None

    def dot(self, size=None, colour=None):
        r = (5 if size is None else int(size)) / 2.0
        cx, cy = _xy(self.x, self.y)
        col = _rgb(colour) if colour is not None else self.pen_col
        self.draw.ellipse([cx - r, cy - r, cx + r, cy + r],
                          fill=col + (255,))

    def circle(self, radius, extent=360, steps=None):
        r = abs(float(radius))
        # centre is 90 degrees left of heading (right if radius < 0)
        side = 1 if radius >= 0 else -1
        ca = math.radians(self.heading + 90 * side)
        cx, cy = self.x + r * math.cos(ca), self.y + r * math.sin(ca)
        start = math.degrees(math.atan2(self.y - cy, self.x - cx))
        sweep = float(extent) * side
        n = steps or max(12, int(abs(sweep) / 5))
        pts = []
        for i in range(n + 1):
            a = math.radians(start + sweep * i / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        if self._fill is not None:
            self._fill.extend(pts[1:])
        elif self.pen:
            self.draw.line([_xy(x, y) for x, y in pts],
                           fill=self.pen_col + (255,),
                           width=self.pen_size, joint="curve")
        self.x, self.y = pts[-1]
        self.heading = (start + sweep + 90 * side) % 360.0

    def write(self, text, align="center", font=None, move=False):
        size, bold = 12, False
        if font:
            parts = list(font)
            if len(parts) > 1:
                size = parts[1]
            if len(parts) > 2 and "bold" in str(parts[2]):
                bold = True
        anchor = {"center": "mm", "left": "lm", "right": "rm",
                  "centre": "mm"}.get(str(align).lower(), "mm")
        # turtle places text on the baseline; shim centres vertically
        # which reads the same at proof scale.
        self.draw.text(_xy(self.x, self.y), str(text),
                       fill=self.pen_col + (255,),
                       font=_font(size, bold), anchor=anchor)

    def stamp(self):
        return 1

    def shape(self, *a, **k):
        return None

    def shapesize(self, *a, **k):
        return None

    def color_fn(self):
        return self.pen_col


# module-level API (some codes use `from turtle import *` style funcs)
_default = {"t": None}


def _dt():
    if _default["t"] is None:
        _default["t"] = Turtle()
    return _default["t"]


def colormode(cmode=None):
    return Screen().colormode(cmode)


def tracer(n=1, delay=10):
    STATE["tracer_n"] = n


def update():
    _bump_frame()


def done():
    return None


def mainloop():
    return None


def bgcolor(*args):
    return Screen().bgcolor(*args)


def setup(width=None, height=None, startx=None, starty=None):
    return Screen().setup(width, height)


def title(text=""):
    return None


def delay(*a, **k):
    return None


def exitonclick():
    return None


def __getattr__(name):
    # forward any other turtle function to the default turtle
    return getattr(_dt(), name)
