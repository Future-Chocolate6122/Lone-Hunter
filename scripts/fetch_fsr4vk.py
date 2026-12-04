#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Checks the fsr4vk provider (experimental FSR 4.1.1 on Vulkan) in a folder. Nothing is downloaded.

    scripts/fetch_fsr4vk.py [--dir DIR] --check

fsr4vk (https://github.com/dvj5411/fsr4vk, GPLv3; its AMD shader and model data are MIT) is a Vulkan
FFX provider for the INT8 FSR 4.1.1 model. Lone Hunter builds it from source
(packaging/windows/build_fsr4vk.sh: upstream commit 7c04e51 plus the AMD descriptor heap fix), reproducibly,
and ships it in the package's fsr4vk folder. FILES pins that build: the launcher and the engine
(gpu/shim/bbport_fsr4vk_manifest.h, made from FILES by tools/fsr41_ui_texts.py) use the provider only when
every file has its pinned size and SHA-256. The module keeps its name so its users need no change.

DIR defaults to BB_FSR4VK_DIR, else <BB_DATA_DIR or port>/fsr4vk.
Exit status 0: the folder holds the verified files. 1: missing or changed.
"""
import argparse
import hashlib
import os
import sys
from pathlib import Path

RELEASE = 'v0.4.3 with the AMD fix, built from source'
SOURCE_URL = 'https://github.com/dvj5411/fsr4vk/tree/7c04e511195bf4420a060d64df84d625a37457e0'

# (name in the build output, name in DIR, size, SHA-256): packaging/windows/build_fsr4vk.sh's result.
FILES = (
    ('amd_fidelityfx_upscaler_vk.dll', 'amd_fidelityfx_upscaler_vk.dll', 19934637,
     'c14c3120f3c11893211ebc489b4eb2ab328a5004b42c9217d652cc3b8e57b77e'),
    ('LICENSES/GPL-3.0.txt', 'LICENSES/GPL-3.0.txt', 35149,
     '3972dc9744f6499f0f9b2dbf76696f2ae7ad8af9b23dde66d6af86c9dfb36986'),
    ('LICENSES/AMD-FidelityFX-SDK-MIT.md', 'LICENSES/AMD-FidelityFX-SDK-MIT.md', 1119,
     'be05d8cd5489deff924dbe91e0c5b8c0ff034d43cd11749bf9a67a0c38252b7b'),
    ('LICENSES/Zstandard-BSD.txt', 'LICENSES/Zstandard-BSD.txt', 1549,
     '7055266497633c9025b777c78eb7235af13922117480ed5c674677adc381c9d8'),
)
CHUNK = 1 << 20

PORT = Path(__file__).resolve().parent.parent
DEFAULT_DIR_TEXT = 'BB_FSR4VK_DIR, else <BB_DATA_DIR or port>/fsr4vk'


def default_dir(port: Path = PORT) -> Path:
    """The package's fsr4vk folder."""
    override = os.environ.get('BB_FSR4VK_DIR')
    return Path(override) if override else Path(os.environ.get('BB_DATA_DIR', port)) / 'fsr4vk'


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, 'rb') as stream:
        for block in iter(lambda: stream.read(CHUNK), b''):
            digest.update(block)
    return digest.hexdigest()


def verified(path: Path, size: int, sha256: str) -> bool:
    try:
        return path.stat().st_size == size and sha256_of(path) == sha256
    except OSError:
        return False


def files_ok(target: Path) -> bool:
    """True when every pinned file is in `target` with its pinned size and hash."""
    return all(verified(Path(target) / name, size, sha) for _, name, size, sha in FILES)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--dir', type=Path, default=None, help='folder to check (default: ' + DEFAULT_DIR_TEXT + ')')
    parser.add_argument('--check', action='store_true', help='verify the folder (the only thing this script does)')
    args = parser.parse_args(argv)
    target = args.dir or default_dir()
    ok = files_ok(target)
    print(f'fsr4vk {RELEASE}: {"files verified" if ok else "files missing or changed"} in {target}')
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
