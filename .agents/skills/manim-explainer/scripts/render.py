"""Render a trusted Manim Community scene in two native aspect ratios."""

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from fractions import Fraction
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

PROFILES = {
    "draft": (480, 15),
    "hd": (720, 30),
    "smooth": (720, 60),
    "final": (1080, 60),
}


def clock(seconds):
    minutes, ms = divmod(round(seconds * 1000), 60000)
    hours, minutes = divmod(minutes, 60)
    ss, ms = divmod(ms, 1000)
    return f"{hours:02}:{minutes:02}:{ss:02},{ms:03}"


def caption_lines(words):
    """Balance two lines so a single trailing word doesn't force extra phone wrapping."""
    words = " ".join(words.split())
    if len(words) <= 39:
        return [words]
    breaks = [
        i
        for i, ch in enumerate(words)
        if ch == " " and i <= 39 and len(words) - i - 1 <= 39
    ]
    if not breaks:
        return []
    cut = min(breaks, key=lambda i: abs(len(words) - 1 - 2 * i))
    return [words[:cut], words[cut + 1 :]]


def captions(rows, duration):
    previous, blocks = 0, []
    for i, row in enumerate(rows, 1):
        start, end, words = row["start"], row["end"], row["text"].strip()
        if not (previous <= start < end <= duration + 0.02) or not words:
            raise ValueError(f"Check timing or text in cue {i}")
        if clock(start) == clock(end):
            raise ValueError(f"Cue {i} is shorter than one millisecond")
        lines = caption_lines(words)
        if not lines:
            raise ValueError(f"Split caption {i} into shorter timed phrases")
        blocks.append(f"{i}\n{clock(start)} --> {clock(end)}\n" + "\n".join(lines))
        previous = end
    if not blocks:
        raise ValueError("Empty captions")
    return "\n\n".join(blocks) + "\n"


def probe(path):
    raw = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration:stream=codec_type,codec_name,width,height,duration,r_frame_rate",
            "-of",
            "json",
            str(path),
        ]
    )
    return json.loads(raw)


def mux(source, target, audio, subs, seconds):
    cmd = ["ffmpeg", "-v", "error", "-n", "-i", str(source)]
    maps = ["-map", "0:v:0", "-c:v", "copy"]
    if audio:
        if float(probe(audio)["format"]["duration"]) > seconds + 0.10:
            raise ValueError(
                "Narration runs past the picture. Extend the scene or edit the take."
            )
        cmd += ["-i", str(audio)]
        maps += ["-map", "1:a:0", "-af", "apad", "-c:a", "aac", "-b:a", "160k"]
    if subs:
        cmd += ["-i", str(subs)]
        maps += [
            "-map",
            f"{2 if audio else 1}:s:0",
            "-c:s",
            "mov_text",
            "-metadata:s:s:0",
            "language=eng",
            "-disposition:s:0",
            "0",
        ]
    subprocess.run(
        cmd + maps + ["-t", str(seconds), "-movflags", "+faststart", str(target)],
        check=True,
    )


def render(args, layout):
    from manim import Scene, tempconfig

    short, fps = PROFILES[args.quality]
    # 480p drafts use the nearest even width. Logical dimensions stay exact.
    long = 2 * round(short * 8 / 9)
    tall = layout == "tall"
    width, height = (short, long) if tall else (long, short)
    stem = f"{args.scene}-{layout}"
    dest = args.out / (stem + ".mp4")
    sidecar = dest.with_suffix(".srt")
    if not args.cues and sidecar.exists():
        raise FileExistsError(
            f"An older subtitle track exists in {sidecar}. Use a fresh --out."
        )
    if not args.replace and (dest.exists() or (args.cues and sidecar.exists())):
        raise FileExistsError(f"Use a fresh --out or explicitly --replace {stem}")
    with tempfile.TemporaryDirectory(dir=args.out) as tmp:
        options = {
            "pixel_width": width,
            "pixel_height": height,
            "frame_rate": fps,
            "frame_width": 8 if tall else 128 / 9,
            "frame_height": 128 / 9 if tall else 8,
            "renderer": "cairo",
            "background_color": "#000000",
            "disable_caching": True,
            "write_to_movie": True,
            "format": "mp4",
            "media_dir": tmp,
            "output_file": stem,
            "preview": False,
            "verbosity": "ERROR",
            "progress_bar": "none",
            "save_last_frame": False,
        }
        with tempconfig(options):
            spec = spec_from_file_location("lesson_source", args.source)
            module = module_from_spec(spec)
            sys.modules[spec.name] = module
            spec.loader.exec_module(module)
            cls = getattr(module, args.scene)
            if not issubclass(cls, Scene):
                raise TypeError("Expected a Manim Scene class")
            scene = cls()
            scene.render()
            movie = Path(scene.renderer.file_writer.movie_file_path)
        seconds = float(probe(movie)["format"]["duration"])
        if args.duration is not None and abs(seconds - args.duration) > 1 / fps + 0.005:
            raise ValueError(f"Expected {args.duration}s, rendered {seconds}s")
        subs = None
        if args.cues:
            subs = Path(tmp) / "track.srt"
            subs.write_text(
                captions(json.loads(args.cues.read_text(encoding="utf-8")), seconds),
                encoding="utf-8",
            )
        staged = Path(tmp) / "finished.mp4"
        mux(movie, staged, args.audio, subs, seconds)
        info = probe(staged)
        streams = {s["codec_type"]: s for s in info["streams"]}
        v = streams["video"]
        if (v["width"], v["height"], v["codec_name"]) != (width, height, "h264"):
            raise RuntimeError(f"Unexpected picture format: {v}")
        if Fraction(v["r_frame_rate"]) != fps:
            raise RuntimeError(f"Expected {fps} fps, got {v['r_frame_rate']}")
        if args.audio and (
            "audio" not in streams
            or abs(float(streams["audio"]["duration"]) - seconds) > 0.10
        ):
            raise RuntimeError("Short or missing narration stream")
        if subs and "subtitle" not in streams:
            raise RuntimeError("Missing caption track")
        subprocess.run(
            ["ffmpeg", "-v", "error", "-xerror", "-i", str(staged), "-f", "null", "-"],
            check=True,
        )
        staged.replace(dest)
        if subs:
            subs.replace(sidecar)
        print(f"{dest}  {width}x{height}  {fps} fps  {seconds:.3f}s", flush=True)
    return seconds


def main():
    sys.dont_write_bytecode = True
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("source", type=Path)
    p.add_argument("scene", help="Scene class name")
    p.add_argument("--format", choices=["wide", "tall", "both"], default="both")
    p.add_argument("--quality", choices=PROFILES, default="draft")
    p.add_argument("--out", type=Path, default=Path("renders"))
    p.add_argument("--audio", type=Path, help="one timed narration file")
    p.add_argument("--cues", type=Path, help="JSON array of start, end and text")
    p.add_argument(
        "--duration", type=float, help="verify the intended duration in seconds"
    )
    p.add_argument(
        "--replace", action="store_true", help="overwrite same named outputs"
    )
    a = p.parse_args()
    if not a.scene.isidentifier() or a.source.suffix != ".py":
        p.error("Give a Python file and class name")
    for path in [a.source, a.audio, a.cues]:
        if path and not path.is_file():
            p.error(f"Missing file {path}")
    for tool in ["ffmpeg", "ffprobe"]:
        if not shutil.which(tool):
            p.error(f"Install {tool} first")
    a.out = a.out.resolve()
    a.out.mkdir(parents=True, exist_ok=True)
    sys.path.insert(1, str(a.source.resolve().parent))
    layouts = ["wide", "tall"] if a.format == "both" else [a.format]
    lengths = [render(a, layout) for layout in layouts]
    if max(lengths) - min(lengths) > 1 / PROFILES[a.quality][1] + 0.005:
        raise ValueError("The layouts drifted apart. Align scene cues.")


if __name__ == "__main__":
    main()
