#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Windows file names ignore case; Linux's do not. For every #include <Name.h> in the sources whose exact name is
missing from the sysroot's headers but exists in another case (Shlobj.h -> shlobj.h), a forwarding header under
OUT, which clang64.cmake adds to the include path (LH_CASE).

    header_case.py SYSROOT_INCLUDE OUT SOURCE_DIR...
"""
import re
import sys
from pathlib import Path

INCLUDE = re.compile(rb'^\s*#\s*include\s*[<"]([A-Za-z0-9_./]+\.h)[>"]', re.M)


def main():
    include, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    lower = {}
    for path in include.rglob('*.h'):
        lower.setdefault(str(path.relative_to(include)).lower(), str(path.relative_to(include)))
    made = 0
    for folder in sys.argv[3:]:
        for source in Path(folder).rglob('*'):
            if source.suffix not in ('.c', '.cpp', '.h', '.hpp', '.inc') or not source.is_file():
                continue
            for name in {m.decode() for m in INCLUDE.findall(source.read_bytes())}:
                real = lower.get(name.lower())
                if real and real != name and not (include / name).exists() and not (out / name).exists():
                    (out / name).parent.mkdir(parents=True, exist_ok=True)
                    (out / name).write_text(f'#include <{real}>\n')
                    made += 1
    print(f'header_case: {made} forwarding headers')


if __name__ == '__main__':
    main()
