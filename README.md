<p align="center">
  <img src="launcher/assets/emblem.png" alt="Emblema de Lone Hunter" width="130">
</p>

<h1 align="center">Lone Hunter</h1>

<p align="center">
  <b>Bloodborne en tu PC, sin conexión a internet</b><br>
  La alternativa offline al launcher de Supermedo
</p>

<p align="center">
  Windows 10/11 · Vulkan 1.3 · NVIDIA DLSS · AMD FSR 4 · 13 idiomas · GPL v3
</p>

<p align="center">
  <a href="#cómo-jugar">Cómo jugar</a> ·
  <a href="#requisitos">Requisitos</a> ·
  <a href="#qué-cambia-respecto-al-port-original">Qué cambia</a> ·
  <a href="#compilar-desde-el-código-fuente">Compilar</a> ·
  <a href="#licencias">Licencias</a>
</p>

---

**Lone Hunter** es el port de Bloodborne para PC preparado para funcionar **sin ninguna conexión de red**: el mismo
juego, los mismos gráficos y el mismo launcher, pero sin juego online, cuentas, actualizaciones ni descargas. Todo lo
que necesita el juego va en el paquete, y cada archivo de terceros se ha revisado antes de incluirlo
([docs/SECURITY_REVIEW.md](docs/SECURITY_REVIEW.md)).

Es una versión modificada de [Bloodborne for Windows](https://github.com/Supermedo/bloodborne_pc) de Supermedo
(bbport 1.9.8.6). El juego original de PlayStation 4 se ejecuta directamente en tu PC: su propio código x86-64 corre
de forma nativa y los gráficos se traducen a Vulkan.

> [!IMPORTANT]
> **No incluye el juego.** Necesitas tu propio volcado desencriptado de Bloodborne, de cualquier edición (EE. UU.
> CUSA00900, Europa CUSA00207, las ediciones Game of the Year como CUSA03173…), en SELF o ELF. Para los parches de
> la comunidad (60/90 FPS o sin límite, resolución, efectos) hace falta la versión 1.09; las demás funcionan a
> 30 FPS. Este proyecto no está afiliado a Sony Interactive Entertainment ni a FromSoftware.

## ¿Por qué una versión offline?

El launcher original incluye juego online, Seamless co-op, inicio de sesión, actualizaciones automáticas,
descargas durante la ejecución y estado de Discord. Todo eso implica conexiones de red desde tu PC. Lone Hunter
es para quien quiere jugar solo, sin cuentas y con la seguridad de que nada sale de su equipo:

- **El código de red se ha eliminado**, no desactivado: ni el motor ni el launcher contienen código para abrir
  conexiones.
- **Nada se descarga mientras juegas**: los archivos de FSR 4, fsr4vk y DLSS vienen en el paquete, comprobados
  archivo por archivo.
- **Todo se puede comprobar**: con los tests del repositorio y con la verificación del paquete.

## Qué cambia respecto al port original

| | Port original | Lone Hunter |
|---|---|---|
| Juego online, Seamless co-op, cuentas, inicio de sesión, códigos de grupo | sí | **eliminados** (del launcher y del juego) |
| Actualizaciones del launcher, otras versiones, canal beta | sí | **eliminados** |
| Descargas durante la ejecución (archivos de FSR 4, fsr4vk) | sí | **ninguna**: todo va en el paquete |
| Estado de Discord y botones o enlaces a Discord, foro y web | sí | **eliminados** |
| fsr4vk (FSR 4.1.1 sobre Vulkan) | binario de una release de la comunidad | **compilado desde el código fuente**, de forma reproducible, y fijado en el motor |
| FFmpeg (vídeos) | el de MSYS2, con protocolos de red y unas 100 DLL | **compilado sin red**, 5 DLL, desde su código fuente firmado |
| Puente de DLSS | compilado con Visual Studio | **compilado desde el código fuente**, de forma reproducible |
| DLL de terceros | fijadas por hash | fijadas por hash y **revisadas** (firma, importaciones, direcciones incrustadas), comprobadas al empaquetar |

Las llamadas de red del propio juego reciben siempre la respuesta «sin conexión» de la consola, como cuando se
desenchufa el cable de la PS4. Todo lo demás (gráficos, reescaladores, generación de fotogramas, mods, parches,
partidas y copias de seguridad, controles, el menú del juego, trofeos) funciona como en bbport 1.9.8.6.

## Funciones

- **Launcher con todos los ajustes en una ventana**, en 13 idiomas, con vista básica (la predeterminada) y vista
  experta.
- **Asistente de primer inicio:** comprueba los archivos del juego (un `eboot.bin` 1.09 limpio, una carpeta
  completa) y tu PC, ajusta la imagen a tu hardware y a tu objetivo, configura teclado o mando y, si encuentra
  partidas de otras versiones, te pregunta si quieres importarlas.
- **Tu objetivo en lugar de jerga gráfica:** Silencioso (720p, 60 FPS, el mínimo trabajo para la tarjeta
  gráfica), Fluido (hasta 120 FPS, reconstruido a la resolución de tu monitor) o Equilibrado (60 FPS estables con
  la mejor imagen). Si cambias algo a mano, pasa a **Personalizado**; la tabla de ajustes se edita en el propio
  launcher, incluida la resolución desde la que se reescala.
- **Como máximo 120 FPS en pantalla**, también con generación de fotogramas (por encima, el juego da pequeños
  tirones), salvo que elijas otro límite a mano.
- **Partidas de otras versiones:** los personajes de shadPS4, del port de Awaken o de una exportación de PS4 se
  encuentran y se importan (antes se hace una copia de seguridad de las tuyas). Los ajustes del launcher original
  se importan una vez, sin sus datos online ni contraseñas.
- **Página de ayuda:** revisa tu instalación y muestra paso a paso cómo resolver cada problema; «Guardar un
  informe» crea un zip para quien te ayude y no envía nada a ninguna parte.
- **NVIDIA DLSS** (reescalado y generación de fotogramas) en tarjetas GeForce RTX, **AMD FSR 3.1, FSR 4 y
  FSR 4.1.1**, TAA nativo.
- **AMD ML-FG 4.0.1** en las RX 9000 compatibles, además de la generación de fotogramas de FSR 3.1 y DLSS.
- **Frecuencia de imagen** hasta 120 FPS, o 30/60/90 FPS; salida de 720p a 4K.
- **Página de trucos**, efectos del juego activables, campo de visión de 30 a 90 grados.
- **Mods y parches de terceros**, cargados sin modificar tus archivos del juego; **DLC** desde tu volcado.
- **Mando y teclado y ratón**, con controles reasignables ([docs/INPUT.md](docs/INPUT.md)).

## Requisitos

- Windows 10 (1903 o posterior) o Windows 11, de 64 bits
- Un Intel Core de 4.ª generación (Haswell, 2013) o posterior, o un AMD Ryzen (AVX, BMI1, MOVBE, LZCNT); los
  Intel de 2.ª y 3.ª generación funcionan con instrucciones traducidas, sin garantías
- Una tarjeta gráfica con Vulkan 1.3 y un controlador actualizado
- Unos 6 GB de memoria libre (RAM + archivo de paginación), 10 GB para salida a 1440p o 4K

## Cómo jugar

1. Descomprime `lonehunter-windows.zip` donde quieras.
2. Abre `Bloodborne.exe`. La primera vez, un breve asistente comprueba la carpeta del juego (la que contiene
   `eboot.bin`) y tu PC, y ajusta la imagen a tu hardware.
3. Pulsa **JUGAR**.

Dentro del juego, **Insert** (o **L3+R3** en el mando) abre el menú de ajustes. El archivo
[README-Windows.txt](packaging/windows/README-Windows.txt) del paquete tiene los detalles (DLC, teclado,
carpetas de datos, reescaladores).

## Sin conexión

- **En el código:** el código online, de actualizaciones y de descargas se ha eliminado, no desactivado. El motor
  no tiene código de sockets, HTTP ni TLS y no enlaza ninguna librería de red; el launcher no importa ningún
  módulo de red y se empaqueta sin los de Python. `tests/test_no_network.py` lo comprueba todo (y falla con el
  port original).
- **En el paquete:** `packaging/windows/verify_package.py` se niega a crear el zip si algún archivo de terceros no
  coincide con [third_party/MANIFEST.json](third_party/MANIFEST.json) o si algún programa o librería importa una
  librería de red sin un motivo documentado.

## Compilar desde el código fuente

El paquete de Windows se compila en **Linux** (probado en Ubuntu 24.04 x86-64), con compilación cruzada. El
compilador, Wine y el resto de herramientas los aporta [nix](https://nixos.org/download/); fsr4vk se compila con el
MinGW-w64 de Ubuntu para que el resultado sea reproducible.

**1. Requisitos** (Ubuntu 24.04):

```bash
sudo apt install git curl unzip zstd gnupg python3 python3-pip build-essential g++-mingw-w64-x86-64-posix binutils-mingw-w64-x86-64
```

Además, [nix](https://nixos.org/download/) con el canal `nixpkgs-unstable` (el que deja el instalador oficial; el
script usa LLVM 22 y Wine de ahí) y, para incluir DLSS, [Rust](https://rustup.rs) (el script instala con `cargo` la
herramienta `xwin`). Hacen falta unos 10 GB libres y, la primera vez, entre 30 y 60 minutos.

**2. El código, con sus submódulos:**

```bash
git clone --recursive https://github.com/Future-Chocolate6122/Lone-Hunter.git
```

```bash
cd Lone-Hunter
```

**3. El paquete:**

```bash
LH_ACCEPT_MSVC_LICENSE=1 bash packaging/windows/cross/package.sh
```

`LH_ACCEPT_MSVC_LICENSE=1` indica que aceptas la licencia de Microsoft de las librerías de Visual C++ y del SDK de
Windows con las que se compila el puente de DLSS; sin esa variable, el paquete sale sin DLSS.

Durante la compilación (nunca al jugar) descarga, comprobando firmas o hashes: las librerías de MSYS2
(repo.msys2.org), el Python oficial para Windows (www.python.org) y PyInstaller (PyPI), el código de fsr4vk, Vulkan y
DLSS y los recursos de FSR 4 y AMD (github.com y raw.githubusercontent.com), `xwin` (crates.io) y, para DLSS, las
librerías de Visual C++ y del SDK de Windows (servidores de Microsoft). El script:

1. descarga las librerías CLANG64 de MSYS2 y comprueba la firma de cada paquete con el llavero de MSYS2;
2. compila FFmpeg sin red desde su código fuente firmado;
3. compila el motor con LLVM;
4. compila fsr4vk y el puente de DLSS desde su código fuente, de forma reproducible;
5. empaqueta el launcher con el Python oficial para Windows (bajo Wine), sin los módulos de red de Python;
6. verifica el paquete (`verify_package.py`) y lo comprime.

El resultado queda en `dist/`: `lonehunter-windows.zip` y, a su lado, el código fuente de FFmpeg y de fsr4vk.

Los scripts de compilación para Windows del port original (`build.sh` y `packaging/windows/package.sh` en MSYS2,
`packaging/windows/build_dlss.sh` con Visual Studio) se conservan como referencia, pero no son la compilación de
Lone Hunter: usan el FFmpeg de MSYS2, que trae librerías de red, y `verify_package.py` rechaza su paquete.

## Licencias

Lone Hunter es software libre: el programa compilado se distribuye bajo la **GNU GPL v3 o posterior**
([LICENSE](LICENSE)). Cada componente conserva su licencia; los textos completos están en la carpeta `licenses\` de
la descarga.

| Código | Autor | Licencia |
|---|---|---|
| Lone Hunter (versión sin conexión, launcher, emblema) | Colaboradores de Lone Hunter | GPL v2 o posterior |
| Port de Bloodborne para Windows | Supermedo | GPL v2 o posterior |
| Launcher para FSR 4.1 (`bbport_fsr41*.py`, `bbport_fsr412.py`, `bbport_driver_runtime.py`) | Supermedo | GPL v3 o posterior |
| bbport, port nativo para Linux | deadinside28 | GPL v2 o posterior |
| Renderizador Vulkan | Equipo de shadPS4 | GPL v2 o posterior (algunos archivos MIT) |
| Puente de DLSS (`bbport_dlss`) | IFreemz y colaboradores de bbport | MIT |
| NVIDIA DLSS SDK | NVIDIA | Licencia propietaria de NVIDIA (RTX SDK) |
| AMD FidelityFX SDK (FSR 4, FSR 3.1, generación de fotogramas) | AMD | Licencia del AMD FidelityFX SDK |
| Recursos de FSR 4 | AMD (vía FireBurn/Q2RTX) | MIT |
| fsr4vk | dvj5411 | GPL v3 (shaders de AMD: MIT; zstd: BSD) |
| Direct3D 12 Agility SDK | Microsoft | Licencia de Microsoft |
| FFmpeg | Desarrolladores de FFmpeg | LGPL 2.1 o posterior |
| SDL3, libc++, Zydis, xxHash, libiconv y otras librerías de MSYS2 | Sus autores | zlib, Apache 2.0 con excepción LLVM, MIT, BSD y LGPL (libiconv) |
| nlohmann/json | Niels Lohmann | MIT |
| BB Chalices Reborn | LL4nc33 | MIT |
| Python | Python Software Foundation | PSF License |
| Tcl/Tk | Tcl Core Team | Licencia de Tcl/Tk (tipo BSD) |
| PyInstaller | Equipo de PyInstaller | GPL v2 con excepción para el cargador |
| Pillow | Jeffrey A. Clark y colaboradores | MIT-CMU |
| Fuentes Cinzel e Inter | Proyectos Cinzel e Inter | SIL Open Font License 1.1 |

El código fuente de FFmpeg y fsr4vk, tal como se compilaron, se publica junto a cada versión. Bloodborne es una marca
de Sony Interactive Entertainment; NVIDIA, GeForce RTX y DLSS son marcas de NVIDIA Corporation.

## Créditos

Lone Hunter se basa en el trabajo de otros; solo los cambios para funcionar sin conexión y el emblema son propios.

El port para Windows de [Supermedo](https://github.com/Supermedo) (Mohammed Albarghouthi) se basa en
[bbport](https://github.com/deadinside28/bloodborne_pc), el port nativo de Bloodborne para Linux de deadinside28, y
en el renderizador de [shadPS4](https://github.com/shadps4-emu/shadPS4). El README original está en
[docs/original-readme](docs/original-readme/README.md).

El juego online del port original (eliminado aquí) usaba el código de red, NP y shadNet de shadPS4 0.20, reunido
por **Awaken** ([BloodBorneButPc](https://github.com/Awakenchan/BloodBorneButPc)), y el Seamless co-op era **BBSC:
Yharnam Together** de **CLSAMG22**. Lone Hunter conserva los nombres de objetos de BBSC (`scripts/bbsc_items.py`)
para que los personajes traídos de Seamless co-op carguen con las campanas del propio juego.

El perfil para tarjetas gráficas de 4 GB procede del mod de 4 GB de **fixdag** y **bashiku**.

También se usan: [FSR-Vulkan](https://github.com/FireBurn/FSR-Vulkan) y el AMD FidelityFX SDK (FSR), los recursos
de FSR 4 de [FireBurn/Q2RTX](https://github.com/FireBurn/Q2RTX), [fsr4vk](https://github.com/dvj5411/fsr4vk), el
puente de DLSS adaptado de [IFreemz/shadPS4-Bloodborne-DLSS-FSR](https://github.com/IFreemz/shadPS4-Bloodborne-DLSS-FSR),
el [SDK de NVIDIA DLSS](https://github.com/NVIDIA/DLSS) (`nvngx_dlss.dll` bajo la licencia de NVIDIA),
[LibAtrac9](https://github.com/Thealexbarney/LibAtrac9), [SDL3](https://github.com/libsdl-org/SDL),
[FFmpeg](https://ffmpeg.org), [Dear ImGui](https://github.com/ocornut/imgui),
[sirit](https://github.com/shadps4-emu/sirit), [magic_enum](https://github.com/Neargye/magic_enum),
[miniz](https://github.com/richgel999/miniz), [xbyak](https://github.com/herumi/xbyak),
[Vulkan Memory Allocator](https://github.com/GPUOpen-LibrariesAndSDKs/VulkanMemoryAllocator),
[MSYS2](https://www.msys2.org) / [LLVM](https://llvm.org), [PyInstaller](https://pyinstaller.org) y
[Pillow](https://python-pillow.org). Parches del juego de Kyo, Lance McDonald, auser1337, illusion, emoose y la
comunidad de Bloodborne.
