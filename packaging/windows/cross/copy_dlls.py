#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""The DLLs a set of Windows programs load from the MSYS2 CLANG64 tree, found by reading their imports (what ldd
does in package.sh), copied beside them; and the licences of the MSYS2 packages they come from.

    copy_dlls.py CLANG64_BIN DEST PROGRAM...       copy the DLLs (recursively) into DEST
    copy_dlls.py --licenses SYSROOT BIN LICENSES   the licence folders of the packages owning BIN's DLLs

System DLLs (anything not in CLANG64_BIN) and the Vulkan loader (the graphics driver's is used) stay out.
"""
import shutil
import sys
import tarfile
import io
import subprocess
from pathlib import Path

import pefile

SKIP = {'vulkan-1.dll'}


def imports(path):
    pe = pefile.PE(str(path), fast_load=True)
    pe.parse_data_directories(directories=[pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_IMPORT'],
                                           pefile.DIRECTORY_ENTRY['IMAGE_DIRECTORY_ENTRY_DELAY_IMPORT']])
    names = {e.dll.decode().lower() for e in getattr(pe, 'DIRECTORY_ENTRY_IMPORT', []) or []}
    names |= {e.dll.decode().lower() for e in getattr(pe, 'DIRECTORY_ENTRY_DELAY_IMPORT', []) or []}
    pe.close()
    return names


def copy(bin_dir, dest, programs):
    available = {p.name.lower(): p for p in Path(bin_dir).glob('*.dll')}
    queue, copied = [Path(p) for p in programs], set()
    while queue:
        for name in imports(queue.pop()):
            if name in available and name not in copied and name not in SKIP:
                copied.add(name)
                shutil.copy2(available[name], Path(dest) / available[name].name)
                queue.append(available[name])
    print(f'copy_dlls: {len(copied)} CLANG64 DLLs')
    return copied


def licenses(sysroot, bin_dir, out):
    """Each package extracted into SYSROOT (its PACKAGES.txt; the files are in sysroot/../msys2-cache) that holds
    one of BIN's DLLs: its share/licenses. DLLs built here (FFmpeg) bring their own licence."""
    sysroot, out = Path(sysroot), Path(out)
    wanted = {p.name.lower() for p in Path(bin_dir).glob('*.dll')}
    cache = sysroot.parent / 'msys2-cache'
    out.mkdir(parents=True, exist_ok=True)
    found = 0
    for pkg in [cache / name for name in (sysroot / 'PACKAGES.txt').read_text().split()]:
        data = subprocess.run(['zstd', '-dc', str(pkg)], capture_output=True, check=True).stdout
        with tarfile.open(fileobj=io.BytesIO(data)) as tar:
            names = tar.getnames()
            if not any(n.startswith('clang64/bin/') and Path(n).name.lower() in wanted for n in names):
                continue
            for member in tar.getmembers():
                if member.isfile() and member.name.startswith('clang64/share/licenses/'):
                    target = out / Path(member.name).relative_to('clang64/share/licenses')
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(tar.extractfile(member).read())
                    found += 1
    print(f'copy_dlls: {found} licence files')


if __name__ == '__main__':
    if sys.argv[1] == '--licenses':
        licenses(*sys.argv[2:5])
    else:
        copy(sys.argv[1], sys.argv[2], sys.argv[3:])
