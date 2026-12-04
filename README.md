# Lone Hunter: Bloodborne for Windows, offline

**Lone Hunter is the Bloodborne PC port made to run fully offline.** It is a modified version of
[Bloodborne for Windows](https://github.com/Supermedo/bloodborne_pc) by Supermedo (bbport 1.9.8.6):
the same game, graphics and launcher, without any network connection. Neither the launcher nor the
game ever connects to the internet: there is no online play, no account, no update check and no
download. Everything the game needs is in the package, and every third-party file in it was
reviewed before it was included ([docs/SECURITY_REVIEW.md](docs/SECURITY_REVIEW.md)).

The original PlayStation 4 game runs directly on your PC: its own x86-64 code runs natively, and
the graphics are translated to Vulkan.

> **No game files are included.** You need your own decrypted dump of Bloodborne, any retail
> edition (US CUSA00900, EU CUSA00207, the Game of the Year editions such as CUSA03173, ...), as
> SELF or plain ELF files. Version 1.09 is needed for the community patches (60/90/unlocked FPS,
> resolution, effects); other versions run at 30 FPS.
> This project is not affiliated with Sony Interactive Entertainment or FromSoftware.

## What is different from the original port

| | Original port | Lone Hunter |
|---|---|---|
| Online play, Seamless co-op, accounts, sign-in, party codes | yes | **removed** (from the launcher and the game) |
| Launcher updates, other versions, beta channel | yes | **removed** |
| Downloads at run time (FSR 4 files, fsr4vk) | yes | **none**: all in the package |
| Discord status, Discord/forum/website buttons and links | yes | **removed** |
| fsr4vk (FSR 4.1.1 on Vulkan) | binary from a community release | **built from source**, reproducibly, and pinned in the engine |
| FFmpeg (videos) | MSYS2's, with its network protocols and ~100 DLLs | **built without network**, 5 DLLs, from its signed source |
| Third-party DLLs | pinned by hash | pinned by hash, **reviewed** (signature, imports, embedded addresses), checked at packaging |

The game's own network calls always get the console's "no connection" answer, as when the PS4's
cable is unplugged. Everything else (graphics, upscalers, frame generation, mods, patches, saves,
backups, controls, the in-game menu, trophies) works as in bbport 1.9.8.6.

## Features

- **Launcher with every setting in one window**, in 13 languages, with a simple and an expert view.
- **Guided first start:** checks your game files (a clean 1.09 `eboot.bin`, a complete folder) and
  your PC, sets the picture for your hardware and your goal, sets up keyboard or controller and
  brings your characters along.
- **Your goal instead of graphics jargon:** Smooth (up to 120 FPS), Balanced or Quiet.
- **Saves from other versions:** characters from shadPS4, Awaken's port or a PS4 export are found
  and imported (your own saves are backed up first). The original port's launcher settings are
  taken over once, without its online settings or password.
- **Help page:** checks your installation and shows the fix for each problem step by step;
  "Save a report" makes a zip for whoever helps you, and sends nothing anywhere.
- **NVIDIA DLSS** on GeForce RTX cards, **AMD FSR 3.1, FSR 4 and FSR 4.1.1**, native TAA.
- **AMD ML-FG 4.0.1** on supported RX 9000 GPUs, alongside FSR 3.1 and DLSS frame generation.
- **Unlocked frame rate** with a frame cap, or 30/60/90 FPS; output from 720p to 4K.
- **Cheats page**, game effects on and off, field of view from 30 to 90 degrees.
- **Mods and third-party patches**, loaded without changing your game files; **DLC** from your dump.
- **Controller and keyboard and mouse**, remappable ([docs/INPUT.md](docs/INPUT.md)).

## Requirements

- Windows 10 (1903 or later) or Windows 11, 64-bit
- An Intel Core 4th generation (Haswell, 2013) or newer, or an AMD Ryzen (AVX, BMI1, MOVBE,
  LZCNT); Intel 2nd and 3rd generation run with translated instructions, best effort
- A graphics card with Vulkan 1.3 and a current driver
- About 6 GB of free memory (RAM + page file), 10 GB for 1440p or 4K output

## How to play

1. Unpack `lonehunter-windows.zip` anywhere.
2. Start `Bloodborne.exe`. The first time, a short guide checks your game folder (the one with
   `eboot.bin`) and your PC, and sets the picture for your hardware.
3. Press **PLAY**.

In the game, **Insert** (or **L3+R3** on a controller) opens the settings menu. The package's
[README-Windows.txt](packaging/windows/README-Windows.txt) has the details (DLC, keyboard, data
folders, upscalers).

## Offline, and how to check it

- **The code:** the online, update and download code is gone, not switched off. The engine has no
  socket, HTTP or TLS code and links no network library; the launcher imports no network module and
  is frozen without Python's. `tests/test_no_network.py` checks all of it (and fails on the original
  port).
- **The package:** `packaging/windows/verify_package.py` refuses to make a zip whose third-party files
  differ from [third_party/MANIFEST.json](third_party/MANIFEST.json), or in which any program or
  library imports a network library without a documented reason.
- **On your PC:** block `Bloodborne.exe` and `bin\bb-probe.exe` in Windows Defender Firewall (the
  commands are in README-Windows.txt); the game plays the same. Resource Monitor or TCPView shows
  that neither ever opens a connection.

## Building from source

The package is built on Linux (any distribution with nix), cross-compiled for Windows:

```bash
LH_ACCEPT_MSVC_LICENSE=1 bash packaging/windows/cross/package.sh
```

`LH_ACCEPT_MSVC_LICENSE=1` means that you accept Microsoft's licence for the Visual C++ runtime and Windows SDK
libraries the DLSS bridge is built with; leave it out for a package without DLSS. While it builds it needs network
access to repo.msys2.org, www.python.org, PyPI and github.com (and Microsoft's download servers for DLSS). It:

1. fetches MSYS2's CLANG64 libraries, each package's signature checked with MSYS2's keyring;
2. builds FFmpeg without network from its signed source;
3. cross-compiles the engine with LLVM;
4. builds fsr4vk and the DLSS bridge from source, both reproducibly;
5. freezes the launcher with python.org's Windows Python (in Wine), without Python's network modules;
6. verifies the package (`verify_package.py`) and zips it.

It writes `dist/lonehunter-windows.zip` and, beside it, the sources of fsr4vk and FFmpeg.

The original port's Windows build scripts (`build.sh` and `packaging/windows/package.sh` in MSYS2,
`packaging/windows/build_dlss.sh` with Visual Studio) are kept for reference but are not Lone Hunter's build: they
use MSYS2's own FFmpeg, which brings network libraries, so `verify_package.py` refuses their package.

## Credits

Lone Hunter is built on the work of others; only the offline changes are its own, and its emblem, a brushed rune after the Hunter's Mark drawn from scratch by `tools/emblem/make_emblem.py`.

The Windows port by [Supermedo](https://github.com/Supermedo) (Mohammed Albarghouthi) is built on
[bbport](https://github.com/deadinside28/bloodborne_pc), the native Linux port of Bloodborne by
deadinside28, and on the [shadPS4](https://github.com/shadps4-emu/shadPS4) renderer. The original
README is in [docs/original-readme](docs/original-readme/README.md).

The original port's online play (removed here) used the network, NP and shadNet code of shadPS4
0.20, put together by **Awaken** ([BloodBorneButPc](https://github.com/Awakenchan/BloodBorneButPc)),
and Seamless co-op was **BBSC: Yharnam Together** by **CLSAMG22**. Lone Hunter keeps BBSC's item
names (`scripts/bbsc_items.py`) so that characters brought from Seamless co-op load with the game's
own bells.

The low-VRAM profile for 4 GB graphics cards comes from the 4 GB mod by **fixdag** and **bashiku**.

Also used: [FSR-Vulkan](https://github.com/FireBurn/FSR-Vulkan) and the AMD FidelityFX SDK (FSR), FSR 4
assets from [FireBurn/Q2RTX](https://github.com/FireBurn/Q2RTX), [fsr4vk](https://github.com/dvj5411/fsr4vk),
the DLSS bridge adapted from [IFreemz/shadPS4-Bloodborne-DLSS-FSR](https://github.com/IFreemz/shadPS4-Bloodborne-DLSS-FSR),
the [NVIDIA DLSS SDK](https://github.com/NVIDIA/DLSS) (`nvngx_dlss.dll` under NVIDIA's license),
[LibAtrac9](https://github.com/Thealexbarney/LibAtrac9), [SDL3](https://github.com/libsdl-org/SDL),
[FFmpeg](https://ffmpeg.org), [Dear ImGui](https://github.com/ocornut/imgui),
[sirit](https://github.com/shadps4-emu/sirit), [magic_enum](https://github.com/Neargye/magic_enum),
[miniz](https://github.com/richgel999/miniz), [xbyak](https://github.com/herumi/xbyak),
[Vulkan Memory Allocator](https://github.com/GPUOpen-LibrariesAndSDKs/VulkanMemoryAllocator),
[MSYS2](https://www.msys2.org) / [LLVM](https://llvm.org), [PyInstaller](https://pyinstaller.org)
and [Pillow](https://python-pillow.org). Game patches by Kyo, Lance McDonald, auser1337,
illusion, emoose and the Bloodborne community.

NVIDIA, GeForce RTX and DLSS are trademarks of NVIDIA Corporation.

## License

The port's own code is GNU GPL v2 or later ([LICENSE](LICENSE)). Some parts are GPL v3 or later:
the FSR 4.1 launcher files (`launcher/bbport_fsr41*.py`, `launcher/bbport_fsr412.py`,
`launcher/bbport_driver_runtime.py`) and fsr4vk. The program built from them together is therefore
distributed under the GNU GPL v3 or later (`licenses\GPL-3.0.txt` in the download). Third-party
components keep their own licenses (see `licenses\` in the download). Lone Hunter is a modified
version of Supermedo's port: the changes are listed above and in the repository's history.
