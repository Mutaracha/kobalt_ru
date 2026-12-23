"""Regression checks for the repository's explicit Actions path allowlists.

This reads only the intentionally simple trigger prefix, not arbitrary YAML.
No extra dependency is added to application builds.
"""
import fnmatch
import importlib.util
import json
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]

spec = importlib.util.spec_from_file_location('series_build_inputs',
                                              Path(__file__).with_name('series_build_inputs.py'))
build_inputs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build_inputs)


def automatic_paths(text):
    """Return push/PR allowlists; reject unfiltered automatic events."""
    prefix = text.split('\njobs:', 1)[0]
    result = {}
    event = None
    for line in prefix.splitlines():
        match = re.fullmatch(r'  (push|pull_request):', line)
        if match:
            event = match[1]
            result[event] = []
        elif re.match(r'  \w+:', line) or (line and not line.startswith((' ', '#'))):
            event = None
        elif event:
            match = re.fullmatch(r"      - '([^']+)'", line)
            if match:
                result[event].append(match[1])
    for event, paths in result.items():
        if not paths or any(path.startswith('!') for path in paths):
            raise AssertionError(f'{event} must have a positive path allowlist')
    return result


class WorkflowTriggerTests(unittest.TestCase):
    def test_evidence_and_docs_do_not_trigger_any_workflow(self):
        uploads = [
            'external/examples/large FB2/book.zip.001',
            'external/examples/fb2-034/new-fixture.zip',
            'external/reports/53cd563/diagnostics.zip',
            'external/build-inputs/example.bin',
            '53cd563/diagnostics.zip',
            'doc/reports/investigation.md', 'AGENTS.md', 'FB2_FORK_PLAN.md',
        ]
        for file in (ROOT / '.github/workflows').glob('*.yml'):
            for event, patterns in automatic_paths(file.read_text()).items():
                for path in uploads:
                    with self.subTest(workflow=file.name, event=event, path=path):
                        self.assertFalse(any(fnmatch.fnmatchcase(path, p) for p in patterns))

    def test_build_inputs_still_trigger_and_dispatch_remains(self):
        for name, patch in [('beta11', 'platforms/beta11/patches/fix.patch'),
                            ('patch-series', 'platforms/patch-series/series.json')]:
            text = (ROOT / f'.github/workflows/{name}.yml').read_text()
            self.assertIn('  workflow_dispatch:', text)
            self.assertNotIn('uploaded-files-only', text)
            self.assertNotIn('Add files via upload', text)
            # A named opt-in may select an EXTRA fixture step after a build
            # input triggered CI. It must not gate jobs or recreate the old
            # commit-message upload classifier.
            message_uses = [line for line in text.splitlines()
                            if 'github.event.head_commit.message' in line]
            expected = (["        if: matrix.sdk == 'linux' && (inputs.large_fb2 == true || contains(github.event.head_commit.message, '[fb2-original-index]'))"]
                        if name == 'beta11' else [])
            self.assertEqual(message_uses, expected)
            events = automatic_paths(text)
            self.assertEqual(set(events), {'push', 'pull_request'})
            for patterns in events.values():
                for path in [patch, 'scripts/check.py', 'tests/manual/check.md',
                             'upstream.lock.json', f'.github/workflows/{name}.yml']:
                    self.assertTrue(any(fnmatch.fnmatchcase(path, p) for p in patterns), path)
                # An upload in the same commit does not suppress a build input.
                self.assertTrue(any(fnmatch.fnmatchcase(path, p)
                                    for path in ['external/examples/book.fb2', patch]
                                    for p in patterns))


    def test_beta12_desktop_runs_font_checksum(self):
        # Plan item 1.1: the CRC-32 font identity regression must stay in the
        # desktop lane's build and ctest selection.
        text = (ROOT / '.github/workflows/beta12-desktop.yml').read_text()
        self.assertIn('kobalt-font-checksum-tests', text)
        self.assertIn(r'engine[.]font-checksum', text)


    def test_beta12_build_lanes_skip_series_prose(self):
        # f8f9597 touched series.json prose only and still started the Qt5
        # build: the package lanes compare the series projection with the
        # commit before the push and skip the compile when only prose moved.
        for name in ('beta12-build.yml', 'beta12-desktop.yml'):
            text = (ROOT / f'.github/workflows/{name}').read_text()
            self.assertIn('scripts/series_build_inputs.py', text, name)
            self.assertIn('needs: changes', text, name)
            self.assertIn("if: needs.changes.outputs.build == 'true'", text, name)
            self.assertIn('github.event.before', text, name)
            # The gate's own inputs: every allowed path but series.json.
            self.assertIn('git diff --quiet "$BASE" HEAD', text, name)


class SeriesBuildInputTests(unittest.TestCase):
    """The projection decides what a series.json edit means for the build."""

    def series(self, **patch):
        row = {'id': '070-fb2-optimizations', 'path': 'platforms/beta12/patches/070.patch',
               'status': 'ready', 'sha256': 'a' * 64, 'scope': 'built', 'validation': 'ok'}
        row.update(patch)
        return {'upstream': 'b' * 40, 'policy': 'ordered-full-stack', 'patches': [row],
                'note': 'series note'}

    def test_prose_only_edit_keeps_the_projection(self):
        before = build_inputs.projection(json.dumps(self.series()))
        after = build_inputs.projection(json.dumps(self.series(
            scope='built, plus a paragraph about a measurement',
            validation='ok; CI on 09c1fd88 is green')))
        self.assertEqual(before, after)

    def test_build_inputs_change_the_projection(self):
        base = build_inputs.projection(json.dumps(self.series()))
        for change in ({'sha256': 'c' * 64}, {'status': 'draft'},
                       {'path': 'platforms/beta12/patches/071.patch'},
                       {'id': '071-other'}):
            with self.subTest(change=change):
                self.assertNotEqual(
                    base, build_inputs.projection(json.dumps(self.series(**change))))

    def test_order_and_missing_file(self):
        rows = self.series()
        rows['patches'].insert(0, dict(rows['patches'][0], id='060-build-integration'))
        swapped = json.dumps(rows)
        self.assertNotEqual(build_inputs.projection(json.dumps(self.series())),
                            build_inputs.projection(swapped))
        self.assertEqual(build_inputs.projection(None), 'missing')
        self.assertNotEqual(build_inputs.projection('{}'), 'missing')


if __name__ == '__main__':
    unittest.main()
