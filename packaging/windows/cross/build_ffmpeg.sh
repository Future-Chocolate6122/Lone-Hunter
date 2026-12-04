#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-or-later
# Lone Hunter's own FFmpeg for Windows: the game only decodes its local videos and sounds (avplayer, ajm), so this
# FFmpeg has every decoder, demuxer and parser built into FFmpeg itself and nothing else:
#   - no network: --disable-network, and no protocol but file;
#   - no external library (--disable-autodetect): no TLS, curl, ssh, srt, rtmp, glib, ... which MSYS2's FFmpeg
#     loads (about a hundred DLLs, several of them network libraries);
#   - no encoder, muxer, device or filter (the game never writes media).
# LGPL 2.1 or later (no --enable-gpl, no non-free part). Installed into the MSYS2 sysroot in place of MSYS2's.
#
#   build_ffmpeg.sh WORK SYSROOT     (package.sh; needs LH_LLVM, LH_RESOURCE and nasm)
set -euo pipefail
work=$1 sysroot=$2
here=$(cd -- "$(dirname -- "$0")" && pwd)
src=$work/ffmpeg-src build=$work/ffmpeg-build
python3 -I "$here/ffmpeg_source.py" "$work/msys2-cache" "$src"
version=$(sed -n "s/^VERSION = '\(.*\)'$/\1/p" "$here/ffmpeg_source.py")
config=(--prefix=/clang64 --target-os=mingw32 --arch=x86_64 --enable-cross-compile
        --cc="$LH_LLVM/clang --target=x86_64-w64-windows-gnu --sysroot=$sysroot/clang64 -resource-dir $LH_RESOURCE"
        --ld="$LH_LLVM/clang --target=x86_64-w64-windows-gnu --sysroot=$sysroot/clang64 -resource-dir $LH_RESOURCE -fuse-ld=lld -rtlib=compiler-rt -unwindlib=libunwind"
        --ar="$LH_LLVM/llvm-ar" --ranlib="$LH_LLVM/llvm-ranlib" --nm="$LH_LLVM/llvm-nm" --strip="$LH_LLVM/llvm-strip"
        --windres="$LH_LLVM/llvm-windres" --host-cc=cc --x86asmexe=nasm --pkg-config=false
        --enable-shared --disable-static --disable-debug
        --disable-autodetect --disable-network --disable-protocols --enable-protocol=file
        --disable-programs --disable-doc --disable-avdevice --disable-avfilter --disable-encoders --disable-muxers
        --disable-hwaccels --disable-devices --disable-filters)
stamp=$(printf '%s\n' "$version" "${config[@]}" | sha256sum | cut -c1-16)
if [[ ! -f $build/.done-$stamp ]]; then
    rm -rf "$build" && mkdir -p "$build"
    tar -xf "$src/ffmpeg-$version.tar.xz" -C "$build" --strip-components=1
    (cd "$build" && ./configure "${config[@]}" > configure.log 2>&1) ||
        { tail -n 30 "$build/configure.log" >&2; exit 1; }
    make -C "$build" -j"$(nproc)" DLLTOOL="$LH_LLVM/llvm-dlltool" > "$build/make.log" 2>&1 || { tail -30 "$build/make.log" >&2; exit 1; }
    touch "$build/.done-$stamp"
fi
make -C "$build" install DLLTOOL="$LH_LLVM/llvm-dlltool" DESTDIR="$sysroot" > /dev/null
# The licence and the exact configuration, for the package (LGPL: the source is ffmpeg-VERSION.tar.xz in dist/).
lic=$work/ffmpeg-licence && rm -rf "$lic" && mkdir -p "$lic"
cp "$build/LICENSE.md" "$build/COPYING.LGPLv2.1" "$lic/"
{
    echo "FFmpeg $version, unmodified source ffmpeg-$version.tar.xz (SHA-256 $(sha256sum "$src/ffmpeg-$version.tar.xz" | cut -d' ' -f1)),"
    echo "signed by FFmpeg's release key FCF986EA15E6E293A5644F10B4322F04D67658D8, built by Lone Hunter's"
    echo "packaging/windows/cross/build_ffmpeg.sh with:"
    printf '  %s\n' "${config[@]}" | sed "s|$sysroot|SYSROOT|g; s|$LH_LLVM|LLVM|g; s|$LH_RESOURCE|RESOURCE|g"
} > "$lic/BUILD.txt"
cp "$src/ffmpeg-$version.tar.xz" "$work/"
echo "build_ffmpeg: FFmpeg $version without network installed into $sysroot/clang64"
