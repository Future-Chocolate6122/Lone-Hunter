#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Puts the FSR 4 v07 assets into a folder for the package, each file checked against its pinned SHA-256.

    fetch_fsr4_v07.py [--dir out/fsr4_shaders] [--check]

Packaging only (it runs on the machine that builds the package, never on a player's PC): the files come from the
commit pinned in packaging/windows/fsr4-v07.json (FireBurn/Q2RTX, built from AMD's MIT-licensed FSR 4 source;
reviewed in docs/SECURITY_REVIEW.md). Files already there with the right hash are kept; a file that does not
match is never kept. --check only verifies the folder. Exit status 0: every file verified.
"""
import argparse
import hashlib
import http.client
import json
import os
from pathlib import Path
import tempfile
import urllib.request

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PIN = json.loads((HERE / 'fsr4-v07.json').read_text(encoding='utf-8'))
RAW = 'https://raw.githubusercontent.com/FireBurn/Q2RTX/{commit}/{path}/{name}'


def verified(path, row):
    try:
        data = Path(path).read_bytes()
    except OSError:
        return False
    return len(data) == row['bytes'] and hashlib.sha256(data).hexdigest() == row['sha256']


def missing(folder):
    return [row['name'] for row in PIN['files'] if not verified(Path(folder) / row['name'], row)]


def fetch(folder):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    for row in PIN['files']:
        target = folder / row['name']
        if verified(target, row):
            continue
        url = RAW.format(commit=PIN['commit'], path=PIN['path'], name=row['name'])
        for attempt in range(4):  # a transfer cut off is tried again; a wrong file never is kept
            try:
                with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'lonehunter-package'}),
                                            timeout=120) as response:
                    data = response.read()
                break
            except (OSError, http.client.HTTPException):
                if attempt == 3:
                    raise
        if len(data) != row['bytes'] or hashlib.sha256(data).hexdigest() != row['sha256']:
            raise ValueError(f'{row["name"]}: size or SHA-256 differs from fsr4-v07.json')
        with tempfile.NamedTemporaryFile(dir=folder, suffix='.part', delete=False) as stream:
            stream.write(data)
        os.replace(stream.name, target)
    extra = sorted(p.name for p in folder.iterdir() if p.name not in {row['name'] for row in PIN['files']})
    if extra:
        raise ValueError(f'{folder} holds files that are not pinned: {", ".join(extra[:5])}')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--dir', type=Path, default=ROOT / 'out' / 'fsr4_shaders')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args(argv)
    try:
        if not args.check:
            fetch(args.dir)
        bad = missing(args.dir)
    except (OSError, ValueError, http.client.HTTPException) as error:
        parser.exit(1, f'fetch_fsr4_v07: {error}\n')
    if bad:
        parser.exit(1, f'fetch_fsr4_v07: {len(bad)} files missing or changed in {args.dir}, e.g. {bad[0]}\n')
    print(f'FSR 4 v07: {len(PIN["files"])} files verified in {args.dir}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
