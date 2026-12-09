import importlib.util
import io
from contextlib import redirect_stdout
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('search', Path(__file__).parents[1] / 'scripts/search_evidence.py')
search = importlib.util.module_from_spec(spec)
spec.loader.exec_module(search)


class SearchTests(unittest.TestCase):
    def test_literal_unicode_and_duplicate_roots(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / '研究.md').write_text('先验\nLOSO [literal]\n', encoding='utf-8')
            output = io.StringIO()
            with redirect_stdout(output):
                result = search.main(['[literal]', '--root', directory, '--root', directory])
            self.assertEqual(result, 0)
            self.assertIn(':2: LOSO [literal]', output.getvalue())
            self.assertIn('Matches: 1', output.getvalue())

    def test_exclusions_and_invalid_encoding(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / '.hidden.md').write_text('secret', encoding='utf8')
            (root / 'node_modules').mkdir()
            (root / 'node_modules/a.md').write_text('secret', encoding='utf8')
            (root / 'bad.md').write_bytes(b'\xff\xfe')
            output = io.StringIO()
            with redirect_stdout(output):
                search.main(['secret', '--root', directory])
            self.assertIn('Matches: 0; skipped files: 1', output.getvalue())

    def test_names_limit_and_cli_validation(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'baseline.md').write_text('one\none', encoding='utf8')
            output = io.StringIO()
            with redirect_stdout(output):
                search.main(['baseline', '--root', directory, '--names-only'])
                search.main(['one', '--root', directory, '--limit', '1'])
            self.assertIn('baseline.md', output.getvalue())
            self.assertIn('Limit reached (1)', output.getvalue())
            with redirect_stdout(io.StringIO()), self.assertRaises(SystemExit):
                from contextlib import redirect_stderr
                with redirect_stderr(io.StringIO()):
                    search.main([' ', '--root', directory])

    def test_symlink_is_skipped_and_size_limit_applies(self):
        with tempfile.TemporaryDirectory() as directory, tempfile.TemporaryDirectory() as external:
            root = Path(directory)
            outside = Path(external) / 'external.md'
            outside.write_text('outside-marker', encoding='utf8')
            try:
                (root / 'linked.md').symlink_to(outside)
                (root / 'linked-directory').symlink_to(external, target_is_directory=True)
            except OSError:
                self.skipTest('Symlink creation unavailable in this environment')
            (root / 'large.md').write_text('outside-marker' * 100, encoding='utf8')
            output = io.StringIO()
            with redirect_stdout(output):
                search.main(['outside-marker', '--root', directory, '--max-bytes', '100'])
            self.assertIn('Matches: 0; skipped files: 1', output.getvalue())


if __name__ == '__main__':
    unittest.main()
