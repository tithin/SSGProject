import os
import sys
import unittest
import tempfile
from pathlib import Path
from main import generate_page

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "docs" / "index.html"

class TestMain(unittest.TestCase): 
    def test_import_does_not_rebuild_docs(self):
        before = os.stat(INDEX).st_mtime_ns

        sys.modules.pop("main", None)
        import main
        after = os.stat(INDEX).st_mtime_ns
        self.assertEqual(before, after)

class TestEscapingIntegration(unittest.TestCase):
    def test_code_block_markup_is_escaped_and_basepath_still_applies(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            md = root / "page.md"
            md.write_text('# Title\n\n```\n<div>hello</div>\n```\n')
            template = root / "template.html"
            template.write_text(
                '<html><head><link href="/style.css"></head>'
                '<body>{{ Content }}</body></html>'
            )
            dest = root / "out" / "page.html"

            generate_page(str(md), str(template), str(dest), "/SSGProject/")
            page = dest.read_text()

        self.assertIn("&lt;div&gt;hello&lt;/div&gt;", page)
        self.assertNotIn("<div>hello</div>", page)
        self.assertIn('href="/SSGProject/style.css"', page)
