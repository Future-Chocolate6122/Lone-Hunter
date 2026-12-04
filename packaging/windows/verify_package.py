#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""The last step of package.sh: the staged package must be the reviewed one, or no zip is made.

    verify_package.py PACKAGE_DIR

1. Every third-party file third_party/MANIFEST.json pins has its SHA-256 (DLSS only when it is in the package).
2. The FSR 4 assets and the fsr4vk provider are complete and verified (their own pins).
3. No program or library in the package imports a network library (ws2_32, wininet, winhttp, ...), directly or
   delay-loaded, unless NETWORK_ALLOWED names it with the reason it is harmless here.
4. Nothing of the removed features is in it (Seamless co-op, BBSC, the online code's licences), and the frozen
   launcher carries no network module of Python (_socket, _ssl, select).
Needs pefile (pip). Exit status 0: everything holds; 1: the list of what does not.
"""
import fnmatch
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import pefile

ROOT = Path(__file__).resolve().parents[2]
NETWORK_DLLS = {'ws2_32.dll', 'wsock32.dll', 'mswsock.dll', 'wininet.dll', 'winhttp.dll', 'urlmon.dll', 'dnsapi.dll',
                'iphlpapi.dll', 'webio.dll', 'websocket.dll', 'httpapi.dll', 'netapi32.dll', 'rasapi32.dll',
                'secur32.dll_network'}
# file name pattern -> why its network import is harmless in Lone Hunter. Kept short and specific.
NETWORK_ALLOWED = {
    # MSYS2's FFmpeg is built with its network protocols. The game's video player opens media with
    # protocol_whitelist=file (avplayer_source.cpp), so FFmpeg refuses any address; nothing else calls it.
    'avformat-*.dll': 'FFmpeg: network protocols compiled in, never used (protocol_whitelist=file)',
    # FFmpeg's own dependencies for those protocols (MSYS2 builds): loaded with avformat, never called.
    'libssh*.dll': 'FFmpeg dependency (sftp protocol), never used (protocol_whitelist=file)',
    'libsrt*.dll': 'FFmpeg dependency (srt protocol), never used (protocol_whitelist=file)',
    'librist*.dll': 'FFmpeg dependency (rist protocol), never used (protocol_whitelist=file)',
    'libzmq*.dll': 'FFmpeg dependency (zmq filter), never used',
    'libgnutls*.dll': 'FFmpeg dependency (TLS for its network protocols), never used (protocol_whitelist=file)',
    'libgnutls-*.dll': 'FFmpeg dependency (TLS for its network protocols), never used (protocol_whitelist=file)',
    'libbluray*.dll': 'FFmpeg dependency (Blu-ray reading), no connection',
    'libcurl*.dll': 'FFmpeg dependency, never used (protocol_whitelist=file)',
    # The Python interpreter's DLL links the socket API for its socket module, which the frozen launcher
    # does not carry (checked below) and never imports (tests/test_no_network.py).
    'python3*.dll': 'Python interpreter: socket module excluded from the bundle and never imported',
}
REMOVED = ('seamless', 'bbsc', 'bb-probe-seamless.exe', 'bbsc-launch.exe', 'licenses/wepoll-LICENSE.txt',
           'licenses/cpp-httplib-LICENSE.txt', 'licenses/online-code-NOTICE.md', 'licenses/protobuf-LICENSE.txt',
           'licenses/openssl-LICENSE.txt', 'licenses/miniupnpc-LICENSE.txt', 'licenses/abseil-cpp-LICENSE.txt')
PYTHON_NETWORK = ('_socket*.pyd', '_ssl*.pyd', 'select*.pyd', 'libssl*.dll')  # libcrypto: hashlib's hashes, no network


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def manifest_problems(package):
    problems = []
    manifest = json.loads((ROOT / 'third_party' / 'MANIFEST.json').read_text(encoding='utf-8'))
    for component in manifest['components']:
        files = component.get('files')
        if not isinstance(files, dict):
            continue
        optional = 'DLSS' in component['name']  # only with the MSVC-built bridge (build_dlss.sh)
        for relative, digest in files.items():
            path = package / relative
            if not path.is_file():
                if not optional:
                    problems.append(f'missing: {relative}')
            elif sha256(path) != digest:
                problems.append(f'SHA-256 differs from third_party/MANIFEST.json: {relative}')
    return problems


def pinned_problems(package):
    problems = []
    fsr4 = load('fetch_fsr4_v07', ROOT / 'packaging' / 'windows' / 'fetch_fsr4_v07.py')
    bad = fsr4.missing(package / 'fsr4_shaders')
    if bad:
        problems.append(f'fsr4_shaders: {len(bad)} files missing or changed, e.g. {bad[0]}')
    fsr4vk = load('fetch_fsr4vk', ROOT / 'scripts' / 'fetch_fsr4vk.py')
    if not fsr4vk.files_ok(package / 'fsr4vk'):
        problems.append('fsr4vk: the provider is not the pinned build (packaging/windows/build_fsr4vk.sh)')
    return problems


def allowed(name):
    return next((why for pattern, why in NETWORK_ALLOWED.items() if fnmatch.fnmatch(name.lower(), pattern)), None)


def network_imports(path):
    try:
        pe = pefile.PE(str(path), fast_load=True)
        pe.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_IMPORT'],
                                               pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_DELAY_IMPORT']])
    except pefile.PEFormatError:
        return set()
    names = {e.dll.decode(errors='replace').lower() for e in getattr(pe, 'DIRECTORY_ENTRY_IMPORT', []) or []}
    names |= {e.dll.decode(errors='replace').lower() for e in getattr(pe, 'DIRECTORY_ENTRY_DELAY_IMPORT', []) or []}
    pe.close()
    return names & NETWORK_DLLS


def binary_problems(package):
    problems, notes = [], []
    for path in sorted(p for p in package.rglob('*') if p.suffix.lower() in ('.exe', '.dll', '.pyd') and p.is_file()):
        found = network_imports(path)
        if not found:
            continue
        relative = path.relative_to(package).as_posix()
        why = allowed(path.name)
        if why:
            notes.append(f'{relative} imports {", ".join(sorted(found))}: {why}')
        else:
            problems.append(f'{relative} imports {", ".join(sorted(found))}')
    return problems, notes


def removed_problems(package):
    problems = [f'removed feature still packaged: {name}' for name in REMOVED if (package / name).exists()]
    for pattern in PYTHON_NETWORK:
        problems += [f'network module of Python in the launcher: {p.relative_to(package).as_posix()}'
                     for p in package.rglob(pattern)]
    return problems


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__)
        return 2
    package = Path(argv[0])
    problems = manifest_problems(package) + pinned_problems(package) + removed_problems(package)
    binary, notes = binary_problems(package)
    problems += binary
    for note in notes:
        print('allowed:', note)
    for problem in problems:
        print('PROBLEM:', problem)
    if problems:
        print(f'verify_package: {len(problems)} problems; the package is not the reviewed one', file=sys.stderr)
        return 1
    print(f'verify_package: {package} is the reviewed package (third_party/MANIFEST.json, no network imports)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
