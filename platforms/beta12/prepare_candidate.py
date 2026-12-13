#!/usr/bin/env python3
"""Export the complete beta12 fork candidate; prepared is NOT device accepted.

Until the beta.12 patch series is populated with re-targeted beta.11 patches,
this script refuses to produce a candidate: the series is audit-only.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


def prepare(root, output):
    sys.path.insert(0, str(root / 'platforms/patch-series'))
    from apply import apply_to, load_series
    manifest = root / 'platforms/beta12/series.json'
    series = load_series(manifest, root)
    # The beta.12 series is audit-only until every beta.11 layer has been
    # re-targeted. Nothing may stay planned or empty.
    if not series['patches']:
        raise ValueError('Beta 12 series is empty (audit-only); re-target beta.11 patches first')
    if any(p['status'] not in ('prepared', 'ready') for p in series['patches']):
        raise ValueError('Complete candidate with every layer prepared/ready required')
    if output.exists():
        raise ValueError('Refusing to overwrite output')
    commit = subprocess.check_output(['git', '-C', str(root), 'rev-parse', 'HEAD'], text=True).strip()
    if os.environ.get('GITHUB_SHA', commit) != commit:
        raise ValueError('Workflow source mismatch')
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='beta12-candidate-', dir=output.parent) as directory:
        source = Path(directory) / 'source'
        source.mkdir()
        apply_to(root, manifest, source, ready_only=True)
        provenance = dict(schema=1, policy='beta12-full-candidate-hardware-unverified', commit=commit,
                          upstream=series['upstream'], fork_source=series['fork_source'],
                          manifest_sha256=hashlib.sha256(manifest.read_bytes()).hexdigest(),
                          patches=series['patches'], updater='disabled',
                          run_url=os.environ.get('GITHUB_SERVER_URL', 'https://github.com') + '/'
                          + os.environ.get('GITHUB_REPOSITORY', 'Mutaracha/kobalt_ru')
                          + '/actions/runs/' + os.environ.get('GITHUB_RUN_ID', 'local'))
        (source / 'series-provenance.json').write_text(json.dumps(provenance, indent=2) + '\n')
        (source / 'source-info.json').write_text(json.dumps(dict(commit=commit, version="v1.0-beta.12",
                    buildNumber=100000 + int(os.environ.get('GITHUB_RUN_NUMBER', '1')))) + '\n')
        source.rename(output)
    print('Exported COMPLETE beta12 candidate; hardware UNVERIFIED')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    prepare(args.repo.resolve(), args.output.resolve())
