"""Load the ordered publication list for the homepage and short CV.

Each paper can supply a flat "bibtex" object with an entry "type" and any
extra BibTeX fields. By default a paper is an arXiv misc entry. The title,
authors, year, DOI and URL come from the paper's top-level fields.
"""

import json
import re
from html import escape as esc
from pathlib import Path

PAPERS_PATH = Path(__file__).resolve().parents[1] / "content" / "papers.json"
_REQUIRED = "id date key ax title names topics keywords en zh cv_label".split()


def author_line(p):
    """Format names in publication order, marking the first equal contributors."""

    def render(name, i):
        text = esc(name)
        if name == "Yuanchang Ye":
            text = f"<strong>{text}</strong>"
        return text + ("<sup>†</sup>" if i < p.get("equal", 0) else "")

    return ", ".join(render(name, i) for i, name in enumerate(p["names"].split(", ")))


def bib(p):
    """Build a citation without changing the supplied metadata."""
    extra = p.get("bibtex", {}).copy()
    kind = extra.pop("type", "misc")
    authors = []
    for name in p["names"].split(", "):
        parts = name.rsplit(" ", 1)
        authors.append(", ".join(reversed(parts)))

    fields = {
        "title": "{" + p["title"] + "}",
        "author": " and ".join(authors),
        "year": p["date"][:4],
    }
    if kind == "misc":
        fields.update(eprint=p["ax"], archivePrefix="arXiv")
    fields.update(extra)
    if p.get("doi"):
        fields["doi"] = p["doi"]
    fields["url"] = p["link"]
    lines = [f"  {key} = {{{value}}}" for key, value in fields.items()]
    return "@" + kind + "{" + p["key"] + ",\n" + ",\n".join(lines) + "\n}"


def load_papers(path=PAPERS_PATH):
    """Validate the public metadata and derive presentation fields."""
    data = Path(path).read_text(encoding="utf-8")
    rows = json.loads(data)
    if not isinstance(rows, list):
        raise ValueError("papers.json must contain an array of papers")
    seen = {"id": set(), "key": set()}
    for index, p in enumerate(rows, 1):
        label = f"papers.json entry {index}"
        if not isinstance(p, dict):
            raise ValueError(f"{label} must be an object")
        for field in _REQUIRED:
            if not isinstance(p.get(field), str) or not p[field].strip():
                raise ValueError(f"{label} needs a non-empty '{field}' string")
        for field, values in seen.items():
            if p[field] in values:
                raise ValueError(f"{label} has duplicate {field} '{p[field]}'")
            values.add(p[field])
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", p["id"]):
            raise ValueError(f"{label} needs a lowercase, hyphen-separated id")
        if not re.fullmatch(r"[1-9][0-9]{3}-(?:0[1-9]|1[0-2])", p["date"]):
            raise ValueError(f"{label} needs a valid YYYY-MM date")
        if not re.fullmatch(r"[0-9]{4}\.[0-9]{4,5}(?:v[1-9][0-9]*)?", p["ax"]):
            raise ValueError(f"{label} needs an arXiv identifier in 'ax'")
        names = p["names"].split(", ")
        if any(not name.strip() or "," in name for name in names):
            raise ValueError(f"{label} needs names separated by a comma and space")
        equal = p.get("equal", 0)
        if type(equal) is not int or not 0 <= equal <= len(names):
            raise ValueError(f"{label} has an invalid equal contributor count")
        fields = p.get("bibtex", {})
        if not isinstance(fields, dict) or not all(
            re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", k) and isinstance(v, str) and v.strip()
            for k, v in fields.items()
        ):
            raise ValueError(f"{label} needs a flat bibtex object with string values")
        p["arxiv"] = "https://arxiv.org/abs/" + p["ax"]
        p["link"] = p.get("url", p["arxiv"])
        p["year"] = p["date"][:4]
        p["bib"] = bib(p)
    return rows


papers = load_papers()
