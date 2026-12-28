#!/usr/bin/env python3
"""Audit the beta.12 fork patch series against the RC1 upstream base.

A patch-application probe, not a build. For every patch of
``platforms/beta12/series.json`` it extracts a pristine ``v1.0-RC.1`` archive
and runs ``git apply --check`` independently, classifying the result. It never
builds or modifies the working checkout; it reports which beta.12 layers carry
over to RC1 and which need re-targeting.

The measured drift (which files moved or changed) for the same run is checked
in as ``platforms/rc1/migration.json``; this script re-proves applicability on
whatever RC1 commit the config names.

This is historical migration evidence, not the current RC1 series gate. Use
``platforms/rc1/verify_series.py`` for ``platforms/rc1/series.json``.

Usage:
    python3 platforms/rc1/audit.py --output build/rc1-audit
"""
import argparse
import io
import json
import os
import re
import subprocess
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def git(repo, *args):
    return subprocess.check_output(['git', '-C', str(repo), *args])


def load_config(repo):
    config = json.loads((repo / 'platforms/rc1/migration.json').read_text())
    if config.get('schema') != 1:
        raise ValueError('Unsupported rc1 migration config')
    for key in ('rc1_upstream', 'beta12_upstream'):
        value = config.get(key, '')
        if not re.fullmatch(r'[0-9a-f]{40}', value):
            raise ValueError('Full commit SHA required: ' + key)
    return config


def load_previous_series(repo):
    manifest = repo / 'platforms/beta12/series.json'
    data = json.loads(manifest.read_text())
    if data.get('schema') != 1 or data.get('policy') != 'ordered-full-stack':
        raise ValueError('Unsupported beta.12 series schema/policy')
    if not re.fullmatch(r'[0-9a-f]{40}', data.get('upstream', '')):
        raise ValueError('beta.12 series upstream must be a full SHA')
    return data


def classify(patch_path, base_dir, env):
    """Return (status, detail) for one patch against a pristine RC1 base."""
    proc = subprocess.run(['git', 'apply', '--check', str(patch_path)],
                          cwd=base_dir, env=env, capture_output=True, text=True)
    if proc.returncode == 0:
        return 'clean', None
    detail = [line for line in proc.stderr.splitlines() if line.strip()]
    missing = sum(1 for line in detail if 'No such file or directory' in line)
    context = sum(1 for line in detail if 'patch failed:' in line)
    if missing and not context:
        status = 'missing-files'
    elif context and not missing:
        status = 'context'
    else:
        status = 'fail'
    return status, {'missing_files': missing, 'context_failures': context,
                    'detail': detail[:40]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'build' / 'rc1-audit')
    args = parser.parse_args()
    repo = ROOT
    output = args.output.resolve()
    config = load_config(repo)
    target = config['rc1_upstream']
    git(repo, 'cat-file', '-e', target + '^{commit}')
    series = load_previous_series(repo)
    output.mkdir(parents=True, exist_ok=True)
    rows = []
    with tempfile.TemporaryDirectory(prefix='kobalt-rc1-audit-') as directory:
        tmp = Path(directory)
        env = {k: v for k, v in os.environ.items()
               if k not in ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE', 'GIT_COMMON_DIR')}
        env['GIT_CEILING_DIRECTORIES'] = str(tmp)
        archive = git(repo, 'archive', target)
        for patch in series['patches']:
            if patch['status'] not in ('ready', 'prepared'):
                continue
            base = tmp / ('base-' + patch['id'])
            base.mkdir()
            with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
                for member in tar.getmembers():
                    if not (base / member.name).resolve().is_relative_to(base.resolve()):
                        raise ValueError('Unsafe archive member: ' + member.name)
                    if member.islnk() or member.isdev():
                        raise ValueError('Unsupported archive member: ' + member.name)
                tar.extractall(base)
            patch_path = (repo / patch['path']).resolve()
            if not patch_path.is_relative_to(repo.resolve()):
                raise ValueError('Patch path escapes repository: ' + patch['id'])
            status, detail = classify(patch_path, base, env)
            rows.append({'id': patch['id'], 'status': status, 'detail': detail})
            print(patch['id'] + ': ' + status, flush=True)
    counts = {}
    for row in rows:
        counts[row['status']] = counts.get(row['status'], 0) + 1
    report = {'config': {'rc1_upstream': target,
                         'beta12_upstream': config['beta12_upstream'],
                         'previous_series': 'platforms/beta12/series.json'},
              'installable': counts.get('fail', 0) == 0 and len(rows) > 0,
              'counts': counts, 'patches': rows}
    (output / 'report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    lines = ['# RC1 migration audit — patch-application probe', '',
             'Each beta.12 patch is tested independently against a pristine',
             '`v1.0-RC.1` (%s) archive.' % target, '',
             '| Patch | Status | Missing files | Context failures |', '|---|---|---:|---:|']
    for row in rows:
        d = row['detail'] or {}
        lines.append('| %s | %s | %d | %d |' % (row['id'], row['status'],
                                                d.get('missing_files', 0),
                                                d.get('context_failures', 0)))
    lines += ['', '## Failure detail', '']
    for row in rows:
        if row['status'] != 'clean':
            lines += ['### ' + row['id'], '```']
            lines += (row['detail'] or {}).get('detail', ['(no detail)'])
            lines += ['```', '']
    (output / 'summary.md').write_text('\n'.join(lines) + '\n')
    print(json.dumps(counts, indent=2))


if __name__ == '__main__':
    main()
