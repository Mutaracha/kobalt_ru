#!/usr/bin/env python3
"""Bounded host probe of this split-ZIP FB2 and the exported source's limits.

Not a native Qt/CREngine run, not an RSS/OOM test. Refuses unfamiliar source
predicates instead of silently applying an obsolete model to a new implementation.
No extraction, network, DTD/entity expansion, image decode or book rewriting.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import tempfile
import xml.parsers.expat as expat
import zipfile


def probe(source, parts):
    def read(name):
        return (source / name).read_text()

    header = read('src/publication/publication.h')
    cache_header = read('src/publication/resource_cache.h')
    inspector = read('src/publication/publication_fb2.cpp')
    publication = read('src/publication/publication.cpp')
    cache = read('src/publication/resource_cache.cpp')
    adapter = read('src/engine/blaze/adapter/reader_source.cpp')
    # Deliberately exact checks: this is evidence about the current path, not
    # a C++ interpreter or a proposed definition of the future supported size.
    required = [
        (inspector, 'length >= 32 && length <= qint64(maxBytes)'),
        (publication, 'if (source.size() > maxBytes)'),
        (publication, 'const auto singleFile = inspectFb2(source, length, error, result);'),
        (cache, 'limit = qBound(qint64(0), limit, budgetBytes);'),
        (cache, 'count > limit - pending.size'),
        (adapter, 'rawFont && sizes.contains(key) ? sizes.value(key) : resources->size(key)'),
    ]
    if not all(marker in text for text, marker in required):
        raise ValueError('Source path changed; review it before reusing this limit model')
    def mib_constant(text, name):
        match = re.search(r'\b' + name + r'\s*=\s*(\d+)\s*\*\s*1024\s*\*\s*1024\s*;', text)
        if not match:
            raise ValueError('Unfamiliar constant: ' + name)
        return int(match[1]) * 1024 * 1024
    maximum = mib_constant(header, 'maxBytes')
    budget = mib_constant(cache_header, 'budgetBytes')
    files = sorted(parts.glob('*.zip.*'))
    if not files or [f.suffix for f in files] != [f'.{i:03}' for i in range(1, len(files) + 1)]:
        raise ValueError('Expected consecutive .zip.001 ... parts')
    if len({f.name.rsplit('.', 1)[0] for f in files}) != 1:
        raise ValueError('Expected parts of exactly one ZIP')
    checksums = []
    with tempfile.TemporaryFile() as joined:
        for file in files:
            digest = hashlib.sha256()
            with file.open('rb') as stream:
                while block := stream.read(1024 * 1024):
                    digest.update(block)
                    joined.write(block)
            checksums.append(dict(name=file.name, bytes=file.stat().st_size,
                                  sha256=digest.hexdigest()))
        joined_size = joined.tell()
        joined.seek(0)
        with zipfile.ZipFile(joined) as archive:
            members = archive.infolist()
            if len(members) != 1 or members[0].is_dir():
                raise ValueError('Expected one FB2 member')
            member = members[0]
            parser = expat.ParserCreate(namespace_separator='|')
            root = []
            def element(name, attributes):
                if not root:
                    root.append(name.split('|')[-1])
            def reject(*args):
                raise ValueError('DTD/entity declarations are not admitted by this host probe')
            parser.StartElementHandler = element
            parser.StartDoctypeDeclHandler = reject
            parser.EntityDeclHandler = reject
            parser.ExternalEntityRefHandler = reject
            digest = hashlib.sha256()
            length = 0
            with archive.open(member) as stream:
                while block := stream.read(64 * 1024):
                    length += len(block)
                    digest.update(block)
                    parser.Parse(block, False)
            parser.Parse(b'', True)
            if root != ['FictionBook'] or length != member.file_size:
                raise ValueError('Not the expected well-formed FB2')
    return dict(
        schema=1, mode='source-path-analysis-not-native-execution',
        joined_zip_bytes=joined_size, xml_bytes=length, xml_sha256=digest.hexdigest(),
        xml_well_formed=True, zip_crc_read_to_eof=True,
        source_limits=dict(raw_fb2_recognition_max_bytes=maximum,
                           resource_cache_budget_bytes=budget),
        findings=dict(raw_fb2_skips_recognition_due_to_size=length > maximum,
                      memory_inspection_rejects_due_to_size=length > maximum,
                      whole_resource_cannot_fit_cache=length > budget),
        parts=checksums)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True, help='Complete patched beta11 export')
    parser.add_argument('--parts', type=Path, required=True, help='Directory of original ZIP parts')
    args = parser.parse_args()
    print(json.dumps(probe(args.source, args.parts), ensure_ascii=False, indent=2))
