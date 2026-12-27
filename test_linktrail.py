import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from linktrail import check


class LinkTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "docs").mkdir()

    def scan(self, text, status):
        (self.root / "docs" / "a.md").write_text(text, encoding="utf-8")
        with redirect_stdout(io.StringIO()) as out:
            self.assertEqual(check(self.root), status)
        return out.getvalue()

    def test_relative(self):
        (self.root / "my pic.png").touch()
        self.assertIn("2 local", self.scan("![x](../my%20pic.png) [y](<../my pic.png>)", 0))

    def test_missing(self):
        self.assertIn("docs/a.md:2: missing", self.scan("title\n[x](gone.md)", 1))

    def test_skip(self):
        self.assertIn("0 local", self.scan("[a](https://example.org) [b](#here) `[c](no)`\n~~~\n[x](no)\n~~~", 0))

    def test_escape(self):
        self.assertIn("outside root", self.scan("[x](../../x)", 1))

    def test_fragment(self):
        self.assertIn("1 local", self.scan("[self](a.md#title)", 0))
