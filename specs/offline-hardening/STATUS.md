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
| 8. Verificación | `tests/test_no_network.py` (10 tests: pasan aquí y fallan con el original) y la batería completa de Python sin fallos nuevos respecto al original |

## Comprobado aquí (Linux, en la nube)

- Tests de Python: 884 aprobados. Los fallos restantes también fallan con el original en Linux (piden Windows), y además `test_probe`, que falla igual con el motor original en Linux.
- Motor: compila en Linux y pasan sus tests de C (runtime, pad, semáforos, contenido, rebirth).
- `fsr4vk`: dos compilaciones en carpetas distintas dan el mismo SHA-256 (`c14c3120…`).
- `verify_package.py`: acepta un paquete montado con los componentes reales y rechaza uno con una DLL que importa `ws2_32` o con restos de Seamless.

## Pendiente (no se puede hacer en este entorno)

1. **Compilar el paquete de Windows** (`build.sh` y `package.sh` en MSYS2 CLANG64). Hace falta Windows con MSYS2, o permitir en este entorno los repositorios de MSYS2 (`repo.msys2.org`, `mirror.msys2.org`) para intentar una compilación cruzada desde Linux.
2. **Revisar las DLL de MSYS2** (SDL3, FFmpeg y dependencias) y el Python congelado: `verify_package.py` lo hace automáticamente al empaquetar. FFmpeg de MSYS2 lleva protocolos de red compilados; está permitido con justificación (el reproductor solo acepta `file`). Mejora recomendada: un FFmpeg propio sin red.
3. **DLSS**: el puente `bbport_dlss.dll` solo compila con Visual Studio (MSVC). Sin él, el paquete no incluye DLSS; el resto funciona igual.
4. **Prueba real en Windows**: arrancar el launcher y una partida con TCPView, Monitor de recursos o las reglas de firewall de `README-Windows.txt`, y confirmar que no hay ninguna conexión.
