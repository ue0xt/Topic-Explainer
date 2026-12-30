"""Create the portable Codex skill. Exclude caches and rendered movies."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parent
SKILL = ROOT / ".agents" / "skills" / "manim-explainer"
ARCHIVE = ROOT / "manim-explainer.zip"


def package():
    with ZipFile(ARCHIVE, "w", compression=ZIP_DEFLATED) as output:
        for path in sorted(SKILL.rglob("*")):
            relative = path.relative_to(SKILL.parent)
            if not path.is_file() or any(
                part.startswith((".", "__")) for part in relative.parts
            ):
                continue
            if path.suffix in {".md", ".wav", ".py", ".yaml", ".txt", ".json"}:
                output.write(path, relative)
    with ZipFile(ARCHIVE) as check:
        assert check.testzip() is None
        assert f"{SKILL.name}/SKILL.md" in check.namelist()
        print(ARCHIVE, len(check.namelist()), "files")


def portable():
    bundle = ROOT / "build" / "Manim-Explainer-Portable.zip"
    bundle.parent.mkdir(exist_ok=True)
    with (
        ZipFile(ARCHIVE) as source,
        ZipFile(bundle, "w", compression=ZIP_DEFLATED) as output,
    ):
        for member in source.namelist():
            output.writestr(member, source.read(member))
        for item in ("install.py", "START-HERE.txt", "ANY-CHAT.txt"):
            output.write(ROOT / "portable" / item, item)
    with ZipFile(bundle) as check:
        assert check.testzip() is None
        print(bundle, len(check.namelist()), "files")


if __name__ == "__main__":
    package()
    portable()
