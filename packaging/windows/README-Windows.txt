Lone Hunter 1.0.0 - Bloodborne for Windows, offline
====================================================

Lone Hunter is the Bloodborne PC port (bbport 1.9.8.6 by Super Medo) made to run fully offline:
neither the launcher nor the game ever connects to the internet. There is no online play, no
account, no update check and no download: everything the game needs is in this folder.

No game files are included. You need your own decrypted dump of Bloodborne, any retail edition
(US CUSA00900, EU CUSA00207, the Game of the Year editions such as CUSA03173, ...): the folder
with eboot.bin, sce_module, sce_sys, dvdroot_ps4, the 1.09 update copied over the base game.
Game version 1.09 is needed for the community patches (60/90/unlocked FPS, resolution,
effects); other versions run at 30 FPS.

Requirements
- Windows 10 (1903 or later) or Windows 11, 64-bit.
- An Intel Core of the 4th generation (Haswell, 2013) or newer, or an AMD Ryzen: the game uses
  instructions of the PS4's processor (AVX, BMI1, MOVBE, LZCNT). Intel 2nd and 3rd generation
  (Sandy and Ivy Bridge) run with translated instructions, best effort. On a processor without
  AVX (many Pentium and Celeron models) the game says what is missing.
- A Vulkan 1.3 graphics card with a current driver.
- About 6 GB of free memory commit (RAM + page file), 10 GB for 1440p/4K output.
  Nothing else: Python and the libraries are inside this folder. AMD's DirectX 12 FSR 4 and
  frame generation also need the Microsoft Visual C++ Redistributable 2015-2022 (x64), which
  most PCs already have; Lone Hunter does not download it.

Starting
- Bloodborne.exe opens the launcher. The first time, a short guide picks your game folder and
  the settings for your PC; then press PLAY. The "Play" page checks the game version, saves,
  graphics card and the FSR 4 files. The pages marked EXPERT in the side bar (All graphics,
  Game files, Cheats, Your PC, Advanced) appear with the "Expert view" switch at its bottom.
- Play Bloodborne.exe starts the game straight away with the settings saved in the launcher,
  without opening it (good for a desktop shortcut or "Add to Steam"). Bloodborne.exe --play
  does the same. The log goes to user\last_run.log.
- Launcher customization -> "Launcher language": English, Russian, Arabic, Spanish, Portuguese,
  French, German, Italian, Polish, Turkish, Chinese, Japanese, Korean (default: the Windows
  language).
- In the game, Insert (or L3+R3 on a gamepad) opens the port's menu (upscaler, resolution,
  effects). Keyboard: WASD move, arrows camera, Space Cross, Left Shift Circle, E Square,
  Q Triangle, 1/3 L1/R1, R/F L2/R2, Z/C L3/R3, I/K/J/L d-pad, Enter Options, Tab touchpad
  (left half), Backspace touchpad (right half). Xbox controllers: Back + d-pad left/right clicks
  the left/right touchpad half (gestures / key items), Back alone the left half.

Data
- Saves and shader caches: user\ next to Bloodborne.exe (the launcher can pick another folder).
- Settings: bbport.ini next to Bloodborne.exe; launcher options in %APPDATA%\lonehunter-launcher.
  At its first start Lone Hunter takes the original port's launcher options over once
  (%APPDATA%\bbport-launcher), without its online settings, account or password.
- Generated files (prepared game image, patches): out\.

Offline, and how to make sure of it
- Lone Hunter has no online code: the game's network calls always get "no connection", the
  launcher has no network module, and every third-party file in this folder was checked before it
  was included (docs\SECURITY_REVIEW.md, docs\MANIFEST.json).
- To have Windows enforce it as well, block both programs in Windows Defender Firewall. In an
  administrator PowerShell, in this folder:
    New-NetFirewallRule -DisplayName "Lone Hunter (launcher)" -Direction Outbound -Action Block -Program "$PWD\Bloodborne.exe"
    New-NetFirewallRule -DisplayName "Lone Hunter (game)" -Direction Outbound -Action Block -Program "$PWD\bin\bb-probe.exe"
  The game plays exactly the same with them.
- To check it yourself: start Resource Monitor (resmon.exe) -> Network, or Sysinternals TCPView,
  then the launcher and a game: Bloodborne.exe and bb-probe.exe never appear there.

Cheats
- The "Cheats" page (expert view) has cheats (never die, enemies do not see or hear you,
  Rally never fades, control the targeted enemy) and gameplay tweaks (no Rally, camera further
  away, no camera auto-rotation, run with less stick tilt, ragdoll physics, the Japanese/Asian
  button layout: Circle confirms and interacts, Cross cancels and dodges, and the button icons
  follow). They are game patches for 1.09, applied when the game starts.

Problems
- Help checks the game folder and this PC and has the known problems with their fixes; after a
  game that ended with an error it names the cause its log shows.
- Black screen at start: Help -> "Only a black screen" -> "Clear the shader cache", then start
  again (the first minutes stutter while the cache is rebuilt).
- Help -> "Save a report" makes a zip with the log, the settings without passwords and this PC's
  details, for whoever helps you. It stays on this PC: nothing is sent anywhere.
- "FSR 4 files missing" or "Reinstall the Windows package": a file of this folder is missing or
  was changed (an incomplete unpack, an antivirus). Unpack the zip again into a new folder and
  move user\ and bbport.ini over.

Upscaling
- FSR 3.1 works on every GPU. FSR 4 uses the files in fsr4_shaders\ (included, checked file by
  file); GPUs without the required shader features fall back to FSR 3.1 by themselves.
- FSR 4.1.1 (experimental): choose FSR 4.1.1 in Upscaler, then AMD DX12 or Vulkan (fsr4vk) on
  "All graphics", and press PLAY. AMD DX12 uses AMD's original runtime; Vulkan uses fsr4vk, built
  from its source for Lone Hunter (its source is published beside the zip). The game loads only
  that exact fsr4vk file. See docs\FSR411_WINDOWS.md.
- DLSS: NVIDIA GeForce RTX 20 series or newer with a current driver, when the package includes
  it (All graphics -> Upscaler -> DLSS). On other GPUs the option is greyed out.
- All graphics -> "Motion-vector cache (experimental)" is off by default. See
  docs\OBJECT_MOTION_CACHE.md.

Frame generation
- All graphics -> Frame generation offers AMD ML-FG 4.0.1 on a supported RX 9000, alongside
  FSR 3.1 and DLSS. Details and measurements: docs\ML_FRAME_GENERATION_WINDOWS.md.

Mods and patches
- Put each mod in its own folder under mods\ (dvdroot_ps4\..., or chr\, parts\, ... directly);
  enable and order them on "Mods & patches". The game files are never changed.
- Third-party patches: shadPS4/GoldHEN XML files for 1.09 in patches\.

Credits and licence
- Lone Hunter is a modified version of the Bloodborne Windows port by Super Medo
  (github.com/Supermedo/bloodborne_pc), itself built on bbport by deadinside28
  (github.com/deadinside28/bloodborne_pc) and the shadPS4 renderer. Its changes: online play,
  updates, downloads and the Discord status removed; fsr4vk built from source; every third-party
  file reviewed (docs\SECURITY_REVIEW.md).
- The full list of projects and patch authors is in README.md; the licences are in licenses\.
  The program is distributed under the GNU GPL v3 or later (licenses\GPL-3.0.txt).
