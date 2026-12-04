# Estado de Lone Hunter 1.0.0 (versión offline)

Rama: `claude/laughing-knuth-6n32m0`. Parte de bbport 1.9.8.6 (rama `windows`).

## Hecho

| Fase | Resultado |
|---|---|
| 1. Inventario | `specs/offline-hardening/inventory.md` |
| 2. Revisión de terceros | `docs/SECURITY_REVIEW.md` y `third_party/MANIFEST.json`. AMD SDK 2.3/2.4, D3D12Core (idéntico al de NuGet de Microsoft) y DLSS: auténticos, firmados y sin importaciones de red. FSR 4 v07: fijado archivo a archivo y validado con `spirv-val`. **fsr4vk compilado desde su código, de forma reproducible** (mismo hash en cualquier carpeta), y fijado en el launcher y en el motor |
| 3. Motor sin red | Eliminados `gpu/bbnet` (sockets, HTTPS/OpenSSL, protobuf, UPnP), cpp-httplib, wepoll, `ws2_32` y el estado de Discord. El juego recibe siempre la respuesta "sin conexión". FFmpeg limitado a archivos locales. Compilado en Linux: `libbbgpu.so` ya no importa `socket`, `connect`, `getaddrinfo` ni ninguna función SSL, y pasa de unas 95 dependencias a 14 |
| 4. Arranque | `run.py` sin servidores, sin `BB_ONLINE` y sin Seamless |
| 5-6. Launcher e interfaz | Fuera las páginas Online y Seamless co-op, el inicio de sesión, la party, el relé, las actualizaciones, "Otras versiones", las descargas de FSR 4 y fsr4vk, los ajustes de Discord, los botones de Discord, foro y web, y la comprobación del reloj por HTTP. El asistente explica que todo es offline. La ayuda ya no tiene temas online y añade uno para archivos del paquete que falten. Los textos nuevos están en los 13 idiomas y se han quitado 479 traducciones huérfanas |
| 7. Empaquetado e identidad | `package.sh` genera `lonehunter-windows.zip`: congela el launcher sin los módulos de red de Python, incluye siempre FSR 4 y fsr4vk verificados, y **`verify_package.py` se niega a crear el zip** si algún archivo de terceros no coincide con el manifiesto o si algún programa o librería importa red sin una justificación documentada. Nombre y versión de Lone Hunter, carpeta de ajustes propia (importa una vez la del original, sin los datos online), README y documentación |
| 8. Verificación | `tests/test_no_network.py` (15 tests; los 10 iniciales fallan con el original) y la batería completa de Python sin fallos nuevos respecto al original |

## Comprobado aquí (Linux, en la nube)

- **Paquete de Windows completo, con DLSS, compilado en Linux**
  (`LH_ACCEPT_MSVC_LICENSE=1 bash packaging/windows/cross/package.sh`): `dist/lonehunter-windows.zip` (227 MB). `verify_package.py` lo acepta: todos los archivos de terceros coinciden con
  el manifiesto y ningún programa ni DLL importa librerías de red, salvo las de Python y Tcl, con su motivo
  documentado.
- **Motor sin Winsock:** los cuatro `.exe` (bb-probe, bb-play y las dos utilidades de capacidades) no importan
  ninguna librería de red. Boost.Asio (temporizadores del kernel) se ha sustituido por `steady_timer.h`, con test.
- **FFmpeg propio sin red:** 5 DLL que solo importan `KERNEL32`, `bcrypt` y el runtime de C. Las DLL de MSYS2 en el
  paquete pasan de 109 a 11 (SDL3, libc++, Zydis, xxHash, ...), sin curl, GnuTLS, OpenSSL, libssh, SRT ni RTMP.
- **Launcher congelado** con el Python oficial de Windows bajo Wine: sin `_socket`, `select`, `_ssl` ni `_hashlib`
  (sin OpenSSL), con el comando `socket` de Tcl oculto; pasan "no network module" y "actual windowed launcher
  runtime".
- Tests de Python: sin fallos nuevos respecto al original. Los que fallan también fallan con el original en Linux
  (piden Windows), y `test_probe` agota su tiempo en este entorno igual que con el motor original.
  `tests/test_no_network.py`: 15 tests.
- Motor en Linux: compila y pasan sus tests de C (runtime, pad, semáforos, contenido, rebirth, temporizador).
- `fsr4vk`: dos compilaciones en carpetas distintas dan el mismo SHA-256 (`c14c3120…`).
- **DLSS:** el puente `bbport_dlss.dll` se compila aquí con clang-cl contra el CRT y el SDK de Microsoft (xwin,
  licencia aceptada por ti) y la librería estática de NVIDIA del commit fijado. Es reproducible (`776ca194…`),
  importa solo `KERNEL32`, `ADVAPI32` y `USER32` y no contiene direcciones web. Las DLL de NVIDIA coinciden con el
  manifiesto.

## Pendiente

1. **Prueba real en Windows** (más adelante): arrancar el launcher y una partida con TCPView, el Monitor de recursos
   o las reglas de firewall de `README-Windows.txt`, y confirmar que no hay ninguna conexión; probar también DLSS en
   una GeForce RTX.

## Decisiones

- **La compilación de Lone Hunter es la de Linux** (`packaging/windows/cross`): todas sus entradas están firmadas o
  fijadas por hash, FFmpeg se compila sin red, fsr4vk y el puente DLSS son reproducibles, y `verify_package.py`
  comprueba el resultado. Los scripts de Windows del port original (MSYS2 y Visual Studio) se conservan como
  referencia, pero su paquete no pasa la verificación (FFmpeg de MSYS2 con red).
