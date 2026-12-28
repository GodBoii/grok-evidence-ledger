import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from evidence_ledger import audit, canonical_url, LedgerError, markdown, read_ledger

ROOT = Path(__file__).resolve().parents[1]
CLEAN = json.loads((ROOT / "examples/clean.json").read_text())
REVIEW = json.loads((ROOT / "examples/review.json").read_text())


class AuditTests(unittest.TestCase):
    def test_clean(self):
        result = audit(CLEAN)
        self.assertEqual(result["summary"], {"claims": 1, "claims_with_known_source": 1,
                                            "sources": 1, "findings": 0})
        self.assertIn("no claim", result["limitation"])

    def test_review(self):
        result = audit(REVIEW)
        self.assertEqual(result["summary"], {"claims": 3, "claims_with_known_source": 1,
                                            "sources": 3, "findings": 6})
        self.assertEqual(result["unreferenced_sources"], ["guide"])
        self.assertEqual([f["code"] for f in result["findings"]],
                         ["duplicate-source", "duplicate-reference", "duplicate-reference",
                          "unknown-reference", "missing-citation", "missing-citation"])

    def test_repeat_across_claims_is_fine(self):
        data = copy.deepcopy(CLEAN)
        data["claims"].append({"id": "c2", "text": "Another claim", "citations": ["release-notes"]})
        self.assertEqual(audit(data)["summary"]["findings"], 0)

    def test_no_sources(self):
        data = {"sources": [], "claims": [{"id": "c1", "text": "Test", "citations": []}]}
        self.assertEqual(audit(data)["findings"][0]["code"], "missing-citation")

    def test_url_normalization(self):
        self.assertEqual(canonical_url("HTTPS://EXAMPLE.COM:443#a", "url"),
                         canonical_url("https://example.com/", "url"))
        self.assertNotEqual(canonical_url("https://example.com/a?x=1", "url"),
                            canonical_url("https://example.com/a?x=2", "url"))
        self.assertNotEqual(canonical_url("https://example.com/a", "url"),
                            canonical_url("https://example.com/A", "url"))
        self.assertEqual(canonical_url("http://[::1]:80/", "url"),
                         ("http", "[::1]", "/", ""))

    def test_unsafe_or_malformed_urls(self):
        for url in ("javascript:alert(1)", "file:///etc/passwd", "https://", "https://x:abc/",
                    "https://user:password@example.com", "https://example.com/a\nb",
                    "https://example.com/a b", "https://[::x]/"):
            with self.subTest(url=url), self.assertRaises(LedgerError):
                canonical_url(url, "url")

    def test_duplicate_source_id(self):
        data = copy.deepcopy(CLEAN)
        data["sources"].append(data["sources"][0])
        with self.assertRaises(LedgerError):
            audit(data)

    def test_duplicate_claim_id(self):
        data = copy.deepcopy(CLEAN)
        data["claims"].append(data["claims"][0])
        with self.assertRaises(LedgerError):
            audit(data)

    def test_shape_rejection(self):
        for data in ({}, {"sources": [], "claims": []}, {"sources": [], "claims": [{}]},
                     {"sources": [], "claims": [{"id": "c1", "text": True, "citations": []}]},
                     {"sources": [], "claims": [{"id": "c1", "text": "ok", "citations": "s1"}]}):
            with self.subTest(data=data), self.assertRaises(LedgerError):
                audit(data)

    def test_terminal_controls(self):
        data = copy.deepcopy(CLEAN)
        data["claims"][0]["text"] = "bad\x1b[31m"
        with self.assertRaises(LedgerError):
            audit(data)

    def test_markdown_displays_without_inline_html_or_images(self):
        data = copy.deepcopy(CLEAN)
        data["claims"][0]["text"] = "<script>alert(1)</script> ![x](https://example.com/img)"
        result = markdown(audit(data))
        self.assertNotIn("<script>", result)
        self.assertNotIn("![", result)
        self.assertIn("&lt;script&gt;", result)
        self.assertIn("Human review", result)

    def test_input_not_mutated(self):
        data = copy.deepcopy(REVIEW)
        audit(data)
        self.assertEqual(data, REVIEW)

    def test_strict_json_and_size_limit(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "data.json"
            for value in ('{"sources":[],"sources":[]}', '{"title":NaN}', " " * (2 * 1024 * 1024 + 1)):
                p.write_text(value)
                with self.subTest(length=len(value)), self.assertRaises(LedgerError):
                    read_ledger(p)


class CliTests(unittest.TestCase):
    def run_cli(self, path, *flags):
        return subprocess.run([sys.executable, str(ROOT / "evidence_ledger.py"), str(path), *flags],
                              capture_output=True, text=True)

    def test_cli_pass(self):
        result = self.run_cli(ROOT / "examples/clean.json")
        self.assertEqual(result.returncode, 0)
        self.assertIn("Coverage:** 1/1 claims", result.stdout)

    def test_cli_findings(self):
        result = self.run_cli(ROOT / "examples/review.json", "--format", "json")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["summary"]["findings"], 6)

    def test_cli_invalid(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "bad.json"
            p.write_text('{"sources": MALFORMED}')
            result = self.run_cli(p)
            self.assertEqual(result.returncode, 2)
            self.assertNotIn("MALFORMED", result.stderr)
            self.assertFalse(result.stdout)
