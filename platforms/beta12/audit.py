#!/usr/bin/env python3
"""Audit the beta.11 fork patch series against the beta.12 upstream base.

This is a patch-application probe, not a build. For every patch listed in the
beta.11 series.json it extracts a pristine beta.12 archive and runs
``git apply --check`` independently, classifying the result. The audit never
builds or modifies a checkout; it reports which beta.11 patches carry forward
cleanly and which need re-targeting or rework.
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


def load_beta11_series(repo):
    manifest = repo / 'platforms/beta11/series.json'
    data = json.loads(manifest.read_text())
    if data.get('schema') != 1 or data.get('policy') != 'ordered-full-stack':
        raise ValueError('Unsupported beta.11 series schema/policy')
    if not re.fullmatch(r'[0-9a-f]{40}', data.get('upstream', '')):
        raise ValueError('beta.11 series upstream must be a full SHA')
    return data


def classify(patch_path, base_dir, env):
    """Return (status, detail) for one patch against a pristine beta.12 base."""
    proc = subprocess.run(['git', 'apply', '--check', str(patch_path)],
                          cwd=base_dir, env=env, capture_output=True, text=True)
    if proc.returncode == 0:
        return 'clean', None
    stderr = proc.stderr
    missing = len(re.findall(r'No such file or directory', stderr))
    context = len(re.findall(r'patch does not apply|patch failed', stderr))
    return 'fail', {'missing_files': missing, 'context_failures': context,
                    'detail': stderr.strip().splitlines()[:6]}


def audit(repo, config, output):
    if output.exists():
        raise ValueError('Refusing to overwrite output: ' + str(output))
    for key in ('beta11_fork', 'beta11_upstream', 'beta12_upstream'):
        value = config[key]
        if len(value) != 40 or any(c not in '0123456789abcdef' for c in value):
            raise ValueError('Full commit SHA required: ' + key)
    target = config['beta12_upstream']
    git(repo, 'cat-file', '-e', target + '^{commit}')
    series = load_beta11_series(repo)
    output.mkdir(parents=True)
    rows = []
    with tempfile.TemporaryDirectory(prefix='kobalt-beta12-audit-') as directory:
        tmp = Path(directory)
        env = {k: v for k, v in os.environ.items()
               if k not in ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE', 'GIT_COMMON_DIR')}
        env['GIT_CEILING_DIRECTORIES'] = str(tmp)
        for patch in series['patches']:
            if patch['status'] not in ('ready', 'prepared'):
                continue
            base = tmp / ('base-' + patch['id'])
            base.mkdir()
            archive = git(repo, 'archive', target)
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
    report = {'config': config, 'installable': counts.get('fail', 0) == 0 and len(rows) > 0,
              'counts': counts, 'patches': rows}
    (output / 'report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    lines = ['# Beta 12 migration audit — patch-application probe', '',
             'Each beta.11 patch is tested independently against a pristine beta.12 archive.', '',
             '| Patch | Status | Missing files | Context failures |', '|---|---|---:|---:|']
    for row in rows:
        if row['status'] == 'clean':
            lines.append(f"| {row['id']} | clean | 0 | 0 |")
        else:
            d = row['detail'] or {}
            lines.append(f"| {row['id']} | fail | {d.get('missing_files', 0)} | {d.get('context_failures', 0)} |")
    lines += ['', '## Failure detail', '']
    for row in rows:
        if row['status'] != 'clean':
            lines.append(f"### {row['id']}")
            lines.append('```')
            lines += (row['detail'] or {}).get('detail', ['(no detail)'])
            lines.append('```')
            lines.append('')
    (output / 'summary.md').write_text('\n'.join(lines) + '\n')
    print(json.dumps(counts, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=ROOT)
    parser.add_argument('--config', type=Path, default=Path(__file__).with_name('migration.json'))
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    audit(args.repo.resolve(), json.loads(args.config.read_text()), args.output.resolve())


if __name__ == '__main__':
    main()
