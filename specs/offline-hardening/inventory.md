# Inventario de red (fase 1)

Estado de partida: rama `windows`, versión 1.9.8.6. Para cada punto: qué hace, decisión y tests
afectados. "Eliminar" significa quitar el código, no desactivarlo.

## 1. Motor del juego (`bb-probe.exe`, C/C++)

| Punto | Qué hace | Decisión |
|---|---|---|
| `gpu/bbnet/` (≈64.000 líneas) | Red, NP y shadNet de shadPS4 0.20: sockets, HTTP (cpp-httplib + OpenSSL), protobuf, UPnP (miniupnpc), wepoll | **Eliminar** el directorio y su bloque en `gpu/CMakeLists.txt` (~l. 202-258), con `target_link_libraries(bbgpu PUBLIC bbnet)` (~l. 269) y el test `windows-trust-test` |
| `gpu/shim/bbgpu.cpp` ~l. 364-370 | `bbnet_register()` | Eliminar |
| `gpu/bbgpu.h` ~l. 18-22 | `bbnet_configure` / `bbnet_initialize` | Eliminar |
| `src/probe.c` ~l. 564, 797 | Configura e inicia la sesión online | Eliminar las llamadas |
| `src/runtime_services.c` ~l. 609-632 | Con `BB_ONLINE=1`, desvía `sceNet*`, `sceNp*`, `sceHttp*` y `sceSsl*` a bbnet | Eliminar el desvío. **Los stubs offline ya existen** (`net_unreachable`, NetCtl desconectado, NP sin sesión): pasan a ser el único camino |
| `src/runtime_services.c` (winsock) | Solo para `htons`/`inet_pton`/`inet_ntop` | Sustituir por implementaciones propias, para no importar `ws2_32` |
| `gpu/CMakeLists.txt` ~l. 311 y 343 | `ws2_32` enlazado en `bbgpu` y `bb-probe` | Quitarlo cuando nada lo use. Lo mismo en `gpu/fg401_dx12/CMakeLists.txt` ~l. 47 (tests) |
| `src/runtime_thread.c` ~l. 341 | `pthread_exit` para los hilos de bbnet | Eliminar si queda sin uso |
| `src/local_chalice.cpp` | Mazmorras del Cáliz sin servidor, local. Solo consulta `BB_ONLINE` para apagarse online | **Mantener** (es offline); quitar la comprobación de `BB_ONLINE` |
| `src/runtime_discord.c`, `src/runtime.h` ~l. 99, `src/probe.c` ~l. 695 | Rich Presence por la tubería local de Discord | **Eliminar**, junto con `scripts/discord_names.py` |
| FFmpeg (`libavformat`, `gpu/shadps4/core/libraries/avplayer`) | Vídeos del juego (archivos locales). El `libavformat` de MSYS2 trae los protocolos de red y decenas de DLL (gnutls, libssh, srt…) | **Revisar en la fase 2.** Opción preferida: FFmpeg propio y mínimo, compilado con `--disable-network` y solo los demuxers y decoders del juego. Como mínimo, limitar el avplayer a `protocol_whitelist=file` |

## 2. Arranque (`run.py`)

| Punto | Decisión |
|---|---|
| `COMMUNITY_SERVER`, `GAME_SERVER`, `COMMUNITY_API_PORT`, `online_overrides()`, `bbsc_overrides()` (~l. 38-90), llamada ~l. 937 | Eliminar. `user/host_overrides*.json` deja de escribirse |
| `seamless_coop()`, `coop_user_dir()`, `COOP_SAVES`, `BB_PROBE=bbsc-launch.exe` (~l. 44, 484-514, 927) | Eliminar el arranque de Seamless |
| `bbsc_items.py` (capa de nombres y `--repair` de personajes con objetos de BBSC, ~l. 756-761, 931-936) | **Mantener**: es local y protege a quien traiga un personaje de Seamless co-op |
| Discord names (~l. 763-768) | Eliminar |
| `BB_ONLINE` y el resto de variables online del entorno | Eliminar |

## 3. Launcher de Windows (Python)

### Módulos completos a eliminar
`bbport_tls.py` (urlopen propio y parcheo global de `socket.create_connection`), `bbport_update.py`,
`bbport_signin.py`, `bbport_seamless.py`, `bbport_yharnam.py`; y las traducciones exclusivas de lo
eliminado: `bbport_lang_supermedo.py`, `_seamless.py`, `_seamless_settings.py`, `_party.py`,
`_relay.py`, `_tls.py`, `_yharnam.py`, `_pools.py`, `_online_layout.py` (revisar antes si alguno
comparte cadenas con otras páginas).

### `bbport_launcher_win.py`
- **Constantes** (~l. 50-105): `BETA`/`BETA_PAGE`, `DISCORD_APPLICATION_ID`, `COMMUNITY_SERVER`,
  `SUPERMEDO_*`, `RUSSIA_RELAY*`, `SEAMLESS_*`, `BBSC_LAUNCH`, `RELEASES_*`, `COMMUNITY_SITE`,
  `BETAS_API`, `OLDEST_INSTALLABLE`, `UPDATE_DIR`, `ASSET_DIGESTS`; `FSR4_BASE` (~l. 592).
- **Funciones de red y online** (~l. 67-110, 916-1220): `relay_routes`, `plays_seamless`,
  `saves_user_dir` (pasa a devolver siempre la carpeta normal), `webapi_address`,
  `community_address`, `game_server`, `shadnet_servers`, `has_own_servers`, `started_by_bbsc`,
  `settled_pool`, `bbsc_server_saved`, `settled_online`, `chosen_pool`, `pool_account`,
  `signed_out_server`, `outside_online_changes`, `webapi_setting`, `server_check`,
  `shadnet_register`, `shadnet_check_login`, `party_call`, `party_line`, `discord_sign_in`.
- **Funciones de actualización** (~l. 7055-7280): `version_tuple` (revisar si se usa en otro
  sitio), `latest_release`, `newer_beta`, `update_to_offer`, `game_zip`, `installable_releases`,
  `update_installer`, `install_update`; y `progress_window` si solo la usa la actualización.
- **Otras funciones de módulo**: `connection_error`, `needs_sign_in`, `seamless_signed_in`,
  `play_seamless_without_window`; `run_role` y `main` (los roles de línea de comandos de
  actualización y seamless).
- **Páginas** (`NAV_SIMPLE`): `online` (`build_online`, ~l. 3342), `seamless` (`build_seamless`,
  ~l. 3845), con `build_party` (~l. 3702).
- **Métodos de `Launcher`**: `download_fsr4`, `download_fsr411` (~l. 5523-5580) y sus botones y
  barras de progreso; `check_update_now`/`check_update` (~l. 6185) y la instalación (~l. 6292); el
  selector "Other versions" (~l. 6459); el canal beta; los `webbrowser.open` a Internet (~l. 2219,
  3479, 5369, 6225, 6266, 7266).
- **Ajustes** (~l. 436 y la carga y guardado del ini): `online*`, `supermedo_*`, `party_key`,
  `thd_*`, `discord*`, `beta_channel` y cualquier clave de actualización. Se ignoran al leer y se
  borran al guardar.
- **Colores y estilos** solo usados por lo eliminado (`DISCORD_BLURPLE`…).

### Otros módulos del launcher
| Módulo | Qué tocar |
|---|---|
| `bbport_setup.py` | El paso `carry` ("Saves & online") pasa a ser solo de guardados (título, textos, `online_offered`); quitar la variante Seamless de la búsqueda e importación de personajes (`plays_seamless`, `shows_seamless`, `saves_view`); quitar los `webbrowser.open` a Internet (~l. 1700) y las menciones al Discord (~l. 1692, 2197, 2225) |
| `bbport_help.py` | Quitar `DISCORD`, `FORUM_HELP`, `VC_REDIST` y el enlace de Microsoft (~l. 23-25, 866, 995, 1061, 1246) y los diagnósticos online. Cuando la solución sea instalar el VC++ Redistributable, se nombra sin enlace. Mantener la limpieza de claves secretas del informe por si llegan `.ini` antiguos |
| `bbport_search.py` | Quitar las entradas `seamless_*`, `updates`, `discord`, `forum`, `online*`, `discord_*` (~l. 83-133) |
| `bbport_news.py` | Sustituir las notas por las de Lone Hunter 1.0.0 y quitar el botón de GitHub (~l. 485) |
| `bbport_steam.py` | Quitar la opción `--seamless` (~l. 79-154) |
| `bbport_saves.py` | `COOP_SAVES`/`from_seamless`: mantener el reconocimiento de carpetas de Seamless co-op solo para **importar** personajes antiguos, o quitarlo (decidir en la fase 5) |
| `bbport_report.py`, `bbport_benchmark.py`, `bbport_fsr41_details.py` | Revisar sus menciones |
| `bbport_lang*.py` | Al final, quitar las cadenas huérfanas (las claves que ya no aparecen en ningún `_()`) |

### Launcher de Linux
`bbport_launcher.py` y `bbport_linux_online.py` quedan fuera de alcance (solo Windows), pero
**ninguno de los dos entra en el paquete de Windows**. Si sus tests importan módulos eliminados, se
quitan esos tests o se adaptan.

## 4. Descargas en tiempo de ejecución → paquete

| Componente | Hoy | Decisión |
|---|---|---|
| FSR 4 v07 (`fsr4_shaders/`) | Lo descarga el launcher desde `raw.githubusercontent.com/FireBurn/Q2RTX` **sin comprobar hash** | Revisarlo (fase 2), fijar el SHA-256 de cada archivo e incluirlo **siempre** en el paquete; sin botón de descarga |
| fsr4vk (FSR 4.1.1 Vulkan) | Ya va en el paquete; el launcher puede volver a descargarlo ("reparar") | Revisarlo (fase 2), compilarlo desde el código si es posible y quitar la reparación por Internet |
| DLL de AMD DX12/VK, frame generation, Agility SDK, DLSS | Solo al empaquetar, con SHA-256 | Revisarlos (fase 2) y dejarlos en el manifiesto |

## 5. Empaquetado (`packaging/windows/`)
- `package.sh`: quitar `seamless/`, `bbsc/`, `bb-probe-seamless.exe` (~l. 138 y siguientes) y las
  DLL de red (OpenSSL, protobuf, miniupnpc, zlib si nadie más la usa). Incluir siempre
  `fsr4_shaders/`. Comprobar todo contra `third_party/MANIFEST.json`.
- `play.c` / `Play Bloodborne.exe`: quitar `--seamless`; renombrar a Lone Hunter.
- `BB-Report-Tool.bat`: quitar los diagnósticos online y las pistas de "actualiza"; se mantiene la
  limpieza de datos privados.
- `scripts/fetch_yharnam.py`, `packaging/bbsc/`: eliminar.
- `scripts/fetch_fsr4vk.py`, `packaging/windows/fetch_*.py`: se mantienen como herramientas de
  empaquetado, nunca en tiempo de ejecución.

## 6. Tests afectados
- **Se eliminan** (prueban funciones eliminadas): `test_launcher_update.py`,
  `test_launcher_update_zip.py`, `test_launcher_signin.py`, `test_launcher_party.py`,
  `test_launcher_pools.py`, `test_launcher_seamless.py`, `test_launcher_tls.py`,
  `test_launcher_beta_channel.py`, `test_launcher_discord_stats.py`, `test_launcher_play_with.py`
  (revisar), `test_linux_online.py`, `test_russia_route.py`, `test_run_coop.py`,
  `test_yharnam.py`, `test_fetch_fsr4vk.py` (revisar: el script sigue como herramienta de
  empaquetado).
- **Se adaptan**: los tests del launcher que comprueban páginas, búsqueda, ayuda, asistente,
  traducciones o ajustes y que mencionan lo eliminado.
- **Se añaden**: el test de "nada de red" (ver criterios de aceptación en `PROMPT.md`).
