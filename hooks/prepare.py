"""MkDocs hook: before each build, copy the CSV files into the site and
regenerate the text view of the catalogue. Works for `mkdocs serve` and in CI."""
import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]


def on_pre_build(config, **kwargs):
    data_dir = ROOT / "docs" / "data"
    data_dir.mkdir(exist_ok=True)
    for name in ("requirements.csv", "sources.csv", "schema.json"):
        src, dst = ROOT / "requirements" / name, data_dir / name
        if not dst.exists() or dst.read_bytes() != src.read_bytes():
            shutil.copy(src, dst)
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build_catalogue.py")], check=True)
