import hashlib
import io
import json
from pathlib import Path
import tarfile
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from collect_candidate import validate, collect_library, require_commit, main


class PackageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / 'package.zip'
        elf = bytearray(64)
        elf[:6] = b'\x7fELF\x01\x01'
        elf[18:20] = b'\x28\x00'
        self.elf = bytes(elf)

    def package(self, *, corrupt=False, extra=False, payload=None):
        payload = self.elf if payload is None else payload
        files = {'libraries/kobalt.so': {'size': len(payload), 'sha256': hashlib.sha256(payload).hexdigest()}}
        manifest = {'tag': 'v1.0-beta.11', 'target': 'qt5', 'buildNumber': 100001, 'files': files}
        archive = io.BytesIO()
        with tarfile.open(fileobj=archive, mode='w:gz') as tar:
            entry = tarfile.TarInfo('usr/local/Kobo/imageformats/libkobalt.so')
            entry.mode = 0o755
            entry.size = len(self.elf)
            tar.addfile(entry, io.BytesIO(self.elf))
        prefix = '.adds/kobalt/releases/current/'
        with zipfile.ZipFile(self.path, 'w') as output:
            output.writestr('.kobo/KoboRoot.tgz', archive.getvalue())
            output.writestr(prefix + 'version', 'v1.0-beta.11')
            output.writestr(prefix + 'manifest.json', json.dumps(manifest))
            output.writestr(prefix + 'package/libraries/kobalt.so', payload + (b'x' if corrupt else b''))
            if extra:
                output.writestr(prefix + 'package/unlisted', b'unknown')

    def test_complete_new_layout(self):
        self.package()
        validate(self.path)

    def test_separate_reader_is_exact_payload_with_manifest(self):
        self.package()
        destination = Path(self.tmp.name) / 'reader'
        collect_library(self.path, destination)
        with zipfile.ZipFile(destination / 'Kobalt-ru-beta11-reader-update-qt5.zip') as overlay:
            prefix = '.adds/kobalt/releases/current/'
            self.assertEqual(overlay.read(prefix + 'package/libraries/kobalt.so'), self.elf)
            self.assertEqual(set(overlay.namelist()), {
                prefix + 'package/libraries/kobalt.so', prefix + 'manifest.json',
                prefix + 'version'})
            with zipfile.ZipFile(self.path) as full:
                for path in overlay.namelist():
                    self.assertEqual(overlay.read(path), full.read(path))
        self.assertIn('libraries/kobalt.so', json.loads((destination / 'manifest.json').read_text())['files'])
        self.assertIn(hashlib.sha256(self.elf).hexdigest(), (destination / 'SHA256SUMS').read_text())
        self.assertFalse((destination / 'libkobalt.so').exists())

    def test_overlay_readme_names_the_commit(self):
        # The device check is the commit line in "About". The overlay README has
        # to name the commit to expect, or a stale install looks successful.
        self.package()
        commit = 'e57dfc922aa59792485bb692f1abe7125227c708'
        destination = Path(self.tmp.name) / 'reader'
        collect_library(self.path, destination, commit)
        readme = (destination / 'README-RU.txt').read_text()
        self.assertIn(commit, readme)
        self.assertIn('О программе', readme)
        # Without a commit the README still explains what to look for.
        other = Path(self.tmp.name) / 'reader-plain'
        collect_library(self.path, other)
        self.assertIn('О программе', (other / 'README-RU.txt').read_text())

    def test_provenance_only_in_outer_build_artifacts(self):
        self.package()
        source = Path(self.tmp.name) / 'source'
        package = source / 'build/kobo-qt5/Kobalt-qt5.zip'
        package.parent.mkdir(parents=True)
        package.write_bytes(self.path.read_bytes())
        (source / 'series-provenance.json').write_bytes(b'build provenance')
        # The packaged library must carry the very commit the provenance names,
        # or the device would show an older build than the artifact claims.
        destination = Path(self.tmp.name) / 'artifact'
        with patch('sys.argv', ['collect_candidate', str(source), str(destination)]):
            main()
        for folder, name in ((destination, 'Kobalt-ru-beta11-qt5.zip'),
                             (destination.with_name('artifact-reader-library'),
                              'Kobalt-ru-beta11-reader-update-qt5.zip')):
            self.assertEqual((folder / 'series-provenance.json').read_bytes(), b'build provenance')
            with zipfile.ZipFile(folder / name) as archive:
                self.assertFalse(any(Path(n).name == 'series-provenance.json'
                                     for n in archive.namelist()))

    def test_payload_drift(self):
        self.package(corrupt=True)
        with self.assertRaisesRegex(ValueError, 'checksum'):
            validate(self.path)

    def test_unlisted_payload(self):
        self.package(extra=True)
        with self.assertRaisesRegex(ValueError, 'manifest'):
            validate(self.path)

    def test_library_must_carry_the_source_commit(self):
        # The About page reads the commit from inside the library. A package that
        # kept an older payload would show an older commit on the device.
        self.package()
        commit = 'e57dfc922aa59792485bb692f1abe7125227c708'
        with self.assertRaisesRegex(ValueError, 'not built from'):
            validate(self.path, commit)
        payload = self.elf + commit.encode()
        self.path.unlink()
        self.package(payload=payload)
        validate(self.path, commit)
        with self.assertRaisesRegex(ValueError, 'Missing source commit'):
            validate(self.path, '')
        with self.assertRaisesRegex(ValueError, 'not built from'):
            require_commit(payload, 'd34896a9c34bbfe627002011d38b61ea0a528882')

    def test_reject_installed_provenance(self):
        self.package()
        with zipfile.ZipFile(self.path, 'a') as output:
            output.writestr('.adds/kobalt/series-provenance.json', b'provenance')
        with self.assertRaisesRegex(ValueError, 'provenance'):
            validate(self.path)


if __name__ == '__main__':
    unittest.main()
