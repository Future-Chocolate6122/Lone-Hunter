# SPDX-License-Identifier: GPL-2.0-or-later
"""Lone Hunter opens no network connection (docs/SECURITY_REVIEW.md, specs/offline-hardening).

What runs on the player's PC is checked here: the Windows launcher, run.py and the scripts it runs, and the
engine's sources and build files. The Linux launcher (bbport_launcher.py, bbport_linux_online.py) is not part of
the Windows package and stays out. Packaging and review tools (packaging/, tools/) may download at build time; they
are never shipped.
"""
from paths import ROOT
import ast
import re
import socket
import sys
import unittest
from pathlib import Path
from unittest import mock

LINUX_ONLY = {'bbport_launcher.py', 'bbport_linux_online.py'}
# Modules that open connections, resolve names or start a browser.
NETWORK_MODULES = {'socket', 'ssl', 'http', 'urllib', 'webbrowser', 'requests', 'httpx', 'aiohttp', 'ftplib',
                   'smtplib', 'poplib', 'imaplib', 'telnetlib', 'xmlrpc', 'socketserver', 'asyncio', 'websocket',
                   'websockets', 'paramiko'}
# Text that names an address for the reader, never fetched: (file, start of the text).
INFORMATIVE_URLS = {('fetch_fsr4vk.py', 'Checks the fsr4vk provider'),
                    ('fetch_fsr4vk.py', 'https://github.com/dvj5411/fsr4vk/tree/'),
                    ('patches.py', '. Put them in the game folder or a mod (https://www.nexusmods.com/')}
# The settings and variables of the original port's online play, updates and Discord status.
ONLINE_VARIABLES = ('BB_ONLINE', 'BB_SHADNET', 'BB_COMMUNITY_SERVER', 'BB_HOST_ROUTES', 'BB_DISCORD', 'BB_UPNP',
                    'BB_CLIENT_VERSION', 'BBSC_', 'SHADPS4_HTTP_HOST_OVERRIDES_JSON')


def runtime_python():
    files = [p for p in sorted((ROOT / 'launcher').glob('*.py')) if p.name not in LINUX_ONLY]
    return files + [ROOT / 'run.py'] + sorted((ROOT / 'scripts').glob('*.py'))


class PythonTests(unittest.TestCase):
    def test_no_network_module_is_imported(self):
        found = []
        for path in runtime_python():
            for node in ast.walk(ast.parse(path.read_text(encoding='utf-8'))):
                names = [a.name for a in node.names] if isinstance(node, ast.Import) else \
                    [node.module] if isinstance(node, ast.ImportFrom) and node.module else []
                found += [f'{path.name}:{node.lineno} {name}' for name in names
                          if name.split('.')[0] in NETWORK_MODULES]
        self.assertEqual(found, [])

    def test_no_web_address_is_used(self):
        found = []
        for path in runtime_python():
            for node in ast.walk(ast.parse(path.read_text(encoding='utf-8'))):
                if isinstance(node, ast.Constant) and isinstance(node.value, str) and \
                        re.search(r'\b(?:https?|ftp|wss?)://', node.value) and \
                        not any(path.name == name and node.value.startswith(start)
                                for name, start in INFORMATIVE_URLS):
                    found.append(f'{path.name}:{node.lineno} {node.value[:70]!r}')
        self.assertEqual(found, [])

    def test_the_removed_modules_stay_removed(self):
        for name in ('bbport_tls', 'bbport_update', 'bbport_signin', 'bbport_seamless', 'bbport_yharnam'):
            self.assertFalse((ROOT / 'launcher' / f'{name}.py').exists(), name)
        self.assertFalse((ROOT / 'scripts' / 'fetch_yharnam.py').exists())
        self.assertFalse((ROOT / 'gpu' / 'bbnet').exists())


class LauncherTests(unittest.TestCase):
    """The launcher with every socket refused: it imports, takes the original port's online settings and builds
    the game's environment without a connection and without any online variable."""

    def test_old_online_settings_reach_nothing(self):
        sys.path.insert(0, str(ROOT / 'launcher'))
        sys.path.insert(0, str(ROOT / 'scripts'))
        refused = mock.Mock(side_effect=AssertionError('a connection was attempted'))
        with mock.patch.object(socket, 'socket', refused), mock.patch.object(socket, 'create_connection', refused), \
                mock.patch.object(socket, 'getaddrinfo', refused):
            try:
                import bbport_launcher_win as L
            except AttributeError as error:  # ctypes.WINFUNCTYPE: Windows only
                self.skipTest(f'the Windows launcher needs Windows: {error}')
            old = {'online': True, 'online_pool': 'supermedo', 'supermedo_npid': 'hunter', 'supermedo_pass': 'secret',
                   'party_key': 'abc', 'online_relay': True, 'discord_status': True, 'check_updates': True,
                   'bbsc_difficulty': 'hard', 'yt_revive': True}
            settings = {**L.APP_DEFAULTS, **{k: v for k, v in old.items() if not L.legacy_key(k)},
                        'game_dir': str(ROOT)}
            self.assertEqual([k for k in old if not L.legacy_key(k)], [])
            env = L.game_environment(settings, dict(L.INI_DEFAULTS))
        refused.assert_not_called()
        self.assertEqual([k for k in env if k.startswith(ONLINE_VARIABLES)], [])
        self.assertFalse([k for k in L.APP_DEFAULTS if L.legacy_key(k)])


class EngineTests(unittest.TestCase):
    """The engine's own code: no socket, name lookup, HTTP or TLS call, and no network library in its build."""

    CALLS = re.compile(r'\b(?:WSAStartup|getaddrinfo|gethostbyname|InternetOpen\w*|WinHttp\w+|URLDownloadToFile\w*|'
                       r'curl_easy_\w+|SSL_connect|httplib::)\b|\bsocket\s*\(\s*(?:AF_|PF_)')

    def test_no_network_call_in_the_sources(self):
        found = []
        for folder in ('src', 'gpu'):
            for path in sorted((ROOT / folder).rglob('*')):
                if 'third_party' in path.parts:  # reviewed on their own (docs/SECURITY_REVIEW.md)
                    continue
                if path.suffix in ('.c', '.cpp', '.h', '.hpp', '.inc') and self.CALLS.search(
                        path.read_text(encoding='utf-8', errors='replace')):
                    found.append(str(path.relative_to(ROOT)))
        self.assertEqual(found, [])

    def test_no_network_library_in_the_build(self):
        build = ''.join(p.read_text(encoding='utf-8') for p in (ROOT / 'gpu').glob('**/CMakeLists.txt')
                        if 'third_party' not in p.parts)
        for name in ('ws2_32', 'wininet', 'winhttp', 'iphlpapi', 'OpenSSL', 'Protobuf', 'miniupnpc', 'bbnet',
                     'httplib', 'wepoll'):
            self.assertNotIn(name, build, name)

    def test_the_game_gets_the_offline_answers_only(self):
        services = (ROOT / 'src' / 'runtime_services.c').read_text(encoding='utf-8')
        self.assertNotIn('BB_ONLINE', services)
        self.assertNotIn('winsock', services)
        self.assertIn('{"sceNetConnect",net_unreachable}', services)
        self.assertIn('{"sceNetSocket",net_unreachable}', services)

    def test_the_video_player_reads_local_files_only(self):
        player = (ROOT / 'gpu/shadps4/core/libraries/avplayer/avplayer_source.cpp').read_text(encoding='utf-8')
        self.assertIn('"protocol_whitelist", "file"', player)
        self.assertNotIn('avformat_open_input(&context, host, nullptr, nullptr)', player)


if __name__ == '__main__':
    unittest.main()
