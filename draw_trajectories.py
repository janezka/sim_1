"""Draw the trajectories in Trajectories_dataset with turtle graphics.

Every file in the folder holds lines in the format

    x y z _ time id 0

(z is ignored; the older 6-column format "x y _ time id 0" is read too).

All trajectories are replayed together, following the time column, each in
its own colour.  The data is magnified to fit the window: one factor
(pixels per metre) is used for both x and y, so shapes are not distorted.

Usage:
    python draw_trajectories.py [folder] [--width W] [--height H]
                                [--scale PX_PER_M] [--frames N]
"""

import argparse
import colorsys
import math
import turtle
from pathlib import Path

DATASET_FOLDER = "Trajectories_dataset"


# ---------------------------------------------------------------- data ----

def load_trajectories(folder=DATASET_FOLDER):
    """Read every *.txt file in folder.

    Returns {id: [(time, x, y), ...]} with each list sorted by time.
    Lines that do not match the format are skipped.
    """
    print("load_trajectories")
    trajectories = {}
    for path in sorted(Path(folder).glob("*.txt")):
        with open(path, encoding="utf-8") as f:
            for line in f:
                cols = line.split()
                if len(cols) == 7:           # x y z _ time id 0
                    t_col, id_col = 4, 5
                elif len(cols) == 6:         # older format: x y _ time id 0
                    t_col, id_col = 3, 4
                else:
                    continue
                try:
                    x, y = float(cols[0]), float(cols[1])
                    t = float(cols[t_col])
                except ValueError:
                    continue
                trajectories.setdefault(cols[id_col], []).append((t, x, y))
    for points in trajectories.values():
        points.sort()
    return trajectories


def bounding_box(trajectories):
    """(xmin, ymin, xmax, ymax) over all points of all trajectories."""
    xs = [x for pts in trajectories.values() for _, x, _ in pts]
    ys = [y for pts in trajectories.values() for _, _, y in pts]
    if not xs:
        raise ValueError("no points to draw")
    return min(xs), min(ys), max(xs), max(ys)


# ------------------------------------------------------------- scaling ----

def magnify_factor(box, width, height, margin=0.05):
    """Pixels per metre so that box fits the window, leaving a margin.

    margin is the fraction of the window kept free on each side.
    The same factor applies to x and y.  A box with no extent in one
    direction is fitted by the other; a single point gets factor 1.
    """
    xmin, ymin, xmax, ymax = box
    usable_w = width * (1 - 2 * margin)
    usable_h = height * (1 - 2 * margin)
    dx, dy = xmax - xmin, ymax - ymin
    factors = []
    if dx > 0:
        factors.append(usable_w / dx)
    if dy > 0:
        factors.append(usable_h / dy)
    return min(factors) if factors else 1.0


def to_screen(x, y, box, scale):
    """Map data (x, y) in metres to turtle coordinates in pixels.

    The centre of box goes to the centre of the window, (0, 0).
    """
    xmin, ymin, xmax, ymax = box
    cx, cy = (xmin + xmax) / 2, (ymin + ymax) / 2
    return (x - cx) * scale, (y - cy) * scale


# -------------------------------------------------------------- colours ----

def colours(n):
    """n clearly different colours, as (r, g, b) in 0..1, evenly spread hues."""
    return [colorsys.hsv_to_rgb(i / max(n, 1), 0.85, 0.85) for i in range(n)]


# ------------------------------------------------------------- drawing ----

def replay_order(trajectories):
    """All points of all trajectories as (time, id, x, y), sorted by time."""
    events = [(t, tid, x, y)
              for tid, pts in trajectories.items() for t, x, y in pts]
    events.sort(key=lambda e: e[0])
    return events


def draw(trajectories, width=800, height=800, scale=None, frames=500):
    """Open a turtle window and replay all trajectories together.

    scale   pixels per metre; None means fit the data to the window.
    frames  about how many times the screen is refreshed during the
            replay: fewer is faster, more is smoother.
    """
    print("draw start")
    box = bounding_box(trajectories)
    if scale is None:
        scale = magnify_factor(box, width, height)

    screen = turtle.Screen()
    screen.setup(width, height)
    screen.title(f"Trajectories  ({scale:.6g} px per m)")
    screen.colormode(1.0)
    screen.tracer(0)                       # draw off-screen, refresh manually

    # One turtle per trajectory: it is the moving object and draws its path.
    # Hidden until it reaches its first point, so it never shows at (0, 0).
    pens = {}
    for tid, colour in zip(trajectories, colours(len(trajectories))):
        pen = turtle.Turtle(shape="circle", visible=False)
        pen.shapesize(0.6)                 # object size, × the 20 px default
        pen.color(colour)                  # path and object in the same colour
        pen.width(2)
        pen.penup()
        pens[tid] = pen

    events = replay_order(trajectories)
    per_frame = max(1, math.ceil(len(events) / max(frames, 1)))
    started = set()
    for i, (_, tid, x, y) in enumerate(events, 1):
        pen = pens[tid]
        pen.goto(to_screen(x, y, box, scale))
        if tid not in started:             # first point: show it, start drawing
            pen.pendown()
            pen.showturtle()
            started.add(tid)
        if i % per_frame == 0:
            screen.update()
    screen.update()
    print("drav done")
    screen.exitonclick()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("folder", nargs="?", default=DATASET_FOLDER,
                        help=f"folder with trajectory files (default {DATASET_FOLDER})")
    parser.add_argument("--width", type=int, default=1800, help="window width, px")
    parser.add_argument("--height", type=int, default=1200, help="window height, px")
    parser.add_argument("--scale", type=float, default=None,
                        help="magnify factor in px per m (default: fit to window)")
    parser.add_argument("--frames", type=int, default=500,
                        help="screen refreshes during the replay (default 500)")
    args = parser.parse_args(argv)

    trajectories = load_trajectories(args.folder)
    if not trajectories:
        parser.error(f"no trajectory files found in {args.folder!r}")
    draw(trajectories, args.width, args.height, args.scale, args.frames)


if __name__ == "__main__":
    main()
