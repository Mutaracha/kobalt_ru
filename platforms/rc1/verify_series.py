#!/usr/bin/env python3
"""Verify the *current* RC1 series and its prepared apply chain.

This is deliberately separate from ``audit.py``.  ``audit.py`` is a historical
migration probe: it applies the beta12 patches independently to pristine RC1.
This script verifies ``platforms/rc1/series.json`` and the RC1 lock entry instead.

No network access is performed.  Fetch the pinned upstream object first when it
is not already in the checkout, then run from the repository root:

    python3 platforms/rc1/verify_series.py \
        --report build/rc1-series-report.json

A successful result means only that the manifest, hashes and prepared/ready
prefix apply.  It does not mean that the full series, a native build, a package
or a device run passed.
"""
import argparse
import importlib.util
import json
import re
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
PROFILE = 'rc1'
MANIFEST = Path('platforms/rc1/series.json')
PREPARE = Path('platforms/rc1/prepare_candidate.py')
REPOSITORY = 'https://github.com/nicoverbruggen/kobalt.git'


def series_api(root):
    """Load the shared series implementation from the selected repository."""
    path = root / 'platforms/patch-series/apply.py'
    spec = importlib.util.spec_from_file_location('rc1_patch_series_apply', path)
    if spec is None or spec.loader is None:
        raise ValueError('Cannot load the shared patch-series implementation')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def validate(root=ROOT, manifest=MANIFEST):
    """Return validated RC1 profile information without exporting anything.

    ``manifest`` is intentionally not a CLI option.  It exists so regression
    tests can prove that a beta12 manifest cannot be silently accepted as the
    current RC1 profile.
    """
    root = Path(root).resolve()
    manifest = Path(manifest)
    if manifest.is_absolute():
        manifest_path = manifest
        manifest_name = manifest_path.relative_to(root).as_posix()
    else:
        manifest_path = root / manifest
        manifest_name = manifest.as_posix()
    if manifest_name != MANIFEST.as_posix():
        raise ValueError('RC1 verification requires ' + MANIFEST.as_posix())

    lock = json.loads((root / 'upstream.lock.json').read_text())
    if lock.get('schema') != 2 or not isinstance(lock.get('versions'), dict):
        raise ValueError('Unexpected source registry schema')
    entry = lock['versions'].get(PROFILE)
    if not isinstance(entry, dict):
        raise ValueError('Missing rc1 source registry entry')
    if entry.get('repository') != REPOSITORY:
        raise ValueError('Unexpected rc1 upstream repository: ' + str(entry.get('repository')))
    if not re.fullmatch(r'[0-9a-f]{40}', entry.get('commit', '')):
        raise ValueError('RC1 upstream must be pinned to a full commit SHA')
    if entry.get('series') != manifest_name:
        raise ValueError('rc1 lock points at another series: ' + str(entry.get('series')))
    if entry.get('prepare') != PREPARE.as_posix():
        raise ValueError('rc1 lock points at another prepare script: ' + str(entry.get('prepare')))

    api = series_api(root)
    data = api.load_series(manifest_path, root)
    if data.get('upstream') != entry.get('commit'):
        raise ValueError('Lock and RC1 series disagree')
    prepared = [p['id'] for p in data['patches']
                if p.get('status') in ('prepared', 'ready')]
    planned = [p['id'] for p in data['patches'] if p.get('status') == 'planned']
    return {
        'root': root,
        'manifest': manifest_path,
        'manifest_name': manifest_name,
        'api': api,
        'series': data,
        'lock': entry,
        'prepared': prepared,
        'planned': planned,
    }


def make_report(info, applied=True):
    """Build a report whose status cannot be mistaken for acceptance."""
    data = info['series']
    planned = info['planned']
    if not applied:
        status = 'validation-only'
    elif planned:
        status = 'prepared-prefix-verified-not-a-candidate'
    else:
        status = 'full-series-apply-verified-build-unverified'
    return {
        'schema': 1,
        'profile': PROFILE,
        'series': info['manifest_name'],
        'upstream': data['upstream'],
        'policy': data['policy'],
        'status': status,
        'prepared_layers': info['prepared'],
        'planned_layers': planned,
        'apply_chain': 'passed' if applied else 'not-run',
        'native_build': 'not-run',
        'package_validation': 'not-run',
        'device_validation': 'unverified',
        'note': 'Apply-chain verification only; not a release or device acceptance.',
    }


def verify(root=ROOT):
    """Validate the RC1 profile and apply its prepared prefix to a temp tree."""
    info = validate(root)
    root = info['root']
    build = root / 'build'
    build.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.rc1-series-verify-', dir=build) as tmp:
        destination = Path(tmp) / 'source'
        destination.mkdir()
        # apply_to performs git apply --check immediately before each patch and
        # stops at the first planned layer.  It never modifies the worktree.
        info['api'].apply_to(root, info['manifest'], destination, ready_only=True)
    report = make_report(info)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=ROOT,
                        help='repository root (default: %(default)s)')
    parser.add_argument('--report', type=Path,
                        help='also write the JSON report to this path')
    args = parser.parse_args()
    try:
        report = verify(args.repo)
        if args.report:
            destination = args.report.resolve()
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
        print(json.dumps(report, ensure_ascii=False, indent=2))
    except (ValueError, OSError, KeyError, subprocess.CalledProcessError) as exc:
        parser.exit(2, str(exc) + '\n')


if __name__ == '__main__':
    main()
