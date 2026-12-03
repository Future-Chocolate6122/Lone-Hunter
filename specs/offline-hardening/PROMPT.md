# Prompt: versión offline y endurecida del port de Bloodborne

> Prompt de trabajo para la sesión que hará los cambios. Se basa en un análisis previo del
> repositorio (rama `windows`, commit `6085365`, versión 1.9.8.6). Las rutas y números de línea
> son orientativos: compruébalos antes de tocar nada.

---

## Contexto

Este repositorio es un fork del port nativo de Bloodborne (PS4) a PC de Supermedo/bbport:
el `eboot.bin` original se ejecuta en x86-64, las bibliotecas de PS4 están reimplementadas en C
(`src/`), la GPU se traduce a Vulkan con el núcleo de vídeo de shadPS4 (`gpu/`) y hay un launcher
en Python/Tk (`launcher/`, el de Windows es `bbport_launcher_win.py`; `bbport_launcher.py` es
el de Linux). `run.py` (Windows) y `run.sh` (Linux) preparan la imagen del juego y lanzan
`bb-probe.exe`.

## Objetivo

Crear **nuestra propia versión, 100 % offline**: el juego y el launcher no deben abrir **ninguna
conexión de red** en tiempo de ejecución. Para ello hay que:

1. Eliminar todo el juego online (mensajes, manchas de sangre, fantasmas, campanas e invocaciones,
   shadNet, SuperMedo Server, fiestas/party, Seamless co-op/BBSC, inicio de sesión, relé "Russia
   route").
2. Eliminar el sistema de actualizaciones (comprobación, descarga, instalación, canal beta,
   "Other versions", notas desde GitHub).
3. Eliminar cualquier otra descarga o consulta en tiempo de ejecución (p. ej. los assets de FSR 4
   descargados desde `raw.githubusercontent.com`).
4. **Ajustar la interfaz** para que no quede ningún rastro: páginas, pestañas, pasos del asistente,
   botones, ajustes, textos de ayuda, entradas de búsqueda, traducciones y diagnósticos que hablen de
   funciones eliminadas.
5. Que el resultado se compile, pase los tests que sigan teniendo sentido y se pueda **demostrar**
   que no hay tráfico de red.

**Lo que no debe cambiar:** el juego offline tiene que funcionar igual que ahora (rendimiento,
gráficos, FSR/DLSS, parches, mods, guardados, trofeos locales, mando y teclado, menú en el juego).

## Inventario de puntos de red (punto de partida, no exhaustivo)

### Motor del juego (C/C++)
- `gpu/bbnet/` entero: red, NP y shadNet de shadPS4 0.20 (cpp-httplib, OpenSSL, protobuf, wepoll,
  miniupnpc). Lo compila `gpu/CMakeLists.txt` (~líneas 202-240) y se registra en
  `gpu/shim/bbgpu.cpp` (`bbnet_register`, ~l. 364-370).
- `src/probe.c`: `bbnet_configure` (~l. 564) y `bbnet_initialize` (~l. 797).
- `gpu/bbgpu.h`: las declaraciones de `bbnet_*`.
- `src/runtime_services.c`: winsock y NetCtl. Ya simula el "cable desenchufado"; debe ser el **único**
  comportamiento: libnet, NetCtl y NP responden siempre "sin red" y sin crear sockets.
- `src/runtime_thread.c` (~l. 341): `pthread_exit` para los hilos de bbnet.
- `src/runtime_discord.c`: Rich Presence por la tubería local de Discord. No es red, pero expone
  datos del jugador a otro programa. **Por defecto: eliminar** (código, `scripts/discord_names.py`,
  la variable `BB_DISCORD*` y los ajustes del launcher).
- Comprobar si quedan otras rutas de sockets, DNS o HTTP en `gpu/shadps4`, `gpu/shim`,
  `gpu/dlss_bridge`, `gpu/fsr*` y `gpu/fg401_dx12` (p. ej. telemetría o actualizaciones de SDKs de
  terceros, o la actualización automática de certificados de Windows).

### Preparación y arranque
- `run.py`: `COMMUNITY_SERVER`, `GAME_SERVER`, `online_overrides()` y
  `user/host_overrides*.json` (~l. 40-75 y ~l. 937), `BB_ONLINE`, y el arranque de Seamless.
- `run.sh` y `scripts/linux_start.py`: sus equivalentes en Linux.
- `scripts/fetch_yharnam.py` y `packaging/bbsc/`: descargan y empaquetan BBSC (Seamless co-op). Hay
  que eliminarlos.
- `scripts/fetch_fsr4vk.py`, `packaging/windows/fetch_*.py`: descargas **en tiempo de compilación o
  empaquetado**. Se pueden mantener (no son tiempo de ejecución), pero hay que documentarlas.

### Launcher (Python)
- `launcher/bbport_tls.py`: `urlopen` propio y **parcheo global de `socket.create_connection`**
  (relé). Hay que eliminarlo.
- `launcher/bbport_launcher_win.py` (el núcleo, ~7.400 líneas):
  - Constantes (~l. 50-96): `BETA_PAGE`, `SUPERMEDO_SERVER`/`WEBAPI`, `SEAMLESS_SERVER`/`WEBAPI`,
    `RELEASES_API`/`PAGE`, `RELEASES_LIST_API`, `BETAS_API`; `FSR4_BASE` (~l. 592).
  - Red: `relay_routes`, `community_address`, `shadnet_servers`, la prueba de conexión
    (~l. 1060-1080), `shadnet_register`, `shadnet_check_login`, `party_call`, `party_line`,
    `discord_sign_in` (~l. 1094-1210).
  - UI: `build_online` (~l. 3342), `build_party` (~l. 3702), `build_seamless` (~l. 3845),
    `download_fsr411`/`download_fsr4` (~l. 5523-5580), `check_update_now`/`check_update`
    (~l. 6185 en adelante), descarga e instalación de actualizaciones (~l. 6292), selector de
    versiones (~l. 6459), `latest_release()` y similares (~l. 7059-7140).
  - Ajustes por defecto (~l. 436): `online_*`, `supermedo_npid`, `supermedo_pass`, `party_key`, etc.
- `launcher/bbport_launcher.py` y `launcher/bbport_linux_online.py`: el equivalente en Linux
  (`build_online_page`, `show_party`, `party_act`…).
- `launcher/bbport_signin.py`: inicio de sesión (contraseña y Discord). Hay que eliminarlo.
- `launcher/bbport_seamless.py`, `launcher/bbport_yharnam.py`: Seamless co-op. Hay que eliminarlos.
- `launcher/bbport_update.py`: actualizador. Hay que eliminarlo.
- `launcher/bbport_news.py`: "What's new". Las notas son locales, pero tiene el botón "Full notes
  on GitHub". Se mantiene sin enlaces o se elimina (ver decisiones).
- `launcher/bbport_setup.py` (asistente de 5 pasos): quitar el paso o la parte de inicio de sesión
  online, que hoy va dentro de `step_ready` o de otro paso (verificarlo), y renumerar los pasos.
- `launcher/bbport_help.py`: enlaces a Discord, foro, VC++ y Microsoft (`webbrowser.open`); los
  diagnósticos de errores online; la lista de claves secretas (~l. 1354).
- `launcher/bbport_search.py`: las entradas de búsqueda de funciones eliminadas.
- Traducciones en 13 idiomas: `bbport_lang*.py`, sobre todo `bbport_lang_supermedo.py`,
  `_seamless*.py`, `_relay.py`, `_tls.py`, `_online_layout.py` y `_news.py`, y las entradas sueltas
  en `bbport_lang_world.py` y `bbport_lang.py`. Hay que eliminar las cadenas que queden huérfanas.
- Cualquier `webbrowser.open(...)` hacia Internet. Las aperturas de archivos locales
  (`report.as_uri()`) se mantienen.

### Empaquetado y documentación
- `packaging/windows/package.sh`: que deje de copiar `seamless/`, `bb-probe-seamless.exe`, los
  módulos de online y actualización, y las DLL de OpenSSL/protobuf si ya nadie las usa.
- `README.md`, `packaging/windows/README-Windows.txt`, `docs/WINDOWS_TROUBLESHOOTING.md`:
  quitar las secciones de juego online y actualizaciones, y los enlaces y badges ajenos.

## Decisiones confirmadas

| Tema | Decisión |
|---|---|
| Nombre | **Lone Hunter** (identificador técnico `lonehunter`), versión 1.0.0, "basado en bbport / Supermedo 1.9.8.6" |
| Plataforma | **Solo Windows** (launcher `_win`, `run.py`, `package.sh`). El launcher y los scripts de Linux no se tocan salvo para que sigan compilando los tests |
| Código online | **Eliminar** del árbol y de la compilación, no solo desactivarlo con un flag |
| Discord Rich Presence | **Eliminar** |
| Enlaces externos (Discord, foro, GitHub, Microsoft) | **Eliminar**. Ningún `webbrowser.open` hacia Internet |
| Componentes de terceros (FSR 3/4/4.1.1, SDK 2.4, frame generation, DLSS, Agility SDK, DLL de MSYS2, runtime de Python) | **Integrarlos todos en el paquete**, previa revisión de seguridad de cada uno (ver fase 2). Ninguna descarga en tiempo de ejecución |
| "What's new" | Solo las notas locales de nuestra versión |
| Créditos y licencias (GPL) | Íntegros, más un apartado "cambios respecto al original" |
| Ajustes heredados | Los `.ini` y guardados existentes cargan. Las claves `supermedo_*`, `party_key`, `online_*`, `discord*` y de actualización se ignoran y se eliminan al guardar |
| Quién hace el trabajo | **El agente lo hace todo por su cuenta**: revisión, compilación y empaquetado. Al usuario solo se le pide lo que físicamente no se puede hacer en la nube: ejecutar el juego en Windows con GPU y archivos del juego |

## Revisión de componentes de terceros (fase 2)

Para cada componente que acaba en el paquete:

1. **Procedencia:** solo de la fuente oficial y en una versión fijada (release, tag o commit).
2. **Integridad:** SHA-256 del archivo descargado y de cada binario extraído, contrastado con el
   publicado por el autor cuando exista.
3. **Firma:** firma Authenticode válida del fabricante en las DLL de AMD, NVIDIA y Microsoft.
4. **Importaciones de red:** ninguna DLL o EXE que cargue el juego o el launcher importa `ws2_32`,
   `wsock32`, `wininet`, `winhttp`, `urlmon`, `dnsapi`, `iphlpapi` ni `mswsock`. Si alguno lo hace,
   se justifica o se sustituye.
5. **Cadenas:** buscar URLs, dominios e IPs incrustados y explicar los que haya.
6. **Desde código fuente cuando se pueda:** `fsr4vk` se compila desde su código (GPLv3) y su
   parche, en lugar de usar el binario del fork. Los SPIR-V de FSR 4 se validan con `spirv-val`, y
   los `.bin` y `.json` se comprueban como datos.
7. **Licencia:** redistribuible y acompañada de su texto.

Resultado:
- `third_party/MANIFEST.json`: origen, versión, licencia, SHA-256 y veredicto.
- `docs/SECURITY_REVIEW.md`: qué se revisó, cómo y con qué conclusión.
- `package.sh` falla si un hash no coincide, y el launcher verifica en local al arrancar, sin
  descargar nada (si algo falla, desactiva esa opción y lo explica).

## Viabilidad en el entorno en la nube (comprobado)

- Accesibles: descargas de releases de GitHub, `git clone`, `raw.githubusercontent.com`, NuGet y
  PyPI.
- No accesibles: los repositorios de paquetes de MSYS2 (`repo.msys2.org`, `mirror.msys2.org`) y
  `codeload.github.com`. Para compilar la versión de Windows desde Linux con llvm-mingw y paquetes
  CLANG64 de MSYS2, hay que pedir al usuario que permita esos hosts.
- No es posible en la nube: ejecutar el juego (no hay Windows, GPU ni archivos del juego). Se
  compensa con verificación estática (importaciones, tests con sockets bloqueados) y una regla de
  firewall documentada. La prueba final de arrancar una partida la hace el usuario.

## Plan de trabajo (por fases, un commit por fase)

1. **Inventario.** Buscar en todo el repo `urlopen`, `http.client`, `socket`, `ssl`, `webbrowser`,
   `requests`, `https?://`, `winsock`, `WSA`, `getaddrinfo`, `connect(`, `httplib`, `bbnet` y
   `BB_ONLINE`. Generar `specs/offline-hardening/inventory.md` con cada punto, su decisión
   (eliminar, sustituir o mantener por ser de compilación) y los tests afectados.
2. **Revisión de componentes de terceros** (sección anterior).
3. **Motor sin red.** Sacar `gpu/bbnet` de CMake, quitar `bbnet_*` de `probe.c`, `bbgpu.h` y
   `bbgpu.cpp`, y dejar las importaciones de libnet, NetCtl y NP del juego resueltas con stubs que
   respondan "sin conexión" (sin crear sockets). Eliminar Discord RPC. Verificar que el ejecutable
   ya no importa `ws2_32.dll`, `wininet`, `winhttp` ni OpenSSL (`objdump -p` / `llvm-objdump`).
   Si alguna dependencia legítima, como SDL, los importa, documentar por qué no se usan.
4. **Arranque.** Limpiar `run.py` y `run.sh`: nada de `BB_ONLINE`, host overrides ni Seamless.
5. **Launcher, lógica.** Eliminar los módulos de red, signin, seamless, yharnam, update y tls, sus
   funciones en `bbport_launcher_win.py` y sus ajustes. Migrar con tolerancia los `.ini` antiguos.
6. **Launcher, interfaz.** Quitar la página Online y sus pestañas, la caja de party, el botón
   Update, el aviso de nueva versión, el canal beta, "Other versions", los enlaces externos, el
   paso o la sección de inicio de sesión del asistente, y las opciones de la vista experta
   relacionadas. Revisar la barra lateral, la búsqueda (Ctrl+F), la ayuda y los diagnósticos.
   Comprobar que la interfaz no queda con huecos ni rejillas descolocadas en ningún idioma (árabe
   RTL incluido).
7. **Traducciones.** Eliminar las cadenas huérfanas en los 13 idiomas y que los tests de
   completitud de traducciones sigan pasando.
8. **Empaquetado y documentación.** `package.sh`, README, licencias y nuestra propia identidad
   (nombre y versión).
9. **Verificación final** (siguiente sección).

## Criterios de aceptación

- **Test de "nada de red"** nuevo en `tests/`:
  - Falla si algún módulo del launcher, `run.py` o `scripts/` usados en tiempo de ejecución importa
    `urllib.request`, `http.client`, `socket`, `ssl`, `webbrowser` o `requests` (los scripts de
    compilación y empaquetado van en una lista blanca explícita).
  - Arranca el launcher y `run.py --dry-run` (o equivalente) con `socket.socket` parcheado para
    lanzar una excepción, y comprueba que no se intenta ninguna conexión.
- **Búsqueda de restos:** ningún resultado de `grep -rniE "supermedo\.com|shadnet|seamless|bbnet|
  party_key|RELEASES_API|api\.github|discord"` fuera de créditos, licencias o el changelog de cambios.
- **Binario:** la tabla de importaciones de `bb-probe.exe` no contiene bibliotecas de red.
- **Tests:** la batería pasa. Los tests de funciones eliminadas (p. ej. `test_launcher_update*`,
  `_signin`, `_party`, `_seamless`, `_tls`, `_beta_channel`, `_discord_stats`, `test_linux_online`,
  `test_russia_route`, `test_run_coop`, `test_yharnam`…) **se eliminan junto con su función**, nunca
  se desactivan. Listarlos en el commit.
- **Prueba manual en Windows** (para el usuario): arrancar el launcher y una partida con un monitor
  de red (Resource Monitor, TCPView o el firewall en modo "bloquear todo saliente con registro") y
  confirmar cero conexiones.
- **Sin regresiones offline:** el asistente se completa, la partida arranca, los ajustes de
  gráficos, upscalers, mods, guardados, importación de personajes, trofeos e informe local siguen
  funcionando.

## Reglas para la sesión

- Trabajar en la rama `claude/laughing-knuth-6n32m0`; hacer commits pequeños por fase, con mensajes
  claros, y hacer push al terminar cada fase.
- No hacer refactors ajenos al objetivo. Si se detecta algo útil (p. ej. trocear el launcher), se
  propone aparte.
- No borrar créditos ni licencias de terceros; el código sigue siendo GPL.
- Ante una duda que cambie el resultado, preguntar antes de seguir.
- Al terminar cada fase, informar de lo hecho, lo pendiente y cualquier test que falle, con su
  salida.
