"""Run with python -m unittest discover -s tests after packaging."""

import json
import re
import sys
import unittest
import wave
from pathlib import Path
from zipfile import ZipFile

import yaml

from package_skill import ARCHIVE, SKILL

sys.path.insert(0, str(SKILL / "scripts"))
from render import captions, clock


class PackageChecks(unittest.TestCase):
    def test_metadata(self):
        doc = (SKILL / "SKILL.md").read_text()
        _, front, _ = doc.split("---", 2)
        metadata = yaml.safe_load(front)
        self.assertEqual(metadata["name"], SKILL.name)
        self.assertTrue(20 < len(metadata["description"]) <= 1024)
        ui = yaml.safe_load((SKILL / "agents" / "openai.yaml").read_text())
        self.assertIn("$" + SKILL.name, ui["interface"]["default_prompt"])
        self.assertTrue(ui["policy"]["allow_implicit_invocation"])

    def test_links_and_manifest(self):
        with ZipFile(ARCHIVE) as z:
            self.assertIsNone(z.testzip())
            for member in z.namelist():
                self.assertTrue(member.startswith(SKILL.name + "/"))
                self.assertNotIn("..", Path(member).parts)
                self.assertNotIn("__pycache__", member)
                self.assertEqual(z.read(member), (SKILL.parent / member).read_bytes())
            for page in SKILL.rglob("*.md"):
                for url in re.findall(r"\]\(([^)]*)\)", page.read_text()):
                    if not url.startswith("https://"):
                        item = (page.parent / url).resolve().relative_to(SKILL.parent)
                        self.assertIn(item.as_posix(), z.namelist())

    def test_cue_track(self):
        data = json.loads((SKILL / "examples" / "walk.json").read_text())
        with wave.open(str(SKILL / "examples" / "walk.wav"), "rb") as stream:
            seconds = stream.getnframes() / stream.getframerate()
        self.assertAlmostEqual(seconds, 38, places=2)
        self.assertEqual(captions(data, seconds).count(" --> "), len(data))
        self.assertEqual(clock(3599.9999), "01:00:00,000")

    def test_invalid_cues(self):
        valid = {"start": 0, "end": 1, "text": "Hello"}
        for bad in [
            [],
            [valid, valid],
            [dict(valid, end=5)],
            [dict(valid, start=-2)],
            [dict(valid, text="word " * 30)],
            [dict(valid, text="")],
        ]:
            with self.assertRaises(ValueError):
                captions(bad, 2)


class ReadabilityChecks(unittest.TestCase):
    def test_caption_breaks(self):
        from render import caption_lines

        phrase = "It forms the long side of a right triangle."
        lines = caption_lines(phrase)
        self.assertEqual(" ".join(lines), phrase)
        self.assertEqual(len(lines), 2)
        self.assertLess(abs(len(lines[0]) - len(lines[1])), 6)
        self.assertEqual(caption_lines("a" * 40), [])
        self.assertEqual(caption_lines("one two"), ["one two"])

    def test_label_spacing(self):
        from types import SimpleNamespace

        from lessonkit import Lesson
        from manim import RIGHT, Rectangle

        frame = SimpleNamespace(w=8, h=14, time=35.0)
        first = Rectangle(width=1, height=0.5)
        second = first.copy().shift(RIGHT * 1.1)
        Lesson.safe(frame, first, second)
        with self.assertRaisesRegex(ValueError, "35.00s"):
            Lesson.safe(frame, first, second, gap=0.16)
        second.shift(RIGHT * 0.06)
        Lesson.safe(frame, first, second, gap=0.16)
        with self.assertRaisesRegex(ValueError, "outside safe area"):
            Lesson.safe(frame, second.shift(RIGHT * 3))

    def test_caption_overlap(self):
        from tempfile import TemporaryDirectory

        from PIL import Image
        from review import preview_caption

        with TemporaryDirectory() as tmp:
            Path(tmp, "track.srt").write_text(
                "1\n00:00:00,500 --> 00:00:02,000\nTest line\n"
            )
            blank = Image.new("RGB", (250, 444))
            before, warning = preview_caption(blank, 0.2, tmp)
            self.assertFalse(warning)
            self.assertIsNone(before.getbbox())
            shown, warning = preview_caption(blank, 1, tmp)
            self.assertFalse(warning)
            self.assertTrue(shown.getbbox())
            busy = blank.copy()
            busy.paste("#ffda61", shown.getbbox())
            _, warning = preview_caption(busy, 1, tmp)
            self.assertTrue(warning)


class NarrationAndMotion(unittest.TestCase):
    def test_voice_lock(self):
        from narration import validate

        voice = {
            "server": "studio",
            "voice": "test",
            "model": "v1",
            "language": "en",
            "speed": 1,
        }
        first = {"file": "a.wav", "profile": voice}
        for field in voice:
            second = {"file": "b.wav", "profile": {**voice, field: "changed"}}
            with self.assertRaisesRegex(ValueError, "clip 2"):
                validate({"clips": [first, second]})

    def test_join_and_pause(self):
        from tempfile import TemporaryDirectory

        from narration import assemble

        with TemporaryDirectory() as d:
            root = Path(d)
            with wave.open(str(root / "part.wav"), "wb") as f:
                f.setparams((1, 2, 48000, 0, "NONE", "NONE"))
                f.writeframes(b"\x10\x00" * 4800)
            clip = {
                "file": "part.wav",
                "profile": {
                    "server": "studio",
                    "voice": "test",
                    "model": "v1",
                    "language": "en",
                },
            }
            manifest = root / "takes.json"
            manifest.write_text(json.dumps({"clips": [dict(clip, pause_ms=150), clip]}))
            spans = assemble(manifest, root / "master.wav")
            self.assertEqual(spans[1]["start"], 0.25)
            self.assertEqual(spans[1]["end"], 0.35)
            with wave.open(str(root / "master.wav")) as f:
                self.assertEqual(f.getnframes(), 16800)
                f.setpos(4800)
                self.assertEqual(f.readframes(7200), bytes(14400))

    def test_smooth_reveal(self):
        from lessonkit import gentle
        from render import PROFILES

        self.assertEqual(PROFILES["final"], (1080, 60))
        p = [gentle(i / 60) for i in range(61)]
        self.assertEqual((p[0], p[30], p[-1]), (0, 0.5, 1))
        self.assertEqual(p, sorted(p))
        self.assertLess(p[1], 0.0001)
        self.assertLess(1 - p[-2], 0.0001)
