"""Take a paper, review or benchmark out of the wiki, or move a paper's page down to a listed entry
(nco/workflows/paper-steps.md, "Removing a paper").

    uv run python nco/tools/remove_paper.py KEY [--keep-listed]

A maintainer decides; an agent runs it only when a maintainer asks. It works on a clean branch `move/KEY` and commits
nothing. With a page: it deletes the page, the `sources` entries that point to it, the footnote definitions that only
link to it and that no hand-written text uses, and any listed entry of the key; for a paper also its code folder
(ignored run artefacts included) and its model record, and for a review or benchmark its row in the folder's
`index.md`. With `--keep-listed`, for a paper page only, it first makes the listed entry from the page, with `checked`
from the page's newest `verified` entry that counts. With only a listed entry, of a paper or a benchmark: it removes the
entry. Then it rebuilds, and lists every line that still holds the key, which a person settles together with what no
search finds: text drawn from the source that does not name it. Every refusal comes before any change. Exit 0 when the
rebuild passed, 1 when it did not or the key cannot be removed this way.
"""

from __future__ import annotations

import argparse
import posixpath
import re
import shutil
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = next(p for p in Path(__file__).resolve().parents if (p / "wikion.yaml").is_file())
sys.path.insert(0, str(ROOT))
from nco.tools import build_views as wiki  # noqa: E402
from nco.tools.listed_entry import entry_from_page, is_todo  # noqa: E402

SOURCE_ITEM = re.compile(r"^  - id:.*\n(?:    .*\n)*", re.M)
DEFINITION = re.compile(r"^\[\^([^\]]+)\]:.*\n?(?:[ \t]+\S.*\n?)*", re.M)


def resolves(link: str, page: str) -> str:
    return posixpath.normpath(posixpath.join(posixpath.dirname(page), link.partition("#")[0]))


def drop_sources(text: str, page: str, target: str) -> str:
    """The text without the `sources` entries whose resource is the page `target` (paths relative to the wiki).

    SystemExit when the front matter would not come out as exactly that, for an unusual layout.
    """
    if not text.startswith("---\n") or (end := text.find("\n---\n", 4)) < 0:
        return text
    head, body = text[4 : end + 1], text[end + 1 :]

    def goes(resource) -> bool:
        return isinstance(resource, str) and resolves(resource, page) == target

    def keep(m):
        resource = re.search(r"^    resource: [\"']?([^\"'\s]+)", m[0], re.M)
        return "" if resource and goes(resource[1]) else m[0]

    new = SOURCE_ITEM.sub(keep, head)
    if new != head:
        new = re.sub(r"^sources:\n(?!  )", "", new, flags=re.M)
    old = wiki.parse_frontmatter(head, wiki.WIKI / page)
    wanted = dict(old)
    if "sources" in old:
        wanted["sources"] = [s for s in old["sources"] or [] if not goes(s.get("resource"))]
        if not wanted["sources"] and old["sources"]:
            del wanted["sources"]
    try:
        got = wiki.parse_frontmatter(new, wiki.WIKI / page) if new != head else old
    except (SystemExit, yaml.YAMLError):
        got = None
    if got != wanted:
        raise SystemExit(f"{page}: cannot take the `sources` entry of {target} out safely; edit it by hand first")
    return "---\n" + new + body


def drop_footnotes(text: str, page: str, target: str) -> str:
    """The text without the footnote definitions that only link to the page `target` and that no hand-written text uses
    (a generated block is rebuilt, so its use does not count)."""
    hand = DEFINITION.sub("", wiki.HAND_WRITTEN_SKIPS.sub("", text))

    def keep(m):
        links = re.findall(r"\]\(([^)\s]+)\)", m[0])
        only_here = bool(links) and all(resolves(link, page) == target for link in links)
        return "" if only_here and f"[^{m[1]}]" not in hand else m[0]

    new = DEFINITION.sub(keep, text)
    return new if new == text else new.rstrip("\n") + "\n"


def drop_entry(text: str, key: str, name: str = "listed.yaml") -> str:
    """The listed file without the entry of `key`; every other line, comments included, is kept.

    SystemExit when the entries left would not be exactly the others, for an unusual layout.
    """
    kept, inside = [], False
    for line in text.splitlines(keepends=True):
        if line.startswith("- "):
            inside = line.split() == ["-", "key:", key]
        elif inside and line.strip() and not line.startswith(" "):
            inside = False
        if not inside:
            kept.append(line)
    new = "".join(kept)
    wanted = [e for e in yaml.safe_load(text) or [] if e.get("key") != key]
    if (yaml.safe_load(new) or []) != wanted:
        raise SystemExit(f"cannot take the listed entry of {key} out safely; edit {name} by hand")
    return new


def listed_entry(key: str, fm: dict) -> dict:
    """The entry for a page moved down, checked as the build checks it; SystemExit says why none can be made."""
    events = fm.get("verified") or []
    events = [events] if isinstance(events, dict) else events
    generated = (fm.get("generated") or {}).get("at")
    counting = [
        e
        for e in events
        if isinstance(e, dict)
        and e.get("by")
        and e.get("at")
        and (generated is None or wiki.to_instant(e["at"]) >= wiki.to_instant(generated))
    ]
    if not counting:
        raise SystemExit(f"{key}: no `verified` entry that counts; the entry needs its own check before a move down")
    last = max(counting, key=lambda e: wiki.to_instant(e["at"]))
    checked = {"by": str(last["by"]), "at": wiki.to_instant(last["at"]).isoformat()}
    entry = entry_from_page(key, fm, wiki.LISTED_FACETS, wiki.facet(fm, ("problems",)), checked)
    if is_todo(entry["source"]) or any(is_todo(v) for v in entry["described_in"].values()):
        raise SystemExit(f"{key}: the page does not give `source` or `described_in`; fill them on the page first")
    wiki.check_listed_entry("content/meta/listed.yaml", entry)
    return entry


def git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, check=False).stdout


def paper_files(key: str) -> list[Path]:
    return [
        wiki.PAPERS / f"{key}.md",
        ROOT / "content" / "code" / key,
        ROOT / "content" / "meta" / "models" / f"{key}.json",
    ]


def drop_row(text: str, key: str) -> str:
    """The registry of an `index.md` without the row of `key`."""
    return re.sub(rf"^\| \[`{key}`\]\({key}\.md\) \|.*\n", "", text, flags=re.M)


def pages_of(key: str) -> list[Path]:
    """The pages of the key, by the names as the folders hold them: a file system that ignores case would find a wrongly
    cased key."""
    folders = (wiki.PAPERS, wiki.WIKI / "reviews", wiki.WIKI / "benchmarks")
    return [p for folder in folders for p in folder.glob("*.md") if p.name == f"{key}.md"]


def page_edits(page: Path) -> dict[Path, str]:
    """The other wiki pages as they are to be written once `page` is gone."""
    target = page.relative_to(wiki.WIKI).as_posix()
    edits = {}
    for path in sorted(wiki.WIKI.rglob("*.md")):
        if path == page:
            continue
        text = path.read_text(encoding="utf-8")
        here = path.relative_to(wiki.WIKI).as_posix()
        new = drop_footnotes(drop_sources(text, here, target), here, target)
        if new != text:
            edits[path] = new
    return edits


def remove(key: str, keep_listed: bool) -> None:
    """Make every new text first, so that a refusal leaves the tree as it was; then write and delete."""
    listed = {f: f.read_text(encoding="utf-8") for f in (wiki.LISTED, wiki.LISTED_BENCHMARKS)}
    holding = [f for f, text in listed.items() if any(e.get("key") == key for e in yaml.safe_load(text) or [])]
    pages = pages_of(key)
    if len(pages) > 1:
        raise SystemExit(f"{key} has more than one page; remove them by hand")
    if not pages:
        if not holding:
            raise SystemExit(f"{key}: no page and no listed entry")
        if keep_listed:
            raise SystemExit(f"{key} is already only a listed entry")
        new = {f: drop_entry(listed[f], key, f.name) for f in holding}
        for f, text in new.items():
            f.write_text(text, encoding="utf-8")
        return
    page = pages[0]
    paper = page.parent == wiki.PAPERS
    if keep_listed and not paper:
        raise SystemExit(f"{key}: only a paper page is moved down; remove this one, then list it again from its source")
    files = paper_files(key) if paper else [page]
    others = git("status", "--porcelain", "--untracked-files=all", "--", *map(str, files)).strip()
    if others:
        raise SystemExit(f"files of {key} that git does not hold would be lost:\n{others}")
    entry = None
    if keep_listed:
        fm_text, _ = wiki.split_frontmatter(page.read_text(encoding="utf-8"))
        entry = listed_entry(key, wiki.parse_frontmatter(fm_text, page))
    new_listed = {f: drop_entry(listed[f], key, f.name) for f in holding}
    if entry:
        added = yaml.safe_dump([entry], sort_keys=False, allow_unicode=True, width=120)
        new_listed[wiki.LISTED] = new_listed.get(wiki.LISTED, listed[wiki.LISTED]).rstrip("\n") + "\n" + added
    edits = page_edits(page)
    if not paper:
        index = page.parent / "index.md"
        edits[index] = drop_row(edits.get(index, index.read_text(encoding="utf-8")), key)

    page.unlink()
    if paper:
        _, code, model = files
        shutil.rmtree(code, ignore_errors=True)
        model.unlink(missing_ok=True)
    for path, text in (new_listed | edits).items():
        path.write_text(text, encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("key")
    parser.add_argument("--keep-listed", action="store_true", help="keep a paper as a listed entry")
    args = parser.parse_args(argv)
    key = args.key
    if not wiki.LISTED_KEY.fullmatch(key):
        raise SystemExit(f"{key}: not a key")
    if git("branch", "--show-current").strip() != f"move/{key}":
        raise SystemExit(f"work on the branch move/{key}")
    if git("status", "--porcelain", "--untracked-files=no").strip():
        raise SystemExit("the working tree has changes: commit or set them aside first")
    remove(key, args.keep_listed)

    build = subprocess.run([sys.executable, str(ROOT / "tools" / "build_views.py")], cwd=ROOT, check=False)
    left = git("grep", "-nw", "--untracked", "-e", key)
    cut = "\n".join(line[:160] for line in left.splitlines())
    print(f"\nLines that still hold {key}, for a person to settle:\n{cut or 'none'}")
    print("Also read for text drawn from the source that does not name it. Then run `bash tools/check_all.sh`.")
    if build.returncode:
        print(
            "The rebuild FAILED: settle what it names, then run `uv run python tools/build_views.py`; "
            "rows in generated blocks go with it."
        )
    return 1 if build.returncode else 0


if __name__ == "__main__":
    sys.exit(main())
