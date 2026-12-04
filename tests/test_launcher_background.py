"""The launcher's background work never ends without a word (R85): a broken HTTP reply (http.client's BadStatusLine,
IncompleteRead, from a proxy, a virus scanner or a captive portal) is no OSError, and it ended helper threads with
"Checking…" on the Online page, a grey download button or no update answer for good. drain_output goes on after a
failing call, read_output after a failing log write (a full drive froze the game), Add to Steam waits for Steam in
a helper thread (and a window closed meanwhile waits for it), and Clear the shader cache refuses while a game runs
and says what it could not delete."""
from paths import ROOT
import gc
import http.client
import io
import os
import queue
import sys
import tempfile
import threading
import time
import types
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(ROOT / 'launcher'))
sys.path.insert(0, str(ROOT / 'scripts'))
import bbport_launcher_win as L  # noqa: E402


def broken_reply(*_args, **_kwargs):
    raise http.client.BadStatusLine('')


def bare_launcher(**attributes):
    """A Launcher without its window: only what the code under test reads."""
    app = L.Launcher.__new__(L.Launcher)
    app.ui_calls, app.output = queue.Queue(), queue.Queue()
    app.messagebox = mock.Mock()
    app.__dict__.update(attributes)
    return app


def run_ui_calls(app, wait=5.0, count=1):
    """The calls a helper thread posted, run as drain_output would (waits for the first `count`)."""
    calls = [app.ui_calls.get(timeout=wait) for _i in range(count)]
    while not app.ui_calls.empty():
        calls.append(app.ui_calls.get_nowait())
    for call in calls:
        call()
    return calls


class FakeRoot:
    def __init__(self):
        self.scheduled, self.reported, self.destroyed, self.withdrawn = [], [], False, False

    def after(self, ms, function):
        self.scheduled.append((ms, function))

    def state(self):
        return 'normal'

    def report_callback_exception(self, kind, value, trace):
        self.reported.append(f'{kind.__name__}: {value}')

    def withdraw(self):
        self.withdrawn = True

    def destroy(self):
        self.destroyed = True


def hidden_root(test):
    """A Tk root that is never shown, for the widgets a page or a window builds (skipped without Tk). Afterwards
    its helper threads are waited for and its widgets and variables collected here: collected later in another
    test's thread, Tcl ended the whole run ("Tcl_AsyncDelete: async handler deleted by the wrong thread")."""
    try:
        import tkinter
        root = tkinter.Tk()
    except Exception as error:
        test.skipTest(f'Tk session unavailable: {error}')
    root.withdraw()
    before = set(threading.enumerate())

    def settle():
        for thread in set(threading.enumerate()) - before:
            thread.join(10)
        for name in [name for name in vars(test) if not name.startswith(('_', 'test'))]:  # pytest's own: test_*
            delattr(test, name)  # the page, the guide, the launcher: unittest keeps the test until the run ends
        gc.collect()
    test.addCleanup(settle)
    test.addCleanup(root.destroy)
    return root


def widgets(parent):
    """Every widget under `parent`, in the order they were made."""
    found = []
    for child in parent.winfo_children():
        found.append(child)
        found += widgets(child)
    return found


def texts(parent):
    """The texts of the labels under `parent`."""
    return [str(w.cget('text')) for w in widgets(parent) if w.winfo_class() in ('TLabel', 'Label')]


def button(parent, text, index=0):
    return [w for w in widgets(parent) if w.winfo_class() == 'TButton' and str(w.cget('text')) == text][index]


class ErrorTextTests(unittest.TestCase):
    def test_never_empty_and_named_where_the_text_says_little(self):
        self.assertEqual(L.error_text(KeyError('tag_name')), "KeyError: 'tag_name'")
        self.assertEqual(L.error_text(OSError('timed out')), 'timed out')
        self.assertEqual(L.error_text(RuntimeError()), 'RuntimeError')

    def test_a_text_that_says_what_happened_stays_as_it_is(self):
        """"BadZipFile: …" in front of the text read worse."""
        import struct
        import subprocess
        import zipfile
        failures = [zipfile.BadZipFile('File is not a zip file'), struct.error('unpack requires a buffer of 4 bytes'),
                    subprocess.TimeoutExpired(['powershell'], 300), RuntimeError('probe')]
        for failure in failures:
            self.assertEqual(L.error_text(failure), str(failure))

    def test_the_kind_where_asked_for(self):
        self.assertEqual(L.error_text(RuntimeError('probe'), kind=True), 'RuntimeError: probe')
        self.assertEqual(L.error_text(RuntimeError(), kind=True), 'RuntimeError')


class HardwareCheckTests(unittest.TestCase):
    def test_a_check_that_stops_still_ends(self):
        """detect_gpu: "Checking the graphics card…" and "checking support…" stayed when it stopped."""
        names = ('append', 'refresh_fsr411', 'refresh_status', 'hardware_ready', 'refresh_motion', 'refresh_fg401')
        app = bare_launcher(app={}, fsr411_support=None, fg401_support=None, **{n: mock.Mock() for n in names})
        with mock.patch.object(L, 'LANG', 'en'), mock.patch.object(L, 'vulkan_verdict', return_value=None), \
                mock.patch.object(L.subprocess, 'run', side_effect=FileNotFoundError('bb-gpu-capabilities.exe')), \
                mock.patch.object(L.bbport_fsr41, 'query', side_effect=RuntimeError('probe')):
            L.Launcher.detect_gpu(app)
            run_ui_calls(app, wait=0)
        self.assertEqual(app.fsr411_support['vk']['reason'], 'check')
        self.assertEqual(L.bbport_fsr412.method_status('vk', app.fsr411_support)['reason'], 'check')
        self.assertEqual(app.fg401_support['fsr401']['reason'], 'check')
        app.append.assert_called_once_with('The check of the graphics card stopped: RuntimeError: probe\n')
        for name in names[2:]:
            getattr(app, name).assert_called()

    def test_check_again_ends_too(self):
        """The "Check again" buttons of FSR 4.1 and frame generation: "check failed", not "checking…" for good."""
        app = bare_launcher(app={}, **{n: mock.Mock() for n in ('append', 'refresh_fsr411', 'refresh_status',
                                                                 'refresh_fg401')})
        with mock.patch.object(L, 'LANG', 'en'), \
                mock.patch.object(L.bbport_fsr41, 'query', side_effect=http.client.BadStatusLine('')), \
                mock.patch.object(L.bbport_fg401, 'query_versions', side_effect=RuntimeError('probe')):
            app.recheck_fsr411()
            self.assertIsNone(app.fsr411_support)
            run_ui_calls(app, count=2)
            app.recheck_fg401()
            self.assertIsNone(app.fg401_support)
            run_ui_calls(app, count=2)
        self.assertEqual(app.fsr411_support['vk']['reason'], 'check')
        self.assertEqual(app.fsr411_support['dx12']['detail'], 'BadStatusLine')
        self.assertEqual(app.fg401_support, L.fg401_check_failed())
        self.assertEqual([c.args[0] for c in app.append.call_args_list],
                         ['The check of the graphics card stopped: BadStatusLine\n',
                          'The check of the graphics card stopped: RuntimeError: probe\n'])
        app.refresh_fg401.assert_called()


class DrainTests(unittest.TestCase):
    """drain_output plans its next round whatever fails in this one."""

    def drained(self, **attributes):
        app = bare_launcher(**{'process': None, 'custom_frame': None, 'root': FakeRoot(), **attributes})
        app._collected = time.monotonic()
        return app

    def test_a_failing_call_is_reported_once_and_the_loop_goes_on(self):
        app = self.drained()
        done = []

        def failing():
            raise ValueError('broken')
        for call in (failing, lambda: done.append(1), failing):
            app.ui_calls.put(call)
        app.drain_output()
        self.assertEqual(done, [1])
        self.assertEqual(app.root.reported, ['ValueError: broken'])  # the same error once
        self.assertEqual([function for _ms, function in app.root.scheduled], [app.drain_output])

    def test_a_failing_part_does_not_stop_the_others(self):
        app = self.drained(append=mock.Mock(), status=mock.Mock())
        app.tidy_up = mock.Mock(side_effect=OSError('gone'))
        app.ui_calls.put(lambda: app.output.put('a line\n'))
        app.drain_output()
        app.append.assert_called_once_with('a line\n')
        self.assertEqual(app.root.reported, ['OSError: gone'])
        self.assertEqual(len(app.root.scheduled), 1)

    def game_end(self, **attributes):
        steps = ('append', 'sync_ini', 'refresh_fsr411', 'refresh_saves', 'stop_button',
                 'refresh_status', 'bring_back', 'show', 'drop_tray')
        app = self.drained(process=mock.Mock(), job=None, placer=None, hidden=False, follow_shared_ini=mock.Mock(),
                           setting=lambda key: False, **{name: mock.Mock() for name in steps})
        app.__dict__.update(attributes)
        app.output.put((0,))
        return app

    def test_play_comes_back_when_a_step_of_the_game_end_fails(self):
        app = self.game_end(sync_ini=mock.Mock(side_effect=PermissionError('bbport.ini is locked')))
        with mock.patch.object(L, 'LANG', 'en'):
            app.drain_output()
        self.assertIsNone(app.process)
        app.stop_button.pack_forget.assert_called_once()
        app.refresh_status.assert_called_once()
        self.assertEqual(app.root.reported, ['PermissionError: bbport.ini is locked'])
        self.assertEqual(len(app.root.scheduled), 2)  # after_exit, and the next round

    def test_no_next_round_once_the_window_closed_with_the_game(self):
        app = self.game_end(hidden=True)
        with mock.patch.object(L, 'LANG', 'en'):
            app.drain_output()
        self.assertTrue(app.root.destroyed)
        self.assertEqual(app.root.scheduled, [])

    def test_a_line_whose_trophy_fails_still_reaches_the_log_page(self):
        """The line the helpers look for: a trophy toast that raised took it from the page."""
        def toast(_new):
            raise RuntimeError('toast')  # a new one each time, as the real one would be
        app = self.drained(append=mock.Mock(), tracker=mock.Mock(), trophies_changed=toast)
        for line in ('Runtime: trophy 7 unlocked\n', 'Runtime: trophy 8 unlocked\n', 'a line\n'):
            app.output.put(line)
        app.drain_output()
        self.assertEqual([c.args[0] for c in app.append.call_args_list],
                         ['Runtime: trophy 7 unlocked\n', 'Runtime: trophy 8 unlocked\n', 'a line\n'])
        self.assertEqual(app.root.reported, ['RuntimeError: toast'])
        self.assertEqual(len(app.root.scheduled), 1)


class FullDrive(io.StringIO):
    """A log file on a drive without room: every write fails, and so does closing it (its last line)."""

    def write(self, text):
        raise OSError(28, 'No space left on device')

    def close(self):
        if not self.closed:
            super().close()
            raise OSError(28, 'No space left on device')


class ReadOutputTests(unittest.TestCase):
    """last_run.log on a full drive: the reader goes on, so the game's output pipe never fills up."""

    def setUp(self):
        patcher = mock.patch.object(L, 'LANG', 'en')
        patcher.start()
        self.addCleanup(patcher.stop)
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)

    def read(self, opener, before=''):
        app = bare_launcher(app={'user_dir': self.folder.name})
        process = types.SimpleNamespace(stdout=io.BytesIO(b'one\r\ntwo\nthree\n'), wait=lambda: 0)
        real = L.RunLog
        with mock.patch.object(L, 'RunLog', lambda path, note: real(path, note, opener=opener)):
            app.read_output(process, before)
        items = []
        while not app.output.empty():
            items.append(app.output.get_nowait())
        return items

    def test_a_failing_write_stops_the_logging_not_the_reading(self):
        items = self.read(lambda *a, **k: FullDrive(), before='repaired\n')
        notes = [item for item in items if isinstance(item, str) and 'could not be written' in item]
        self.assertEqual(len(notes), 1)
        self.assertIn('No space left on device', notes[0])
        self.assertIn('last_run.log', notes[0])
        self.assertEqual([item for item in items if item in ('one\r\n', 'two\n', 'three\n')],
                         ['one\r\n', 'two\n', 'three\n'])
        self.assertEqual(items[-1], (0,))  # the game's end reaches the window

    def test_a_log_that_cannot_be_opened_is_said_too(self):
        items = self.read(mock.Mock(side_effect=PermissionError(13, 'Access is denied')))
        self.assertEqual(sum('could not be written' in item for item in items if isinstance(item, str)), 1)
        self.assertEqual(items[-1], (0,))

    def test_whatever_stops_the_forwarding_the_pipe_is_read_to_its_end(self):
        """An unread pipe freezes the game: the rest is read before the wait for the game's end."""
        app = bare_launcher(app={'user_dir': self.folder.name}, root=FakeRoot())
        stdout = io.BytesIO(b'one\n' + b'x' * 300_000 + b'\nlast\n')

        def forward(process, log):
            process.stdout.readline()
            raise RuntimeError('a bug')
        app.forward_output = forward
        app.read_output(types.SimpleNamespace(stdout=stdout, wait=lambda: 0))
        self.assertEqual(stdout.read(), b'')
        self.assertEqual(app.output.get_nowait(), (0,))
        run_ui_calls(app, wait=0)
        self.assertEqual(app.root.reported, ['RuntimeError: a bug'])

    def test_the_log_as_before_when_the_drive_has_room(self):
        self.read(open, before='repaired\n')
        self.assertEqual((Path(self.folder.name) / 'last_run.log').read_text(encoding='utf-8'),
                         'repaired\none\ntwo\nthree\n')


class ShaderCacheTests(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.object(L, 'LANG', 'en')
        patcher.start()
        self.addCleanup(patcher.stop)
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.cache = Path(self.folder.name) / 'cache'
        (self.cache / 'pipelines').mkdir(parents=True)
        (self.cache / 'pipelines' / 'a.bin').write_bytes(b'x')
        self.app = bare_launcher(process=None, app={'cache_dir': self.folder.name})

    def test_not_while_a_game_runs_from_elsewhere(self):
        """Started through Steam or a shortcut: the launcher has no process, the game holds the start mutex."""
        with mock.patch.object(L, 'game_underway', return_value=True):
            self.app.clear_cache()
        self.assertIn('Close the game first', self.app.messagebox.showinfo.call_args.args[1])
        self.assertTrue((self.cache / 'pipelines' / 'a.bin').exists())

    def test_cleared(self):
        with mock.patch.object(L, 'game_underway', return_value=False):
            self.app.clear_cache()
        self.assertFalse(self.cache.exists())
        self.assertIn('Shader cache cleared', self.app.messagebox.showinfo.call_args.args[1])

    @unittest.skipUnless(os.name == 'nt', 'Windows keeps an open file from being deleted')
    def test_a_failed_delete_is_said(self):
        with open(self.cache / 'pipelines' / 'a.bin', 'rb'), mock.patch.object(L, 'game_underway', return_value=False):
            self.app.clear_cache()
        self.app.messagebox.showinfo.assert_not_called()
        self.assertIn('Part of the shader cache could not be deleted', self.app.messagebox.showerror.call_args.args[1])


class SteamTests(unittest.TestCase):
    """Add to Steam: the wait for Steam to close (up to half a minute) runs off the Tk thread."""

    def setUp(self):
        import bbport_steam
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.steam, self.closed = Path(folder.name), threading.Event()
        patchers = [mock.patch.object(L, 'LANG', 'en'),
                    mock.patch.object(bbport_steam, 'steam_folder', return_value=self.steam),
                    mock.patch.object(bbport_steam, 'user_configs', return_value=[self.steam / 'config']),
                    mock.patch.object(bbport_steam, 'steam_running', side_effect=lambda: not self.closed.is_set()),
                    mock.patch.object(bbport_steam, 'add_shortcut'), mock.patch.object(L.subprocess, 'Popen'),
                    mock.patch.object(L.os, 'startfile', create=True)]
        started = []
        for patcher in patchers:
            started.append(patcher.start())
            self.addCleanup(patcher.stop)
        self.add, self.popen, self.startfile = started[-3:]
        self.app = bare_launcher(collect=mock.Mock(), process=None, tray=None, root=FakeRoot())
        self.app.messagebox.askyesno.return_value = True

    def test_the_window_does_not_wait_for_steam(self):
        app = self.app
        start = time.monotonic()
        app.add_to_steam()
        self.assertLess(time.monotonic() - start, 0.4)
        app.add_to_steam()  # a second click while it waits: said, nothing more
        self.assertIn('still being added to Steam', app.messagebox.showinfo.call_args.args[1])
        self.assertEqual(app.messagebox.askyesno.call_count, 1)
        self.assertTrue(app.ui_calls.empty())
        self.add.assert_not_called()
        self.closed.set()
        run_ui_calls(app, wait=10)
        self.popen.assert_called_once()
        self.assertEqual(self.add.call_args.args[0], self.steam / 'config' / 'shortcuts.vdf')
        self.startfile.assert_called_once_with('steam://open/games')
        self.assertIn('Bloodborne is in your Steam library', app.messagebox.showinfo.call_args.args[1])
        self.assertEqual(app.messagebox.showinfo.call_count, 2)
        self.assertFalse(app.steam_adding)
        self.assertFalse(app.root.destroyed)

    def test_closed_while_it_waits_it_finishes_first(self):
        """Ended at once, Steam stayed closed and a cut-off shortcuts.vdf lost every non-Steam game in it."""
        app = self.app
        app.add_to_steam()
        app.close()
        self.assertTrue(app.root.withdrawn)
        self.assertFalse(app.root.destroyed)
        self.add.assert_not_called()
        self.closed.set()
        run_ui_calls(app, wait=10)
        self.add.assert_called_once()
        self.startfile.assert_called_once_with('steam://open/games')  # Steam's library with the game: the answer
        app.messagebox.showinfo.assert_not_called()
        self.assertTrue(app.root.destroyed)

    def test_opened_again_meanwhile_it_stays_open(self):
        app = self.app
        app.root.deiconify = app.root.lift = app.root.focus_force = lambda: None
        app.root.state = lambda *_a: 'normal'
        app.add_to_steam()
        app.close()
        app.bring_back()  # a second start of the launcher brings this one to the front
        self.closed.set()
        run_ui_calls(app, wait=10)
        self.assertFalse(app.root.destroyed)
        app.messagebox.showinfo.assert_called_once()


class SetupGuideTests(unittest.TestCase):
    """The guide's fourth step: the saves, and a card that says Lone Hunter stays offline (no online controls)."""

    def setUp(self):
        import bbport_setup
        import tkinter
        from tkinter import ttk
        root = hidden_root(self)
        patcher = mock.patch.object(L, 'LANG', 'en')
        patcher.start()
        self.addCleanup(patcher.stop)
        variables = {}

        def var(key, _store):
            if key not in variables:
                variables[key] = tkinter.StringVar(root)
            return variables[key]
        self.app = bare_launcher(tk=tkinter, ttk=ttk, px=int, var=var, collect=mock.Mock(),
                                 saves_card=lambda body, **_options: tkinter.Frame(body))
        guide = self.guide = bbport_setup.SetupGuide.__new__(bbport_setup.SetupGuide)
        guide.app, guide.tk, guide.ttk, guide.px = self.app, tkinter, ttk, int
        guide.first = True
        self.body = tkinter.Frame(root)

    def test_found_saves_are_one_question_and_one_button(self):
        """No "Where do you come from?": the saves step says what it found and asks once; Import imports it."""
        import inspect
        import bbport_setup
        found = types.SimpleNamespace(source='shadPS4', when=lambda: 'yesterday')
        self.app.find_saves = lambda show: show([found])
        self.app.describe_save = lambda save: 'Hunter'
        self.app.save_target = lambda: Path(tempfile.gettempdir()) / 'no-saves-here'
        self.app.state_line = lambda parent, state, text, bg, wrap=0: __import__('tkinter').Label(parent, text=text)
        self.app.load_save = mock.Mock(return_value=('ok', 'Saves imported.'))
        self.guide.step_carry(self.body)
        shown = ' '.join(texts(self.body))
        self.assertIn('were found on this PC: shadPS4 (Hunter, last played yesterday). Do you want to import them?',
                      shown)
        button, = [w for w in widgets(self.body) if w.winfo_class() == 'TButton']
        self.assertEqual(str(button.cget('text')), 'Import')
        button.invoke()
        self.app.load_save.assert_called_once_with(found)
        self.assertIn('Saves imported.', ' '.join(texts(self.body)))
        self.assertNotIn('Where do you come from?', inspect.getsource(bbport_setup.SetupGuide.step_welcome))

    def test_the_frame_generation_box_decides(self):
        """Ticked: the card's frame generation; cleared: off, even when the original port's settings had it on."""
        import tkinter
        self.app.rating = types.SimpleNamespace(frame_gen='dlss')
        self.app.recommended = lambda res: (res, '2560x1440', [('ini', 'frame_gen', 'dlss', 'kept as it was')])
        self.app.apply_profile = mock.Mock()
        self.guide.choice, self.guide.frame_gen = '1440p', tkinter.BooleanVar(value=False)
        self.guide.apply_graphics()
        self.assertIn(('ini', 'frame_gen', 'off', ''), self.app.apply_profile.call_args[0][0])
        self.guide.frame_gen.set(True)
        self.guide.apply_graphics()
        self.assertIn(('ini', 'frame_gen', 'dlss', ''), self.app.apply_profile.call_args[0][0])

    def test_each_goal_has_its_resolution(self):
        """Quiet 720p (rated as 1080p); Smooth the display's 1440p, rated as the 1080p it renders as; Balanced the
        recommended 1440p."""
        import bbport_hardware as hardware
        app = self.app
        app.rating = hardware.assess(hardware.GPU_BY_ID['nvidia-rtx-5060-ti-8-gb'],
                                     hardware.cpu_from_name('AMD Ryzen 7 7700X 8-Core Processor'), 32)
        app.display_size = lambda: (2560, 1440)
        app.current_settings, app.app = lambda: {}, {}
        for goal, expected in (('quiet', ('1080p', '1280x720')), ('smooth', ('1080p', '2560x1440')),
                               ('balanced', ('1440p', '2560x1440'))):
            with self.subTest(goal=goal):
                app.var('goal', 'app').set(goal)
                res, output, entries = app.recommended()
                self.assertEqual((res, output), expected)
                self.assertIn(('ini', 'output_res', output), [entry[:3] for entry in entries])
        self.assertEqual(app.recommended('720p')[:2], ('1080p', '1280x720'))  # the guide's 720p card

    def test_the_frame_rate_says_up_to_120(self):
        """The unlocked mode with its own cap runs at most 120 FPS on screen: not "Unlocked" in the summaries."""
        app = self.app
        for mode, cap, expected in (('uncap', '', 'Up to 120 FPS'), ('uncap', '144', 'Unlocked, capped at 144 FPS'),
                                    ('uncap', '0', 'Unlocked (frame-time patch)'), ('60', '', '60 FPS')):
            with self.subTest(mode=mode, cap=cap):
                app.var('fps_mode', 'app').set(mode)
                app.var('frame_cap', 'app').set(cap)
                self.assertEqual(app.fps_text(), expected)

    def custom_app(self):
        import bbport_hardware as hardware
        app = self.app
        app.rating = hardware.assess(hardware.GPU_BY_ID['nvidia-rtx-5060-ti-8-gb'],
                                     hardware.cpu_from_name('AMD Ryzen 7 7700X 8-Core Processor'), 32)
        app.display_size = lambda: (2560, 1440)
        app.app = {}
        app.refresh_status = lambda: None
        app.remember_hardware = lambda signature: None
        app.gpu_line, app.cpu, app.ram = '', None, 32
        app.rating_views = []
        return app

    def test_a_change_by_hand_makes_the_goal_custom(self):
        """A goal's settings changed by hand (here, on another page or in the game's menu): "Custom"; choosing a goal
        applies its settings again, and Undo brings the own ones back with "Custom"."""
        app = self.custom_app()
        app.var('goal', 'app').set('balanced')
        app.apply_profile(app.recommended()[2], remember_undo=False)
        app.notice_custom()
        self.assertEqual(app.var('goal', 'app').get(), 'balanced')  # as applied: still the goal
        app.var('preset', 'ini').set('4')  # e.g. the game's menu
        app.notice_custom()
        self.assertEqual(app.var('goal', 'app').get(), 'custom')
        self.assertEqual(app.base_goal(), 'balanced')  # the recommendation stays the one it came from
        app.set_goal('smooth')
        self.assertEqual(app.var('preset', 'ini').get(), '3')
        app.undo_profile()
        self.assertEqual((app.var('goal', 'app').get(), app.var('preset', 'ini').get()), ('custom', '4'))

    def test_an_amd_card_gets_what_it_runs(self):
        """DLSS and its frame generation (settings from an NVIDIA PC) on a Radeon: FSR 4 and FSR 3.1, said on the
        status line; an automatic change, the goal stays (not "Custom")."""
        import bbport_hardware as hardware
        app = self.custom_app()
        rx9070 = hardware.GPU_BY_ID['amd-rx-9070-xt']
        app.rating = hardware.assess(rx9070, hardware.cpu_from_name('AMD Ryzen 7 7700X 8-Core Processor'), 32)
        app.detected_gpu = lambda: (rx9070, False, '')
        app.var('goal', 'app').set('balanced')
        app.var('upscaler', 'ini').set('dlss')
        app.var('frame_gen', 'ini').set('dlss')
        app.app['auto_applied'] = app.current_settings()
        app.status = mock.Mock()
        app.compatible_settings()
        self.assertEqual((app.var('upscaler', 'ini').get(), app.var('frame_gen', 'ini').get()), ('fsr4', 'fsr3'))
        self.assertIn('cannot run', app.status.configure.call_args[1]['text'])
        app.notice_custom()
        self.assertEqual(app.var('goal', 'app').get(), 'balanced')

    def test_a_goal_chosen_stays_chosen(self):
        """Choosing a goal applies its settings one after another: a check for changes by hand in between made it
        "Custom" (the goal Quiet showed Custom at once)."""
        app = self.custom_app()
        app.var('goal', 'app').set('balanced')
        app.apply_profile(app.recommended()[2], remember_undo=False)
        real = app.apply_settings

        def checked_halfway(settings):
            items = list(settings.items())
            real(dict(items[:len(items) // 2]))
            app.notice_custom()  # as a trace running idle tasks would, half way
            real(dict(items[len(items) // 2:]))
        app.apply_settings = checked_halfway
        for goal in ('quiet', 'smooth', 'balanced'):
            app.set_goal(goal)
            app.notice_custom()
            self.assertEqual(app.var('goal', 'app').get(), goal)

    def test_custom_opens_the_settings(self):
        """Custom, always there: it keeps the settings and opens them on Picture & performance; the recommendation
        stays the last goal's."""
        app = self.custom_app()
        app.var('goal', 'app').set('quiet')
        app.show, app.reveal_profile = mock.Mock(), mock.Mock()
        app.choose_custom()
        self.assertEqual((app.var('goal', 'app').get(), app.base_goal()), ('custom', 'quiet'))
        app.show.assert_called_once_with('picture')
        app.reveal_profile.assert_called_once()

    def test_the_render_resolution(self):
        app = self.custom_app()
        self.assertEqual(app.render_text('2560x1440', 'dlss', '3'), '1280 × 720 · Performance')
        self.assertEqual(app.render_text('2560x1440', 'dlss', '1'), '1707 × 960 · Quality')
        self.assertEqual(app.render_text('1920x1080', 'off', '1'), '1920 × 1080 · native, no upscaling')

    def test_a_closed_guide_leaves_no_goal_note_behind(self):
        """The guide's goal note is gone once it closes: a later goal change updated it and failed (TclError)."""
        import tkinter
        gone, kept = tkinter.Label(self.body), tkinter.Label(self.body)
        self.app.goal_notes = [gone, kept]
        gone.destroy()
        self.app.var('goal', 'app').set('quiet')
        self.app.show_goal()
        self.assertEqual(self.app.goal_notes, [kept])
        self.assertIn('720p', kept.cget('text'))

    def test_the_saves_step_says_offline_and_asks_for_no_account(self):
        self.guide.step_carry(self.body)
        shown = ' '.join(texts(self.body))
        self.assertIn('Offline, on this PC only', shown)
        self.assertIn('never connects to the internet', shown)
        for word in ('Sign in', 'Discord', 'Play online', 'SuperMedo', 'shadNet'):
            self.assertNotIn(word, shown)


class ReportToolTests(unittest.TestCase):
    def test_the_button_comes_back_whatever_stopped_the_tool(self):
        """The BB Report Tool that ran past its 5 minutes: "Collecting the report…" and a grey button for good."""
        import subprocess
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        app = bare_launcher(app={}, collect=mock.Mock())
        press, note = mock.Mock(), mock.Mock()
        with mock.patch.object(L, 'LANG', 'en'), mock.patch.object(L, 'DATA_DIR', Path(folder.name)), \
                mock.patch.object(L.bbport_help, 'report_tool', return_value=Path(folder.name) / 'tool.bat'), \
                mock.patch('subprocess.run', side_effect=subprocess.TimeoutExpired(['powershell'], 300)):
            app.save_report(press, note)
            run_ui_calls(app)
        self.assertEqual(press.state.call_args_list, [mock.call(['disabled']), mock.call(['!disabled'])])
        self.assertEqual(note.configure.call_args.kwargs['text'],
                         "Could not save it: Command '['powershell']' timed out after 300 seconds")


@unittest.skipUnless(os.name == 'nt', "the game test's monitor reads Windows' counters")
class MonitorTests(unittest.TestCase):
    def test_one_failed_sample_does_not_end_the_monitor(self):
        """A monitor that stopped read no more frame statistics: the game test took the game for frozen."""
        import bbport_benchmark

        class Quick(threading.Event):
            def wait(self, timeout=None):
                return super().wait(0.02)
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        log = Path(folder.name) / 'last_run.log'
        log.write_text('', encoding='utf-8')
        asked = []

        def game_pids():
            asked.append(1)
            if len(asked) == 1:
                raise RuntimeError('a process list that changed while it was read')
            return []
        counters = mock.Mock(**{'sample.return_value': (None, None)})
        with mock.patch.object(bbport_benchmark, 'game_pids', side_effect=game_pids), \
                mock.patch.object(bbport_benchmark, 'GpuCounters', return_value=counters):
            monitor = bbport_benchmark.Monitor(log)
            monitor.stop_event = Quick()
            monitor.start()
            try:
                for _i in range(250):
                    if len(asked) >= 2:
                        break
                    time.sleep(0.02)
                log.write_text('Frame stats: 60.0 FPS, worst frame 20.1 ms; 3 shader/pipeline compiles, 12.0 ms, '
                               '1500 draws/frame\n', encoding='utf-8')
                for _i in range(250):
                    if monitor.frames:
                        break
                    time.sleep(0.02)
            finally:
                monitor.stop()
        self.assertGreaterEqual(len(asked), 2)
        self.assertEqual([frame['fps'] for frame in monitor.frames], [60.0])
        counters.close.assert_called_once()


class PlacerTests(unittest.TestCase):
    def test_one_failing_look_does_not_end_the_placing(self):
        import bbport_display
        import ctypes
        looks = []

        def find():
            looks.append(1)
            raise ctypes.ArgumentError('a window that is gone')
        placer = bbport_display.Placer({}, (1920, 1080), find=find).start()
        try:
            for _i in range(100):
                if len(looks) >= 2:
                    break
                time.sleep(0.05)
        finally:
            placer.stop()
        self.assertGreaterEqual(len(looks), 2)


if __name__ == '__main__':
    unittest.main()
