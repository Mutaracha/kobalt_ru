#!/usr/bin/env python3
"""Audit a pinned beta10 fork against beta11; never build or modify a checkout."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import tarfile
import tempfile


def git(repo, *args):
    return subprocess.check_output(['git', '-C', str(repo), *args])


def entries(repo, revision):
    result = {}
    for line in git(repo, 'ls-tree', '-rz', revision).split(b'\0'):
        if line:
            meta, name = line.split(b'\t', 1)
            mode, kind, oid = meta.decode().split()
            if kind != 'blob':
                raise ValueError('Unsupported tree entry: ' + name.decode())
            result[name.decode()] = (mode, oid)
    return result


def merge(base, ours, theirs, scratch):
    """Return status and optional conflict text. Do not guess binary/delete merges."""
    if ours == theirs:
        return 'already-upstream', None
    if theirs == base:
        return 'fork-only', None
    if ours == base:
        return 'upstream-only', None
    if any(x is None for x in (base, ours, theirs)):
        return 'conflict-add-delete', None
    if any(b'\0' in data for data in (base, ours, theirs)):
        return 'conflict-binary', None
    paths = []
    for name, data in [('fork', ours), ('base', base), ('beta11', theirs)]:
        path = scratch / name
        path.write_bytes(data)
        paths.append(str(path))
    proc = subprocess.run(['git', 'merge-file', '-p', '--diff3', '-L', 'beta10-fork',
                           '-L', 'beta10-upstream', '-L', 'beta11-upstream', *paths], capture_output=True)
    if proc.returncode < 0 or proc.returncode > 127:
        raise RuntimeError(proc.stderr.decode(errors='replace'))
    return ('text-merge-needs-review', None) if proc.returncode == 0 else ('conflict-text', proc.stdout)


def audit(repo, config, output):
    if output.exists():
        raise ValueError('Refusing to overwrite output: ' + str(output))
    for key in ('beta10_fork', 'beta10_upstream', 'beta11_upstream'):
        value = config[key]
        if len(value) != 40 or any(c not in '0123456789abcdef' for c in value):
            raise ValueError('Full commit SHA required: ' + key)
        git(repo, 'cat-file', '-e', value + '^{commit}')
    source, base, target = (config[k] for k in ('beta10_fork', 'beta10_upstream', 'beta11_upstream'))
    manifest = json.loads(git(repo, 'show', source + ':' + config['series']))
    if manifest['upstream'] != base or any(p['status'] != 'ready' for p in manifest['patches']):
        raise ValueError('Expected complete ready beta10 series at pinned source')
    base_tree, target_tree = entries(repo, base), entries(repo, target)
    output.mkdir(parents=True)
    rows = []
    with tempfile.TemporaryDirectory(prefix='kobalt-beta11-audit-') as directory:
        tmp = Path(directory)
        fork = tmp / 'fork-tree'
        fork.mkdir()
        with tarfile.open(fileobj=io.BytesIO(git(repo, 'archive', base))) as archive:
            for member in archive.getmembers():
                if not (fork / member.name).resolve().is_relative_to(fork.resolve()):
                    raise ValueError('Unsafe archive member: ' + member.name)
                if member.issym() and not (fork / member.name).parent.joinpath(member.linkname).resolve().is_relative_to(fork.resolve()):
                    raise ValueError('Unsafe archive symlink: ' + member.name)
                if member.islnk() or member.isdev():
                    raise ValueError('Unsupported archive member: ' + member.name)
            archive.extractall(fork)
        env = {k: v for k, v in os.environ.items()
               if k not in ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE', 'GIT_COMMON_DIR')}
        env['GIT_CEILING_DIRECTORIES'] = str(tmp)
        for i, patch in enumerate(manifest['patches']):
            data = git(repo, 'show', source + ':' + patch['path'])
            if hashlib.sha256(data).hexdigest() != patch['sha256']:
                raise ValueError('Patch checksum mismatch: ' + patch['id'])
            path = tmp / (str(i) + '.patch')
            path.write_bytes(data)
            subprocess.run(['git', 'apply', '--whitespace=nowarn', str(path)],
                           cwd=fork, env=env, check=True)
        paths = set(base_tree) | {str(p.relative_to(fork)) for p in fork.rglob('*') if p.is_file() or p.is_symlink()}
        for name in sorted(paths):
            path = fork / name
            exists = path.exists() or path.is_symlink()
            ours = os.readlink(path).encode() if path.is_symlink() else path.read_bytes() if exists else None
            old = base_tree.get(name)
            old_data = git(repo, 'cat-file', 'blob', old[1]) if old else None
            mode = '120000' if path.is_symlink() else ('100755' if path.stat().st_mode & 0o111 else '100644') if exists else None
            if ours == old_data and mode == (old[0] if old else None):
                continue
            new = target_tree.get(name)
            new_data = git(repo, 'cat-file', 'blob', new[1]) if new else None
            status, conflict = merge(old_data, ours, new_data, tmp)
            if mode != (old[0] if old else None) and new and old and new[0] != old[0] and new[0] != mode:
                status = 'conflict-mode'
            if path.is_symlink() and status == 'text-merge-needs-review':
                status = 'conflict-symlink'
            rows.append({'path': name, 'status': status})
            if conflict is not None:
                dest = output / 'conflicts' / (name + '.diff3')
                dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(conflict)
    counts = {}
    for row in rows:
        counts[row['status']] = counts.get(row['status'], 0) + 1
    report = {'config': config, 'installable': False, 'counts': counts, 'files': rows}
    (output / 'report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    lines = ['# Beta11 migration audit — NOT an installable build', '',
             'Text merges are candidates, not semantic acceptance or compilation evidence.', '',
             '| Classification | Files |', '|---|---:|']
    lines += [f'| {key} | {value} |' for key, value in sorted(counts.items())]
    lines += ['', '## Manual conflicts', ''] + [f"- `{r['path']}`: {r['status']}" for r in rows if r['status'].startswith('conflict')]
    (output / 'summary.md').write_text('\n'.join(lines) + '\n')
    print(json.dumps(counts, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument('--config', type=Path, default=Path(__file__).with_name('migration.json'))
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    audit(args.repo.resolve(), json.loads(args.config.read_text()), args.output.resolve())


if __name__ == '__main__':
    main()
