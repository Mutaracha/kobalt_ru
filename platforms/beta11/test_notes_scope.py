"""Offline guards for FB2-only notes and upstream-owned cache versions.

These compare exact source, not device appearance. The native test owns the
computed-style/DOM/cache checks and must still be run by CI.
"""
from pathlib import Path
import os
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
UPSTREAM = '9f74370fb41571bc3a338cf979699077067d9c0d'
ADAPTER = 'src/engine/blaze/adapter/'


def upstream(path):
    return subprocess.check_output(['git', '-C', str(ROOT), 'show', UPSTREAM + ':' + path])


def patched(path):
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp, path)
        target.parent.mkdir(parents=True)
        result = subprocess.run(['git', '-C', str(ROOT), 'show', UPSTREAM + ':' + path],
                                capture_output=True)
        if result.returncode == 0:
            target.write_bytes(result.stdout)
        env = dict(os.environ, GIT_CEILING_DIRECTORIES=str(Path(tmp).parent))
        subprocess.run(['git', 'apply', '--include=' + path,
                        str(ROOT / 'platforms/beta11/patches/030-engine-integration.patch')],
                       cwd=tmp, env=env, check=True)
        return target.read_text()


class NoteScopeTests(unittest.TestCase):
    def test_epub_marker_algorithm_is_upstream(self):
        name = ADAPTER + 'reader_links.cpp'
        start = 'void EngineDocument::markPageNotes()'
        end = '\nstruct EngineDocument::OffPageLink'
        original = upstream(name).decode().split(start, 1)[1].split(end, 1)[0]
        actual = patched(name).split(start, 1)[1].split(end, 1)[0]
        dispatch = ('    if (fb2Document_) {\n'
                    '        markFb2PageNotes();\n        return;\n    }\n')
        self.assertEqual(actual.replace(dispatch, '', 1), original)

    def test_label_styles_are_fb2_only(self):
        source = patched(ADAPTER + 'engine_document.cpp')
        self.assertIn('if (fb2Document_)\n            overrides += forkstyles::noteLabelsCss();', source)
        styles = patched(ADAPTER + 'reader_fork_styles.cpp')
        self.assertIn('font-size: 0.512rem', styles)
        self.assertIn('font-size: 0.64rem', styles)
        self.assertIn('margin-right: 0.5em', styles)
        self.assertNotIn('a.label', styles)
        self.assertNotIn('a._idFootnoteAnchor', styles)

    def test_upstream_cache_policy_is_not_version_bumped(self):
        path = 'platforms/cache-policy.cmake'
        self.assertEqual(patched(path).encode(), upstream(path))
        links = patched(ADAPTER + 'reader_links.cpp')
        self.assertNotIn('kobalt.note-labels.version', links)
        self.assertEqual(links.count('setInt("kobalt.page-notes.version", 1)'), 2)
        self.assertNotRegex(links, r'setInt\("kobalt.page-notes.version",\s*[2-9]')
