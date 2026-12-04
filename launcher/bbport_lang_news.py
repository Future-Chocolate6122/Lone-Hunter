# SPDX-License-Identifier: GPL-2.0-or-later
"""The What's new window (bbport_news): its own texts and each version's notice, in every language
besides English. Keyed by the English text like bbport_lang; merged into its tables on import. A
version's list of changes stays in English, like its release notes."""
import bbport_lang

KEYS = [
    "WHAT'S NEW",
    'Version {}',
    'Continue',
    'Important',
    'What changed in this version, and what to know.',
]
TEXTS = {
    'ru': ['ЧТО НОВОГО', 'Версия {}', 'Продолжить', 'Важно', 'Что изменилось в этой версии и что нужно знать.'],
    'ar': ['ما الجديد', 'الإصدار {}', 'متابعة', 'مهم', 'ما الذي تغيّر في هذا الإصدار وما يجب معرفته.'],
    'es': ['NOVEDADES', 'Versión {}', 'Continuar', 'Importante', 'Qué cambió en esta versión y qué debes saber.'],
    'pt': ['NOVIDADES', 'Versão {}', 'Continuar', 'Importante', 'O que mudou nesta versão e o que você precisa saber.'],
    'fr': ['NOUVEAUTÉS', 'Version {}', 'Continuer', 'Important', 'Ce qui a changé dans cette version, et ce qu’il faut savoir.'],
    'de': ['NEUIGKEITEN', 'Version {}', 'Weiter', 'Wichtig', 'Was sich in dieser Version geändert hat und was du wissen solltest.'],
    'it': ['NOVITÀ', 'Versione {}', 'Continua', 'Importante', 'Cosa è cambiato in questa versione e cosa sapere.'],
    'pl': ['NOWOŚCI', 'Wersja {}', 'Dalej', 'Ważne', 'Co zmieniło się w tej wersji i co warto wiedzieć.'],
    'tr': ['YENİLİKLER', 'Sürüm {}', 'Devam', 'Önemli', 'Bu sürümde neler değişti ve bilmeniz gerekenler.'],
    'zh': ['新内容', '版本 {}', '继续', '重要', '此版本的变化，以及需要了解的事项。'],
    'ja': ['新着情報', 'バージョン {}', '続ける', '重要', 'このバージョンの変更点と知っておくべきこと。'],
    'ko': ['새로운 소식', '버전 {}', '계속', '중요', '이 버전에서 바뀐 점과 알아 둘 내용.'],
}

for _language, _texts in TEXTS.items():
    assert len(_texts) == len(KEYS), (_language, len(_texts), len(KEYS))
    bbport_lang.EXTRA_TRANSLATIONS.setdefault(_language, {}).update(zip(KEYS, _texts))
