#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-or-later
# Builds the fsr4vk provider (FSR 4.1.1 on Vulkan, amd_fidelityfx_upscaler_vk.dll) from source, instead of
# shipping a binary built by someone else (docs/SECURITY_REVIEW.md, "fsr4vk").
#
#   bash packaging/windows/build_fsr4vk.sh [OUT_DIR]        (default: out/fsr4vk)
#
# Source: fsr4vk v0.4.3 (github.com/dvj5411/fsr4vk, GPLv3; AMD's shader and model data are MIT), commit
# 7c04e51, plus fsr4vk/fsr4vk-descriptor-heaps.patch (the fix for AMD's Windows driver, from 0xCydral's
# source release; checked to be the only change). Vulkan headers and the vulkan-1.dll import list come
# from Khronos' own repositories at v1.4.357. Every input is pinned by commit or SHA-256.
#
# Needs: git, python3, zstd and a MinGW-w64 GCC cross compiler (Ubuntu: g++-mingw-w64-x86-64-posix,
# binutils-mingw-w64-x86-64, zstd; GCC 13). The build is reproducible: the same inputs and compiler give
# the same DLL, whose SHA-256 is pinned in scripts/fetch_fsr4vk.py (FILES), and the engine loads only that
# file (gpu/shim/bbport_fsr4vk_manifest.h). The script stops when the result differs.
set -euo pipefail
cd -- "$(dirname -- "$0")/../.."
root=$PWD
out=${1:-$root/out/fsr4vk}
work=$root/out/fsr4vk-build

FSR4VK_URL=https://github.com/dvj5411/fsr4vk
FSR4VK_COMMIT=7c04e511195bf4420a060d64df84d625a37457e0
PATCH=$root/packaging/windows/fsr4vk/fsr4vk-descriptor-heaps.patch
PATCH_SHA256=3123782ab7029822b99298e0bb5bdd01055d11e09db63d8c3c0b2962f58b7c17
HEADERS_URL=https://github.com/KhronosGroup/Vulkan-Headers
HEADERS_COMMIT=e3b1eec08173d6b825cd3ac88c885a63b621504a   # tag v1.4.357
LOADER_URL=https://github.com/KhronosGroup/Vulkan-Loader
LOADER_COMMIT=5f157b62e333c63260d05d81bf66faa216ab0fb8    # tag v1.4.357

for tool in git python3 zstd x86_64-w64-mingw32-dlltool x86_64-w64-mingw32-windres x86_64-w64-mingw32-strip; do
    command -v "$tool" >/dev/null || { echo "build_fsr4vk: need $tool" >&2; exit 1; }
done
cxx=$(command -v x86_64-w64-mingw32-g++-posix || command -v x86_64-w64-mingw32-g++ || true)
cc=$(command -v x86_64-w64-mingw32-gcc-posix || command -v x86_64-w64-mingw32-gcc || true)
[[ -n $cxx && -n $cc ]] || { echo 'build_fsr4vk: need the MinGW-w64 GCC cross compiler' >&2; exit 1; }
echo "$PATCH_SHA256  $PATCH" | sha256sum --quiet -c - || { echo 'build_fsr4vk: patch changed' >&2; exit 1; }

checkout() {  # url commit dir: a clean checkout of exactly that commit
    local url=$1 commit=$2 dir=$3
    if [[ ! -d $dir/.git ]]; then
        git init -q "$dir"
        git -C "$dir" remote add origin "$url"
    fi
    git -C "$dir" fetch -q --depth 1 origin "$commit"
    git -C "$dir" checkout -q --force "$commit"
    git -C "$dir" clean -qfdx
    [[ $(git -C "$dir" rev-parse HEAD) == "$commit" ]] || { echo "build_fsr4vk: $url is not at $commit" >&2; exit 1; }
}

rm -rf "$work"
mkdir -p "$work/shim" "$work/sdk/include" "$work/lib"
checkout "$FSR4VK_URL" "$FSR4VK_COMMIT" "$work/src"
checkout "$HEADERS_URL" "$HEADERS_COMMIT" "$work/Vulkan-Headers"
checkout "$LOADER_URL" "$LOADER_COMMIT" "$work/Vulkan-Loader"
git -C "$work/src" apply "$PATCH"
# Upstream's build checks that the tree is clean: the patch becomes a local commit.
git -C "$work/src" -c user.name=lonehunter -c user.email=build@localhost commit -qam 'AMD descriptor heap fix'

cp -r "$work/Vulkan-Headers/include/vulkan" "$work/Vulkan-Headers/include/vk_video" "$work/sdk/include/"
# A relative name: dlltool puts it into the import library's symbol names, which end up in the DLL.
(cd "$work" && x86_64-w64-mingw32-dlltool -d Vulkan-Loader/loader/vulkan-1.def -D vulkan-1.dll -l lib/libvulkan-1.dll.a)
# Upstream's script calls the plain tool names: the POSIX-thread compilers under those names, made
# reproducible. Upstream stages its inputs in a random folder (mapped to one name here), GCC's random seed is
# fixed, and the linker writes no time stamp and no image base derived from the output path (ASLR stays on).
wrapper() {  # name compiler: a small script, never a link (writing to a link would overwrite the compiler)
    rm -f "$work/shim/x86_64-w64-mingw32-$1"
    {
        echo '#!/bin/sh'
        echo 'stage='
        echo 'for arg in "$@"; do'
        echo "    case \$arg in *'/frozen-'*) stage=\$(printf '%s\\n' \"\$arg\" | sed -n 's|^\\(-[A-Za-z]*\\)\\{0,1\\}\\(.*/frozen-[A-Za-z0-9]*\\).*|\\2|p'); break;; esac"
        echo 'done'
        echo "exec '$2' \"\$@\" -frandom-seed=fsr4vk \${stage:+-ffile-prefix-map=\$stage=/fsr4vk} -Wl,--no-insert-timestamp -Wl,--disable-auto-image-base"
    } > "$work/shim/x86_64-w64-mingw32-$1"
    chmod +x "$work/shim/x86_64-w64-mingw32-$1"
}
wrapper g++ "$cxx"
wrapper gcc "$cc"
ln -sf "$(command -v x86_64-w64-mingw32-windres)" "$work/shim/x86_64-w64-mingw32-windres"
ln -sf "$(command -v x86_64-w64-mingw32-strip)" "$work/shim/x86_64-w64-mingw32-strip"

(cd "$work/src" && PYTHONHASHSEED=0 SOURCE_DATE_EPOCH=1700000000 PATH="$work/shim:$PATH" VULKAN_SDK="$work/sdk" \
    FSR4_VULKAN_IMPORT_LIBRARY="$work/lib/libvulkan-1.dll.a" FSR4_EMBED_ASSETS="$work/src/assets/general" \
    FSR4_PROVIDER_OUTPUT_DIR="$work/provider" bash tools/build-vulkan-provider-windows.sh)

rm -rf "$out"
mkdir -p "$out/LICENSES"
cp "$work/provider/amd_fidelityfx_upscaler_vk.dll" "$out/"
cp "$work/src/LICENSES/GPL-3.0.txt" "$work/src/LICENSES/AMD-FidelityFX-SDK-MIT.md" "$out/LICENSES/"
cp "$work/src/third_party/zstd/LICENSE" "$out/LICENSES/Zstandard-BSD.txt"
cp "$PATCH" "$out/"
cat > "$out/SOURCE.txt" <<EOF
fsr4vk v0.4.3 (GPLv3 provider, MIT AMD FidelityFX data), built for Lone Hunter from source:
  $FSR4VK_URL at commit $FSR4VK_COMMIT
  plus fsr4vk-descriptor-heaps.patch (beside this file): it drops the variable descriptor count flag from the
  three heap bindings, which AMD's Windows driver does not accept.
Vulkan headers: $HEADERS_URL at $HEADERS_COMMIT; import list: $LOADER_URL at $LOADER_COMMIT.
Licenses: LICENSES/ (GPLv3 for the provider).
EOF
# The result must be the pinned one (scripts/fetch_fsr4vk.py FILES: the DLL and the licenses).
python3 "$root/scripts/fetch_fsr4vk.py" --check --dir "$out" || {
    echo 'build_fsr4vk: the result differs from the pinned SHA-256 (another compiler version?)' >&2; exit 1; }
echo "fsr4vk built from source and verified: $out/amd_fidelityfx_upscaler_vk.dll"
