"""What the site takes from a benchmark page's tags and `environments` (nco/rules/wiki-structure.md, section 3)."""

from pathlib import PurePosixPath


def contributions(tags):
    """What the page gives: its `contrib/` tags that the Explorer filters on."""
    return [t.split("/", 1)[1] for t in tags or [] if t in ("contrib/library", "contrib/dataset")]


def problems_and_domains(environments):
    """The problems and domains of the entries of `environments`, as the registry resolves them: {name, page or None}.

    A tag or listed name is itself the problem. A variant code (capitals) counts under the page it links to, and under
    itself when the wiki has neither the variant's page nor the family's.
    """
    problems, domains = [], []
    for entry in environments:
        name, page = entry["name"], entry["page"]
        problems.append(PurePosixPath(page).stem if page and name != name.lower() else name)
        if page:
            domains.append(PurePosixPath(page).parent.name)
    return list(dict.fromkeys(problems)), list(dict.fromkeys(domains))
