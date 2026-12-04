import importlib.util
import json
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('prepare_source', Path(__file__).with_name('prepare_source.py'))
source = importlib.util.module_from_spec(spec)
spec.loader.exec_module(source)


class SourceLayoutTests(unittest.TestCase):
    def test_default_and_profiles(self):
        self.assertEqual(source.load_lock(source.ROOT)['version'], 'beta11')
        self.assertEqual(source.load_lock(source.ROOT, 'beta10')['commit'],
                         '1796a32559dbb2912bd565990d1c7a0ca7ac4e52')

    def test_unknown_profile(self):
        with self.assertRaises(ValueError):
            source.load_lock(source.ROOT, 'latest')

    def test_invalid_registry_rejected(self):
        original = json.loads((source.ROOT / 'upstream.lock.json').read_text())
        for problem in ('mismatch', 'escape', 'moving-pin'):
            with self.subTest(problem=problem), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                registry = json.loads(json.dumps(original))
                for entry in registry['versions'].values():
                    for key in ('series', 'prepare'):
                        path = root / entry[key]
                        path.parent.mkdir(parents=True, exist_ok=True)
                        path.write_text(json.dumps({'upstream': entry['commit']}))
                entry = registry['versions']['beta10']
                if problem == 'mismatch':
                    entry['commit'] = '0' * 40
                elif problem == 'escape':
                    entry['prepare'] = '../outside.py'
                else:
                    entry['commit'] = 'main'
                (root / 'upstream.lock.json').write_text(json.dumps(registry))
                with self.assertRaises(ValueError):
                    source.load_lock(root)

    def test_no_implicit_external_overlay(self):
        self.assertNotIn('copytree', Path(source.__file__).read_text())
        self.assertTrue((source.ROOT / 'external/build-inputs').is_dir())
        self.assertFalse((source.ROOT / 'test & diagnostic').exists())
