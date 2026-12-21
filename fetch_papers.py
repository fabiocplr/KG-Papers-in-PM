#!/usr/bin/env python3
"""Holt neue Paper zu Process Mining von arXiv und schreibt sie ins Repo.

- Die Suchanfragen stehen in config.json.
- Neue Paper landen in data/papers.json (wird von index.html angezeigt).
- Die neuesten Einträge werden zusätzlich in die README geschrieben.
- Gibt es nichts Neues, wird keine Datei verändert, also gibt es auch keinen Commit.
"""

from __future__ import annotations

import json
import os
import re
import sys
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent
CONFIG_FILE = ROOT / "config.json"
DATA_FILE = ROOT / "data" / "papers.json"
README_FILE = ROOT / "README.md"

API_URL = "https://export.arxiv.org/api/query"
NS = {"a": "http://www.w3.org/2005/Atom", "x": "http://arxiv.org/schemas/atom"}

README_START = "<!-- PAPERS:START -->"
README_END = "<!-- PAPERS:END -->"
README_LATEST = 10
PAUSE_SECONDS = 3  # arXiv bittet um mindestens 3 Sekunden zwischen Anfragen


# --------------------------------------------------------------------------
# arXiv abfragen und Antwort lesen
# --------------------------------------------------------------------------


def _text(node: ET.Element, path: str) -> str:
    el = node.find(path, NS)
    return " ".join((el.text or "").split()) if el is not None else ""


def parse_feed(xml_text: str) -> list[dict]:
    """Wandelt die Atom-Antwort der arXiv-API in eine Liste von Papers um."""
    root = ET.fromstring(xml_text)
    papers = []
    for entry in root.findall("a:entry", NS):
        abs_url = _text(entry, "a:id")
        if "/api/errors" in abs_url:
            detail = _text(entry, "a:summary") or _text(entry, "a:title")
            raise RuntimeError(f"arXiv meldet einen Fehler: {detail}")
        if "/abs/" not in abs_url:
            continue
        # Versionsnummer abschneiden: ".../abs/2401.01234v2" -> "2401.01234"
        arxiv_id = re.sub(r"v\d+$", "", abs_url.split("/abs/", 1)[1])

        pdf = ""
        for link in entry.findall("a:link", NS):
            if link.get("title") == "pdf":
                pdf = link.get("href", "")
        if not pdf:
            pdf = abs_url.replace("/abs/", "/pdf/")

        primary = entry.find("x:primary_category", NS)
        papers.append(
            {
                "id": arxiv_id,
                "title": _text(entry, "a:title"),
                "authors": [_text(a, "a:name") for a in entry.findall("a:author", NS)],
                "summary": _text(entry, "a:summary"),
                "published": _text(entry, "a:published"),
                "category": primary.get("term", "") if primary is not None else "",
                "url": f"https://arxiv.org/abs/{arxiv_id}",
                "pdf": re.sub(r"^http://", "https://", pdf),
            }
        )
    return papers


def fetch_query(query: str, max_results: int) -> list[dict]:
    """Eine Suchanfrage an arXiv, mit ein paar Wiederholungen bei Fehlern."""
    repo = os.environ.get("GITHUB_REPOSITORY", "local")
    headers = {"User-Agent": f"paper-digest/1.0 (github.com/{repo})"}
    params = {
        "search_query": query,
        "sortBy": "submittedDate",
        "sortOrder": "descending",
        "start": 0,
        "max_results": max_results,
    }
    last_error: Exception | None = None
    for attempt in range(1, 5):
        try:
            resp = requests.get(API_URL, params=params, headers=headers, timeout=60)
            if resp.status_code in (429, 500, 502, 503, 504):
                raise requests.HTTPError(f"HTTP {resp.status_code}")
            resp.raise_for_status()
            return parse_feed(resp.text)
        except (requests.RequestException, ET.ParseError) as err:
            last_error = err
            wait = 10 * attempt
            print(f"  Versuch {attempt} fehlgeschlagen ({err}), warte {wait}s", file=sys.stderr)
            time.sleep(wait)
    raise RuntimeError(f"Abfrage '{query}' endgültig fehlgeschlagen: {last_error}")


# --------------------------------------------------------------------------
# Daten und README pflegen
# --------------------------------------------------------------------------


def load_papers() -> list[dict]:
    if DATA_FILE.exists():
        return json.loads(DATA_FILE.read_text(encoding="utf-8")).get("papers", [])
    return []


def save_papers(papers: list[dict]) -> None:
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps({"papers": papers}, ensure_ascii=False, indent=2)
    DATA_FILE.write_text(payload + "\n", encoding="utf-8")


def _md_escape(text: str) -> str:
    return re.sub(r"([\[\]])", r"\\\1", text)


def render_readme_block(papers: list[dict]) -> str:
    if not papers:
        return "_Noch keine Paper geladen. Der Workflow füllt diese Liste automatisch._"
    lines = []
    for p in papers[:README_LATEST]:
        authors = ", ".join(p["authors"][:3]) + (" et al." if len(p["authors"]) > 3 else "")
        lines.append(
            f"- **[{_md_escape(p['title'])}]({p['url']})** – {authors} ({p['published'][:10]})"
        )
    return "\n".join(lines)


def update_readme(papers: list[dict]) -> bool:
    """Ersetzt den Bereich zwischen den Markern. Gibt True zurück, wenn sich etwas geändert hat."""
    if not README_FILE.exists():
        return False
    text = README_FILE.read_text(encoding="utf-8")
    pattern = re.compile(re.escape(README_START) + r".*?" + re.escape(README_END), re.S)
    if not pattern.search(text):
        return False
    block = render_readme_block(papers)
    new_text = pattern.sub(lambda _m: f"{README_START}\n{block}\n{README_END}", text)
    if new_text == text:
        return False
    README_FILE.write_text(new_text, encoding="utf-8")
    return True


# --------------------------------------------------------------------------
# Hauptprogramm
# --------------------------------------------------------------------------


def main() -> int:
    config = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    queries: list[str] = config["queries"]
    max_results = int(os.environ.get("PAPERS_MAX", config.get("max_results_per_query", 50)))

    existing = load_papers()
    known_ids = {p["id"] for p in existing}
    today = datetime.now(timezone.utc).date().isoformat()

    found: dict[str, dict] = {}
    failures = 0
    for i, query in enumerate(queries):
        if i:
            time.sleep(PAUSE_SECONDS)
        print(f"Suche: {query}")
        try:
            items = fetch_query(query, max_results)
        except Exception as err:  # noqa: BLE001 – eine kaputte Anfrage soll die anderen nicht stoppen
            failures += 1
            print(f"::warning::{err}")
            continue
        for paper in items:
            entry = found.setdefault(paper["id"], {**paper, "queries": []})
            if query not in entry["queries"]:
                entry["queries"].append(query)

    if failures == len(queries):
        print("Alle Abfragen sind fehlgeschlagen.", file=sys.stderr)
        return 1

    new = [{**p, "first_seen": today} for pid, p in found.items() if pid not in known_ids]
    print(f"{len(new)} neue Paper gefunden")

    if new:
        papers = existing + new
        papers.sort(key=lambda p: (p["published"], p["id"]), reverse=True)
        save_papers(papers)
        update_readme(papers)

    github_output = os.environ.get("GITHUB_OUTPUT")
    if github_output:
        with open(github_output, "a", encoding="utf-8") as fh:
            fh.write(f"new_count={len(new)}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
