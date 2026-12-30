"""A silent visual proof. The old square stays visible as each new border grows."""

from lessonkit import GOLD, INK, MINT, SKY, Lesson, label
from manim import (
    DOWN,
    LEFT,
    PI,
    RIGHT,
    UP,
    FadeIn,
    FadeOut,
    LaggedStart,
    Square,
    VGroup,
)


class OddSquares(Lesson):
    def construct(self):
        unit = 0.97 if self.tall else 0.91
        top = UP * (4.54 if self.tall else 3.07)
        bottom = DOWN * (3.56 if self.tall else 3.0)
        center = UP * (0.35 if self.tall else 0.07)
        title = label("Can odd numbers build a square?", 43, limit=10)
        if self.tall:
            title = label("Can odd numbers\nbuild a square?", 47)
        title.move_to(top)
        self.safe(title)
        self.add(title)

        def cell(x, y, color):
            return Square(
                side_length=0.89 * unit,
                color=color,
                stroke_width=2.6,
                fill_color=color,
                fill_opacity=0.38,
            ).move_to(center + unit * (x * RIGHT + y * DOWN))

        # Add the bottom row, then the remaining right column without the shared corner.
        def border(n):
            off = (n - 1) / 2
            row = VGroup(*(cell(i - off, off, GOLD) for i in range(n)))
            column = VGroup(*(cell(off, j - off, GOLD) for j in reversed(range(n - 1))))
            assert len(row) + len(column) == 2 * n - 1
            return row, column

        def formula(n):
            tokens = []
            for i in range(1, n + 1):
                if i > 1:
                    tokens.append(label("+", 42))
                tokens.append(label(str(2 * i - 1), 47, GOLD if i == n else SKY))
            tokens.extend([label("=", 42), label(str(n) + "²", 46, INK)])
            return VGroup(*tokens).arrange(RIGHT, buff=0.17).move_to(bottom)

        old = VGroup()
        equation = None
        for n, cue in enumerate([0.35, 2.65, 5.6, 10.6], start=1):
            self.until(cue)
            if n > 1:
                self.play(
                    old.animate.shift((LEFT + UP) * unit / 2).set_color(SKY),
                    FadeOut(equation),
                    run_time=0.55,
                )
            row, col = border(n)
            equation = formula(n)
            self.safe(row, equation)
            self.play(
                LaggedStart(
                    *(FadeIn(c, shift=UP * 0.12) for c in [*row, *col]), lag_ratio=0.43
                ),
                run_time=0.34 + 0.16 * n,
            )
            old.add(*row, *col)
            self.play(FadeIn(equation), run_time=0.45)
            if n == 3:
                self.until(8.2)
                prompt = label("How many tiles next?", 44, limit=6.9).move_to(top)
                self.play(FadeOut(title), run_time=0.26)
                self.play(FadeIn(prompt), run_time=0.34)
                title = prompt
            if n == 4:
                self.play(FadeOut(title), run_time=0.3)

        self.until(14.05)
        self.play(
            FadeOut(equation),
            old.animate.shift((LEFT + UP) * unit / 2).set_color(SKY),
            run_time=0.55,
        )
        row, col = border(5)
        col.set_color(MINT)
        five = label("5", 48, GOLD).move_to(top + LEFT * 0.72)
        plus = label("+", 42).move_to(top)
        four = label("4", 48, MINT).move_to(top + RIGHT * 0.72)
        self.play(
            LaggedStart(*(FadeIn(c, shift=UP * 0.16) for c in row), lag_ratio=0.38),
            FadeIn(five),
            run_time=1.2,
        )
        self.until(16.45)
        self.play(
            LaggedStart(*(FadeIn(c, shift=LEFT * 0.16) for c in col), lag_ratio=0.38),
            FadeIn(plus),
            FadeIn(four),
            run_time=1.15,
        )
        explain = label("One row. One shorter column.", 35, limit=7.1).move_to(bottom)
        self.play(FadeIn(explain), run_time=0.55)
        self.until(20.05)
        count = VGroup(five, plus, four)
        nine = label("5 + 4 = 9", 45, GOLD).move_to(top)
        self.play(
            FadeOut(explain), FadeOut(count), col.animate.set_color(GOLD), run_time=0.5
        )
        self.play(FadeIn(nine), run_time=0.4)
        total = formula(5)
        self.safe(total, row, col)
        self.play(FadeIn(total), run_time=0.5)
        self.until(23.25)
        self.play(FadeOut(nine), FadeOut(total), run_time=0.45)
        rule = label("Each new border is odd.", 41, limit=7).move_to(top)
        nrow = label("n", 47, GOLD, slant="ITALIC").next_to(row, DOWN, buff=0.18)
        ncol = label("n − 1", 37, MINT).next_to(col, RIGHT, buff=0.16)
        if self.tall:
            # Put the column label outside the tiles even on a narrow screen.
            ncol.rotate(PI / 2).next_to(col, RIGHT, buff=0.16)
        self.play(col.animate.set_color(MINT), FadeIn(nrow), FadeIn(ncol), run_time=0.6)
        result = VGroup(
            label("n", 44, GOLD),
            label("+", 40),
            label("(n − 1)", 44, MINT),
            label("=  2n − 1", 44),
        ).arrange(RIGHT, buff=0.18)
        result.move_to(bottom + DOWN * (0.35 if not self.tall else 0.45))
        self.safe(ncol, nrow, result, rule)
        self.play(FadeIn(result), run_time=0.55)
        self.until(26.5)
        self.play(FadeIn(rule), run_time=0.55)
        self.until(29)
        self.play(
            FadeOut(rule), FadeOut(result), FadeOut(nrow), FadeOut(ncol), run_time=0.42
        )
        final = label("The first n odd numbers", 40, limit=7).move_to(top)
        total_n = label("1 + 3 + ··· + (2n − 1) = n²", 39, limit=7).move_to(bottom)
        self.safe(final, total_n)
        self.play(
            FadeIn(final), FadeIn(total_n), col.animate.set_color(GOLD), run_time=0.7
        )
        self.until(34)
