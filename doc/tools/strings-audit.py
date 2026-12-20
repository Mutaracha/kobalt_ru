#!/usr/bin/env python3
"""Compare the fork's Russian overlay with the pinned upstream English strings.

The fork keeps `assets/ru.strings` as an overlay whose keys must match the
English source exactly (enforced by `cmake/strings.cmake`). That check proves
key parity only: it cannot see a Russian line that was never updated after the
English wording changed, a description that dropped a sentence, or a
translation left behind when upstream removed its key.

This tool answers those questions offline, against the pinned upstream file:

  * `missing`     - English key that has no Russian line (parity failure);
  * `orphan`      - Russian key that the previous English file had and the
                    current one dropped: a dead translation to delete;
  * `fork_only`   - Russian key that the English file never had: an intentional
                    fork line (plural forms, debug language, comics), reported
                    so a new accidental one is visible;
  * `stale`       - the English text changed since the previous version and the
                    Russian line did not; split into `cosmetic` (quotes,
                    ellipsis, capitalisation, whitespace) and `substantive`;
  * `short`       - Russian significantly shorter than English, or with fewer
                    sentences than the English original;
  * `abbreviated` - with `--review`, the applied Russian line is shorter than
                    the wording recorded in the translation review table.

Inputs: `--en` is the pinned upstream `assets/en.strings`; `--ru` is either a
plain strings file or a fork patch that creates `assets/ru.strings` (the patch
is read, never applied). `--en-previous`/`--ru-previous` enable `stale`.

The tool reads files only. It never edits strings and never fetches anything:
export the pinned upstream tree first (`scripts/prepare_source.py`) or use a
local copy of its `assets/en.strings`.

Usage:

  python3 doc/tools/strings-audit.py \
      --en build/source-beta12/assets/en.strings \
      --ru platforms/beta12/patches/010-ru-localization.patch \
      --en-previous build/en-beta11.strings \
      --ru-previous platforms/beta11/patches/010-ru-localization.patch \
      --review doc/reports/beta12-strings-translation.md

Exit status is 0 when the audit ran; pass `--strict` to fail on any finding.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

ENTRY = re.compile(r'^"((?:[^"\\]|\\.)+)"\s*=\s*"((?:[^"\\]|\\.)*)";\s*$')
PATCH_HEAD = re.compile(r'^diff --git a/(\S+) b/(\S+)$')
REVIEW_ROW = re.compile(r'^\|\s*`([^`]+)`\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|\s*$')


def unescape(value):
    return value.replace('\\"', '"')


def parse_strings(text):
    """Return {key: value} for a .strings file; later lines win."""
    table = {}
    for line in text.splitlines():
        match = ENTRY.match(line.strip())
        if match:
            table[unescape(match.group(1))] = unescape(match.group(2))
    return table


def read_strings(path, preferred=None):
    """Read a .strings file, or extract it from a patch that creates it."""
    text = Path(path).read_text(encoding='utf-8')
    if not text.startswith('diff --git'):
        return parse_strings(text)
    wanted = preferred or 'assets/ru.strings'
    current = None
    lines = []
    for line in text.splitlines():
        head = PATCH_HEAD.match(line)
        if head:
            current = head.group(2)
            continue
        if current == wanted and line.startswith('+') and not line.startswith('+++'):
            lines.append(line[1:])
    if not lines:
        raise SystemExit('%s does not create %s' % (path, wanted))
    return parse_strings('\n'.join(lines))


def review_proposals(path):
    """Return {key: proposed Russian} from the review table, skipping notes."""
    table = {}
    text = Path(path).read_text(encoding='utf-8')
    for line in text.splitlines():
        match = REVIEW_ROW.match(line)
        if not match:
            continue
        key, _english, proposal = match.groups()
        if not key or not proposal or proposal.startswith('—'):
            continue
        # Rows that describe a label change quote the English side; they are
        # notes rather than translations.
        if _english.startswith('"') or proposal.startswith('⚠'):
            continue
        table[key] = proposal
    return table


def normalise(text):
    """Fold the differences that never need a new translation."""
    folded = text.replace('\u2019', "'").replace('\u2018', "'")
    folded = folded.replace('\u201c', '"').replace('\u201d', '"')
    folded = folded.replace('\u2026', '...').replace('\u00a0', ' ')
    folded = re.sub(r'\s+', ' ', folded)
    return folded.strip().lower()


def sentences(text):
    parts = re.split(r'(?<=[.!?])\s+', text.strip())
    return len([part for part in parts if part])


def classify_stale(en, en_previous, ru, ru_previous):
    stale, cosmetic = [], []
    for key, value in en.items():
        before = en_previous.get(key)
        if before is None or before == value:
            continue
        if ru.get(key) != ru_previous.get(key):
            continue  # The overlay was updated together with the source.
        entry = {'key': key, 'en_previous': before, 'en': value, 'ru': ru.get(key, '')}
        body = entry['en']
        if normalise(before) == normalise(body):
            cosmetic.append(entry)
        else:
            stale.append(entry)
    stale.sort(key=lambda item: item['key'])
    cosmetic.sort(key=lambda item: item['key'])
    return stale, cosmetic


def collect_short(en, ru, ratio, minimum, same_sentences):
    short = []
    for key, value in en.items():
        text = ru.get(key)
        if not text or len(value) < 45:
            continue
        size = len(text) / max(len(value), 1)
        dropped = sentences(value) > sentences(text)
        if size < ratio or (dropped and not same_sentences):
            short.append({
                'key': key,
                'en': value,
                'ru': text,
                'ratio': round(size, 2),
                'sentences': [sentences(value), sentences(text)],
            })
    short.sort(key=lambda item: item['ratio'])
    return short


def collect_abbreviated(ru, proposals, minimum):
    rows = []
    for key, proposed in proposals.items():
        applied = ru.get(key)
        if not applied or applied == proposed:
            continue
        delta = len(proposed) - len(applied)
        if delta < minimum:
            continue
        rows.append({'key': key, 'applied': applied, 'reviewed': proposed, 'shorter_by': delta})
    rows.sort(key=lambda item: -item['shorter_by'])
    return rows


def show(title, rows, limit, render):
    print('%s: %d' % (title, len(rows)))
    for row in rows[:limit]:
        print('  ' + render(row))
    if len(rows) > limit:
        print('  ... %d more (raise --limit to see them)' % (len(rows) - limit))


def main():
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--en', required=True, help='pinned upstream assets/en.strings')
    parser.add_argument('--ru', required=True, help='fork assets/ru.strings or a patch that creates it')
    parser.add_argument('--en-previous', help='previous version of assets/en.strings')
    parser.add_argument('--ru-previous', help='previous version of the fork overlay')
    parser.add_argument('--review', help='translation review table (Markdown) for abbreviation rows')
    parser.add_argument('--ratio', type=float, default=0.7,
                        help='report a Russian line shorter than this share of English (default 0.7)')
    parser.add_argument('--abbreviated-by', type=int, default=8,
                        help='report an applied line at least this many characters shorter (default 8)')
    parser.add_argument('--limit', type=int, default=20, help='rows printed per section (default 20)')
    parser.add_argument('--json', action='store_true', help='print one JSON document instead of a report')
    parser.add_argument('--strict', action='store_true', help='exit 1 when any finding is reported')
    args = parser.parse_args()

    en = read_strings(args.en)
    ru = read_strings(args.ru)
    if not en:
        raise SystemExit('no strings parsed from %s' % args.en)

    report = {
        'en_keys': len(en),
        'ru_keys': len(ru),
        'missing': sorted(set(en) - set(ru)),
        'orphan': [],
        'fork_only': [],
        'stale': [],
        'cosmetic': [],
        'short': collect_short(en, ru, args.ratio, 0, False),
        'abbreviated': [],
    }

    extra_ru = sorted(set(ru) - set(en))
    if args.en_previous:
        en_previous = read_strings(args.en_previous)
        ru_previous = read_strings(args.ru_previous) if args.ru_previous else ru
        report['orphan'] = [key for key in extra_ru if key in en_previous]
        report['fork_only'] = [key for key in extra_ru if key not in en_previous]
        report['stale'], report['cosmetic'] = classify_stale(en, en_previous, ru, ru_previous)
    else:
        report['orphan'] = extra_ru

    if args.review:
        report['abbreviated'] = collect_abbreviated(
                ru, review_proposals(Path(args.review)), args.abbreviated_by)

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=1))
    else:
        print('keys: %d English, %d Russian' % (report['en_keys'], report['ru_keys']))
        show('missing', report['missing'], args.limit, lambda key: key)
        show('orphan (dead)', report['orphan'], args.limit, lambda key: '%s = %s' % (key, ru[key]))
        show('fork_only', report['fork_only'], args.limit, lambda key: '%s = %s' % (key, ru[key]))
        show('stale (substantive)', report['stale'], args.limit,
             lambda row: '%s\n    was: %s\n    now: %s\n    ru : %s'
             % (row['key'], row['en_previous'], row['en'], row['ru']))
        show('stale (cosmetic)', report['cosmetic'], args.limit,
             lambda row: '%s: %s -> %s' % (row['key'], row['en_previous'], row['en']))
        show('short', report['short'], args.limit,
             lambda row: '%s (%.2f, sentences %d->%d)\n    en: %s\n    ru: %s'
             % (row['key'], row['ratio'], row['sentences'][0], row['sentences'][1],
                row['en'], row['ru']))
        show('abbreviated', report['abbreviated'], args.limit,
             lambda row: '%s (-%d)\n    reviewed: %s\n    applied : %s'
             % (row['key'], row['shorter_by'], row['reviewed'], row['applied']))

    findings = sum(len(value) for key, value in report.items()
                   if isinstance(value, list) and key not in ('cosmetic',))
    if args.strict and findings:
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
