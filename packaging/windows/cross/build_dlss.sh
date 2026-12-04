#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-or-later
# The DLSS bridge (bbport_dlss.dll, gpu/dlss_bridge) built on Linux, as packaging/windows/build_dlss.sh does with
# Visual Studio: NVIDIA's static library nvsdk_ngx_s.lib is MSVC code, so the bridge is compiled by clang-cl and
# linked by lld-link (LLVM 22) against Microsoft's C runtime and Windows SDK, which xwin fetches from Microsoft's
# own Visual Studio manifest (each file's SHA-256 checked against it).
#
#   LH_ACCEPT_MSVC_LICENSE=1 build_dlss.sh WORK      (package.sh; needs LH_LLVM, LH_SYSROOT, xwin and git)
#
# Microsoft's licence for those libraries must be accepted by whoever builds: LH_ACCEPT_MSVC_LICENSE=1 says so.
# Without it nothing is fetched and the package is made without DLSS.
# Writes out/bbport_dlss.dll, out/nvngx_dlss.dll, out/nvngx_dlssg.dll and out/NVIDIA-DLSS-LICENSE.txt.
set -euo pipefail
work=$1
root=$(cd -- "$(dirname -- "$0")/../../.." && pwd)
DLSS_COMMIT=9981c6350dc58c0ce21f024fd65e31e851c31689  # github.com/NVIDIA/DLSS, tag v310.9.16 (third_party/MANIFEST.json)
NGX_LIB=lib/Windows_x86_64/x64/nvsdk_ngx_s.lib       # static CRT (/MT): no Visual C++ runtime to install
NGX_LIB_SHA256=7b9a5239c1145af5f645ab472aa066f9ea79db36ac819562312aae69d65f3765
CRT_VERSION=14.44.17.14 SDK_VERSION=10.0.26100

if [[ ${LH_ACCEPT_MSVC_LICENSE:-} != 1 ]]; then
    echo 'build_dlss: LH_ACCEPT_MSVC_LICENSE=1 not set (Microsoft licence for its C runtime and SDK): no DLSS' >&2
    exit 3
fi

# ---- Microsoft's C runtime and Windows SDK (headers and import libraries) --------------------------------------
xw=$work/xwin
if [[ ! -f $xw/.done-$CRT_VERSION-$SDK_VERSION ]]; then
    rm -rf "$xw"
    xwin --accept-license --arch x86_64 --variant desktop --crt-version "$CRT_VERSION" --sdk-version "$SDK_VERSION" \
        --cache-dir "$work/xwin-cache" splat --output "$xw" > "$work/xwin.log" 2>&1 ||
        { tail -20 "$work/xwin.log" >&2; exit 1; }
    touch "$xw/.done-$CRT_VERSION-$SDK_VERSION"
fi

# ---- NVIDIA's DLSS SDK at the pinned commit: headers, static library, runtime DLLs, licence ----------------------
git=$work/dlss-git sdk=$work/dlss-sdk
if [[ ! -d $git/.git ]]; then
    git clone -q --filter=blob:none --no-checkout https://github.com/NVIDIA/DLSS.git "$git"
fi
git -C "$git" cat-file -e "$DLSS_COMMIT^{commit}" 2>/dev/null || git -C "$git" fetch -q origin "$DLSS_COMMIT"
rm -rf "$sdk" && mkdir -p "$sdk"
git -C "$git" archive "$DLSS_COMMIT" include "$NGX_LIB" lib/Windows_x86_64/rel/nvngx_dlss.dll \
    lib/Windows_x86_64/rel/nvngx_dlssg.dll LICENSE.txt | tar -x -C "$sdk"
echo "$NGX_LIB_SHA256  $sdk/$NGX_LIB" | sha256sum --quiet -c - || { echo "build_dlss: $NGX_LIB changed" >&2; exit 1; }

# ---- the bridge ----------------------------------------------------------------------------------------------------
build=$work/dlss-bridge && rm -rf "$build" && mkdir -p "$build/include"
cp -r "$LH_SYSROOT/clang64/include/vulkan" "$LH_SYSROOT/clang64/include/vk_video" "$build/include/"  # Vulkan only
"$LH_LLVM/clang" --driver-mode=cl --target=x86_64-pc-windows-msvc /nologo /std:c++20 /O2 /MT /EHsc /GS /Brepro \
    /DNDEBUG /DNOMINMAX /DWIN32_LEAN_AND_MEAN \
    /imsvc "$xw/crt/include" /imsvc "$xw/sdk/include/ucrt" /imsvc "$xw/sdk/include/um" /imsvc "$xw/sdk/include/shared" \
    /I "$sdk/include" /I "$build/include" \
    "/clang:-ffile-prefix-map=$root=." /c "$root/gpu/dlss_bridge/bbport_dlss_bridge.cpp" /Fo"$build/bbport_dlss_bridge.obj"
"$LH_LLVM/lld-link" /nologo /dll /brepro /dynamicbase /highentropyva /nxcompat /guard:no /machine:x64 \
    /libpath:"$xw/crt/lib/x86_64" /libpath:"$xw/sdk/lib/um/x86_64" /libpath:"$xw/sdk/lib/ucrt/x86_64" \
    /out:"$build/bbport_dlss.dll" "$build/bbport_dlss_bridge.obj" "$sdk/$NGX_LIB" \
    kernel32.lib user32.lib advapi32.lib  # what Visual Studio links by default and nvsdk_ngx_s.lib uses
mkdir -p "$root/out"
cp "$build/bbport_dlss.dll" "$sdk/lib/Windows_x86_64/rel/nvngx_dlss.dll" "$sdk/lib/Windows_x86_64/rel/nvngx_dlssg.dll" \
    "$root/out/"
cp "$sdk/LICENSE.txt" "$root/out/NVIDIA-DLSS-LICENSE.txt"
echo "build_dlss: out/bbport_dlss.dll (sha256 $(sha256sum "$root/out/bbport_dlss.dll" | cut -c1-16)…), NVIDIA's DLLs"
