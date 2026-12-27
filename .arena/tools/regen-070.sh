#!/bin/sh
# Regenerate platforms/beta12/patches/070 from /tmp/v26 (the v13 tree) and
# refresh the sha256, the size and the line counts in series.json.
set -e
repo=/home/user/kobalt_ru
cd /tmp/base060
cp -a /tmp/v26/. /tmp/base060/
git add -A
git diff --cached > /tmp/070-v13.patch
stat=$(git diff --cached --numstat | awk '{a+=$1; d+=$2; n++} END {printf "%d %d %d", n, a, d}')
files=$(echo "$stat" | cut -d' ' -f1)
added=$(echo "$stat" | cut -d' ' -f2)
removed=$(echo "$stat" | cut -d' ' -f3)
cp /tmp/070-v13.patch "$repo/platforms/beta12/patches/070-fb2-optimizations.patch"
cd "$repo"
python3 - "$added" "$removed" <<'PY'
import json, hashlib, re, sys
from pathlib import Path
added, removed = sys.argv[1], sys.argv[2]
patch = Path('platforms/beta12/patches/070-fb2-optimizations.patch')
data = patch.read_bytes()
sha, size = hashlib.sha256(data).hexdigest(), len(data)
mf = Path('platforms/beta12/series.json')
m = json.loads(mf.read_text())
e = [p for p in m['patches'] if p['id'] == '070-fb2-optimizations'][0]
e['validation'] = re.sub(r'\d+ bytes, \d+ lines added and \d+ removed',
                         f'{size} bytes, {added} lines added and {removed} removed',
                         e['validation'])
e['sha256'] = sha
mf.write_text(json.dumps(m, ensure_ascii=False, indent=1) + "\n")
print(f'patch {size} bytes, sha256 {sha}, {added} added / {removed} removed')
PY
