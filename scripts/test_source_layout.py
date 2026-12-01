import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('prepare_source', Path(__file__).with_name('prepare_source.py'))
source = importlib.util.module_from_spec(spec)
spec.loader.exec_module(source)


class SourceLayoutTests(unittest.TestCase):
    def test_current_lock(self):
        self.assertEqual(len(source.load_lock(source.ROOT)['commit']), 40)

    def test_mismatched_pin_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            lock = source.load_lock(source.ROOT)
            (root / 'upstream.lock.json').write_text(json.dumps(lock))
            (root / 'platforms/beta11').mkdir(parents=True)
            (root / lock['series']).write_text(json.dumps({'upstream': '0' * 40}))
            with self.assertRaises(ValueError):
                source.load_lock(root)

    def test_no_implicit_external_overlay(self):
        self.assertNotIn('copytree', Path(source.__file__).read_text())
        self.assertTrue((source.ROOT / 'external/build-inputs').is_dir())
