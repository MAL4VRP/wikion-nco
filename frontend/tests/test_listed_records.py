"""What the site takes from listed papers and listed benchmarks (frontend/tools/listed_records.py). Made-up entries only."""
import copy
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "frontend" / "tools"))
import listed_records as lr  # noqa: E402

COMPONENTS = {"embedding": ["linear-projection"], "encoder": ["shared-block", "rare-block"], "decoder": ["n-a"],
              "decision-head": ["dot-product-pointer"], "feasibility": ["mask"]}
ENTRY = {"key": "Other_Author_2021", "title": "Another solver (Other et al., 2021)", "year": 2021,
         "source": "https://arxiv.org/abs/2101.00001v2", "facets": {"scope": "neuro-co", "problems": ["tsp"], "components": COMPONENTS},
         "described_in": {"tsp": "§3"}}
BENCH = {"key": "Libra_Author_2025", "title": "Libra (Author et al., 2025)", "year": 2025, "source": "https://arxiv.org/abs/2501.00001v2",
         "contrib": ["library", "results"], "environments": [], "stated_in": "as listed in v2", "read": "full"}


def test_blocks_once_each_without_n_a():
    assert lr.blocks_of(ENTRY) == ["linear-projection", "shared-block", "rare-block", "dot-product-pointer", "mask"]


def test_not_stated_is_no_block():
    entry = {**ENTRY, "facets": {**ENTRY["facets"], "components": {**COMPONENTS, "embedding": ["not-stated"]}}}
    assert lr.blocks_of(entry) == ["shared-block", "rare-block", "dot-product-pointer", "mask"]


def test_a_block_with_two_users_and_no_page_is_missing_and_one_with_a_page_is_not(tmp_path):
    (tmp_path / "linear-projection.md").write_text("# page\n")
    other = {"facets": {"components": {"encoder": ["shared-block"], "embedding": ["linear-projection"]}}}
    users = lr.block_users([other], [ENTRY])
    record = lr.listed_paper(ENTRY, users, tmp_path)
    assert record["missing_blocks"] == ["shared-block"]        # two users and no page; `mask` has no page by rule; `rare-block` has one user
    assert record["blocks"][0] == "linear-projection"


def test_a_listed_paper_record_keeps_its_source_tags_and_sections():
    record = lr.listed_paper(ENTRY, lr.block_users([], [ENTRY]))
    assert record["source"] == ENTRY["source"] and record["facets"]["problems"] == ["tsp"] and record["described_in"] == {"tsp": "§3"}
    assert record["missing_blocks"] == []
    json.dumps(record)


def test_a_listed_benchmark_keeps_only_the_contributions_the_explorer_filters_on():
    record = lr.listed_benchmark(BENCH, [{"name": "tsp", "page": "content/wiki/problems/routing/tsp.md"}, {"name": "pdp", "page": None}])
    assert record["contrib"] == ["library"] and record["all_contrib"] == ["library", "results"]
    assert record["problems"] == ["tsp", "pdp"] and record["domains"] == ["routing"]
    assert record["stated_in"] == "as listed in v2" and record["source"] == BENCH["source"]


def test_a_benchmark_with_no_environments_has_no_problems():
    record = lr.listed_benchmark(copy.deepcopy(BENCH), [])
    assert record["problems"] == [] and record["domains"] == []
