"""A right-angle walk. Reuse the same endpoints throughout the explanation."""

from lessonkit import GOLD, INK, MINT, Lesson, graph_paper, label, marker
from manim import (
    DOWN,
    LEFT,
    RIGHT,
    UP,
    Arrow,
    Create,
    Dot,
    FadeIn,
    FadeOut,
    GrowArrow,
    Line,
    MoveAlongPath,
    ShowPassingFlash,
    VGroup,
    linear,
)


class Walk(Lesson):
    def construct(self):
        u = 1.22 if self.tall else 1.21
        center = UP * 2.08 + LEFT * 0.27 if self.tall else LEFT * 2.99 + UP * 0.38
        note = DOWN * 3.05 if self.tall else RIGHT * 3.53
        a = center - RIGHT * 1.5 * u - UP * 2 * u
        b, c = a + RIGHT * 3 * u, a + (3 * RIGHT + 4 * UP) * u
        # Align all three points to major grid lines. The grid is just a ruler.
        paper = graph_paper(center + RIGHT * 0.5 * u, u, 3, 3)
        self.add(paper)
        start, finish = marker(a), marker(c)
        walker = Dot(a, color=GOLD, radius=0.115).set_z_index(6)
        foot = label("Start", 31).next_to(start, LEFT, buff=0.16)
        end = label("Finish", 31).next_to(finish, UP, buff=0.16)
        leg1 = Line(a, b, color=GOLD, stroke_width=6)
        leg2 = Line(b, c, color=GOLD, stroke_width=6)
        m3 = label("3 m", 40, GOLD).next_to(leg1, DOWN, buff=0.22)
        m4 = label("4 m", 40, GOLD).next_to(leg2, RIGHT, buff=0.23)
        self.safe(start, foot, end, m3, m4)
        self.add(start, foot, walker)
        self.until(0.55)
        self.play(
            Create(leg1),
            MoveAlongPath(walker, leg1.copy()),
            run_time=1.66,
            rate_func=linear,
        )
        self.play(FadeIn(m3), run_time=0.33)
        self.play(
            Create(leg2),
            MoveAlongPath(walker, leg2.copy()),
            run_time=2.20,
            rate_func=linear,
        )
        self.play(
            FadeIn(m4), FadeOut(walker), FadeIn(finish), FadeIn(end), run_time=0.4
        )
        ask = label(
            "How far from\nthe start?", 52, limit=5.7, line_spacing=0.85
        ).move_to(note)
        self.play(FadeIn(ask), run_time=0.55)
        self.until(8.95)
        self.play(FadeOut(ask), run_time=0.32)
        path = VGroup(leg1, leg2)
        trace = Line(a, b).add_line_to(c).set_stroke(INK, 10)
        self.play(
            ShowPassingFlash(trace, time_width=0.35), run_time=2.15, rate_func=linear
        )

        def row(tokens, point, gap=0.17):
            group = VGroup(*[label(s, 48, col) for s, col in tokens]).arrange(
                RIGHT, buff=gap
            )
            return group.move_to(point)

        add = row(
            [("3 m", GOLD), ("+", INK), ("4 m", GOLD), ("=", INK), ("7 m", GOLD)], note
        )
        self.safe(ask, add)
        self.until(11.8)
        self.play(FadeIn(add[0]), m3.animate.scale(1.15), run_time=0.35)
        self.play(
            FadeIn(add[1:3]),
            m3.animate.scale(1 / 1.15),
            m4.animate.scale(1.15),
            run_time=0.52,
        )
        self.play(m4.animate.scale(1 / 1.15), run_time=0.3)
        self.until(13.35)
        self.play(FadeIn(add[3:]), run_time=0.55)
        distance = label("Distance", 44, GOLD).move_to(note + 0.92 * UP)
        self.until(14.8)
        self.play(FadeIn(distance), run_time=0.55)
        self.until(17.25)
        self.play(
            FadeOut(distance),
            FadeOut(add),
            path.animate.set_opacity(0.52),
            run_time=0.55,
        )
        direct = Arrow(a, c, buff=0.18, color=MINT, stroke_width=7, tip_length=0.32)
        self.play(GrowArrow(direct), run_time=2.34)
        self.until(21.2)
        corner = VGroup(
            Line(b + LEFT * 0.33, b + (LEFT + UP) * 0.33),
            Line(b + (LEFT + UP) * 0.33, b + UP * 0.33),
        ).set_stroke(INK, 3.4)
        self.play(Create(corner), path.animate.set_opacity(1), run_time=0.58)
        self.until(22.5)
        self.play(
            ShowPassingFlash(direct.copy().set_color(INK), time_width=0.45),
            run_time=1.12,
        )
        sq = row(
            [("3²", GOLD), ("+", INK), ("4²", GOLD), ("=", INK), ("25", MINT)],
            note + 0.5 * UP,
        )
        five = label("5 m", 42, MINT).move_to(center + LEFT * 0.66 + UP * 0.19)
        self.safe(sq, five)
        self.until(24.22)
        self.play(FadeIn(sq[0]), run_time=0.5)
        self.until(25.28)
        self.play(FadeIn(sq[1:3]), run_time=0.58)
        self.until(26.48)
        self.play(FadeIn(sq[3:]), run_time=0.54)
        root = row([("25", MINT), ("=", INK), ("5²", MINT)], note - 0.55 * UP)
        self.safe(root)
        self.until(27.88)
        self.play(FadeIn(root[:2]), run_time=0.55)
        self.until(29.02)
        self.play(FadeIn(root[2]), FadeIn(five), run_time=0.58)
        self.until(30.65)
        self.play(FadeOut(sq), FadeOut(root), FadeOut(corner), run_time=0.48)
        displacement = label("Displacement", 42, MINT).move_to(note + DOWN * 0.52)
        short = label("5 m", 50).next_to(displacement, DOWN, buff=0.27)
        direction = Arrow(
            [0, 0, 0],
            [0.39, 0.52, 0],
            buff=0,
            color=MINT,
            stroke_width=4,
            tip_length=0.16,
        )
        short = (
            VGroup(short, direction)
            .arrange(RIGHT, buff=0.22)
            .next_to(displacement, DOWN, buff=0.23)
        )
        distance.move_to(note + UP * 1.48)
        total = label("7 m", 50).next_to(distance, DOWN, buff=0.27)
        if self.tall:
            # Keep both measurements above the optional phone captions.
            VGroup(displacement, short).arrange(RIGHT, buff=0.52).move_to(
                note + DOWN * 0.52
            )
            distance.move_to(note + UP * 0.58).align_to(displacement, LEFT)
            total.move_to(distance).align_to(short, LEFT)
        self.safe(distance, total, displacement, short, gap=0.16)
        self.play(FadeIn(displacement), FadeIn(short), run_time=0.6)
        self.until(33.32)
        self.play(FadeIn(distance), FadeIn(total), run_time=0.55)
        self.until(35.6)
        self.play(
            ShowPassingFlash(
                Line(direct.get_start(), direct.get_end(), color=INK, stroke_width=9),
                time_width=0.34,
            ),
            run_time=1.3,
        )
        self.until(38)
