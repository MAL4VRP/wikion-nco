"""The site is published from one place only: a Pages site is public even when its repository is private."""

from pathlib import Path

import yaml

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
JOBS = yaml.safe_load((ROOT / ".github/workflows/site.yml").read_text(encoding="utf-8"))["jobs"]
ONLY = "github.event_name == 'push' && github.ref == 'refs/heads/main' && github.repository == 'MAL4VRP/wikion-nco'"


def test_only_a_push_to_the_public_main_publishes():
    assert JOBS["publish"]["if"] == ONLY
    assert JOBS["publish"]["needs"] == "site"
    assert JOBS["site"]["env"]["PUBLISH"] == "${{ " + ONLY + " }}"
    publishing = [s for s in JOBS["site"]["steps"] if "pages" in s.get("uses", "") or "SITE_BASE" in s.get("env", {})]
    assert len(publishing) == 2 and all(s["if"] == "${{ env.PUBLISH == 'true' }}" for s in publishing)
