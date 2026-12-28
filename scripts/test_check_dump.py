import contextlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest


spec = importlib.util.spec_from_file_location(
    'check_dump', Path(__file__).with_name('check-dump.py'))
check_dump = importlib.util.module_from_spec(spec)
spec.loader.exec_module(check_dump)


def captured(function, *args):
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        function(*args)
    return output.getvalue()


class CheckDumpTests(unittest.TestCase):
    def test_rc1_missing_telemetry_is_not_a_pass(self):
        output = captured(check_dump.print_rc1_container, [])
        self.assertIn('не подтверждены журналом', output)
        self.assertNotIn('для EPUB это и нужно', output)
        self.assertNotIn('PASS', output)

    def test_rc1_reports_absent_fields_but_allows_null_values(self):
        event = {'event': 'fb2-index', 'monotonic_ms': 0, 'build_ms': 12}
        rows = check_dump.rc1_container_rows([event])
        self.assertEqual(rows[0][0], 'fb2-index')
        self.assertIn('units', rows[0][2])
        self.assertNotIn('build_ms', rows[0][2])

        cache = {'event': 'fb2-cache', 'monotonic_ms': 1}
        cache.update({field: None for field in check_dump.RC1_EVENT_FIELDS['fb2-cache']})
        cache.update(unit='ch001.fb2', hit=True, bytes=128, evicted=0)
        output = captured(check_dump.print_rc1_container, [cache])
        self.assertIn('обязательные поля присутствуют', output)
        self.assertIn('наблюдения кеша: hit=1, total=1', output)
        self.assertIn('не доказывает изоляцию кешей', output)

    def test_rc1_reports_stable_unit_indices(self):
        event = {'event': 'fb2-unit', 'monotonic_ms': 0}
        event.update({field: None for field in check_dump.RC1_EVENT_FIELDS['fb2-unit']})
        event.update(index=3, kind='chapter', cache_hit=True)
        output = captured(check_dump.print_rc1_container, [event])
        self.assertIn('наблюдаемые идентификаторы units: 3', output)
        self.assertIn('стабильность ID требует сравнения нескольких запусков', output)

    def test_rc1_mode_does_not_use_beta12_legacy_events(self):
        events = [
            {'event': 'spare-skipped', 'monotonic_ms': 0, 'reason': 'test'},
            {'event': 'full-document-ready', 'monotonic_ms': 1, 'spare': True},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'events-1.json'
            self.assertEqual(check_dump.detect_mode(events, path, 'rc1'), 'неизвестен')
            self.assertEqual(
                check_dump.detect_mode(events, path, 'beta12'),
                'не hybrid (по spare-skipped)')

    def test_cli_rc1_profile_does_not_use_beta12_sections(self):
        with tempfile.TemporaryDirectory() as tmp:
            journal = Path(tmp) / 'events-1.json'
            journal.write_text(json.dumps({'event': 'session', 'monotonic_ms': 0}) + '\n')
            rc1 = captured(check_dump.main, ['--profile', 'rc1', str(journal)])
            self.assertIn('Профиль: rc1', rc1)
            self.assertIn('RC1 — контейнерная модель', rc1)
            self.assertNotIn('B5б', rc1)
            self.assertNotIn('S5 —', rc1)

            beta12 = captured(check_dump.main, [str(journal)])
            self.assertIn('Профиль: beta12', beta12)
            self.assertIn('B5б', beta12)
            self.assertIn('S5 —', beta12)


if __name__ == '__main__':
    unittest.main()
