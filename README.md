# Lone Hunter: Bloodborne para Windows, sin conexión

> **El objetivo de Lone Hunter es ofrecer una alternativa offline al launcher de Supermedo.**
> Es el mismo port de Bloodborne para PC, con el mismo juego, los mismos gráficos y el mismo launcher, pero
> **sin ninguna conexión de red**. Ni el launcher ni el juego se conectan nunca a internet: no hay juego online,
> ni cuentas, ni comprobación de actualizaciones, ni descargas. Todo lo que necesita el juego va en el paquete, y
> cada archivo de terceros se ha revisado antes de incluirlo ([docs/SECURITY_REVIEW.md](docs/SECURITY_REVIEW.md)).

Lone Hunter es una versión modificada de [Bloodborne for Windows](https://github.com/Supermedo/bloodborne_pc) de
Supermedo (bbport 1.9.8.6). El juego original de PlayStation 4 se ejecuta directamente en tu PC: su propio código
x86-64 corre de forma nativa y los gráficos se traducen a Vulkan.

> **No incluye archivos del juego.** Necesitas tu propio volcado desencriptado de Bloodborne, de cualquier edición
> (EE. UU. CUSA00900, Europa CUSA00207, las ediciones Game of the Year como CUSA03173…), en SELF o ELF. Para los
> parches de la comunidad (60/90 FPS o sin límite, resolución, efectos) hace falta la versión 1.09; las demás
> funcionan a 30 FPS.
> Este proyecto no está afiliado a Sony Interactive Entertainment ni a FromSoftware.

## ¿Por qué una versión offline?

El launcher original incluye juego online, Seamless co-op, inicio de sesión, actualizaciones automáticas,
descargas durante la ejecución y estado de Discord. Todo eso implica conexiones de red desde tu PC. Lone Hunter
es para quien quiere jugar solo, sin cuentas y con la seguridad de que nada sale de su equipo:

- **El código de red se ha eliminado**, no desactivado: ni el motor ni el launcher contienen código para abrir
  conexiones.
- **Nada se descarga mientras juegas**: los archivos de FSR 4, fsr4vk y DLSS vienen en el paquete, comprobados
  archivo por archivo.
- **Todo se puede comprobar**: con los tests del repositorio, con la verificación del paquete y en tu propio PC
  con el firewall de Windows.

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
  partidas de otras versiones, te pregunta si quieres cargarlas.
- **Tu objetivo en lugar de jerga gráfica:** Silencioso (720p, 60 FPS, el mínimo trabajo para la tarjeta
  gráfica), Fluido (hasta 120 FPS) o Equilibrado (60 FPS estables con la mejor imagen).
- **Partidas de otras versiones:** los personajes de shadPS4, del port de Awaken o de una exportación de PS4 se
  encuentran y se importan (antes se hace una copia de seguridad de las tuyas). Los ajustes del launcher original
  se importan una vez, sin sus datos online ni contraseñas.
- **Página de ayuda:** revisa tu instalación y muestra paso a paso cómo resolver cada problema; «Guardar un
  informe» crea un zip para quien te ayude y no envía nada a ninguna parte.
- **NVIDIA DLSS** (reescalado y generación de fotogramas) en tarjetas GeForce RTX, **AMD FSR 3.1, FSR 4 y
  FSR 4.1.1**, TAA nativo.
- **AMD ML-FG 4.0.1** en las RX 9000 compatibles, además de la generación de fotogramas de FSR 3.1 y DLSS.
- **Frecuencia de imagen sin límite** con tope, o 30/60/90 FPS; salida de 720p a 4K.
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

## Sin conexión, y cómo comprobarlo

- **En el código:** el código online, de actualizaciones y de descargas se ha eliminado, no desactivado. El motor
  no tiene código de sockets, HTTP ni TLS y no enlaza ninguna librería de red; el launcher no importa ningún
  módulo de red y se empaqueta sin los de Python. `tests/test_no_network.py` lo comprueba todo (y falla con el
  port original).
- **En el paquete:** `packaging/windows/verify_package.py` se niega a crear el zip si algún archivo de terceros no
  coincide con [third_party/MANIFEST.json](third_party/MANIFEST.json) o si algún programa o librería importa una
  librería de red sin un motivo documentado.
- **En tu PC:** bloquea `Bloodborne.exe` y `bin\bb-probe.exe` en el Firewall de Windows Defender (los comandos
  están en README-Windows.txt); el juego funciona igual. El Monitor de recursos o TCPView muestran que ninguno de
  los dos abre nunca una conexión.

## Compilar desde el código fuente

El paquete se compila en Linux (cualquier distribución con nix), con compilación cruzada para Windows:

```bash
LH_ACCEPT_MSVC_LICENSE=1 bash packaging/windows/cross/package.sh
```

`LH_ACCEPT_MSVC_LICENSE=1` indica que aceptas la licencia de Microsoft de las librerías de Visual C++ y del SDK de
Windows con las que se compila el puente de DLSS; sin esa variable, el paquete sale sin DLSS. Durante la
compilación necesita acceso a repo.msys2.org, www.python.org, PyPI y github.com (y a los servidores de descarga de
Microsoft para DLSS). El script:

1. descarga las librerías CLANG64 de MSYS2 y comprueba la firma de cada paquete con el llavero de MSYS2;
2. compila FFmpeg sin red desde su código fuente firmado;
3. compila el motor con LLVM;
4. compila fsr4vk y el puente de DLSS desde su código fuente, de forma reproducible;
5. empaqueta el launcher con el Python oficial para Windows (bajo Wine), sin los módulos de red de Python;
6. verifica el paquete (`verify_package.py`) y lo comprime.

El resultado es `dist/lonehunter-windows.zip` y, a su lado, el código fuente de fsr4vk y de FFmpeg.

Los scripts de compilación para Windows del port original (`build.sh` y `packaging/windows/package.sh` en MSYS2,
`packaging/windows/build_dlss.sh` con Visual Studio) se conservan como referencia, pero no son la compilación de
Lone Hunter: usan el FFmpeg de MSYS2, que trae librerías de red, y `verify_package.py` rechaza su paquete.

## Licencias

Lone Hunter combina dos licencias:

- **MIT para lo propio de Lone Hunter** ([LICENSE-MIT](LICENSE-MIT)): los archivos escritos para este proyecto,
  es decir, la compilación cruzada (`packaging/windows/cross/`), la verificación del paquete, el temporizador del
  motor, la revisión de binarios, el emblema y su generador, los iconos, las traducciones propias, los tests de
  «sin red» y la documentación de seguridad. La lista exacta está al final de [LICENSE-MIT](LICENSE-MIT).
- **La licencia original para todo lo demás:** el código del port es **GNU GPL v2 o posterior** ([LICENSE](LICENSE)),
  y algunas partes son **GPL v3 o posterior** (los archivos del launcher para FSR 4.1, `launcher/bbport_fsr41*.py`,
  `launcher/bbport_fsr412.py` y `launcher/bbport_driver_runtime.py`, y fsr4vk). Los cambios que Lone Hunter hace en
  archivos del port original también son GPL, como exige esa licencia.
- **El programa compilado** con todo ello se distribuye bajo la **GNU GPL v3 o posterior** (`licenses\GPL-3.0.txt`
  en la descarga): MIT es compatible con la GPL, pero el conjunto sigue siendo una obra derivada de código GPL.
- **Componentes de terceros:** cada uno conserva su propia licencia (carpeta `licenses\` de la descarga): FFmpeg
  (LGPL 2.1 o posterior, compilado por Lone Hunter; su código fuente se publica junto al paquete), el SDK de AMD
  FidelityFX, el SDK de NVIDIA DLSS (licencia de NVIDIA), las librerías de MSYS2, Python, PyInstaller y Pillow,
  entre otros.
- Lone Hunter es una versión modificada del port de Supermedo: los cambios están descritos arriba y en el
  historial del repositorio.
- Bloodborne es una marca de Sony Interactive Entertainment. NVIDIA, GeForce RTX y DLSS son marcas de NVIDIA
  Corporation.

## Colaborar

Las contribuciones son bienvenidas. Para que Lone Hunter siga siendo una alternativa offline fiable:

- **Ninguna conexión de red, nunca.** No se aceptan cambios que añadan código de red, descargas, telemetría ni
  actualizaciones automáticas. `tests/test_no_network.py` y `packaging/windows/verify_package.py` lo comprueban.
- **Abre un issue antes de un cambio grande**, para hablarlo primero. Para errores, adjunta el informe de
  «Guardar un informe» (Ayuda) o el archivo `user\last_run.log`.
- **Trabaja en una rama y abre un pull request** con una descripción de qué cambia y por qué.
- **Pasa los tests** antes de enviar el cambio (`python -m pytest tests`); añade tests para lo que cambies.
- **Textos del launcher en los 13 idiomas:** los textos nuevos van traducidos en
  `launcher/bbport_lang_lonehunter.py`.
- **Componentes de terceros:** cualquier archivo nuevo debe revisarse (firma, importaciones, origen) y fijarse por
  hash en `third_party/MANIFEST.json`, documentándolo en `docs/SECURITY_REVIEW.md`.
- Al contribuir aceptas que tu aportación se publique bajo la licencia del archivo que cambias: MIT en los archivos
  propios de Lone Hunter, GPL en los del port original.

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
