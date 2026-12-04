# SPDX-License-Identifier: GPL-2.0-or-later
"""What's new: shown over the launcher at its first start in a new version (VERSION_TEXT, so every beta
counts), and again from Help > What's new (and the Play page's "New in version" line until seen).
NOTES holds each version's notice (what players must know or do, in every language: bbport_lang_news) and its changes
(in English). A version without notes shows nothing at start."""
import bbport_theme as theme

L = None  # bbport_launcher_win, set by bind()


def bind(module):
    global L
    L = module


def _(*texts):
    return L._(*texts)


def notes(version):
    """(notice, [(section, [change, ...]), ...]) of a version, or None."""
    return NOTES.get(version)


NOTES = {
    '1.2.0': (
        None,
        [('Goals', [
            'A new goal, "Custom": always there, it opens Picture & performance; any setting changed by hand, in '
            'the launcher or in the game\'s menu, makes the goal "Custom".',
            'The table "Settings for your PC" can be edited, the render resolution (the one the upscaler rebuilds '
            'from) included.',
            'The goals set frame generation: off with "Quiet", on with "Smooth" and "Balanced" where the graphics '
            'card can run it, at most 120 FPS on screen.',
            'A chosen goal stays chosen (before, choosing "Quiet" could switch to "Custom").',
         ]),
         ('Graphics', [
            'Frame generation (its type and multiplier) is on Picture & performance.',
            'Upscaler and frame generation follow the graphics card: an AMD card gets FSR 4 or FSR 3.1, never DLSS.',
            'All graphics (expert view) no longer repeats the settings of Picture & performance.',
         ]),
         ('Launcher', [
            'The setup guide asks only where the game is (usually the img0 folder, the one with eboot.bin).',
            'The "Player name" option is gone: it was the PSN name, and there is no PSN offline.',
         ])]),
    '1.0.0': (
        None,
        [('Lone Hunter', [
            'The first version of Lone Hunter: the Bloodborne PC port (bbport 1.9.8.6) made to run fully offline.',
            'It never connects to the internet: online play, Seamless co-op, the accounts and sign-in, the launcher '
            'updates, the downloads and the Discord status are gone, from the launcher and from the game itself.',
            'Everything the game needs is in the package: the FSR 4 files, fsr4vk (now built from its source) and '
            "AMD's and NVIDIA's files, each one checked before it was included (docs/SECURITY_REVIEW.md).",
            'Settings from the original port are kept; its online account, password and party code are dropped '
            'and never written again.',
         ]),
         ('Unchanged', [
            'The game itself, its graphics and upscalers, mods, patches, saves and backups, controls and the '
            'in-game menu work as in bbport 1.9.8.6.',
         ])]),
}


class NewsPanel:
    """Over the whole window below the title bar, like the setup guide: a card with the version's notice
    and changes. Continue (Enter / Esc) closes it; it counts as seen once shown."""

    def __init__(self, app, version):
        self.app, tk, ttk, px = app, app.tk, app.ttk, app.px
        notice, sections = notes(version)
        self.frame = tk.Frame(app.root, bg=theme.DEEP)
        top = app.titlebar_height() if hasattr(app, 'titlebar_height') else 0
        self.frame.place(x=0, y=top, relwidth=1, relheight=1, height=-top)
        self.frame.lift()
        card = tk.Frame(self.frame, bg=theme.CARD, highlightthickness=1, highlightbackground=theme.BORDER_STRONG)
        card.place(relx=0.5, rely=0.5, anchor='center', width=px(760), relheight=0.88)

        head = tk.Frame(card, bg=theme.CARD)
        head.pack(fill='x', padx=px(28), pady=(px(24), px(10)))
        tk.Label(head, text=_("WHAT'S NEW"), bg=theme.CARD, fg=theme.GOLD, font=(theme.HEAD, 9)).pack(anchor='w')
        tk.Label(head, text=_('Version {}').format(version), bg=theme.CARD, fg=theme.TEXT_STRONG,
                 font=(theme.HEAD_BOLD, 19)).pack(anchor='w')

        bar = tk.Frame(card, bg=theme.CARD)
        bar.pack(side='bottom', fill='x', padx=px(28), pady=(px(12), px(22)))
        ttk.Button(bar, text=_('Continue'), style='Accent.TButton', command=self.close).pack(side='right')

        if notice:
            box = tk.Frame(card, bg=theme.SURFACE, highlightthickness=1, highlightbackground=theme.GOLD)
            box.pack(fill='x', padx=px(28), pady=(0, px(12)))
            tk.Label(box, text='ⓘ  ' + _('Important'), bg=theme.SURFACE, fg=theme.GOLD_LIGHT,
                     font=(theme.BODY_SEMI, 10)).pack(anchor='w', padx=px(14), pady=(px(10), 0))
            tk.Label(box, text=notice(), bg=theme.SURFACE, fg=theme.TEXT, font=(theme.BODY, 10), justify='left',
                     wraplength=px(680)).pack(anchor='w', padx=px(14), pady=(px(4), px(12)))

        body = tk.Frame(card, bg=theme.CARD)
        body.pack(fill='both', expand=True, padx=(px(28), px(12)))
        text = tk.Text(body, bg=theme.CARD, fg=theme.TEXT, relief='flat', bd=0, highlightthickness=0, wrap='word',
                       font=(theme.BODY, 10), padx=0, pady=0, cursor='arrow', spacing1=px(2), spacing3=px(4))
        scroll = ttk.Scrollbar(body, orient='vertical', command=text.yview)
        text.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right', fill='y')
        text.pack(side='left', fill='both', expand=True)
        text.tag_configure('section', font=(theme.BODY_SEMI, 11), foreground=theme.GOLD_LIGHT,
                           spacing1=px(10), spacing3=px(4))
        text.tag_configure('item', lmargin1=px(4), lmargin2=px(20))
        for index, (section, items) in enumerate(sections):
            text.insert('end', ('\n' if index else '') + _(section) + '\n', 'section')
            for item in items:
                text.insert('end', '•  ' + _(item) + '\n', 'item')
        text.configure(state='disabled')  # read only (still scrolls and selects)

        for key in ('<Escape>', '<Return>'):  # on the panel, which has the focus: the launcher's own stay
            self.frame.bind(key, lambda _e: self.close())
        self.frame.focus_set()
        app.app['seen_version'] = version  # shown: not again at the next start, whatever closes it

    def close(self):
        self.frame.destroy()
        self.app.news_panel = None
        self.app.collect()  # the seen version saved now, not only when the launcher closes
        self.app.refresh_status()
