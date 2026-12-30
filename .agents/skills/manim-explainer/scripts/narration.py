"""Check Voice Studio request metadata and join approved local takes without retiming."""

import argparse
import json
import subprocess
import tempfile
import wave
from pathlib import Path

RATE = 48000


def validate(data):
    clips = data.get("clips")
    if not isinstance(clips, list) or not clips:
        raise ValueError("Supply at least one approved clip")
    baseline = clips[0].get("profile")
    for i, clip in enumerate(clips, 1):
        profile = clip.get("profile")
        if not isinstance(profile, dict) or any(
            not isinstance(profile.get(k), str) or not profile[k].strip()
            for k in ("server", "voice", "model", "language")
        ):
            raise ValueError(f"Missing narrator settings in clip {i}")
        if profile != baseline:
            raise ValueError(
                f"Narrator settings changed in clip {i}. Review before joining."
            )
        if (
            not isinstance(clip.get("pause_ms", 0), int)
            or not 0 <= clip.get("pause_ms", 0) <= 60000
        ):
            raise ValueError(f"Invalid pause in clip {i}")
        if not isinstance(clip.get("file"), str) or not clip["file"].strip():
            raise ValueError(f"Missing file in clip {i}")
    return clips


def assemble(manifest, output):
    clips = validate(json.loads(manifest.read_text(encoding="utf-8")))
    if output.suffix.lower() != ".wav":
        raise ValueError("Choose a new WAV path")
    timing = output.with_suffix(".timing.json")
    if output.exists() or timing.exists():
        raise FileExistsError("Choose a fresh output name")
    spans = []
    with tempfile.TemporaryDirectory(dir=output.parent) as temp:
        target = Path(temp) / "master.wav"
        with wave.open(str(target), "wb") as track:
            track.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
            for i, clip in enumerate(clips, 1):
                path = (manifest.parent / clip["file"]).resolve(strict=True)
                if not path.is_file() or not path.is_relative_to(
                    manifest.parent.resolve()
                ):
                    raise ValueError("Keep all recordings inside the manifest folder")
                pcm = subprocess.check_output(
                    [
                        "ffmpeg",
                        "-v",
                        "error",
                        "-xerror",
                        "-nostdin",
                        "-protocol_whitelist",
                        "file",
                        "-i",
                        str(path),
                        "-map",
                        "0:a:0",
                        "-ac",
                        "1",
                        "-ar",
                        str(RATE),
                        "-f",
                        "s16le",
                        "pipe:1",
                    ]
                )
                if not pcm or not any(pcm):
                    raise ValueError(f"Empty or silent clip {i}")
                start = track.tell() / RATE
                track.writeframesraw(pcm)
                spans.append({"clip": i, "start": start, "end": track.tell() / RATE})
                track.writeframesraw(
                    b"\x00\x00" * (clip.get("pause_ms", 0) * RATE // 1000)
                )
            duration = track.tell() / RATE
        target.rename(output)
    timing.write_text(
        json.dumps({"seconds": duration, "sections": spans}, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"{output}  {duration:.3f}s  {timing}")
    return spans


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    assemble(args.manifest, args.output)
