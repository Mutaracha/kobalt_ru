#!/usr/bin/env python3
"""Print the build-relevant projection of a patch series for one revision.

A `series.json` is both a build input and documentation: it lists the patch
order, the file each patch lives in, its status and its sha256, and it carries
the long `scope`/`validation`/`note` prose that grows with every measurement. A
prose-only edit changed nothing in the packages but still started the Qt5 build,
so the build workflows compare this projection of the pushed commit with the
projection of the commit before it: equal means the series did not change for
the build.

The default series is `platforms/beta12/series.json`; pass `--series` (or
`--file`) to project a different profile such as `platforms/rc1/series.json`.

Exit status is 0 whenever a projection could be printed; a missing file at the
requested revision prints `missing`, which never equals a real projection.
"""
import argparse
import json
import subprocess

SERIES = 'platforms/beta12/series.json'
# Fields that decide what the build applies, in the order the file lists them.
FIELDS = ('id', 'path', 'status', 'sha256')


def read_text(rev, path):
    """The file at `rev`, or None when it does not exist there."""
    try:
        return subprocess.run(['git', 'show', f'{rev}:{path}'], check=True,
                              capture_output=True, text=True).stdout
    except subprocess.CalledProcessError:
        return None


def projection(text):
    """Canonical build inputs of a series file, without its prose."""
    if text is None:
        return 'missing'
    series = json.loads(text)
    rows = [' '.join(str(patch.get(field, '')) for field in FIELDS)
            for patch in series.get('patches', [])]
    return json.dumps({'upstream': series.get('upstream'),
                       'policy': series.get('policy'),
                       'patches': rows},
                      ensure_ascii=False, sort_keys=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--rev', default='HEAD', help='revision to read (default: HEAD)')
    parser.add_argument('--series', default=SERIES,
                        help='series.json path relative to the repo (default: %(default)s)')
    parser.add_argument('--file', help='read this file instead of a revision')
    arguments = parser.parse_args()
    if arguments.file:
        try:
            with open(arguments.file, encoding='utf-8') as handle:
                text = handle.read()
        except FileNotFoundError:
            text = None
    else:
        text = read_text(arguments.rev, arguments.series)
    print(projection(text))


if __name__ == '__main__':
    main()
