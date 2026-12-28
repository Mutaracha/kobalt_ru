#!/usr/bin/env python3
"""Export the RC1 tree from the pinned upstream commit (base profile).

The RC1 profile is registered as a *base*: ``platforms/rc1/series.json`` pins
``v1.0-RC.1`` and lists all seven layers as ``planned``, because none of the
beta.12 patches applies to the RC1 tree yet. This script extracts the pristine
RC1 source and applies only the layers that are ``ready``/``prepared`` (none,
today), then writes a provenance file that says exactly that. It never claims a
candidate.

Re-targeting order: ``doc/reports/rc1-migration-plan.md`` — 010 first, then
020..070, each regenerated against "RC1 + preceding layers".
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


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
        shutil.copytree(source, output)
    print('Exported RC1 source tree (%d layers applied); hardware UNVERIFIED' % len(ready))
