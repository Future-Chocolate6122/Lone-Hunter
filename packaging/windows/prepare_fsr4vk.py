#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Stage the fsr4vk provider that packaging/windows/build_fsr4vk.sh built, and its corresponding source.

    prepare_fsr4vk.py [--dir out/fsr4vk] [--stage PACKAGE/fsr4vk] [--source-zip dist/fsr4vk-src.zip]

Nothing is downloaded: the provider must have been built from source first, and every file is checked
against scripts/fetch_fsr4vk.py FILES (the pinned, reproducible build) before it is staged. The source zip
holds the exact tree it was built from (upstream fsr4vk at the pinned commit with the AMD patch applied),
which the GPL asks to offer beside the binary.
"""
import argparse
import importlib.util
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('package_fsr4vk_files', ROOT / 'scripts/fetch_fsr4vk.py')
provider = importlib.util.module_from_spec(spec)
spec.loader.exec_module(provider)

EXTRA = ('SOURCE.txt', 'fsr4vk-descriptor-heaps.patch')
SOURCE_NAME = 'fsr4vk-v0.4.3-amdfix-src.zip'


def stage_provider(built: Path, destination: Path) -> None:
    """Copies only the pinned provider files and its notes; refuses a build that does not verify."""
    if not provider.files_ok(built):
        raise ValueError(f'{built} does not hold the pinned fsr4vk build: run packaging/windows/build_fsr4vk.sh')
    for name in [name for _, name, _, _ in provider.FILES] + list(EXTRA):
        output = destination / name
        output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(built / name, output)
    if not provider.files_ok(destination):
        raise ValueError('staged fsr4vk files failed verification')


def source_zip(tree: Path, zip_path: Path) -> None:
    """The source the provider was built from (build_fsr4vk.sh's checkout, patch committed), as a zip."""
    if not (tree / '.git').is_dir():
        raise ValueError(f'{tree} is not the build checkout: run packaging/windows/build_fsr4vk.sh')
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(['git', '-C', str(tree), 'archive', '--format=zip', '--prefix=fsr4vk-v0.4.3-amdfix-src/',
                    '-o', str(zip_path.resolve()), 'HEAD'], check=True)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--dir', type=Path, default=ROOT / 'out/fsr4vk')
    parser.add_argument('--stage', type=Path, help='copy only provider files and notices into this package folder')
    parser.add_argument('--source-zip', type=Path, help='write the corresponding source here')
    args = parser.parse_args(argv)
    try:
        if args.stage:
            stage_provider(args.dir, args.stage)
        if args.source_zip:
            source_zip(ROOT / 'out/fsr4vk-build/src', args.source_zip)
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        parser.exit(1, f'prepare_fsr4vk: {error}\n')
    print(f'fsr4vk {provider.RELEASE}: provider verified' + (f' and staged in {args.stage}' if args.stage else ''))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
