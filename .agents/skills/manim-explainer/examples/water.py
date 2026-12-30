"""Conservation of atoms. A counting diagram, not a microscopic reaction path."""

from math import cos, radians, sin

from lessonkit import BLACKBOARD, GOLD, ROSE, SKY, SOFT, Lesson, label
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    ApplyMethod,
    Arrow,
    Circle,
    Create,
    FadeIn,
    FadeOut,
    LaggedStart,
    Line,
    VGroup,
    there_and_back,
)


def atom(element, point):
    color, radius = (SKY, 0.35) if element == "H" else (ROSE, 0.46)
    ring = Circle(
        radius=radius,
        stroke_width=3.6,
        color=color,
        fill_color=BLACKBOARD,
        fill_opacity=1,
    )
    return VGroup(ring, label(element, 34, color)).move_to(point).set_z_index(3)


def bond(a, b):
    return Line(a, b, color=SOFT, stroke_width=4).set_z_index(-1)


def formula(parts):
    """Basic formula tokens with manually lowered subscripts for Pango fonts."""
    result = VGroup()
    for coefficient, elements in parts:
        if coefficient:
            result.add(label(str(coefficient), 48, GOLD))
        for symbol, count in elements:
            letter = label(symbol, 48)
            if count > 1:
                sub = (
                    label(str(count), 29)
                    .next_to(letter, RIGHT, buff=0.035)
                    .shift(DOWN * 0.23)
                )
                result.add(VGroup(letter, sub))
            else:
                result.add(letter)
    return result.arrange(RIGHT, buff=0.065, aligned_edge=UP)


class Water(Lesson):
    def construct(self):
        top = UP * (4.25 if self.tall else 2.86)
        bottom = -top
        question = label("How many water molecules?", 40, limit=7).move_to(top)
        # Every on-screen token survives the regrouping. No copies of atoms.
        h_points = [x * RIGHT + y * UP for x in (-2.22, 2.22) for y in (0.58, -0.58)]
        o_points = [LEFT * 0.67, RIGHT * 0.67]
        hs = VGroup(*(atom("H", p) for p in h_points))
        os = VGroup(*(atom("O", p) for p in o_points))
        before = VGroup(
            bond(*h_points[:2]),
            bond(*h_points[2:]),
            *(bond(*o_points).shift(UP * y) for y in (-0.075, 0.075)),
        )
        hydrogen = [(2, [("H", 2)])]
        oxygen = [(None, [("O", 2)])]
        water = [(2, [("H", 2), ("O", 1)])]
        reactants = VGroup(formula(hydrogen), label("+", 45), formula(oxygen)).arrange(
            RIGHT, buff=0.25
        )
        reactants.move_to(bottom)
        self.safe(question, hs, os, reactants)
        self.add(question, hs, os, before)
        self.play(FadeIn(reactants), run_time=0.7)
        self.until(3)
        self.play(FadeOut(reactants), run_time=0.4)
        counts = VGroup(label("4 H", 44, SKY), label("2 O", 44, ROSE)).arrange(
            RIGHT, buff=0.88
        )
        counts.move_to(bottom)
        self.play(
            LaggedStart(
                *(ApplyMethod(h.scale, 1.22, rate_func=there_and_back) for h in hs),
                lag_ratio=0.45,
            ),
            FadeIn(counts[0]),
            run_time=1.9,
        )
        self.play(
            LaggedStart(
                *(ApplyMethod(o.scale, 1.2, rate_func=there_and_back) for o in os),
                lag_ratio=0.45,
            ),
            FadeIn(counts[1]),
            run_time=1.45,
        )
        self.until(7.5)
        key = label("Two H per O in water", 43, limit=7).move_to(top)
        self.play(FadeOut(question), FadeOut(before), run_time=0.46)
        self.play(FadeIn(key), run_time=0.4)

        # Bookkeeping only. Align each pair without crossing any token paths.
        offset = 1.62 if self.tall else 2.17
        a = radians(104.5 / 2)
        x, y = 1.32 * sin(a), 1.32 * cos(a)
        centers = [sign * offset * RIGHT + UP * 0.4 for sign in (-1, 1)]
        destinations = [
            p + sign * x * RIGHT - y * UP for p in centers for sign in (-1, 1)
        ]
        # Lift before translating so the oxygen tokens clear the upper hydrogens.
        self.play(*(o.animate.shift(UP * 1.61) for o in os), run_time=0.6)
        self.play(
            *(o.animate.move_to(p + UP * 1.21) for o, p in zip(os, centers)),
            run_time=0.72,
        )
        self.play(
            hs[0].animate.move_to(destinations[0]),
            hs[1].animate.move_to(destinations[1]),
            hs[2].animate.move_to(destinations[3]),
            hs[3].animate.move_to(destinations[2]),
            run_time=1.6,
        )
        self.play(*(o.animate.move_to(p) for o, p in zip(os, centers)), run_time=0.8)
        after = VGroup(*(bond(centers[i // 2], p) for i, p in enumerate(destinations)))
        self.play(
            LaggedStart(*(Create(line) for line in after), lag_ratio=0.32), run_time=1.1
        )
        self.safe(hs, os, key, counts)
        self.until(14)
        product = formula(water).move_to(top)
        self.play(FadeOut(key), run_time=0.35)
        self.play(FadeIn(product), run_time=0.5)
        self.until(16.55)
        self.play(FadeOut(counts), run_time=0.46)
        arrow = Arrow(
            LEFT * 0.56, RIGHT * 0.56, stroke_width=3, tip_length=0.17, buff=0
        )
        eq = (
            VGroup(reactants, arrow, product.copy())
            .arrange(RIGHT, buff=0.25)
            .move_to(bottom)
        )
        if eq.width > 6.95 and self.tall:
            eq.scale_to_fit_width(6.95)
        self.safe(eq)
        self.play(
            FadeIn(reactants), FadeIn(arrow), product.animate.become(eq[2]), run_time=1
        )
        end = label("Same atoms. New bonds.", 40, limit=7).move_to(top)
        self.play(FadeIn(end), run_time=0.48)
        self.until(22)
