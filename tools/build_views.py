"""Build the derived parts of the wiki (`--help` lists the options). This wiki's topic does the building, in
nco/tools/build_views.py; rules, checks and workflows name this path, so it only starts that builder."""

from __future__ import annotations

import sys
from pathlib import Path

if sys.version_info < (3, 11):  # noqa: UP036 (this entry point also runs without the project environment)
    sys.exit("Python 3.11 or later is required (pyproject.toml: requires-python).")

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
sys.path.insert(0, str(ROOT))
from nco.tools.build_views import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
