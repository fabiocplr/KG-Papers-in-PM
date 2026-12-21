import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import fetch_papers as fp  # noqa: E402

REAL_CONFIG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))

SAMPLE_FEED = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom" xmlns:arxiv="http://arxiv.org/schemas/atom">
  <title>ArXiv Query</title>
  <entry>
    <id>http://arxiv.org/abs/2401.01234v2</id>
    <updated>2024-01-05T10:00:00Z</updated>
    <published>2024-01-02T09:30:00Z</published>
    <title>Object-Centric
      Process Mining [Survey]</title>
    <summary>  We build a Knowledge-Graph and
      an ontology for event logs with an LLM.  </summary>
    <author><name>Ada Lovelace</name></author>
    <author><name>Alan Turing</name></author>
    <author><name>Grace Hopper</name></author>
    <author><name>Edsger Dijkstra</name></author>
    <link href="http://arxiv.org/abs/2401.01234v2" rel="alternate" type="text/html"/>
    <link title="pdf" href="http://arxiv.org/pdf/2401.01234v2" rel="related" type="application/pdf"/>
    <arxiv:primary_category term="cs.DB" scheme="http://arxiv.org/schemas/atom"/>
  </entry>
  <entry>
    <id>http://arxiv.org/abs/cs/0703001v1</id>
    <published>2007-03-01T00:00:00Z</published>
    <title>Old style identifier</title>
    <summary>Old.</summary>
    <author><name>Someone</name></author>
  </entry>
</feed>
"""

ERROR_FEED = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <entry>
    <id>http://arxiv.org/api/errors#incorrect_id_format_for_1234</id>
    <title>Error</title>
    <summary>incorrect id format</summary>
  </entry>
</feed>
"""

UNRELATED = {
    "id": "9999.0001",
    "title": "Unrelated cooking paper",
    "authors": ["Chef"],
    "summary": "How to boil an egg.",
    "published": "2020-01-01T00:00:00Z",
    "category": "cs.AI",
    "url": "https://arxiv.org/abs/9999.0001",
    "pdf": "https://arxiv.org/pdf/9999.0001",
    "first_seen": "2020-01-02",
    "queries": ["x"],
}


class ParseTests(unittest.TestCase):
    def test_parse_feed(self):
        papers = fp.parse_feed(SAMPLE_FEED)
        self.assertEqual(len(papers), 2)
        first = papers[0]
        self.assertEqual(first["id"], "2401.01234")  # Version abgeschnitten
        self.assertEqual(first["title"], "Object-Centric Process Mining [Survey]")  # Whitespace normalisiert
        self.assertEqual(first["summary"], "We build a Knowledge-Graph and an ontology for event logs with an LLM.")
        self.assertEqual(len(first["authors"]), 4)
        self.assertEqual(first["category"], "cs.DB")
        self.assertEqual(first["pdf"], "https://arxiv.org/pdf/2401.01234v2")
        self.assertEqual(first["url"], "https://arxiv.org/abs/2401.01234")
        old = papers[1]
        self.assertEqual(old["id"], "cs/0703001")
        self.assertEqual(old["pdf"], "https://arxiv.org/pdf/cs/0703001v1")  # Fallback ohne pdf-Link
        self.assertEqual(old["category"], "")

    def test_error_entry_raises(self):
        with self.assertRaises(RuntimeError):
            fp.parse_feed(ERROR_FEED)


class TopicTests(unittest.TestCase):
    def setUp(self):
        self.compiled = fp.compile_topics(REAL_CONFIG["topics"])

    def topics(self, title, summary=""):
        return fp.classify({"title": title, "summary": summary}, self.compiled)

    def test_real_sample_paper_gets_all_expected_topics(self):
        paper = fp.parse_feed(SAMPLE_FEED)[0]
        self.assertEqual(
            fp.classify(paper, self.compiled),
            ["Knowledge Graph", "Ontologie", "LLM", "Process Mining"],
        )

    def test_hyphens_and_plurals(self):
        self.assertIn("Knowledge Graph", self.topics("Knowledge-graph embeddings"))
        self.assertIn("Knowledge Graph", self.topics("Many knowledge graphs"))
        self.assertIn("Ontologie", self.topics("Ontologies for BPM"))
        self.assertIn("LLM", self.topics("Using LLMs for event logs"))

    def test_whole_word_matching_avoids_false_hits(self):
        self.assertEqual(self.topics("A ragged bowl", "A fragment of owlish kgb files"), [])
        self.assertIn("LLM", self.topics("RAG pipelines"))
        self.assertIn("Ontologie", self.topics("The OWL language"))

    def test_filter(self):
        required = {"Knowledge Graph", "Ontologie"}
        self.assertTrue(fp.passes_filter({"topics": ["Ontologie"]}, required))
        self.assertFalse(fp.passes_filter({"topics": ["LLM", "Process Mining"]}, required))
        self.assertTrue(fp.passes_filter({"topics": []}, set()))  # kein Filter konfiguriert

    def test_readme_block_escapes_brackets_shortens_authors_and_shows_topics(self):
        paper = fp.parse_feed(SAMPLE_FEED)[0]
        paper["topics"] = ["Knowledge Graph", "Ontologie"]
        block = fp.render_readme_block([paper])
        self.assertIn(r"\[Survey\]", block)
        self.assertIn("Ada Lovelace, Alan Turing, Grace Hopper et al.", block)
        self.assertIn("_Knowledge Graph, Ontologie_", block)


class MainFlowTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.data = self.tmp / "data" / "papers.json"
        self.readme = self.tmp / "README.md"
        self.readme.write_text(f"# Test\n\n{fp.README_START}\nplatzhalter\n{fp.README_END}\n\nRest\n")
        self.write_config(require=["Knowledge Graph", "Ontologie"])
        patches = [
            mock.patch.object(fp, "CONFIG_FILE", self.tmp / "config.json"),
            mock.patch.object(fp, "DATA_FILE", self.data),
            mock.patch.object(fp, "README_FILE", self.readme),
            mock.patch.object(fp, "PAUSE_SECONDS", 0),
            mock.patch.object(fp, "fetch_query", side_effect=lambda q, n: fp.parse_feed(SAMPLE_FEED)),
        ]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)

    def write_config(self, require):
        config = {
            "queries": ["q1", "q2"],
            "max_results_per_query": 5,
            "require_topics": require,
            "topics": REAL_CONFIG["topics"],
        }
        (self.tmp / "config.json").write_text(json.dumps(config))

    def papers(self):
        return json.loads(self.data.read_text())["papers"]

    def test_first_run_filters_tags_and_second_run_changes_nothing(self):
        self.assertEqual(fp.main(), 0)
        papers = self.papers()
        self.assertEqual([p["id"] for p in papers], ["2401.01234"])  # das alte Paper passt nicht zum Filter
        self.assertEqual(papers[0]["queries"], ["q1", "q2"])
        self.assertEqual(papers[0]["topics"], ["Knowledge Graph", "Ontologie", "LLM", "Process Mining"])
        readme = self.readme.read_text()
        self.assertIn("Object-Centric", readme)
        self.assertIn("Rest", readme)

        before = (self.data.read_bytes(), self.readme.read_bytes())
        self.assertEqual(fp.main(), 0)
        after = (self.data.read_bytes(), self.readme.read_bytes())
        self.assertEqual(before, after)  # nichts Neues -> unverändert -> kein Commit

    def test_without_filter_everything_is_kept(self):
        self.write_config(require=[])
        self.assertEqual(fp.main(), 0)
        self.assertEqual(len(self.papers()), 2)

    def test_existing_papers_are_retagged_and_irrelevant_ones_pruned(self):
        legacy = fp.parse_feed(SAMPLE_FEED)[0]  # alter Datensatz ohne "topics"
        legacy.update({"first_seen": "2024-01-03", "queries": ["alt"]})
        self.data.parent.mkdir(parents=True)
        self.data.write_text(json.dumps({"papers": [legacy, UNRELATED]}))

        self.assertEqual(fp.main(), 0)
        papers = self.papers()
        self.assertEqual([p["id"] for p in papers], ["2401.01234"])
        self.assertEqual(papers[0]["first_seen"], "2024-01-03")  # bleibt erhalten
        self.assertIn("Knowledge Graph", papers[0]["topics"])

    def test_all_queries_failing_returns_error_and_keeps_data(self):
        with mock.patch.object(fp, "fetch_query", side_effect=RuntimeError("down")):
            self.assertEqual(fp.main(), 1)
        self.assertFalse(self.data.exists())


if __name__ == "__main__":
    unittest.main()
