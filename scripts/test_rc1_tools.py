import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


verify_series = load_module('rc1_verify_series', ROOT / 'platforms/rc1/verify_series.py')
prepare_source = load_module('rc1_prepare_source', Path(__file__).with_name('prepare_source.py'))
prepare_candidate = load_module('rc1_prepare_candidate', ROOT / 'platforms/rc1/prepare_candidate.py')
collect_candidate = load_module('rc1_collect_candidate', ROOT / 'platforms/rc1/collect_candidate.py')
device_prototype = load_module(
    'rc1_device_prototype', ROOT / 'platforms/rc1/spike/device_prototype.py')
fb2_device_checks = load_module(
    'rc1_fb2_device_checks', ROOT / 'platforms/rc1/fb2_device_checks.py')


class Rc1SeriesToolTests(unittest.TestCase):
    def test_lock_selects_the_rc1_profile_explicitly(self):
        entry = prepare_source.load_lock(ROOT, 'rc1')
        self.assertEqual(entry['commit'], '8fe1ec9f22a6c43fc76c897f30f24f827e156d05')
        self.assertEqual(entry['series'], 'platforms/rc1/series.json')
        self.assertEqual(entry['prepare'], 'platforms/rc1/prepare_candidate.py')

    def test_prepare_candidate_cli_uses_rc1_exporter(self):
        output = ROOT / 'build' / 'rc1-cli-test'
        with mock.patch.object(prepare_candidate, 'prepare') as prepare, \
                mock.patch('sys.argv', ['prepare_candidate.py', '--output', str(output)]):
            prepare_candidate.main()
        prepare.assert_called_once_with(ROOT, output)

    def test_current_manifest_is_validated_as_rc1(self):
        info = verify_series.validate(ROOT)
        self.assertEqual(info['manifest_name'], 'platforms/rc1/series.json')
        self.assertEqual(info['series']['upstream'], info['lock']['commit'])
        self.assertEqual(info['prepared'], [
            '010-ru-localization', '020-build-integration', '030-reader-ui',
            '050-fb2-epub-provider', '060-fb2-unit-index',
            '070-fb2-indexed-provider', '080-fb2-robustness',
            '090-fb2-structure', '100-fb2-float-footnotes', '110-fb2-kobo-routing'])
        self.assertEqual(info['planned'], ['120-comics-epub'])

    def test_migration_current_patch_records_match_the_series(self):
        migration = json.loads((ROOT / 'platforms/rc1/migration.json').read_text())
        info = verify_series.validate(ROOT)
        by_id = {patch['id']: patch for patch in info['series']['patches']}
        self.assertEqual(migration['current_series'], info['manifest_name'])
        for recorded in migration['migrated']['patches']:
            current = by_id[recorded['id']]
            self.assertEqual(recorded['path'], current['path'])
            self.assertEqual(recorded['sha256'], current['sha256'])
            self.assertEqual(recorded['status'], current['status'])
            self.assertEqual(
                recorded['bytes'], (ROOT / current['path']).stat().st_size)

    def test_beta12_manifest_cannot_be_substituted(self):
        with self.assertRaisesRegex(ValueError, 'requires platforms/rc1/series.json'):
            verify_series.validate(ROOT, Path('platforms/beta12/series.json'))

    def test_lock_cannot_point_to_beta12_manifest(self):
        info = verify_series.validate(ROOT)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'upstream.lock.json').write_text(json.dumps({
                'schema': 2,
                'versions': {'rc1': dict(info['lock'],
                                         series='platforms/beta12/series.json')},
            }))
            with self.assertRaisesRegex(ValueError, 'lock points at another series'):
                verify_series.validate(root)

    def test_lock_rejects_an_unexpected_upstream_repository(self):
        info = verify_series.validate(ROOT)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'upstream.lock.json').write_text(json.dumps({
                'schema': 2,
                'versions': {'rc1': dict(info['lock'], repository='https://example.invalid/kobalt.git')},
            }))
            with self.assertRaisesRegex(ValueError, 'Unexpected rc1 upstream repository'):
                verify_series.validate(root)

    def test_lock_and_manifest_mismatch_is_rejected(self):
        info = verify_series.validate(ROOT)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'upstream.lock.json').write_text(json.dumps({
                'schema': 2,
                'versions': {'rc1': dict(info['lock'], commit='0' * 40)},
            }))
            # Keep the real series data while changing only the registry pin.
            with mock.patch.object(verify_series, 'series_api', return_value=info['api']), \
                    mock.patch.object(info['api'], 'load_series', return_value=info['series']):
                with self.assertRaisesRegex(ValueError, 'Lock and RC1 series disagree'):
                    verify_series.validate(root)

    def test_apply_success_is_not_release_acceptance(self):
        info = verify_series.validate(ROOT)
        report = verify_series.make_report(info)
        self.assertEqual(report['status'], 'prepared-prefix-verified-not-a-candidate')
        self.assertEqual(report['apply_chain'], 'passed')
        self.assertEqual(report['native_build'], 'not-run')
        self.assertEqual(report['package_validation'], 'not-run')
        self.assertEqual(report['device_validation'], 'unverified')
        self.assertEqual(report['planned_layers'], info['planned'])

    def test_verify_invokes_the_shared_ordered_apply_chain(self):
        info = verify_series.validate(ROOT)
        with mock.patch.object(verify_series, 'validate', return_value=info), \
                mock.patch.object(info['api'], 'apply_to') as apply_to:
            report = verify_series.verify(ROOT)
        apply_to.assert_called_once()
        self.assertTrue(apply_to.call_args.kwargs['ready_only'])
        self.assertEqual(report['apply_chain'], 'passed')

    def test_rc1_workflow_uses_the_current_series_verifier(self):
        workflow = (ROOT / '.github/workflows/rc1.yml').read_text()
        self.assertIn('platforms/rc1/verify_series.py', workflow)
        self.assertNotIn('run: python3 platforms/rc1/audit.py', workflow)
        self.assertIn('scripts/prepare_source.py --offline --version rc1', workflow)
        self.assertIn("python3 -m unittest discover -s scripts", workflow)

    def test_device_package_names_match_the_ci_handoff(self):
        self.assertEqual(collect_candidate.FULL_PACKAGE_NAME, 'Kobalt-ru-rc1-qt5.zip')
        self.assertEqual(
            collect_candidate.READER_OVERLAY_NAME,
            'Kobalt-ru-rc1-reader-update-qt5.zip')
        workflow = (ROOT / '.github/workflows/rc1-build.yml').read_text()
        self.assertIn(
            'package=build/rc1-device-package/' + collect_candidate.FULL_PACKAGE_NAME,
            workflow)
        self.assertIn(
            'overlay=build/rc1-device-package-reader-library/'
            + collect_candidate.READER_OVERLAY_NAME,
            workflow)

    def test_device_notes_scenario_opens_the_link_page(self):
        catalog = {'scenarios': [{'id': 'check.page-turns'}, {'id': 'check.chapters'}]}
        scenarios = device_prototype.device_scenarios(catalog)
        by_id = {scenario['id']: scenario for scenario in scenarios}
        self.assertEqual(set(by_id), set(device_prototype.DEVICE_SCENARIOS))
        notes = by_id['check.fb2.device.notes']
        self.assertEqual(notes['setup'][:4], [
            {'close': True}, {'event': 'book-close'},
            {'open': 'benchmark'}, {'settle': True}])
        self.assertIn({'visible': 'chapter1'}, notes['setup'])
        self.assertIn({'press': 'chapter1'}, notes['setup'])
        self.assertEqual(notes['steps'][0], {'hold': {'link': 'long note'}})
        self.assertEqual(notes['steps'][-1]['expect'], 'position')
        self.assertEqual(notes['steps'][-1]['not_as'], 'note')

    def test_fb2_device_checks_scenarios_target_the_fb2_book(self):
        catalog = {'scenarios': [{'id': 'check.page-turns'}, {'id': 'check.chapters'}]}
        scenarios = fb2_device_checks.device_scenarios(catalog)
        by_id = {scenario['id']: scenario for scenario in scenarios}
        self.assertEqual(set(by_id), set(fb2_device_checks.DEVICE_SCENARIOS))
        for scenario in scenarios:
            self.assertEqual(scenario['book'], 'fb2check')
            self.assertEqual(scenario['kind'], 'check')
        notes = by_id['check.fb2.notes']
        self.assertEqual(notes['setup'][:4], [
            {'close': True}, {'event': 'book-close'},
            {'open': 'fb2check'}, {'settle': True}])
        self.assertIn({'visible': 'chapter1'}, notes['setup'])
        self.assertIn({'press': 'chapter1'}, notes['setup'])
        self.assertEqual(notes['steps'][0],
                         {'hold': {'link': fb2_device_checks.NOTE_LINK_LABEL}})
        self.assertTrue(any(
            step.get('widget') == 'linkPanel' and step.get('check')
            for step in notes['steps']))
        # Production float footnotes open the preview panel; the check does
        # not assume the spike converter's navigate-to-notes behaviour.
        self.assertFalse(any(step.get('expect') == 'position' for step in notes['steps']))

    def test_fb2_device_checks_retargets_inherited_template_opens(self):
        catalog = {'scenarios': [
            {'id': 'check.page-turns', 'book': 'benchmark',
             'setup': [{'open': 'benchmark'}],
             'steps': [{'open': 'benchmark'}]},
            {'id': 'check.chapters', 'book': 'benchmark',
             'setup': [{'open': 'benchmark'}],
             'steps': [{'open': 'benchmark'}]},
        ]}
        scenarios = fb2_device_checks.device_scenarios(catalog)
        by_id = {scenario['id']: scenario for scenario in scenarios}
        for identifier in ('check.fb2.paging', 'check.fb2.toc'):
            scenario = by_id[identifier]
            self.assertEqual(scenario['book'], 'fb2check')
            self.assertEqual(scenario['setup'][0]['open'], 'fb2check')
            self.assertEqual(scenario['steps'][0]['open'], 'fb2check')
            self.assertFalse(any(
                target == 'benchmark'
                for target in fb2_device_checks._open_targets(scenario)))

    def test_fb2_device_check_fixture_is_deterministic_cp1251(self):
        fixture = fb2_device_checks.build_fixture()
        self.assertEqual(fixture, fb2_device_checks.build_fixture())
        self.assertIn(b'encoding="windows-1251"', fixture)
        self.assertIn(b'long note', fixture)
        self.assertIn(b'id="note-one"', fixture)
        self.assertIn(b'id="cover.png"', fixture)
        # Four titled chapters plus the nested section keep chapter4 in the
        # TOC; the notes section is the sixth section element.
        self.assertGreaterEqual(fixture.count(b"<section"), 6)
        text = fixture.decode("cp1251")
        self.assertIn("Проверочные сценарии FB2", text)
        self.assertIn("Примечания", text)
        self.assertIn("long note", text)

    def test_fb2_device_check_cover_is_a_valid_portrait_png(self):
        fixture = fb2_device_checks.build_fixture()
        cover = fb2_device_checks._cover_png_from_book(fixture)
        self.assertEqual(fb2_device_checks._validate_cover_png(cover),
                         fb2_device_checks.COVER_PNG_SIZE)
        damaged = bytearray(cover)
        damaged[40] ^= 1
        with self.assertRaises(ValueError):
            fb2_device_checks._validate_cover_png(bytes(damaged))

    def test_fb2_device_checks_prepare_keeps_benchmark_book(self):
        # Upstream check-evaluation rejects an eval package without the
        # installed kobalt-benchmark.kepub.epub file, so prepare must keep
        # the pristine benchmark entry packaged next to the FB2 fixture.
        with tempfile.TemporaryDirectory() as temporary:
            source = Path(temporary)
            benchmark = source / 'tests/fixtures/benchmark.epub'
            benchmark.parent.mkdir(parents=True)
            benchmark.write_bytes(b'upstream-benchmark-bytes')
            catalog_dir = source / 'tools/eval'
            catalog_dir.mkdir(parents=True)
            (catalog_dir / 'scenarios.json').write_text(json.dumps({
                'books': {'benchmark': {
                    'file': 'tests/fixtures/benchmark.epub',
                    'sha256': fb2_device_checks.digest(benchmark.read_bytes()),
                    'package': True}},
                'scenarios': [{'id': 'check.page-turns'}, {'id': 'check.chapters'}],
            }))
            result = fb2_device_checks.prepare_device_inputs(source)
            catalog = json.loads(
                (catalog_dir / 'scenarios.json').read_text())
            self.assertEqual(set(catalog['books']), {'benchmark', 'fb2check'})
            self.assertEqual(catalog['books']['benchmark']['sha256'],
                             fb2_device_checks.digest(b'upstream-benchmark-bytes'))
            fixture = (source / fb2_device_checks.BOOK).read_bytes()
            self.assertEqual(result['sha256'], fb2_device_checks.digest(fixture))
            self.assertEqual(catalog['books']['fb2check']['sha256'], result['sha256'])
            # Launch model: the Kobo host can only reopen the book opened
            # first, and the default checks run is benchmark-EPUB-gated.
            # The filter selects our scenarios and the FB2 entry is the
            # current book; ★ Kobalt Benchmark must not be the launcher.
            self.assertEqual(catalog['filter'], 'check.fb2')
            self.assertIs(catalog['checks'], False)
            self.assertIs(catalog['books']['fb2check']['current'], True)

    def test_fb2_device_checks_workflow_uses_production_series(self):
        workflow = (ROOT / '.github/workflows/rc1-fb2-device-checks.yml').read_text()
        self.assertIn('scripts/prepare_source.py --offline --version rc1', workflow)
        self.assertIn('platforms/rc1/fb2_device_checks.py prepare', workflow)
        self.assertIn('platforms/rc1/fb2_device_checks.py collect', workflow)
        self.assertIn('kobalt-fb2-provider-tests', workflow)
        # The spike converter/probe patches belong to the diagnostic
        # prototype workflow, not to the production device checks.
        self.assertNotIn('fb2-native-probe', workflow)
        self.assertNotIn('fb2-markup-prototype', workflow)
        self.assertNotIn('device_prototype.py', workflow)


if __name__ == '__main__':
    unittest.main()
