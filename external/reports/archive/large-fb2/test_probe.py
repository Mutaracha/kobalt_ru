"""Host evidence-tool tests only; these do not execute Qt or CREngine."""
import importlib.util
from pathlib import Path
import tempfile
import unittest
import zipfile

spec = importlib.util.spec_from_file_location('large_fb2_probe', Path(__file__).with_name('probe.py'))
probe = importlib.util.module_from_spec(spec)
spec.loader.exec_module(probe)


class ProbeTests(unittest.TestCase):
    def fixture(self, root, payload=b'<FictionBook><body/></FictionBook>'):
        sources = {
            'src/publication/publication.h': 'maxBytes = 64 * 1024 * 1024;',
            'src/publication/resource_cache.h': 'budgetBytes = 32 * 1024 * 1024;',
            'src/publication/publication_fb2.cpp': 'length >= 32 && length <= qint64(maxBytes)',
            'src/publication/publication.cpp': '''if (source.size() > maxBytes)
const auto singleFile = inspectFb2(source, length, error, result);''',
            'src/publication/resource_cache.cpp': '''limit = qBound(qint64(0), limit, budgetBytes);
count > limit - pending.size''',
            'src/engine/blaze/adapter/reader_source.cpp':
                'rawFont && sizes.contains(key) ? sizes.value(key) : resources->size(key)',
        }
        for name, text in sources.items():
            path = root / 'source' / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        parts = root / 'parts'
        parts.mkdir()
        with zipfile.ZipFile(parts / 'book.zip.001', 'w', zipfile.ZIP_DEFLATED) as archive:
            archive.writestr('book.fb2', payload)
        return root / 'source', parts

    def test_small_well_formed_and_split(self):
        with tempfile.TemporaryDirectory() as directory:
            source, parts = self.fixture(Path(directory))
            file = parts / 'book.zip.001'
            data = file.read_bytes()
            file.write_bytes(data[:40])
            (parts / 'book.zip.002').write_bytes(data[40:])
            result = probe.probe(source, parts)
            self.assertTrue(result['xml_well_formed'])
            self.assertFalse(any(result['findings'].values()))
            self.assertEqual(result['source_limits']['resource_cache_budget_bytes'], 33554432)

    def test_changed_source_is_not_silently_modelled(self):
        with tempfile.TemporaryDirectory() as directory:
            source, parts = self.fixture(Path(directory))
            (source / 'src/publication/publication_fb2.cpp').write_text('new implementation')
            with self.assertRaisesRegex(ValueError, 'Source path changed'):
                probe.probe(source, parts)

    def test_missing_part_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            source, parts = self.fixture(Path(directory))
            (parts / 'book.zip.001').rename(parts / 'book.zip.002')
            with self.assertRaisesRegex(ValueError, 'consecutive'):
                probe.probe(source, parts)

    def test_entities_not_expanded(self):
        with tempfile.TemporaryDirectory() as directory:
            source, parts = self.fixture(Path(directory),
                b'<!DOCTYPE FictionBook [<!ENTITY x "data">]><FictionBook>&x;</FictionBook>')
            with self.assertRaisesRegex(ValueError, 'DTD/entity'):
                probe.probe(source, parts)

    def test_bad_root_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            source, parts = self.fixture(Path(directory), b'<rss/>')
            with self.assertRaisesRegex(ValueError, 'well-formed FB2'):
                probe.probe(source, parts)


if __name__ == '__main__':
    unittest.main()
