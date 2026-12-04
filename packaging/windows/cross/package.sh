#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-or-later
# Builds Lone Hunter's Windows package on Linux: dist/lonehunter-windows/ and dist/lonehunter-windows.zip, the same
# package packaging/windows/package.sh makes in MSYS2 on Windows.
#
#   bash packaging/windows/cross/package.sh                            (without DLSS)
#   LH_ACCEPT_MSVC_LICENSE=1 bash packaging/windows/cross/package.sh   (with DLSS: you accept Microsoft's licence)
#
# Needs: nix (LLVM 22, glslang, Wine), python3, git, zstd, gpg and network access to repo.msys2.org and
# www.python.org (build time only). What it does:
#  1. the MSYS2 CLANG64 libraries, each package's signature checked against MSYS2's keyring (msys2_fetch.py), and
#     Lone Hunter's own FFmpeg, without network or external libraries, from its signed source (build_ffmpeg.sh);
#  2. the engine (bb-probe.exe and its helpers) cross-compiled with clang (clang64.cmake);
#  3. fsr4vk built from source (../build_fsr4vk.sh) unless out/fsr4vk already holds the pinned build;
#  4. the launcher frozen by PyInstaller in Wine with the official Windows Python, without its network modules;
#  5. the package assembled, verified (../verify_package.py) and zipped.
#  6. with LH_ACCEPT_MSVC_LICENSE=1 (Microsoft's licence for its C runtime and SDK, accepted by whoever builds),
#     the DLSS bridge built by clang-cl against them (build_dlss.sh, needs xwin); without it, no DLSS.
set -euo pipefail
cd -- "$(dirname -- "$0")/../../.."
root=$PWD
work=$root/out/cross
mkdir -p "$work" dist

PYTHON_VERSION=3.14.10
PYTHON_ZIP=python-$PYTHON_VERSION-amd64.zip
PYTHON_SHA256=cc28026a650970cc1570bb127312f1f9634eb67abfe157ae6ca1acbbc627d091
MSYS2_PACKAGES=(crt-git headers-git libc++ libunwind compiler-rt winpthreads vulkan-headers vulkan-loader
                vulkan-memory-allocator sdl3 fmt boost robin-map xxhash zydis spirv-headers)  # FFmpeg: build_ffmpeg.sh

# ---- tools -------------------------------------------------------------------------------------------------------
tools=$work/tools
mkdir -p "$tools"
nixtool() {  # name package...: a link to that program from nixpkgs
    local name=$1; shift
    local path
    path=$(nix-shell -p "$@" --run "command -v $name" 2>/dev/null | tail -1)
    [[ -x $path ]] || { echo "cross: $name not found in nixpkgs" >&2; exit 1; }
    ln -sf "$path" "$tools/$name"
}
for t in clang clang++ ld.lld lld-link llvm-ar llvm-nm llvm-ranlib llvm-rc llvm-windres llvm-strip llvm-dlltool; do
    nixtool "$t" llvmPackages_22.clang-unwrapped llvmPackages_22.lld llvmPackages_22.llvm
done
nixtool glslang glslang
nixtool glslangValidator glslang
nixtool wine wineWow64Packages.stable
nixtool nasm nasm
# A host Python with pefile, for copy_dlls.py and verify_package.py.
hostpy=$(nix-shell -p 'python3.withPackages (p: [ p.pefile ])' --run 'command -v python3' 2>/dev/null | tail -1)
"$hostpy" -c 'import pefile' || { echo 'cross: no Python with pefile' >&2; exit 1; }

# ---- MSYS2 libraries (signatures checked) ------------------------------------------------------------------------
sysroot=$work/msys2
rm -rf "$sysroot"  # nothing left over from an earlier set of packages
python3 -I packaging/windows/cross/msys2_fetch.py "$work/msys2-cache" "$sysroot" "${MSYS2_PACKAGES[@]}"
clang64=$sysroot/clang64
resource=$work/resource
rm -rf "$resource" && mkdir -p "$resource/lib"
ln -s "$("$tools/clang" -print-resource-dir)/include" "$resource/include"
ln -s "$(ls -d "$clang64"/lib/clang/*/lib/windows | head -1)" "$resource/lib/windows"
python3 packaging/windows/cross/header_case.py "$clang64/include" "$work/header-case" gpu src third_party tools
export LH_LLVM=$tools LH_SYSROOT=$sysroot LH_RESOURCE=$resource LH_CASE=$work/header-case
PATH=$tools:$PATH bash packaging/windows/cross/build_ffmpeg.sh "$work" "$sysroot"

# ---- the engine --------------------------------------------------------------------------------------------------
for patch in gpu/patches/fsr-vulkan/*.patch; do
    git -C gpu/third_party/fsr-vulkan apply --reverse --check "$root/$patch" 2>/dev/null ||
        git -C gpu/third_party/fsr-vulkan apply "$root/$patch"
done
PATH=$tools:$PATH cmake -S gpu -B out/win -G Ninja -DCMAKE_TOOLCHAIN_FILE="$root/packaging/windows/cross/clang64.cmake" \
    -DCMAKE_BUILD_TYPE=RelWithDebInfo -DBB_PGO=off -DBB_LTO=OFF >/dev/null
PATH=$tools:$PATH ninja -C out/win bb-probe bb-gpu-capabilities bb-fg401-capabilities bb-play > out/win-build.log 2>&1 ||
    { grep -v '^\[' out/win-build.log | tail -40 >&2; echo 'cross: engine build failed (out/win-build.log)' >&2; exit 1; }

# ---- fsr4vk ------------------------------------------------------------------------------------------------------
if ! python3 scripts/fetch_fsr4vk.py --check --dir out/fsr4vk >/dev/null || [[ ! -d out/fsr4vk-build/src/.git ]]; then
    bash packaging/windows/build_fsr4vk.sh
fi

# ---- DLSS bridge (only with Microsoft's licence accepted) ---------------------------------------------------------
rm -f out/bbport_dlss.dll out/nvngx_dlss.dll out/nvngx_dlssg.dll out/NVIDIA-DLSS-LICENSE.txt
if [[ ${LH_ACCEPT_MSVC_LICENSE:-} == 1 ]]; then
    command -v xwin >/dev/null || cargo install -q --locked xwin --version 0.10.0
    bash packaging/windows/cross/build_dlss.sh "$work"
fi

# ---- Windows Python with PyInstaller, in Wine --------------------------------------------------------------------
export WINEPREFIX=$work/wine WINEDEBUG=-all XDG_RUNTIME_DIR=$work/xdg
mkdir -p -m 700 "$XDG_RUNTIME_DIR"
py=$work/python
if [[ ! -x $py/python.exe ]]; then
    [[ -f $work/$PYTHON_ZIP ]] || curl -sSfL -o "$work/$PYTHON_ZIP" "https://www.python.org/ftp/python/$PYTHON_VERSION/$PYTHON_ZIP"
    echo "$PYTHON_SHA256  $work/$PYTHON_ZIP" | sha256sum --quiet -c - || { echo 'cross: Python zip changed' >&2; exit 1; }
    rm -rf "$py" && mkdir -p "$py" && unzip -q "$work/$PYTHON_ZIP" -d "$py"
    python3 -m pip download -q --platform win_amd64 --python-version "${PYTHON_VERSION%.*}" --implementation cp \
        --only-binary=:all: -d "$work/wheels" pyinstaller pillow pefile pywin32-ctypes
    "$tools/wine" "$py/python.exe" -m pip install -q --no-index --find-links "$work/wheels" pyinstaller pillow pefile \
        2>&1 | grep -v XDG_RUNTIME_DIR || true
fi
winpath() { echo "Z:${1//\//\\}"; }
pyi() { "$tools/wine" "$py/python.exe" -m PyInstaller "$@" 2>&1 | grep -v XDG_RUNTIME_DIR || true; }
hidden=()
for module in argparse base64 bisect collections contextlib hashlib json re shutil struct tempfile \
              xml.etree.ElementTree ctypes.wintypes; do
    hidden+=(--hidden-import "$module")
done
excluded=()  # as package.sh: nothing of the launcher may open a connection, and without these nothing can
for module in socket _socket ssl _ssl _hashlib select selectors http urllib.request urllib.error xmlrpc ftplib \
              smtplib poplib imaplib socketserver webbrowser asyncio; do
    excluded+=(--exclude-module "$module")
done
rm -rf out/pyi-check out/pyi-check-work out/pyi-dist out/pyi-work
pyi --noconfirm --clean --log-level WARN --console --name launcher-runtime-check \
    --distpath "$(winpath "$root/out/pyi-check")" --workpath "$(winpath "$root/out/pyi-check-work")" \
    --specpath "$(winpath "$root/out/pyi-check-work")" --paths "$(winpath "$root/launcher")" "${excluded[@]}" \
    "$(winpath "$root/packaging/windows/check_launcher_runtime.py")"
"$tools/wine" out/pyi-check/launcher-runtime-check/launcher-runtime-check.exe 2>&1 | grep -v XDG_RUNTIME_DIR
pyi --noconfirm --clean --log-level WARN --windowed --name Bloodborne \
    --icon "$(winpath "$root/launcher/bloodborne.ico")" --distpath "$(winpath "$root/out/pyi-dist")" \
    --workpath "$(winpath "$root/out/pyi-work")" --specpath "$(winpath "$root/out/pyi-work")" \
    --paths "$(winpath "$root/scripts")" "${hidden[@]}" "${excluded[@]}" \
    --add-data "$(winpath "$root/launcher/assets");assets" "$(winpath "$root/launcher/bbport_launcher_win.py")"
[[ -f out/pyi-dist/Bloodborne/Bloodborne.exe ]] || { echo 'cross: the launcher was not frozen' >&2; exit 1; }
"$tools/wine" out/pyi-check/launcher-runtime-check/launcher-runtime-check.exe --launcher \
    "$(winpath "$root/out/pyi-dist/Bloodborne/Bloodborne.exe")" \
    "$(winpath "$root/packaging/windows/check_launcher_runtime.py")" 2>&1 | grep -v XDG_RUNTIME_DIR

# ---- the package -------------------------------------------------------------------------------------------------
dest=out/stage/lonehunter-windows
rm -rf out/stage && mkdir -p "$dest/bin" "$dest/launcher"
cp -r out/pyi-dist/Bloodborne/. "$dest/"
"$tools/llvm-strip" -o "$dest/Play Bloodborne.exe" out/win/bb-play.exe
cp launcher/bloodborne.ico launcher/bloodborne.png "$dest/launcher/"
for exe in bb-probe.exe bb-gpu-capabilities.exe bb-fg401-capabilities.exe; do
    "$tools/llvm-strip" --strip-debug -o "$dest/bin/$exe" "out/win/$exe"
done
# The CLANG64 DLLs the programs load (not the Vulkan loader: the graphics driver's in System32 is used).
"$hostpy" packaging/windows/cross/copy_dlls.py "$clang64/bin" "$dest/bin" \
    "$dest/bin/bb-probe.exe" "$dest/bin/bb-gpu-capabilities.exe" "$dest/bin/bb-fg401-capabilities.exe"
cp -r scripts patches "$dest/"
python3 packaging/windows/fetch_fsr411_dx12.py
cp out/fsr411-dx12/amd_fidelityfx_upscaler_dx12.dll "$dest/bin/"
python3 packaging/windows/fetch_fsr24_upscaling.py
mkdir -p "$dest/bin/fsr24"
cp out/fsr24/amd_fidelityfx_upscaler_dx12.dll out/fsr24/amd_fidelityfx_upscaler_vk.dll "$dest/bin/fsr24/"
python3 packaging/windows/fetch_fg401_dx12.py
cp out/fsr411-dx12/amd_fidelityfx_framegeneration_dx12.dll \
   out/fsr411-dx12/amd_fidelityfx_loader_dx12.dll out/fsr411-dx12/D3D12Core.dll "$dest/bin/"
python3 packaging/windows/fetch_fg402_sdk24.py
cp out/fsr24/amd_fidelityfx_framegeneration_dx12.dll "$dest/bin/fsr24/"
python3 packaging/windows/prepare_fsr4vk.py --stage "$dest/fsr4vk" --source-zip dist/fsr4vk-v0.4.3-amdfix-src.zip
python3 packaging/windows/fetch_fsr4_v07.py --dir out/fsr4_shaders
cp -r out/fsr4_shaders "$dest/"
mkdir -p "$dest/tools" && cp tools/legacy-cpu-plan.json "$dest/tools/"
cp run.py LICENSE README.md packaging/windows/README-Windows.txt packaging/windows/BB-Report-Tool.bat "$dest/"
mkdir -p "$dest/bin/LocalChalice" && cp data/local_chalice/catalog.bin "$dest/bin/LocalChalice/"
if [[ -f out/bbport_dlss.dll && -f out/nvngx_dlss.dll ]]; then
    cp out/bbport_dlss.dll out/nvngx_dlss.dll "$dest/bin/"
    if [[ -f out/nvngx_dlssg.dll ]]; then cp out/nvngx_dlssg.dll "$dest/bin/"; fi
    mkdir -p "$dest/licenses" && cp out/NVIDIA-DLSS-LICENSE.txt "$dest/licenses/"
    cp gpu/dlss_bridge/LICENSE.txt "$dest/licenses/bbport_dlss-LICENSE.txt"
else
    echo 'cross: no DLSS in this package (LH_ACCEPT_MSVC_LICENSE=1 builds it: build_dlss.sh)' >&2
fi
mkdir -p "$dest/licenses" "$dest/docs/benchmarks"
cp -r "$work/ffmpeg-licence" "$dest/licenses/FFmpeg"  # LGPL 2.1+: BUILD.txt names the source, which is in dist/
cp "$work"/ffmpeg-*.tar.xz dist/
cp packaging/windows/licenses/*.txt packaging/windows/licenses/AMD-FSR-SDK-*.md "$dest/licenses/"
cp data/local_chalice/LICENSE-BB.Chalices.Reborn.txt "$dest/licenses/"
cp launcher/assets/fonts/Cinzel-OFL.txt "$dest/licenses/Cinzel-OFL.txt"
cp launcher/assets/fonts/Inter-LICENSE.txt "$dest/licenses/Inter-OFL.txt"
# The licences of the MSYS2 packages whose DLLs are in the package (copy_dlls.py wrote their names).
"$hostpy" packaging/windows/cross/copy_dlls.py --licenses "$sysroot" "$dest/bin" "$dest/licenses/msys2"
cp docs/RX6000_OBJECT_MOTION.md docs/FSR41_WINDOWS.md docs/FSR411_WINDOWS.md docs/OBJECT_MOTION_CACHE.md \
   docs/ML_FRAME_GENERATION_WINDOWS.md docs/FSR24_UPSCALING.md docs/SDK24_ML_FG.md docs/SECURITY_REVIEW.md \
   third_party/MANIFEST.json "$dest/docs/"
cp docs/benchmarks/fsr411-vulkan-20261016.json docs/benchmarks/object-motion-cache-20261016.json \
   docs/benchmarks/fsr-sewer-20261016.json docs/benchmarks/fsr411-sharpen-warehouse-20261020.json \
   docs/benchmarks/ml-fg401-20261017.json docs/benchmarks/mlfg-sharpen-warehouse-20261020.json \
   docs/benchmarks/ml-fg401-profile.ini "$dest/docs/benchmarks/"
find "$dest" -name __pycache__ -prune -exec rm -r {} +
python3 scripts/package_files.py --write "$dest" "$(sed -n "s/^VERSION = '\(.*\)'$/\1/p" launcher/bbport_launcher_win.py)"
# The reviewed package or none.
"$hostpy" packaging/windows/verify_package.py "$dest"
rm -f dist/lonehunter-windows.zip
python3 -c "import shutil; shutil.make_archive('dist/lonehunter-windows', 'zip', 'out/stage')"
rm -rf dist/lonehunter-windows && cp -r "$dest" dist/lonehunter-windows
du -sh "$dest" dist/lonehunter-windows.zip
