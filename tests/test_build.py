from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from build import build, collect, ROOT
import shutil


class BuildTest(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.source = self.root / 'prompts'
        self.source.mkdir()
        shutil.copytree(ROOT / 'assets', self.root / 'assets')
        self.output = self.root / '_site'

    def tearDown(self):
        self.tmp.cleanup()

    def test_generated_page_and_exact_download(self):
        path = self.source / 'Business Analysis' / 'Impact Assessment.md'
        path.parent.mkdir()
        raw = '# Impact Assessment\n\nCheck <script>alert(1)</script> & assumptions.\n'
        path.write_text(raw, encoding='utf-8')
        result = build(self.root, self.output)
        self.assertEqual(result[0]['title'], 'Impact Assessment')
        page = self.output / 'prompts/business-analysis/impact-assessment'
        html = (page / 'index.html').read_text()
        self.assertIn('../../../assets/style.css', html)
        self.assertIn('&lt;script&gt;alert(1)&lt;/script&gt;', html)
        self.assertNotIn('<script>alert(1)</script>', html)
        self.assertEqual((page / 'prompt.md').read_bytes(), path.read_bytes())
        self.assertIn('prompts/business-analysis/impact-assessment/', (self.output / 'index.html').read_text())
        path.unlink()
        build(self.root, self.output)
        self.assertFalse(page.exists())

    def test_no_heading_required(self):
        (self.source / 'simple-prompt.md').write_text('Do a thing.', encoding='utf-8')
        self.assertEqual(collect(self.source)[0]['title'], 'Simple Prompt')

    def test_duplicate_slug_rejected(self):
        (self.source / 'one two.md').write_text('one')
        (self.source / 'one-two.md').write_text('two')
        with self.assertRaisesRegex(ValueError, 'Duplicate prompt URL'):
            collect(self.source)

    def test_empty_library_builds(self):
        self.assertEqual(build(self.root, self.output), [])
        self.assertTrue((self.output / 'index.html').exists())


if __name__ == '__main__':
    unittest.main()
