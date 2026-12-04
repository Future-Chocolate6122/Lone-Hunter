# Security review of the third-party components

Lone Hunter is meant to run with **no network connection at all**. Everything it needs is in the
package, and every third-party binary or data file in it was reviewed first. The list with hashes is
[`third_party/MANIFEST.json`](../third_party/MANIFEST.json); this file explains how each one was
checked and what was found. Reviewed on 2026-12-03.

## How each component was checked

1. **Source:** downloaded only from its publisher (AMD's GPUOpen, NVIDIA, Microsoft, Khronos) or, for
   community work, from the author's own repository, at a pinned release, tag or commit.
2. **Integrity:** SHA-256 of the download and of every file taken from it, compared with the pins the
   project already had and, where the publisher offers it, with a second official source.
3. **Signature:** Authenticode signatures checked with `osslsigncode`, offline, against the code-signing
   roots Windows trusts (`tools/security/roots/`, each checked by its fingerprint). The signed digest
   must match the file, and the chain must reach a trusted root at the signature's timestamp.
   Revocation lists cannot be fetched offline, so revocation is not checked.
4. **Network imports:** none of the DLLs may import a network library (`ws2_32`, `wsock32`, `mswsock`,
   `wininet`, `winhttp`, `urlmon`, `dnsapi`, `iphlpapi`, …), directly or delay-loaded.
5. **Embedded addresses:** URLs, host names and IPv4 addresses in the files' strings were listed.
6. **Built from source where possible**, instead of trusting someone else's binary.
7. **Data files:** shaders validated with Khronos' `spirv-val`, manifests parsed.

Steps 3 to 5 are done by [`tools/security/review_binaries.py`](../tools/security/review_binaries.py)
(read-only: nothing is executed).

## Results

| Component | Source | Signature | Network imports | Verdict |
|---|---|---|---|---|
| AMD FidelityFX SDK 2.3.0: FSR 4.1.1 DX12, ML frame generation, loader | AMD GPUOpen release (hash pinned) | AMD, valid | none | ✅ |
| D3D12Core.dll (Agility SDK 1.616.0) | In AMD's archive; **byte-identical** to Microsoft's NuGet package 1.616.0 | Microsoft, valid | none | ✅ |
| AMD FidelityFX SDK 2.4.0: upscaler DX12/Vulkan, frame generation DX12 | AMD GPUOpen repository, tag v2.4.0 (hash pinned) | AMD, valid | none | ✅ |
| fsr4vk 0.4.3 + AMD fix (FSR 4.1.1 on Vulkan) | **Built here from source** | (own build) | none | ✅ |
| FSR 4 v07 model assets | FireBurn/Q2RTX, pinned commit | (data) | (data) | ✅ |
| NVIDIA DLSS 310.9.16 runtime | NVIDIA/DLSS, tag v310.9.16 | NVIDIA, valid | none | ✅ |
| DLSS bridge `bbport_dlss.dll` | Our source (`gpu/dlss_bridge`), **built here** with clang-cl, reproducibly | (own build) | none | ✅ |
| MSYS2 CLANG64 libraries (SDL3, libc++, Zydis, xxHash, …) | repo.msys2.org, **every package's signature checked** | MSYS2 packagers (certified by MSYS2's master keys) | none | ✅ |
| FFmpeg 9.1 (video and sound decoding) | **Built here** from FFmpeg's release tarball: MSYS2's signed source package, SHA-256 pinned, FFmpeg's release signature checked | (own build) | none: built **without network**, protocol `file` only | ✅ |
| Windows Python 3.14.10 (the frozen launcher's runtime) | python.org, SHA-256 pinned | Python Software Foundation | the launcher is frozen **without** Python's network modules | ✅ |
| PyInstaller, Pillow, pefile | PyPI wheels | — | build tools, plus Pillow's DLLs in the launcher | ✅ |

The only URLs inside the signed DLLs are the certificate and revocation addresses of their own
signatures (DigiCert, Sectigo, Microsoft PKI). Windows itself may look these up when it checks a
signature; the DLLs do not contact them. `dxcompiler.dll` also contains links in its error messages;
it is in AMD's archive but **not** shipped.

### fsr4vk: from someone else's binary to our own build

The original port shipped an unsigned DLL from a community fork's release (0xCydral, a patched
fsr4vk 0.4.3), and the launcher could download it again. It was the highest-risk component: native
code from an individual, loaded into the game. What was done:

- The fork's source archive was compared with **upstream fsr4vk** (dvj5411, commit `7c04e51`). Apart
  from line endings, the only differences are the declared patch (`fsr4vk-descriptor-heaps.patch`: the
  descriptor heap flags AMD's Windows driver rejects, plus one log line) and the fork's build notes.
- The provider's source has no network code.
- It is now **built from that source** by
  [`packaging/windows/build_fsr4vk.sh`](../packaging/windows/build_fsr4vk.sh). It uses the MinGW-w64 GCC
  of the distribution and Khronos' own Vulkan headers and loader export list, all pinned. Upstream's
  own checks pass (frozen inputs, AMD64 exports, asset identities).
- Our DLL has the same five exports and the same Vulkan imports as the fork's, and imports only
  `kernel32.dll`, `msvcrt.dll` and `vulkan-1.dll`. ASLR (high entropy) and NX are on.
- The build is **reproducible**: from any folder it gives the same file (SHA-256 `c14c3120…`). The
  script fixes what made it differ: upstream's random staging folder, GCC's random seed, the PE time
  stamp, the image base the linker derived from the output path, and the import library's name. That
  hash is pinned in `scripts/fetch_fsr4vk.py` and compiled into the engine
  (`gpu/shim/bbport_fsr4vk_manifest.h`), which refuses any other `fsr4vk` DLL.
- The package also carries the exact source it was built from (`fsr4vk-v0.4.3-amdfix-src.zip`), as the
  GPL asks.

### FSR 4 v07 assets

These are compute shaders and model weights generated by Q2RTX from AMD's MIT-licensed FSR 4 source
(see `LICENSE-FSR4-v07.txt`). They run on the GPU and cannot open connections. All 170 SPIR-V modules
pass `spirv-val`, and the six manifests are valid JSON. The launcher used to download them at run
time **without** a hash check. Now they are pinned file by file in
[`packaging/windows/fsr4-v07.json`](../packaging/windows/fsr4-v07.json) and always included.

### Building the package on Linux (packaging/windows/cross)

The package can be built without Windows. The libraries the engine links come from MSYS2's CLANG64 repository as on
Windows, but each package is accepted only when its detached signature verifies with MSYS2's keyring the way
`pacman` checks it (`msys2_fetch.py`): the five master keys in `msys2-trusted` are the roots, a packager's key is
valid when they certified it, and keys in `msys2-revoked` are refused. The compiler is LLVM 22 from nixpkgs (MSYS2's
libc++ needs clang 21 or newer). The launcher is frozen by PyInstaller running in Wine with python.org's Windows
Python, pinned by SHA-256, whose binaries are signed by the Python Software Foundation. The launcher is frozen
without `_socket`, `select`, `_ssl` and `_hashlib`, so it carries neither OpenSSL's `libssl` nor its `libcrypto`
(`hashlib` uses Python's own SHA-256, SHA-1 and BLAKE2). Tk needs Tcl, whose DLL has a `socket` command of its own;
the launcher hides that command when it starts (`hide_tcl_socket`). `verify_package.py` then checks every DLL that
ends up in the package, the MSYS2 ones included: only Python's and Tcl's DLLs may import Winsock, for the reasons
above, and the package is refused if any other file does.

### FFmpeg: built without network

MSYS2's FFmpeg is built with nearly every option: its network protocols and some forty external libraries. Shipped
as it was, it brought about a hundred DLLs into the package, several of them network libraries that import Winsock
(curl, GnuTLS, OpenSSL, libssh, libssh2, SRT, RTMP, GLib/GIO). The game only decodes its own local videos and sounds
(H.264, HEVC, AAC), so Lone Hunter builds FFmpeg itself (`packaging/windows/cross/build_ffmpeg.sh`):

- **Source checked twice** (`ffmpeg_source.py`): MSYS2's source package for the same FFmpeg, its signature checked
  like the binary packages; inside it FFmpeg's unmodified release tarball, its SHA-256 pinned
  (`1a4d394a…`, the same as in MSYS2's signed PKGBUILD) and its signature checked against FFmpeg's release
  signing key (`FCF986EA15E6E293A5644F10B4322F04D67658D8`, in the repository and named in that PKGBUILD).
- **Options:** `--disable-network`, no protocol but `file`, `--disable-autodetect` (no external library at all),
  no encoder, muxer, device, filter or hardware acceleration. Every decoder, demuxer and parser built into FFmpeg
  itself stays. LGPL 2.1 or later (`licenses/FFmpeg`: licence and exact options); the source tarball is published
  beside the package.
- **Result:** five DLLs (`avcodec`, `avformat`, `avutil`, `swresample`, `swscale`) that import only `KERNEL32`,
  `bcrypt` (random numbers) and the C runtime. The package's DLLs from MSYS2 went from 109 to 11, and none of them
  imports a network library.

The video player still opens media with `protocol_whitelist=file` (`avplayer_source.cpp`): two independent layers.

### DLSS

NVIDIA's DLLs (`nvngx_dlss.dll`, `nvngx_dlssg.dll`) come from NVIDIA/DLSS at the pinned commit, are signed by NVIDIA,
match `third_party/MANIFEST.json` and import no network library. Over-the-air DLSS updates are opt-in through
`NVSDK_NGX_UpdateFeature`, which the bridge never calls.

The bridge `bbport_dlss.dll` is our own code (MIT, `gpu/dlss_bridge`). It links NVIDIA's static library
`nvsdk_ngx_s.lib`, which is MSVC code, so it is built (`packaging/windows/cross/build_dlss.sh`) by clang-cl and
lld-link against Microsoft's C runtime 14.44 and Windows SDK 10.0.26100, which `xwin` takes from Microsoft's Visual
Studio manifest with each file's SHA-256 checked. Microsoft's licence for those libraries is accepted by whoever
builds (`LH_ACCEPT_MSVC_LICENSE=1`); without it the package is made without DLSS.

- `nvsdk_ngx_s.lib`: taken from the pinned commit with git (its object ID is part of the commit) and its SHA-256
  pinned (`7b9a5239…`).
- The bridge imports only `KERNEL32`, `ADVAPI32` (NVIDIA's library reads its driver's registry keys) and `USER32`,
  exports only `BbDlssGetApi`, has ASLR (high entropy) and NX, and contains no web address. It uses the static C
  runtime (`/MT`): no Visual C++ runtime to install.
- The build is **reproducible**: two builds in different folders give the same file (SHA-256 `776ca194…` with
  LLVM 22.1.8, CRT 14.44.17.14 and SDK 10.0.26100).
- NVIDIA's library checks the signature of the DLSS DLL it loads with Windows' own `WinVerifyTrust`. Windows may
  then look up the certificate's revocation list, as for any signed file; the game does not. The firewall rules in
  `README-Windows.txt` block that too.

## What a review cannot do

The AMD, NVIDIA and Microsoft DLLs are closed source. The review proves that they are the genuine
files (hash and signature), that they import no network library and that they embed no addresses of
their own. It cannot prove what the code inside does. Two more layers cover that:

- the game's own code paths that could open connections are gone (online play, updates, downloads,
  Discord);
- the firewall rule in the README blocks the game and the launcher completely, whatever any
  component tries.

## Reproducing the review

```bash
pip install pefile && apt-get install osslsigncode spirv-tools
python tools/security/review_binaries.py <folder or files> --json report.json
for f in fsr4_shaders/*.spv; do spirv-val --target-env vulkan1.3 "$f"; done
```
