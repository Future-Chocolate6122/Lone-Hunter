#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""FFmpeg's source for Lone Hunter's own FFmpeg (build_ffmpeg.sh), checked twice before it is used.

    ffmpeg_source.py CACHE OUT

1. MSYS2's source package of the same FFmpeg it ships (repo.msys2.org/mingw/sources), its signature checked with
   MSYS2's keyring exactly as msys2_fetch.py checks the binary packages (CACHE holds that keyring);
2. inside it, FFmpeg's own release tarball: its SHA-256 pinned here (and in MSYS2's PKGBUILD), and its detached
   signature checked against FFmpeg's release signing key (ffmpeg-release-key.asc, fingerprint pinned here and
   listed in MSYS2's signed PKGBUILD).
OUT receives ffmpeg-VERSION.tar.xz, its .asc, and FFmpeg's licence texts are taken from the tarball by the build.
"""
import re
import subprocess
import sys
import tarfile
import hashlib
import io
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import msys2_fetch  # noqa: E402

VERSION = '9.1'
SOURCE_PACKAGE = 'mingw-w64-ffmpeg-9.1-2.src.tar.zst'
TARBALL = f'ffmpeg-{VERSION}.tar.xz'
TARBALL_SHA256 = '1a4d394ae63d190a526cd052eb4415c156b5c5e2df37efab41a7de0b8fde2433'
FFMPEG_KEY = 'FCF986EA15E6E293A5644F10B4322F04D67658D8'  # FFmpeg release signing key <ffmpeg-devel@ffmpeg.org>
SOURCES = 'https://repo.msys2.org/mingw/sources/'


def main():
    cache, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    gnupg = msys2_fetch.keyring(cache)
    pkg = msys2_fetch.get(SOURCES + SOURCE_PACKAGE, cache / SOURCE_PACKAGE)
    sig = msys2_fetch.get(SOURCES + SOURCE_PACKAGE + '.sig', cache / (SOURCE_PACKAGE + '.sig'))
    msys2_fetch.verify(gnupg, cache, pkg, sig)
    data = subprocess.run(['zstd', '-dc', str(pkg)], capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        member = lambda name: tar.extractfile(f'mingw-w64-ffmpeg/{name}').read()
        tarball, signature, pkgbuild = member(TARBALL), member(TARBALL + '.asc'), member('PKGBUILD').decode()
    if hashlib.sha256(tarball).hexdigest() != TARBALL_SHA256:
        raise SystemExit(f'{TARBALL}: SHA-256 differs from the pinned one')
    if TARBALL_SHA256 not in pkgbuild or not re.search(rf"validpgpkeys=\([^)]*{FFMPEG_KEY}", pkgbuild):
        raise SystemExit("MSYS2's PKGBUILD does not name the pinned tarball and FFmpeg key")
    (out / TARBALL).write_bytes(tarball)
    (out / (TARBALL + '.asc')).write_bytes(signature)
    with tempfile.TemporaryDirectory() as home:
        run = lambda *a: subprocess.run(['gpg', '--homedir', home, '--batch', *a], capture_output=True, text=True)
        run('--import', str(Path(__file__).with_name('ffmpeg-release-key.asc')))
        result = run('--status-fd', '1', '--verify', str(out / (TARBALL + '.asc')), str(out / TARBALL))
    good = re.search(r'^\[GNUPG:\] VALIDSIG \w+ .* (\w+)$', result.stdout, re.M)
    if result.returncode != 0 or not good or good.group(1) != FFMPEG_KEY:
        raise SystemExit(f'{TARBALL}: not signed by FFmpeg\'s release key\n{result.stdout}{result.stderr}')
    print(f'ffmpeg_source: {TARBALL} verified (MSYS2 signature, SHA-256, FFmpeg release signature)')


if __name__ == '__main__':
    main()
