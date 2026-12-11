#!/usr/bin/env python3
"""Fetch the locked upstream object and export the selected complete patched source tree."""
import argparse
import importlib.util
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]

# The source tree must stay clean: diagnostic materials live under external/,
# never at the repository root. test_source_layout enforces this invariant.


def load_lock(root, version=None):
    registry = json.loads((root / 'upstream.lock.json').read_text())
    if registry.get('schema') != 2 or not isinstance(registry.get('versions'), dict):
        raise ValueError('Unexpected source registry schema')
    selected = version or registry.get('default')
    if selected not in registry['versions']:
        raise ValueError('Unknown source version: ' + str(selected))
    for name, entry in registry['versions'].items():
        if not re.fullmatch(r'[a-z0-9][a-z0-9-]*', name):
            raise ValueError('Invalid version name')
        if entry.get('repository') != 'https://github.com/nicoverbruggen/kobalt.git':
            raise ValueError('Unexpected upstream repository')
        if not re.fullmatch('[0-9a-f]{40}', entry.get('commit', '')):
            raise ValueError('Upstream must be pinned to a full commit SHA')
        for key in ('series', 'prepare'):
            path = Path(entry[key])
            if path.is_absolute() or not (root / path).resolve().is_relative_to(root.resolve()):
                raise ValueError('Registry path escapes repository')
        series = json.loads((root / entry['series']).read_text())
        if series['upstream'] != entry['commit']:
            raise ValueError('Lock and patch series disagree: ' + name)
    return dict(registry['versions'][selected], version=selected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--version', help='Patch profile from upstream.lock.json (default: beta11)')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--offline', action='store_true', help='Require the locked object locally')
    args = parser.parse_args()
    lock = load_lock(ROOT, args.version)
    output = (args.output or ROOT / 'build' / ('source-' + lock['version'])).resolve()
    if output.exists() or output.is_symlink():
        parser.error('Output already exists; choose a new directory')
    if not args.offline:
        subprocess.run(['git', '-C', str(ROOT), 'fetch', '--no-tags', lock['repository'], lock['commit']], check=True)
    subprocess.run(['git', '-C', str(ROOT), 'cat-file', '-e', lock['commit'] + '^{commit}'], check=True)
    spec = importlib.util.spec_from_file_location('prepare_candidate', ROOT / lock['prepare'])
    import sys
    sys.path.insert(0, str((ROOT / lock['prepare']).parent))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.prepare(ROOT, output)


if __name__ == '__main__':
    main()
