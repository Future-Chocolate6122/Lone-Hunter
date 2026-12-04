# SPDX-License-Identifier: GPL-2.0-or-later
"""Windows fsr4vk packaging: the provider built from source (build_fsr4vk.sh) is staged only when every file has
its pinned hash, nothing is downloaded, and the corresponding source comes from the build's own checkout."""
from paths import ROOT
import hashlib
import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import zipfile

spec = importlib.util.spec_from_file_location('package_fsr4vk', ROOT/'packaging/windows/prepare_fsr4vk.py')
package = importlib.util.module_from_spec(spec)
spec.loader.exec_module(package)
files = package.provider


class Fsr4VkPackageTest(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.built = self.root/'built'
        members = {'amd_fidelityfx_upscaler_vk.dll': b'MZ provider built from source',
                   'LICENSES/GPL-3.0.txt': b'gpl', 'LICENSES/AMD-FidelityFX-SDK-MIT.md': b'mit',
                   'LICENSES/Zstandard-BSD.txt': b'bsd'}
        for name, data in {**members, 'SOURCE.txt': b'source note', 'fsr4vk-descriptor-heaps.patch': b'patch',
                           'debug-leftover.dll': b'not shipped'}.items():
            (self.built/name).parent.mkdir(parents=True, exist_ok=True)
            (self.built/name).write_bytes(data)
        override = patch.object(files, 'FILES', tuple((name, name, len(data), hashlib.sha256(data).hexdigest())
                                                       for name, data in members.items()))
        override.start()
        self.addCleanup(override.stop)

    def test_nothing_is_downloaded(self):
        for module in (package, files):
            source = Path(module.__file__).read_text(encoding='utf-8')
            for word in ('urllib', 'http.client', 'urlopen', 'socket'):
                self.assertNotIn(word, source, module.__file__)

    def test_stages_only_the_pinned_files_and_notes(self):
        stage = self.root/'package'/'fsr4vk'
        package.stage_provider(self.built, stage)
        self.assertTrue(files.files_ok(stage))
        staged = sorted(str(p.relative_to(stage)).replace('\\', '/') for p in stage.rglob('*') if p.is_file())
        self.assertEqual(staged, sorted([name for _m, name, _s, _h in files.FILES] +
                                        ['SOURCE.txt', 'fsr4vk-descriptor-heaps.patch']))

    def test_a_changed_build_is_refused(self):
        (self.built/'amd_fidelityfx_upscaler_vk.dll').write_bytes(b'MZ something else')
        with self.assertRaises(ValueError):
            package.stage_provider(self.built, self.root/'package'/'fsr4vk')
        self.assertFalse((self.root/'package').exists())

    def test_main_reports_a_missing_build(self):
        with self.assertRaises(SystemExit) as stop:
            package.main(['--dir', str(self.root/'missing'), '--stage', str(self.root/'package')])
        self.assertEqual(stop.exception.code, 1)

    def test_source_zip_is_the_build_checkout(self):
        tree = self.root/'tree'
        (tree/'provider').mkdir(parents=True)
        (tree/'provider'/'ffx_vk_provider.cpp').write_text('// provider\n')
        git = ['git', '-C', str(tree), '-c', 'user.name=t', '-c', 'user.email=t@localhost']
        subprocess.run(['git', 'init', '-q', str(tree)], check=True)
        subprocess.run(git + ['add', '.'], check=True)
        subprocess.run(git + ['commit', '-qm', 'tree'], check=True)
        out = self.root/'fsr4vk-src.zip'
        package.source_zip(tree, out)
        with zipfile.ZipFile(out) as archive:
            self.assertIn('fsr4vk-v0.4.3-amdfix-src/provider/ffx_vk_provider.cpp', archive.namelist())
        with self.assertRaises(ValueError):
            package.source_zip(self.root/'not-a-checkout', out)


class PinTest(unittest.TestCase):
    def test_the_pin_matches_the_engine_manifest(self):
        """The launcher and the engine accept the same build (tools/fsr41_ui_texts.py writes the manifest)."""
        manifest = (ROOT/'gpu/shim/bbport_fsr4vk_manifest.h').read_text(encoding='utf-8')
        for _member, name, size, sha in files.FILES:
            self.assertIn(f'{{"{name}", {size}, "{sha}"}}', manifest)


if __name__ == '__main__':
    unittest.main()
