#!/usr/bin/env python3
"""Export the RC1 tree from the pinned upstream commit (base profile).

``platforms/rc1/series.json`` pins ``v1.0-RC.1`` and lists the fork layers in
apply order. This script extracts the pristine RC1 source, applies the layers
that are ``ready``/``prepared`` (an ordered prefix) and writes provenance. It
never claims a candidate.

The export is not a Git checkout, so ``cmake/release-version.cmake`` would stop
with "Kobalt versioning requires a Git checkout or source-info.json". The export
therefore writes ``source-info.json`` itself (version from the series, commit of
this repository, build number from ``GITHUB_RUN_NUMBER`` when CI provides it).

Re-targeting order: ``doc/reports/rc1-migration-plan.md`` — 010 first, then
020..070, each regenerated against "RC1 + preceding layers".

The command-line entry point is offline and requires the pinned object to be
local.  The lock-driven ``scripts/prepare_source.py --version rc1`` wrapper is
the canonical export path.
"""
import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]


def source_info(root, series):
    import os
    return {
        'commit': subprocess.check_output(
            ['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip(),
        'version': series.get('version', 'v1.0-RC.1'),
        'buildNumber': int(os.environ.get('GITHUB_RUN_NUMBER') or 1),
    }


def prepare(root, output):
    sys.path.insert(0, str(root / 'platforms/patch-series'))
    from apply import apply_to, load_series

    manifest = root / 'platforms/rc1/series.json'
    series = load_series(manifest, root)
    if output.exists() or output.is_symlink():
        raise ValueError('Refusing to overwrite output')
    commit = subprocess.check_output(
        ['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip()
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='rc1-source-', dir=output.parent) as directory:
        source = Path(directory) / 'tree'
        source.mkdir()
        apply_to(root, manifest, source, ready_only=True)
        ready = [p['id'] for p in series['patches']
                 if p.get('status') in ('prepared', 'ready')]
        provenance = dict(
            schema=1,
            policy='rc1-partial-series' if ready else 'rc1-base-only-hardware-unverified',
            commit=commit,
            upstream=series['upstream'],
            fork_source=series['fork_source'],
            layers=ready,
            planned=[p['id'] for p in series['patches'] if p.get('status') == 'planned'],
            note='Pristine RC1 base only; the fork series has not been re-targeted yet.'
                 if not ready else 'Partial RC1 series; not a candidate.',
            updater='disabled')
        (source / 'series-provenance.json').write_text(json.dumps(provenance, indent=2) + '\n')
        (source / 'source-info.json').write_text(json.dumps(source_info(root, series)) + '\n')
        shutil.copytree(source, output)
    print('Exported RC1 source tree (%d layers applied); hardware UNVERIFIED' % len(ready))


def main():
    """Offline CLI for the RC1 exporter; the lock-driven wrapper is preferred."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=ROOT,
                        help='repository root (default: %(default)s)')
    parser.add_argument('--output', type=Path, required=True,
                        help='new export directory; existing paths are refused')
    args = parser.parse_args()
    try:
        prepare(args.repo.resolve(), args.output.resolve())
    except (ValueError, OSError, KeyError, subprocess.CalledProcessError) as exc:
        parser.exit(2, str(exc) + '\n')


if __name__ == '__main__':
    main()
