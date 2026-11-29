import json
from pathlib import Path
import tempfile
import unittest

from audit import audit, merge


class MergeTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.tmp = Path(self.directory.name)

    def classify(self, base, ours, theirs):
        return merge(base, ours, theirs, self.tmp)

    def test_fork_only(self):
        self.assertEqual(self.classify(b'old', b'fork', b'old'), ('fork-only', None))

    def test_already_upstream(self):
        self.assertEqual(self.classify(b'old', b'new', b'new'), ('already-upstream', None))

    def test_disjoint_text_is_not_acceptance(self):
        self.assertEqual(self.classify(b'a\nb\nc\n', b'A\nb\nc\n', b'a\nb\nC\n'),
                         ('text-merge-needs-review', None))

    def test_overlapping_text_conflicts(self):
        status, text = self.classify(b'old\n', b'fork\n', b'beta11\n')
        self.assertEqual(status, 'conflict-text')
        self.assertIn(b'<<<<<<< beta10-fork', text)
        self.assertIn(b'||||||| beta10-upstream', text)
        self.assertIn(b'>>>>>>> beta11-upstream', text)
        self.assertNotIn(str(self.tmp).encode(), text)

    def test_binary_is_not_text_merged(self):
        self.assertEqual(self.classify(b'a\0', b'b\0', b'c\0'), ('conflict-binary', None))

    def test_add_and_delete(self):
        for base, ours, theirs in [(b'old', None, b'new'), (None, b'fork', b'new')]:
            self.assertEqual(self.classify(base, ours, theirs), ('conflict-add-delete', None))

    def test_output_is_never_overwritten(self):
        with self.assertRaisesRegex(ValueError, 'overwrite'):
            audit(self.tmp, {}, self.tmp)

    def test_configuration_is_pinned_and_not_installable(self):
        config = json.loads(Path(__file__).with_name('migration.json').read_text())
        self.assertEqual(config['status'], 'audit-only-not-installable')
        for key in ('beta10_fork', 'beta10_upstream', 'beta11_upstream'):
            self.assertRegex(config[key], r'^[0-9a-f]{40}$')


if __name__ == '__main__':
    unittest.main()
