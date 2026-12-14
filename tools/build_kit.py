"""Package tracked creator resources only. Run with --check to detect stale content."""
import argparse
from pathlib import Path
import subprocess
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "creator-kit.zip"


def inputs():
    files = subprocess.check_output(
        ["git", "ls-files", "-z", "--", "assets", "skills", "templates",
         "RULES.md", "ORGANIZERS.md"], cwd=ROOT
    ).decode().strip("\0").split("\0")
    return {"All-Things-AI/" + name: ROOT / name for name in files} | {
        "All-Things-AI/README.md": ROOT / "tools/kit-intro.md.in"
    }


def check(archive, items):
    with ZipFile(archive) as z:
        if sorted(z.namelist()) != sorted(items):
            raise SystemExit("Unexpected file list. Rebuild the kit.")
        for name, path in items.items():
            if z.read(name) != path.read_bytes():
                raise SystemExit(f"Stale kit file {name}. Rebuild the kit.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    items = inputs()
    if not parser.parse_args().check:
        with TemporaryDirectory(dir=ROOT) as tmp:
            out = Path(tmp) / KIT.name
            with ZipFile(out, "w") as z:
                for name, path in sorted(items.items()):
                    z.writestr(ZipInfo(name), path.read_bytes(), compress_type=ZIP_DEFLATED)
            check(out, items)
            out.replace(KIT)
    check(KIT, items)
    print(f"Verified {len(items)} kit files.")
