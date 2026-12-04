"""Tests for the host experiment; not native reader/layout acceptance."""
import base64
import hashlib
import importlib.util
import io
from pathlib import Path
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('separate_binary', Path(__file__).with_name('separate_binary.py'))
split = importlib.util.module_from_spec(spec)
spec.loader.exec_module(split)


def book(payload=b'YWJj', attributes=b'id="pic" content-type="image/png"', close=False):
    element = b'<binary ' + attributes + (b'/>' if close else b'>' + payload + b'</binary>')
    return (b'<?xml version="1.0" encoding="utf-8"?>\n'
            b'<FictionBook xmlns="' + split.NS.encode() + b'" xmlns:l="http://www.w3.org/1999/xlink">'
            b'<description><title-info><coverpage><image l:href="#pic"/>'
            b'</coverpage></title-info></description><body><section id="chapter"><p>Before '
            b'<emphasis>marked</emphasis> after.</p><image l:href="#pic"/></section></body>'
            + element + b'\n</FictionBook>')


class SeparationTests(unittest.TestCase):
    def run_book(self, data):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / 'original.fb2'
            source.write_bytes(data)
            result = split.experiment(source, root / 'scratch', True)
            self.assertEqual(source.read_bytes(), data)
            return result, (root / 'scratch/structure.fb2').read_bytes()

    def test_byte_preserving_projection_and_resource(self):
        data = book()
        result, reduced = self.run_book(data)
        self.assertEqual(reduced, data.replace(b'>YWJj</binary>', b'></binary>'))
        self.assertTrue(result['structure_semantics_equal'])
        self.assertTrue(result['resource_bytes_equal_to_reference'])
        self.assertEqual(result['decoded_resources']['pic'],
                         dict(bytes=3, sha256=hashlib.sha256(b'abc').hexdigest()))
        self.assertIn(b'<emphasis>marked</emphasis> after.', reduced)
        self.assertEqual(reduced.count(b'l:href="#pic"'), 2)

    def test_cdata_comments_whitespace_and_entities_in_base64(self):
        result, _ = self.run_book(book(b' \n<![CDATA[Y]]><!--ignored-->&#87; Jj\t'))
        self.assertEqual(result['decoded_resources']['pic']['sha256'], hashlib.sha256(b'abc').hexdigest())

    def test_quoted_tag_terminator(self):
        _, reduced = self.run_book(book(attributes=b'id="pic" data-note="a>b"'))
        self.assertIn(b'<binary id="pic" data-note="a>b"></binary>', reduced)

    def test_block_boundaries_and_repeated_random_resource_reads(self):
        data = bytes(range(256)) * 400
        encoded = base64.b64encode(data)
        with tempfile.TemporaryFile() as stream:
            stream.write(book(encoded))
            index = split.scan(stream)
            entry = index['entries'][0]
            for _ in range(3):
                sink = io.BytesIO()
                result = split.decode_entry(stream, entry, sink.write)
                self.assertEqual(sink.getvalue(), data)
                self.assertEqual(result['bytes'], len(data))

    def test_self_closing_binary(self):
        result, reduced = self.run_book(book(close=True))
        self.assertEqual(result['decoded_resources']['pic']['bytes'], 0)
        self.assertEqual(reduced, book(close=True))

    def test_bad_base64(self):
        for payload in (b'YW!j', b'YWJ', b'YQ==YQ==', b'YQ== extra'):
            with self.subTest(payload=payload), self.assertRaises((ValueError, base64.binascii.Error)):
                self.run_book(book(payload))

    def test_duplicate_id(self):
        data = book().replace(b'</FictionBook>', b'<binary id="pic">YWJj</binary></FictionBook>')
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            self.run_book(data)

    def test_nested_element_in_binary(self):
        with self.assertRaisesRegex(ValueError, 'Nested'):
            self.run_book(book(b'<p>YWJj</p>'))

    def test_dtd_rejected(self):
        data = book().replace(b'<FictionBook ', b'<!DOCTYPE FictionBook><FictionBook ', 1)
        with self.assertRaisesRegex(ValueError, 'DTD/entity'):
            self.run_book(data)

    def test_unsupported_encoding_rejected(self):
        with self.assertRaisesRegex(ValueError, 'unsupported encoding'):
            self.run_book(book().replace(b'utf-8', b'iso-8859-1'))

    def test_missing_target(self):
        with self.assertRaisesRegex(ValueError, 'Missing binary targets'):
            self.run_book(book(attributes=b'id="different"'))

    def test_oversized_tag_rejected(self):
        with self.assertRaisesRegex(ValueError, 'bounded probe'):
            self.run_book(book(attributes=b'id="pic" extra="' + b'x' * split.BLOCK + b'"'))

    def test_source_truncated_after_index(self):
        with tempfile.TemporaryFile() as stream:
            stream.write(book())
            index = split.scan(stream)
            stream.truncate(index['entries'][0]['payload_start'] + 1)
            with self.assertRaisesRegex(ValueError, 'truncated'):
                split.decode_entry(stream, index['entries'][0], lambda data: None)


if __name__ == '__main__':
    unittest.main()
