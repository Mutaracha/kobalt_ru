#!/usr/bin/env python3
"""Export beta11 plus the updater safety patch ONLY, not the complete fork."""
import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import tarfile
import tempfile


def prepare(repo, output):
    config = json.loads((repo / 'platforms/beta11/safety.json').read_text())
    pin = config['upstream']
    if len(pin) != 40 or any(c not in '0123456789abcdef' for c in pin):
        raise ValueError('Expected pinned beta11 commit')
    patch = (repo / config['patch']).resolve()
    if not patch.is_relative_to(repo.resolve()):
        raise ValueError('Unsafe patch path')
    if hashlib.sha256(patch.read_bytes()).hexdigest() != config['sha256']:
        raise ValueError('Safety patch checksum mismatch')
    if output.exists() or output.is_symlink():
        raise ValueError('Refusing to overwrite output')
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='beta11-safety-', dir=output.parent) as tmp:
        root = Path(tmp) / 'source'
        root.mkdir()
        archive = subprocess.check_output(['git', '-C', str(repo), 'archive', pin])
        with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
            for item in tar.getmembers():
                if not (root / item.name).resolve().is_relative_to(root.resolve()):
                    raise ValueError('Unsafe archive path')
                if item.issym() and not (root / item.name).parent.joinpath(item.linkname).resolve().is_relative_to(root.resolve()):
                    raise ValueError('Unsafe archive symlink')
                if item.islnk() or item.isdev():
                    raise ValueError('Unsupported archive entry')
            tar.extractall(root)
        env = {k: v for k, v in os.environ.items()
               if k not in ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE', 'GIT_COMMON_DIR')}
        env['GIT_CEILING_DIRECTORIES'] = str(Path(tmp).resolve())
        subprocess.run(['git', 'apply', '--check', str(patch)], cwd=root, env=env, check=True)
        subprocess.run(['git', 'apply', str(patch)], cwd=root, env=env, check=True)
        root.rename(output)
    print('Prepared beta11 UPDATER SAFETY TEST source, NOT complete kobalt_ru')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--repo', type=Path, default=Path(__file__).resolve().parents[2])
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    prepare(args.repo.resolve(), args.output.resolve())
