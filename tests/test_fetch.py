import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import fetch_papers as fp  # noqa: E402

SAMPLE_FEED = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom" xmlns:arxiv="http://arxiv.org/schemas/atom">
  <title>ArXiv Query</title>
  <entry>
    <id>http://arxiv.org/abs/2401.01234v2</id>
    <updated>2024-01-05T10:00:00Z</updated>
    <published>2024-01-02T09:30:00Z</published>
    <title>Object-Centric
      Process Mining [Survey]</title>
    <summary>  A short
      abstract.  </summary>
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


class ParseTests(unittest.TestCase):
    def test_parse_feed(self):
        papers = fp.parse_feed(SAMPLE_FEED)
        self.assertEqual(len(papers), 2)
        first = papers[0]
        self.assertEqual(first["id"], "2401.01234")  # Version abgeschnitten
        self.assertEqual(first["title"], "Object-Centric Process Mining [Survey]")  # Whitespace normalisiert
        self.assertEqual(first["summary"], "A short abstract.")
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

    def test_readme_block_escapes_brackets_and_shortens_authors(self):
        block = fp.render_readme_block(fp.parse_feed(SAMPLE_FEED))
        self.assertIn(r"\[Survey\]", block)
        self.assertIn("Ada Lovelace, Alan Turing, Grace Hopper et al.", block)


class MainFlowTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        (self.tmp / "config.json").write_text(json.dumps({"queries": ["q1", "q2"], "max_results_per_query": 5}))
        (self.tmp / "README.md").write_text(f"# Test\n\n{fp.README_START}\nplatzhalter\n{fp.README_END}\n\nRest\n")
        patches = [
            mock.patch.object(fp, "CONFIG_FILE", self.tmp / "config.json"),
            mock.patch.object(fp, "DATA_FILE", self.tmp / "data" / "papers.json"),
            mock.patch.object(fp, "README_FILE", self.tmp / "README.md"),
            mock.patch.object(fp, "PAUSE_SECONDS", 0),
            mock.patch.object(fp, "fetch_query", side_effect=lambda q, n: fp.parse_feed(SAMPLE_FEED)),
        ]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)

    def test_first_run_adds_papers_second_run_changes_nothing(self):
        self.assertEqual(fp.main(), 0)
        data = json.loads((self.tmp / "data" / "papers.json").read_text())
        self.assertEqual(len(data["papers"]), 2)  # dedupliziert über beide Abfragen
        self.assertEqual(data["papers"][0]["queries"], ["q1", "q2"])
        self.assertIn("Object-Centric", (self.tmp / "README.md").read_text())
        self.assertIn("Rest", (self.tmp / "README.md").read_text())

        before = ((self.tmp / "data" / "papers.json").read_bytes(), (self.tmp / "README.md").read_bytes())
        self.assertEqual(fp.main(), 0)
        after = ((self.tmp / "data" / "papers.json").read_bytes(), (self.tmp / "README.md").read_bytes())
        self.assertEqual(before, after)  # nichts Neues -> Dateien unverändert -> kein Commit

    def test_all_queries_failing_returns_error(self):
        with mock.patch.object(fp, "fetch_query", side_effect=RuntimeError("down")):
            self.assertEqual(fp.main(), 1)
        self.assertFalse((self.tmp / "data" / "papers.json").exists())


if __name__ == "__main__":
    unittest.main()
