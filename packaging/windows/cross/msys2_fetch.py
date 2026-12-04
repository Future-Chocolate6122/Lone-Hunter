#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Download MSYS2 CLANG64 packages with their dependencies, verify each one's signature with the MSYS2 keyring,
and extract them into a sysroot.

    msys2_fetch.py CACHE ROOT PACKAGE...

CACHE keeps downloads (packages, .sig, the database, the keyring); ROOT receives the extracted clang64 tree.
Nothing is extracted unless gpg verifies its detached signature against the keyring package's keys.
"""
import io
import re
import subprocess
import sys
import tarfile
import urllib.request
from pathlib import Path

REPO = 'https://repo.msys2.org/mingw/clang64/'
MSYS = 'https://repo.msys2.org/msys/x86_64/'
PREFIX = 'mingw-w64-clang-x86_64-'


def get(url, target):
    if not target.exists():
        for attempt in range(4):
            try:
                with urllib.request.urlopen(url, timeout=300) as r:
                    data = r.read()
                break
            except Exception:
                if attempt == 3:
                    raise
        target.write_bytes(data)
    return target


def database(cache):
    db = get(REPO + 'clang64.db', cache / 'clang64.db')
    packages, provides = {}, {}
    raw = db.read_bytes()
    if raw[:4] == b'\x28\xb5\x2f\xfd':  # zstd
        raw = subprocess.run(['zstd', '-dc', str(db)], capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
        for member in tar.getmembers():
            if not member.name.endswith('/desc'):
                continue
            text = tar.extractfile(member).read().decode()
            fields = dict(re.findall(r'%([A-Z]+)%\n(.*?)(?:\n\n|\Z)', text, re.S))
            name = fields['NAME']
            entry = {'file': fields['FILENAME'], 'depends': fields.get('DEPENDS', '').split()}
            packages[name] = entry
            for p in fields.get('PROVIDES', '').split():
                provides[re.split(r'[<>=]', p)[0]] = name
    return packages, provides


def keyring(cache):
    gnupg = cache / 'gnupg'
    if (gnupg / 'pubring.kbx').exists():
        return gnupg
    gnupg.mkdir(mode=0o700, exist_ok=True)
    with urllib.request.urlopen(MSYS, timeout=60) as r:
        listing = r.read().decode()
    name = sorted(set(re.findall(r'msys2-keyring-[^"<>]+?-any\.pkg\.tar\.zst(?=")', listing)))[-1]
    pkg = get(MSYS + name, cache / name)
    data = subprocess.run(['zstd', '-dc', str(pkg)], capture_output=True, check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(data)) as tar:
        keys = tar.extractfile('usr/share/pacman/keyrings/msys2.gpg').read()
        trusted = tar.extractfile('usr/share/pacman/keyrings/msys2-trusted').read().decode()
        revoked = tar.extractfile('usr/share/pacman/keyrings/msys2-revoked').read().decode()
    run = lambda *a, **k: subprocess.run(['gpg', '--homedir', str(gnupg), '--batch', *a], capture_output=True, check=True, **k)
    run('--import', input=keys)
    # pacman's model: the master keys in msys2-trusted are fully trusted; a packager's key is valid when they
    # certified it (the web of trust), unless it is in msys2-revoked.
    masters = [line.split(':')[0] for line in trusted.splitlines() if line.strip()]
    run('--import-ownertrust', input=''.join(f'{fpr}:6:\n' for fpr in masters).encode())  # roots, as pacman-key's local signatures
    run('--check-trustdb')
    (cache / 'revoked.txt').write_text(revoked)
    print(f'keyring {name}: {len(masters)} master keys, {len(revoked.split())} revoked')
    return gnupg


def validity(gnupg, fingerprint):
    out = subprocess.run(['gpg', '--homedir', str(gnupg), '--batch', '--with-colons', '--list-keys', fingerprint],
                         capture_output=True, text=True).stdout
    pub = next((line for line in out.splitlines() if line.startswith('pub:')), '')
    return pub.split(':')[1] if pub else ''


def verify(gnupg, cache, pkg, sig):
    revoked = set((cache / 'revoked.txt').read_text().split())
    result = subprocess.run(['gpg', '--homedir', str(gnupg), '--batch', '--status-fd', '1', '--verify', str(sig), str(pkg)],
                            capture_output=True, text=True)
    good = re.search(r'^\[GNUPG:\] VALIDSIG (\w+) .* (\w+)$', result.stdout, re.M)
    if result.returncode != 0 or not good:
        raise SystemExit(f'BAD SIGNATURE: {pkg.name}\n{result.stdout}{result.stderr}')
    primary = good.group(2)
    if primary in revoked or good.group(1) in revoked:
        raise SystemExit(f'signature by a revoked key: {pkg.name} ({primary})')
    if validity(gnupg, primary) not in ('f', 'u'):  # full: certified by MSYS2's master keys; ultimate: a master key
        raise SystemExit(f'signature by a key MSYS2 does not vouch for: {pkg.name} ({primary})')


def resolve(names, packages, provides):
    wanted, stack = [], [PREFIX + n if not n.startswith(PREFIX) else n for n in names]
    while stack:
        name = re.split(r'[<>=]', stack.pop())[0]
        name = name if name in packages else provides.get(name, name)
        if name in wanted:
            continue
        if name not in packages:
            print('skipped (not in clang64):', name)
            continue
        wanted.append(name)
        stack += packages[name]['depends']
    return wanted


def main():
    cache, root = Path(sys.argv[1]), Path(sys.argv[2])
    cache.mkdir(parents=True, exist_ok=True)
    root.mkdir(parents=True, exist_ok=True)
    packages, provides = database(cache)
    gnupg = keyring(cache)
    wanted = resolve(sys.argv[3:], packages, provides)
    for name in wanted:
        file = packages[name]['file']
        pkg = get(REPO + file, cache / file)
        sig = get(REPO + file + '.sig', cache / (file + '.sig'))
        verify(gnupg, cache, pkg, sig)
        subprocess.run(['tar', '--zstd', '-xf', str(pkg), '-C', str(root), '--exclude=.BUILDINFO', '--exclude=.MTREE',
                        '--exclude=.PKGINFO', '--exclude=.INSTALL'], check=True)
    print(f'{len(wanted)} packages verified and extracted into {root}')
    (root / 'PACKAGES.txt').write_text('\n'.join(sorted(packages[n]['file'] for n in wanted)) + '\n')


if __name__ == '__main__':
    main()
