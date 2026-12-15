"""macOS entry point: seed writable application data without overwriting user changes."""
from pathlib import Path
import os
import runpy
import shutil
import sys

import version

APP_NAME = "Morinus"


def prepare_data():
    bundled = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[2]))
    destination = Path.home() / "Library" / "Application Support" / APP_NAME
    destination.mkdir(parents=True, exist_ok=True)
    # after an update the program's own data is replaced, the user's never is
    marker = destination / "version.txt"
    updated = not marker.exists() or marker.read_text(encoding="utf-8").strip() != version.VERSION
    for name in ("Res", "SWEP", "Hors", "Opts"):
        source = bundled / name
        if not source.is_dir():
            raise RuntimeError(f"Missing bundled resource directory: {source}")
        target = destination / name
        own = updated and name in ("Res", "SWEP")
        shutil.copytree(source, target, dirs_exist_ok=True, copy_function=copy_program_file if own else copy_if_missing)
    marker.write_text(version.VERSION, encoding="utf-8")
    os.environ["MORINUS_DATA_HOME"] = str(destination)
    os.chdir(destination)


def copy_if_missing(src, dst):
    if not Path(dst).exists():
        shutil.copy2(src, dst)
    return dst


def copy_program_file(src, dst):
    # the place list is the user's
    if Path(dst).name == "placedb.dat":
        return copy_if_missing(src, dst)
    shutil.copy2(src, dst)
    return dst


if __name__ == "__main__":
    prepare_data()
    runpy.run_module("morinus", run_name="__main__")
