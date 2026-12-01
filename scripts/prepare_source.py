#!/usr/bin/env python3
"""Fetch the locked upstream object and export the complete patched beta11 tree."""
import argparse
import importlib.util
import json
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def load_lock(root):
    lock = json.loads((root / 'upstream.lock.json').read_text())
    if lock.get('schema') != 1 or lock.get('repository') != 'https://github.com/nicoverbruggen/kobalt.git':
        raise ValueError('Unexpected upstream repository/schema')
    if not re.fullmatch('[0-9a-f]{40}', lock.get('commit', '')):
        raise ValueError('Upstream must be pinned to a full commit SHA')
    if lock.get('series') != 'platforms/beta11/series.json':
        raise ValueError('Unexpected active series')
    series = json.loads((root / lock['series']).read_text())
    if series['upstream'] != lock['commit']:
        raise ValueError('Lock and patch series disagree')
    return lock


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'build/source')
    parser.add_argument('--offline', action='store_true', help='Require the locked object locally')
    args = parser.parse_args()
    lock = load_lock(ROOT)
    output = args.output.resolve()
    if output.exists() or args.output.is_symlink():
        parser.error('Output already exists; choose a new directory')
    if not args.offline:
        subprocess.run(['git', '-C', str(ROOT), 'fetch', '--no-tags', lock['repository'], lock['commit']], check=True)
    subprocess.run(['git', '-C', str(ROOT), 'cat-file', '-e', lock['commit'] + '^{commit}'], check=True)
    spec = importlib.util.spec_from_file_location('prepare_candidate', ROOT / 'platforms/beta11/prepare_candidate.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.prepare(ROOT, output)


if __name__ == '__main__':
    main()
