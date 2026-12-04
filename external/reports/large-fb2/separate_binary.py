#!/usr/bin/env python3
"""Host-only UTF-8 FB2 resource-separation experiment; NOT a reader importer.

Keeps all original element/attribute bytes, removing only binary interiors from
an experimental XML copy. Index offsets refer to the unchanged original file.
No pagination, href rewriting, image transcoding or generated EPUB is involved.
DTD/entities are refused. The index is evidence, not a production cache format.
"""
import argparse
import base64
import hashlib
import json
from pathlib import Path
import os
import xml.parsers.expat as expat

BLOCK = 64 * 1024
NS = 'http://www.gribuser.ru/xml/fictionbook/2.0'
BINARY = NS + '|binary'


def reject(*args):
    raise ValueError('DTD/entity declarations are not supported by this experiment')


def parser():
    p = expat.ParserCreate(namespace_separator='|')
    p.StartDoctypeDeclHandler = reject
    p.EntityDeclHandler = reject
    p.ExternalEntityRefHandler = reject
    return p


def signature(stream):
    s = os.fstat(stream.fileno())
    return s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns


def fingerprint(stream):
    stream.seek(0)
    h = hashlib.sha256()
    while block := stream.read(BLOCK):
        h.update(block)
    return h.hexdigest()


def tag_end(stream, start):
    stream.seek(start)
    data = stream.read(BLOCK)
    quote = None
    for i, byte in enumerate(data):
        if quote:
            if byte == quote:
                quote = None
        elif byte in (34, 39):
            quote = byte
        elif byte == 62:
            return start + i + 1, data[:i].rstrip().endswith(b'/')
    raise ValueError('Opening tag exceeds the bounded probe window')


def scan(stream):
    """Return resource byte ranges without accumulating any binary text."""
    stream.flush()
    before = signature(stream)
    # This experiment deliberately supports the original's UTF-8 only. It does
    # not silently rewrite byte offsets in UTF-16 or legacy-encoding inputs.
    stream.seek(0)
    head = stream.read(256)
    if b'\x00' in head:
        raise ValueError('UTF-8 experiment: UTF-16 is not supported')
    p = parser()
    depth = 0
    current = None
    entries = []
    ids = set()
    source_hash = hashlib.sha256()
    # tag_end seeks the descriptor. Restore the parse cursor after every feed.
    def xml_decl(version, encoding, standalone):
        if encoding and encoding.lower().replace('_', '-') not in ('utf-8', 'utf8'):
            raise ValueError('UTF-8 experiment: unsupported encoding')
    p.XmlDeclHandler = xml_decl

    def start(name, attributes):
        nonlocal depth, current
        depth += 1
        if depth == 1 and name != NS + '|FictionBook':
            raise ValueError('Expected a namespaced FictionBook root')
        if current is not None:
            raise ValueError('Nested element inside binary')
        if name != BINARY:
            return
        if depth != 2:
            raise ValueError('Expected binary as a direct FictionBook child')
        key = attributes.get('id', '')
        if not key or key in ids:
            raise ValueError('Missing or duplicate binary ID')
        ids.add(key)
        end, empty = tag_end(stream, p.CurrentByteIndex)
        current = dict(id=key, content_type=attributes.get('content-type', ''),
                       element_start=p.CurrentByteIndex, payload_start=end,
                       self_closing=empty)

    def end(name):
        nonlocal depth, current
        if name == BINARY:
            current['payload_end'] = (current['payload_start'] if current['self_closing']
                                      else p.CurrentByteIndex)
            entries.append(current)
            current = None
        depth -= 1

    p.StartElementHandler = start
    p.EndElementHandler = end
    position = 0
    while True:
        stream.seek(position)
        block = stream.read(BLOCK)
        if not block:
            break
        position += len(block)
        source_hash.update(block)
        p.Parse(block, False)
    p.Parse(b'', True)
    if before != signature(stream):
        raise ValueError('Source changed during indexing')
    return dict(schema=1, experimental=True, encoding='utf-8', source_bytes=position,
                source_sha256=source_hash.hexdigest(), entries=entries)


def copy_range(stream, out, start, end):
    stream.seek(start)
    remaining = end - start
    while remaining:
        block = stream.read(min(BLOCK, remaining))
        if not block:
            raise ValueError('Source truncated')
        out.write(block)
        remaining -= len(block)


def project(stream, index, out):
    """Original bytes minus binary interiors, including CDATA/comments there."""
    at = 0
    for entry in index['entries']:
        copy_range(stream, out, at, entry['payload_start'])
        at = entry['payload_end']
    copy_range(stream, out, at, index['source_bytes'])


def decode_entry(stream, entry, sink):
    """Decode one resource on demand with bounded base64 carry, not a DOM."""
    stream.seek(entry['payload_start'])
    remaining = entry['payload_end'] - entry['payload_start']
    # No namespace processing here: prefixes were validated in the whole XML,
    # but their declarations can be inherited outside this isolated payload.
    p = expat.ParserCreate()
    p.StartDoctypeDeclHandler = reject
    p.EntityDeclHandler = reject
    p.ExternalEntityRefHandler = reject
    carry = b''
    count = 0
    digest = hashlib.sha256()

    def text(value):
        nonlocal carry, count
        data = value.encode('ascii').translate(None, b' \t\r\n')
        carry += data
        # Keep the final quartet until EOF to validate padding/truncation.
        n = max(0, ((len(carry) - 1) // 4) * 4)
        if not n:
            return
        chunk, carry = carry[:n], carry[n:]
        if b'=' in chunk:
            raise ValueError('Premature base64 padding')
        decoded = base64.b64decode(chunk, validate=True)
        digest.update(decoded)
        count += len(decoded)
        sink(decoded)

    p.CharacterDataHandler = text
    p.Parse(b'<payload>', False)
    while remaining:
        block = stream.read(min(BLOCK, remaining))
        if not block:
            raise ValueError('Source truncated during resource read')
        remaining -= len(block)
        p.Parse(block, False)
    p.Parse(b'</payload>', True)
    if carry:
        decoded = base64.b64decode(carry, validate=True)
        digest.update(decoded)
        count += len(decoded)
        sink(decoded)
    return dict(bytes=count, sha256=digest.hexdigest())


def semantics(stream):
    """Chunk-independent digest of all XML events except binary characters.

    Binary element shells/IDs and every image href remain part of the digest.
    Comments and lexical quoting are covered separately by byte-range copying.
    """
    p = parser()
    binary = False
    in_text = False
    h = hashlib.sha256()
    images = []
    counts = {}
    def close_text():
        nonlocal in_text
        if in_text:
            h.update(b'\x00')
            in_text = False
    def start(name, attributes):
        nonlocal binary
        close_text()
        counts[name.split('|')[-1]] = counts.get(name.split('|')[-1], 0) + 1
        h.update(b'S' + json.dumps([name, sorted(attributes.items())], ensure_ascii=False).encode())
        binary = name == BINARY
        if name == NS + '|image':
            images.append(attributes.get('http://www.w3.org/1999/xlink|href', ''))
    def end(name):
        nonlocal binary
        close_text()
        h.update(b'E' + name.encode() + b'\x00')
        if name == BINARY:
            binary = False
    def text(value):
        nonlocal in_text
        if binary or not value:
            return
        if not in_text:
            h.update(b'T')
            in_text = True
        h.update(value.encode())
    p.StartElementHandler, p.EndElementHandler, p.CharacterDataHandler = start, end, text
    stream.seek(0)
    while block := stream.read(BLOCK):
        p.Parse(block, False)
    p.Parse(b'', True)
    return dict(semantic_sha256=h.hexdigest(), counts=counts, image_hrefs=images)


def reference_resources(stream):
    """Independent, per-resource materializing baseline for this experiment.

    Limited to 16MiB of encoded text per resource; not a proposed reader path.
    """
    p = parser()
    current = None
    chunks = []
    length = 0
    result = {}
    def start(name, attributes):
        nonlocal current, length
        if name == BINARY:
            current = attributes['id']
            chunks.clear()
            length = 0
    def text(value):
        nonlocal length
        if current is not None:
            length += len(value)
            if length > 16 * 1024 * 1024:
                raise ValueError('Reference-only per-resource limit exceeded')
            chunks.append(value)
    def end(name):
        nonlocal current
        if name == BINARY:
            raw = ''.join(chunks).encode('ascii').translate(None, b' \t\r\n')
            decoded = base64.b64decode(raw, validate=True)
            result[current] = dict(bytes=len(decoded), sha256=hashlib.sha256(decoded).hexdigest())
            chunks.clear()
            current = None
    p.StartElementHandler, p.EndElementHandler, p.CharacterDataHandler = start, end, text
    stream.seek(0)
    while block := stream.read(BLOCK):
        p.Parse(block, False)
    p.Parse(b'', True)
    return result


def experiment(book, work, verify_all=False):
    work.mkdir(parents=True, exist_ok=False)
    with book.open('rb') as stream:
        before = signature(stream)
        index = scan(stream)
        slim = work / 'structure.fb2'
        with slim.open('xb') as out:
            project(stream, index, out)
        original = semantics(stream)
        with slim.open('rb') as reduced:
            filtered = semantics(reduced)
        if original != filtered:
            raise ValueError('Projection changed structure/text/IDs/image hrefs')
        keys = {e['id'] for e in index['entries']}
        missing = sorted({ref for ref in original['image_hrefs']
                          if ref.startswith('#') and ref[1:] not in keys})
        if missing:
            raise ValueError('Missing binary targets: ' + repr(missing))
        # Verification-only pass; production would NOT decode every resource
        # before opening. No decoded bytes are retained in the index.
        entries = index['entries']
        selected = entries if verify_all else [entries[i] for i in sorted(
            {0, len(entries) // 2, len(entries) - 1})] if entries else []
        decoded = {}
        for entry in selected:
            decoded[entry['id']] = decode_entry(stream, entry, lambda data: None)
        reference = reference_resources(stream)
        if any(value != reference[key] for key, value in decoded.items()):
            raise ValueError('Lazy resource bytes differ from independent reference')
        if before != signature(stream) or fingerprint(stream) != index['source_sha256']:
            raise ValueError('Source changed during experiment')
        result = dict(mode='host-prototype-not-kobalt-open', source_bytes=index['source_bytes'],
                      structure_bytes=slim.stat().st_size, resource_count=len(entries),
                      structure_semantics_equal=True, image_references_preserved=True,
                      source_sha256=index['source_sha256'], counts=original['counts'],
                      verified_resources=len(decoded), resource_bytes_equal_to_reference=True,
                      decoded_resources=decoded)
        (work / 'index.json').write_text(json.dumps(index, ensure_ascii=False, indent=2))
        (work / 'result.json').write_text(json.dumps(result, ensure_ascii=False, indent=2))
        return result


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--book', type=Path, required=True)
    cli.add_argument('--work', type=Path, required=True, help='New scratch directory, not Git')
    cli.add_argument('--verify-all', action='store_true', help='Verification only: decode every resource')
    args = cli.parse_args()
    print(json.dumps(experiment(args.book, args.work, args.verify_all), ensure_ascii=False, indent=2))
