"""Install one local skill without modifying shell profiles or existing files."""

import argparse
import shutil
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

NAME = "manim-explainer"
SOURCE = Path(__file__).resolve().parent / NAME


def install(root):
    root = root.expanduser().resolve()
    dest = root / NAME
    for item in [
        "SKILL.md",
        "scripts/render.py",
        "scripts/lessonkit.py",
        "examples/walk.wav",
    ]:
        if not (SOURCE / item).is_file():
            raise SystemExit(
                "Extract the whole portable ZIP before running install.py."
            )
    if dest.is_symlink():
        raise SystemExit(f"Existing link left unchanged: {dest}")
    if dest.exists():
        for src in SOURCE.rglob("*"):
            if not src.is_file() or "__pycache__" in src.parts:
                continue
            target = dest / src.relative_to(SOURCE)
            if not target.is_file() or target.read_bytes() != src.read_bytes():
                raise SystemExit(
                    f"Existing version left untouched. Back it up and move it first: {dest}"
                )
        print("Already installed:", dest)
        return
    if SOURCE in dest.parents:
        raise SystemExit("Choose a skills folder outside the source skill.")
    root.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=root) as tmp:
        staged = Path(tmp) / NAME
        shutil.copytree(
            SOURCE, staged, ignore=shutil.ignore_patterns("__pycache__", "*.pyc")
        )
        staged.rename(dest)
    print("Installed:", dest)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group()
    group.add_argument(
        "--project", type=Path, help="Install in this project's .agents/skills"
    )
    group.add_argument(
        "--skills-dir", type=Path, help="Use another tool's skills directory"
    )
    args = p.parse_args()
    install(args.skills_dir or (args.project or Path.home()) / ".agents" / "skills")
    print("Reopen Codex and try $manim-explainer Explain why shadows change length.")
    print("For local rendering see START-HERE.txt. No software was downloaded.")
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            print(f"Missing from PATH: {tool}")
    if sys.version_info < (3, 11):  # noqa: UP036
        print("Use Python 3.11 or newer for rendering.")
