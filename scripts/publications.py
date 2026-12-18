# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
# SPDX-License-Identifier: GPL-3.0-or-later
"""Maintain the publication lists of the website.

The list lives in data/publications.toml. This script writes it into the
English and Portuguese pages, between the BEGIN/END marker comments.

    uv run scripts/publications.py build            # rewrite the lists in the HTML pages
    uv run scripts/publications.py add DOI [DOI..]  # append entries using doi.org metadata
    uv run scripts/publications.py check            # list ORCID works missing from the data file

`add` takes --type (article, thesis, other, conference) to override the guessed
type and --featured to show the entry on the home page. Run `build` afterwards.
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
import tomllib
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "publications.toml"
SITE = ROOT / "site"
ORCID = "0000-0003-2609-3017"
USER_AGENT = "amchagas.github.io-publications/1.0 (static site)"

# Pages the lists are written into, per language.
PAGES = {
    "en": {"list": SITE / "publications" / "index.html", "featured": SITE / "index.html"},
    "pt": {"list": SITE / "pt" / "publications" / "index.html", "featured": SITE / "pt" / "index.html"},
}

# Entry types, in the order the sections appear, with their headings.
SECTIONS = {
    "article": {"en": "Journal articles", "pt": "Artigos em periódicos"},
    "thesis": {"en": "Thesis", "pt": "Tese"},
    "other": {"en": "Preprints, reports and other outputs", "pt": "Preprints, relatórios e outras publicações"},
    "conference": {"en": "Conference contributions", "pt": "Contribuições em conferências"},
}

# Authors whose names match this are highlighted.
ME = re.compile(r"\bChagas\b")

# Long author lists are shortened to the first few, me, and the last author.
MAX_AUTHORS = 12
KEEP_FIRST = 3


class DataError(Exception):
    """The data file or a page is not in the expected shape."""


# ---------------------------------------------------------------- loading


def load() -> dict:
    with DATA.open("rb") as f:
        data = tomllib.load(f)
    pubs = data.get("publication", [])
    for i, p in enumerate(pubs, 1):
        where = f"entry {i} ({p.get('title', 'no title')[:50]!r})"
        for key in ("year", "type", "title", "authors", "venue"):
            if key not in p:
                raise DataError(f"{where} has no '{key}'")
        if p["type"] not in SECTIONS:
            raise DataError(f"{where} has type {p['type']!r}; use one of {', '.join(SECTIONS)}")
        if not isinstance(p["year"], int):
            raise DataError(f"{where} has a year that is not a number")
    return data


def sorted_pubs(pubs: list[dict]) -> list[dict]:
    # Newest first; entries from the same year keep their order in the file.
    return sorted(pubs, key=lambda p: -p["year"])


# -------------------------------------------------------------- rendering


def link(p: dict) -> str | None:
    if p.get("doi"):
        return "https://doi.org/" + p["doi"]
    return p.get("url")


def render_authors(authors: list[str]) -> str:
    keep = list(range(len(authors)))
    if len(authors) > MAX_AUTHORS:
        mine = [i for i, a in enumerate(authors) if ME.search(a)]
        keep = sorted(set(range(KEEP_FIRST)) | set(mine) | {len(authors) - 1})
    parts: list[str] = []
    previous = -1
    for i in keep:
        if i != previous + 1:
            parts.append("…")
        name = html.escape(authors[i])
        parts.append(f"<strong>{name}</strong>" if ME.search(authors[i]) else name)
        previous = i
    return ", ".join(parts)


def render_venue(p: dict) -> str:
    out = f"<cite>{html.escape(p['venue'])}</cite>"
    if p.get("details"):
        details = re.sub(r"(?<=\w)-(?=\w)", "–", p["details"])  # page ranges take an en dash
        out += " " + html.escape(details)
    return f"{out}, {p['year']}"


def render_title(p: dict) -> str:
    title = html.escape(p["title"])
    url = link(p)
    if url:
        return f'<a class="pub-title" href="{html.escape(url)}">{title}</a>'
    return f'<span class="pub-title">{title}</span>'


def lang_attr(p: dict, page_lang: str) -> str:
    """Mark entries whose language differs from the page, for screen readers."""
    entry_lang = p.get("lang", "en")
    if entry_lang == page_lang:
        return ""
    return ' lang="pt-BR"' if entry_lang == "pt" else f' lang="{html.escape(entry_lang)}"'


def render_list(pubs: list[dict], lang: str) -> str:
    out: list[str] = []
    for kind, headings in SECTIONS.items():
        group = [p for p in pubs if p["type"] == kind]
        if not group:
            continue
        out.append(f'<section class="pub-group" aria-labelledby="pubs-{kind}">')
        out.append(f'  <h2 id="pubs-{kind}">{headings[lang]} <span class="count">{len(group)}</span></h2>')
        out.append('  <ol class="pubs">')
        year = None
        for p in group:
            shown = "" if p["year"] == year else str(p["year"])
            year = p["year"]
            out.append(f'    <li class="pub"{lang_attr(p, lang)}>')
            out.append(f'      <span class="pub-year" aria-hidden="true">{shown}</span>')
            out.append('      <div class="pub-body">')
            out.append(f"        {render_title(p)}")
            out.append(f'        <p class="pub-authors">{render_authors(p["authors"])}</p>')
            out.append(f'        <p class="pub-venue">{render_venue(p)}</p>')
            out.append("      </div>")
            out.append("    </li>")
        out.append("  </ol>")
        out.append("</section>")
    return "\n".join(out)


def render_featured(pubs: list[dict], lang: str) -> str:
    out = ['<ul class="featured">']
    for p in pubs:
        if p.get("featured"):
            out.append(f"  <li{lang_attr(p, lang)}>")
            out.append(f"    {render_title(p)}")
            out.append(f'    <p class="pub-venue">{render_venue(p)}</p>')
            out.append("  </li>")
    out.append("</ul>")
    return "\n".join(out)


def replace_block(path: Path, name: str, content: str) -> None:
    text = path.read_text(encoding="utf-8")
    pattern = re.compile(
        rf"(?P<indent>[ \t]*)<!-- BEGIN {name} -->.*?<!-- END {name} -->", re.DOTALL
    )
    match = pattern.search(text)
    if not match:
        raise DataError(f"{path.relative_to(ROOT)} has no <!-- BEGIN {name} --> … <!-- END {name} --> markers")
    indent = match.group("indent")
    body = "\n".join(indent + line if line else line for line in content.splitlines())
    block = f"{indent}<!-- BEGIN {name} -->\n{body}\n{indent}<!-- END {name} -->"
    path.write_text(text[: match.start()] + block + text[match.end() :], encoding="utf-8")


def build() -> None:
    pubs = sorted_pubs(load().get("publication", []))
    for lang, pages in PAGES.items():
        replace_block(pages["list"], "publications", render_list(pubs, lang))
        replace_block(pages["featured"], "featured", render_featured(pubs, lang))
    featured = sum(1 for p in pubs if p.get("featured"))
    print(f"Wrote {len(pubs)} entries ({featured} featured) into {len(PAGES)} languages.")


# ----------------------------------------------------------- adding by DOI


def fetch_json(url: str, accept: str, timeout: int = 30) -> dict:
    request = urllib.request.Request(url, headers={"Accept": accept, "User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return json.load(response)


def fetch_metadata(doi: str) -> dict:
    """Return CSL-like metadata for a DOI.

    Crossref's own API is much faster than doi.org content negotiation, so try it
    first; DOIs it does not register (Zenodo, OSF and other DataCite DOIs) fall back
    to doi.org. The fields used below have the same names in both formats, except
    that Crossref calls a literal author name "name" and uses its own type names.
    """
    quoted = urllib.parse.quote(doi, safe="")
    try:
        record = fetch_json(f"https://api.crossref.org/works/{quoted}", "application/json")["message"]
    except urllib.error.HTTPError as err:
        if err.code != 404:
            raise
    else:
        for author in record.get("author", []):
            if "name" in author and "family" not in author:
                author["literal"] = author["name"]
        types = {"journal-article": "article-journal", "dissertation": "thesis"}
        record["type"] = types.get(record.get("type", ""), record.get("type", ""))
        return record
    url = "https://doi.org/" + urllib.parse.quote(doi, safe="/:;()")
    return fetch_json(url, "application/vnd.citationstyles.csl+json", timeout=90)


def clean(text: str) -> str:
    text = re.sub(r"<[^>]+>", "", text)  # Crossref titles sometimes carry <i> tags
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def format_author(a: dict) -> str:
    if "literal" in a:
        return clean(a["literal"])
    family = clean(a.get("family", ""))
    given = clean(a.get("given", ""))
    if ME.search(f"{given} {family}"):
        return "A. Maia Chagas"  # the records spell this name several ways
    initials = " ".join("-".join(part[0] + "." for part in word.split("-") if part) for word in given.split())
    return f"{initials} {family}".strip()


def guess_type(csl_type: str) -> str:
    if csl_type == "article-journal":
        return "article"
    if csl_type == "thesis":
        return "thesis"
    return "other"


def toml_string(value: str) -> str:
    return json.dumps(value, ensure_ascii=False)


def entry_from_csl(doi: str, csl: dict, kind: str | None, featured: bool) -> str:
    title = csl.get("title", "")
    title = clean(title[0] if isinstance(title, list) else title)
    venue = csl.get("container-title") or csl.get("publisher") or ""
    venue = clean(venue[0] if isinstance(venue, list) else venue)
    year = (csl.get("issued", {}).get("date-parts") or [[None]])[0][0]
    details = csl.get("volume", "")
    if details and csl.get("issue"):
        details += f"({csl['issue']})"
    page = csl.get("page") or csl.get("article-number")
    if page:
        details = f"{details}: {page}" if details else str(page)
    authors = [format_author(a) for a in csl.get("author", [])]
    lines = [
        "[[publication]]",
        f"year = {year}",
        f'type = "{kind or guess_type(csl.get("type", ""))}"',
        f"title = {toml_string(title)}",
        "authors = [" + ", ".join(toml_string(a) for a in authors) + "]",
        f"venue = {toml_string(venue)}",
    ]
    if details:
        lines.append(f"details = {toml_string(clean(str(details)))}")
    lines.append(f"doi = {toml_string(doi)}")
    if featured:
        lines.append("featured = true")
    return "\n".join(lines)


def known_dois(data: dict) -> set[str]:
    dois = {p["doi"].lower() for p in data.get("publication", []) if p.get("doi")}
    return dois | {d.lower() for d in data.get("ignore_dois", [])}


def add(dois: list[str], kind: str | None, featured: bool) -> int:
    known = known_dois(load())
    failed = 0
    for doi in dois:
        doi = re.sub(r"^(https?://(dx\.)?doi\.org/|doi:)", "", doi.strip(), flags=re.I)
        if doi.lower() in known:
            print(f"skip   {doi}: already in the data file or its ignore list")
            continue
        try:
            csl = fetch_metadata(doi)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as err:
            print(f"failed {doi}: {err}", file=sys.stderr)
            failed += 1
            continue
        if not (csl.get("issued", {}).get("date-parts") or [[None]])[0][0]:
            print(f"failed {doi}: the metadata has no publication year; add it by hand", file=sys.stderr)
            failed += 1
            continue
        entry = entry_from_csl(doi, csl, kind, featured)
        with DATA.open("a", encoding="utf-8") as f:
            f.write("\n" + entry + "\n")
        known.add(doi.lower())
        print(f"added  {doi}: {entry.splitlines()[3][8:90]}")
    return 1 if failed else 0


# ---------------------------------------------------------- ORCID check


def check() -> None:
    known = known_dois(load())
    works = fetch_json(f"https://pub.orcid.org/v3.0/{ORCID}/works", "application/json")
    missing = []
    for group in works.get("group", []):
        summary = group["work-summary"][0]
        ids = summary.get("external-ids", {}).get("external-id", []) or []
        dois = [i["external-id-value"] for i in ids if i.get("external-id-type") == "doi"]
        if not dois or not any(d.lower() in known for d in dois):
            year = (summary.get("publication-date") or {}).get("year", {}) or {}
            missing.append((year.get("value", "????"), dois[0] if dois else "(no DOI)", summary["title"]["title"]["value"]))
    if not missing:
        print("Every ORCID work is in the data file or its ignore list.")
        return
    print("ORCID works not in data/publications.toml:")
    for year, doi, title in sorted(missing, reverse=True):
        print(f"  {year}  {doi}  {title[:80]}")
    print("Add them with `add DOI`, or put the DOI in ignore_dois.")


# ------------------------------------------------------------------ main


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("build", help="write the lists into the HTML pages")
    p_add = sub.add_parser("add", help="append entries using doi.org metadata")
    p_add.add_argument("dois", nargs="+")
    p_add.add_argument("--type", choices=list(SECTIONS), help="override the guessed type")
    p_add.add_argument("--featured", action="store_true", help="show on the home page")
    sub.add_parser("check", help="list ORCID works missing from the data file")
    args = parser.parse_args()
    try:
        if args.command == "build":
            build()
        elif args.command == "add":
            return add(args.dois, args.type, args.featured)
        else:
            check()
    except DataError as err:
        print(f"error: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
