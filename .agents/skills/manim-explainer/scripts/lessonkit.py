"""A small Manim Community vocabulary. Coordinates use 8 units on the short side."""

import manimpango
import numpy as np
from manim import (
    ORIGIN,
    RIGHT,
    UP,
    Circle,
    Dot,
    Line,
    Scene,
    Text,
    VGroup,
    config,
)

INK = "#F6F5EF"
SOFT = "#B2C2C9"
GOLD = "#FFDA61"
MINT = "#5CE2BD"
ROSE = "#FF8FA4"
SKY = "#7BBFF6"
BLACKBOARD = "#000000"
GRID = "#245566"
SERIF = next(
    (
        f
        for f in ("Latin Modern Roman", "CMU Serif", "DejaVu Serif", "Times New Roman")
        if f in manimpango.list_fonts()
    ),
    "serif",
)


def label(words, size=36, color=INK, *, limit=None, font=SERIF, **kwargs):
    """Typeset a short phrase. Reject unreadable overflow instead of silently shrinking."""
    obj = Text(words, font=font, font_size=size, color=color, **kwargs)
    if limit is not None and obj.width > limit:
        if limit / obj.width < 0.8:
            raise ValueError(f"Rephrase or split {words!r} to fit {limit:.1f} units")
        obj.scale_to_fit_width(limit)
    return obj


def marker(point, color=INK, r=0.095):
    return (
        VGroup(
            Circle(
                radius=r * 1.65,
                color=color,
                stroke_width=2.5,
                fill_opacity=1,
                fill_color=BLACKBOARD,
            ),
            Dot(radius=r * 0.67, color=color),
        )
        .move_to(point)
        .set_z_index(5)
    )


def graph_paper(center=ORIGIN, unit=1, x_steps=4, y_steps=4):
    """A finite grid, with a quieter half step. Major lines pass through center."""
    lines = VGroup()
    for direction, normal, length, count in (
        (UP, RIGHT, y_steps, x_steps),
        (RIGHT, UP, x_steps, y_steps),
    ):
        for i in range(-2 * count, 2 * count + 1):
            p = np.array(center) + normal * (i * unit / 2)
            half = direction * length * unit
            fade = 1 - 0.65 * (abs(i) / (2 * count)) ** 3
            lines.add(
                Line(
                    p - half,
                    p + half,
                    color=GRID,
                    stroke_width=1.35 if i % 2 == 0 else 0.8,
                    stroke_opacity=fade * (0.9 if i % 2 == 0 else 0.48),
                )
            )
    return lines.set_z_index(-10)


def gentle(t):
    """Quintic easing with zero speed and acceleration at each end."""
    return t**3 * (10 + t * (6 * t - 15))


class Lesson(Scene):
    """One timing track works across layouts. Measure holds against absolute cues."""

    def setup(self):
        self.tall = config.pixel_height > config.pixel_width
        self.w, self.h = config.frame_width, config.frame_height
        self.camera.background_color = BLACKBOARD
        self.fps = float(config.frame_rate)

    def reveal(self, *animations, end, **kwargs):
        """Land a diagram change on a spoken cue, with smooth starts and stops."""
        frames = round((end - self.time) * self.fps)
        if frames < 2:
            raise ValueError(f"Allow more time for the reveal ending at {end}s")
        self.play(*animations, run_time=frames / self.fps, rate_func=gentle, **kwargs)

    def until(self, second):
        frames = round((second - self.time) * self.fps)
        if frames < -1:
            raise ValueError(f"Missed cue {second:.2f}s at {self.time:.2f}s")
        if frames > 0:
            self.wait(frames / self.fps)

    def safe(self, *objects, margin=0.34, gap=None):
        """Check edges and, optionally, spacing between simultaneous labels."""
        boxes = []
        for obj in objects:
            left, right = obj.get_left()[0], obj.get_right()[0]
            bottom, top = obj.get_bottom()[1], obj.get_top()[1]
            if (
                min(
                    left + self.w / 2,
                    self.w / 2 - right,
                    bottom + self.h / 2,
                    self.h / 2 - top,
                )
                < margin
            ):
                raise ValueError(f"{obj!r} outside safe area at {self.time:.2f}s")
            if gap is not None:
                for other, l2, r2, b2, t2 in boxes:
                    if max(left - r2, l2 - right, bottom - t2, b2 - top) < gap - 1e-6:
                        raise ValueError(
                            f"Leave {gap} units between {other!r} and {obj!r} "
                            f"at {self.time:.2f}s"
                        )
                boxes.append((obj, left, right, bottom, top))
