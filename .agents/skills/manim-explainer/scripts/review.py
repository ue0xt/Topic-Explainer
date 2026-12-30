"""Extract a labeled review sheet from an MP4. No marks are added to the movie."""

import argparse
import math
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import av
from PIL import Image, ImageChops, ImageDraw, ImageFont


def caption_times(movie, folder, count):
    """Sample at cue midpoints, including the final cue. Use the actual embedded track."""
    track = Path(folder) / "track.srt"
    subprocess.run(
        [
            "ffmpeg",
            "-v",
            "error",
            "-i",
            str(movie.resolve()),
            "-map",
            "0:s:0",
            str(track),
        ],
        check=True,
    )
    with av.open(str(track)) as src:
        times = [
            float((p.pts + p.duration / 2) * p.time_base)
            for p in src.demux(subtitles=0)
            if p.pts is not None and p.duration
        ]
    if not times:
        raise ValueError("No timed subtitles in the movie")
    if len(times) <= count:
        return times
    return [times[round(i * (len(times) - 1) / (count - 1))] for i in range(count)]


def preview_caption(thumb, second, folder):
    """Approximate player placement on the review sheet without changing the MP4."""
    w, h = thumb.size
    command = [
        "ffmpeg",
        "-v",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        f"{w}x{h}",
        "-framerate",
        "1000",
        "-i",
        "pipe:0",
        "-vf",
        f"setpts=PTS+{round(second * 1000)},subtitles=track.srt",
        "-frames:v",
        "1",
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
        "pipe:1",
    ]
    pixels = subprocess.check_output(command, cwd=folder, input=thumb.tobytes())
    shown = Image.frombytes("RGB", thumb.size, pixels)
    # A bright mark inside the caption rectangle deserves a look. Ignore the faint grid.
    box = (
        ImageChops.difference(thumb, shown)
        .convert("L")
        .point(lambda x: 255 if x > 45 else 0)
        .getbbox()
    )
    overlap = bool(box and any(high > 135 for _, high in thumb.crop(box).getextrema()))
    return shown, overlap


def review(path, output, times, count, columns, captions=False):
    with av.open(str(path)) as src, TemporaryDirectory() as folder:
        v = src.streams.video[0]
        secs = (
            float(v.duration * v.time_base)
            if v.duration
            else src.duration / av.time_base
        )
        fps = float(v.average_rate or 30)
        if captions:
            if not src.streams.subtitles:
                raise ValueError("This movie has no subtitle track. Omit --captions.")
            midpoints = caption_times(path, folder, count)
            times = times or midpoints
        if not times:
            times = [(secs - 1 / fps) * i / (count - 1) for i in range(count)]
        if any(not 0 <= t < secs for t in times):
            raise ValueError(f"Choose times within the {secs:.3f}s clip")
        tall = v.codec_context.height > v.codec_context.width
        w = 250 if tall else 416
        h = round(w * v.codec_context.height / v.codec_context.width)
        cols = min(columns or (4 if tall else 3), len(times))
        out = Image.new(
            "RGB", (cols * (w + 4), math.ceil(len(times) / cols) * (h + 28)), "#343434"
        )
        draw = ImageDraw.Draw(out)
        font = ImageFont.load_default(size=15)
        for i, t in enumerate(times):
            target = int(t / v.time_base)
            src.seek(target, stream=v, backward=True)
            frame = next(
                (
                    f
                    for f in src.decode(v)
                    if f.time is not None and f.time >= t - 1 / fps * 0.6
                ),
                None,
            )
            if frame is None:
                raise ValueError(f"No frame found at {t:.2f}s")
            thumb = frame.to_image(width=w, height=h)
            overlap = False
            if captions:
                thumb, overlap = preview_caption(thumb, frame.time, folder)
                if overlap:
                    print(f"Check possible caption overlap at {frame.time:.2f}s")
            x, y = i % cols * (w + 4) + 2, i // cols * (h + 28) + 2
            out.paste(thumb, (x, y))
            draw.text(
                (x + 5, y + h + 4),
                f"{frame.time:.2f} s" + ("   Check overlap" if overlap else ""),
                fill="#ffda61" if overlap else "white",
                font=font,
            )
        out.save(output)
        print(
            f"{path.name}  {v.codec_context.width}x{v.codec_context.height}  {secs:.3f}s  "
            f"{len(src.streams.audio)} audio  {len(src.streams.subtitles)} subtitle"
        )
        print(output)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("movie", type=Path)
    p.add_argument("--at", type=float, nargs="+", help="sample at these seconds")
    p.add_argument(
        "--count", type=int, default=12, help="even samples if --at is absent"
    )
    p.add_argument("--columns", type=int)
    p.add_argument(
        "--captions",
        action="store_true",
        help="Preview the first subtitle track at cue midpoints or --at times (requires FFmpeg with libass)",
    )
    p.add_argument("--out", type=Path)
    a = p.parse_args()
    if a.count < 2 or (a.columns is not None and a.columns < 1):
        p.error("Need at least two even samples and one column")
    dest = a.out or a.movie.with_suffix(
        ".captions.png" if a.captions else ".review.png"
    )
    if dest.suffix.lower() != ".png":
        p.error("Choose a .png output")
    review(a.movie, dest, a.at, a.count, a.columns, a.captions)
