# SPDX-License-Identifier: GPL-2.0-or-later
"""Lone Hunter's own launcher texts (the offline version: no online play, no updates, no downloads), in every
language besides English. Keyed by the English text like bbport_lang; merged into its tables on import."""
import bbport_lang

KEYS = [
    'Its summary is in the clipboard, to paste with the zip.',
    "Save a report: a zip with the log, your settings and this PC's details (no passwords). Give it to whoever "
    'helps you, so they see the cause at once.',
    "Included with Lone Hunter, checked file by file (built by Q2RTX from AMD's MIT-licensed FidelityFX source).",
    'Both are included with Lone Hunter: fsr4vk built from its source, and AMD DX12.',
    '• FSR 4 files missing: FSR 3.1 is used meanwhile. Unpack Lone Hunter again (Help)',
    'AMD FSR 4 needs the Microsoft Visual C++ Redistributable (Help)',
    'Offline, on this PC only',
    'Bring your saves along from other versions.',
    'Copied: paste it where you ask for help.',
    'Lone Hunter plays offline and never connects to the internet: no accounts, no online play, no updates or '
    'downloads. Your saves stay in your saves folder, and the launcher keeps backups of them.',
    "The port does not come with the game, and it can't give out game files or help anyone find them: use a dump "
    'of a game you own.',
    'Show all {}',
    'Install the Microsoft Visual C++ Redistributable 2015-2022 for x64 (VC_redist.x64.exe, made by Microsoft). '
    'Lone Hunter does not download it.',
    'Files of Lone Hunter are missing',
    'The package brings everything the game needs, the FSR 4 files among them. One is missing or was changed: the '
    'zip was not unpacked completely, or an antivirus moved a file away.',
    'Unpack the Lone Hunter zip again into a new, empty folder.',
    'Move your user folder (your saves) and bbport.ini from the old folder into the new one.',
    'An antivirus took a file: restore it from its quarantine and add the Lone Hunter folder to its exclusions.',
    'Your saves',
]
TEXTS = {
    'ru': [
        'Сводка скопирована в буфер обмена — вставьте её вместе с архивом.',
        'Сохраните отчёт: архив с журналом, вашими настройками и сведениями об этом ПК (без паролей). Передайте его '
        'тому, кто вам помогает, — так причина будет видна сразу.',
        'Входят в Lone Hunter и проверяются пофайлово (собраны Q2RTX из исходников AMD FidelityFX под лицензией MIT).',
        'Оба входят в Lone Hunter: fsr4vk, собранный из исходников, и AMD DX12.',
        '• Нет файлов FSR 4: пока используется FSR 3.1. Распакуйте Lone Hunter заново (Помощь)',
        'AMD FSR 4 нужен Microsoft Visual C++ Redistributable (Помощь)',
        'Офлайн, только на этом ПК',
        'Перенесите сохранения из других версий.',
        'Скопировано: вставьте туда, где просите помощи.',
        'Lone Hunter работает офлайн и никогда не подключается к интернету: никаких аккаунтов, сетевой игры, '
        'обновлений и загрузок. Ваши сохранения остаются в папке сохранений, а лаунчер делает их резервные копии.',
        'Порт не включает игру и не может раздавать её файлы или помогать их искать: используйте дамп своей копии '
        'игры.',
        'Показать все ({})',
        'Установите Microsoft Visual C++ Redistributable 2015–2022 для x64 (VC_redist.x64.exe от Microsoft). '
        'Lone Hunter его не скачивает.',
        'Не хватает файлов Lone Hunter',
        'Пакет содержит всё, что нужно игре, включая файлы FSR 4. Один из файлов отсутствует или изменён: архив '
        'распакован не полностью или антивирус переместил файл.',
        'Распакуйте архив Lone Hunter заново в новую пустую папку.',
        'Перенесите папку user (ваши сохранения) и bbport.ini из старой папки в новую.',
        'Антивирус забрал файл: восстановите его из карантина и добавьте папку Lone Hunter в исключения.',
        'Ваши сохранения',
    ],
    'ar': [
        'الملخص في الحافظة، لتلصقه مع ملف zip.',
        'احفظ تقريرًا: ملف zip فيه السجل وإعداداتك وبيانات هذا الحاسوب (بدون كلمات مرور). أعطه لمن يساعدك ليرى '
        'السبب فورًا.',
        'مضمّنة مع Lone Hunter ومفحوصة ملفًا ملفًا (بناها Q2RTX من شيفرة AMD FidelityFX المرخّصة بـ MIT).',
        'كلاهما مضمّن مع Lone Hunter: ‏fsr4vk مبنيّ من شيفرته المصدرية، و AMD DX12.',
        '• ملفات FSR 4 مفقودة: يُستخدم FSR 3.1 مؤقتًا. فكّ ضغط Lone Hunter من جديد (المساعدة)',
        'يحتاج AMD FSR 4 إلى Microsoft Visual C++ Redistributable (المساعدة)',
        'دون اتصال، على هذا الحاسوب فقط',
        'انقل حفظاتك من الإصدارات الأخرى.',
        'تم النسخ: الصقه حيث تطلب المساعدة.',
        'يعمل Lone Hunter دون اتصال ولا يتصل بالإنترنت أبدًا: لا حسابات ولا لعب عبر الإنترنت ولا تحديثات ولا '
        'تنزيلات. تبقى حفظاتك في مجلد الحفظ، ويحتفظ المشغّل بنسخ احتياطية منها.',
        'لا يأتي المنفذ مع اللعبة، ولا يمكنه توزيع ملفاتها أو المساعدة في العثور عليها: استخدم نسخة مستخرجة من '
        'لعبة تملكها.',
        'عرض الكل ({})',
        'ثبّت Microsoft Visual C++ Redistributable 2015-2022 لنظام x64 (الملف VC_redist.x64.exe من Microsoft). '
        'لا يقوم Lone Hunter بتنزيله.',
        'ملفات Lone Hunter مفقودة',
        'تحتوي الحزمة على كل ما تحتاجه اللعبة، ومنها ملفات FSR 4. أحد الملفات مفقود أو مُعدَّل: لم يُفكّ ضغط ملف '
        'zip بالكامل، أو نقل برنامج مكافحة الفيروسات ملفًا.',
        'فكّ ضغط ملف Lone Hunter من جديد في مجلد جديد فارغ.',
        'انقل مجلد user (حفظاتك) والملف bbport.ini من المجلد القديم إلى الجديد.',
        'أخذ برنامج مكافحة الفيروسات ملفًا: استعده من الحجر وأضف مجلد Lone Hunter إلى استثناءاته.',
        'حفظاتك',
    ],
    'es': [
        'El resumen está en el portapapeles, para pegarlo junto al zip.',
        'Guarda un informe: un zip con el registro, tus ajustes y los datos de este PC (sin contraseñas). Dáselo a '
        'quien te ayude, así verá la causa enseguida.',
        'Incluidos en Lone Hunter y comprobados archivo por archivo (generados por Q2RTX a partir del código de AMD '
        'FidelityFX con licencia MIT).',
        'Ambos vienen incluidos en Lone Hunter: fsr4vk compilado desde su código fuente y AMD DX12.',
        '• Faltan archivos de FSR 4: mientras tanto se usa FSR 3.1. Descomprime Lone Hunter de nuevo (Ayuda)',
        'AMD FSR 4 necesita Microsoft Visual C++ Redistributable (Ayuda)',
        'Sin conexión, solo en este PC',
        'Trae tus partidas de otras versiones.',
        'Copiado: pégalo donde pidas ayuda.',
        'Lone Hunter funciona sin conexión y nunca se conecta a internet: sin cuentas, sin juego en línea, sin '
        'actualizaciones ni descargas. Tus partidas se quedan en tu carpeta de partidas y el launcher guarda copias '
        'de seguridad.',
        'El port no incluye el juego y no puede dar archivos del juego ni ayudar a encontrarlos: usa un volcado de '
        'un juego que tengas.',
        'Mostrar todos ({})',
        'Instala Microsoft Visual C++ Redistributable 2015-2022 para x64 (VC_redist.x64.exe, de Microsoft). '
        'Lone Hunter no lo descarga.',
        'Faltan archivos de Lone Hunter',
        'El paquete trae todo lo que necesita el juego, entre ello los archivos de FSR 4. Falta uno o ha cambiado: '
        'el zip no se descomprimió entero o un antivirus movió un archivo.',
        'Descomprime de nuevo el zip de Lone Hunter en una carpeta nueva y vacía.',
        'Mueve tu carpeta user (tus partidas) y bbport.ini de la carpeta antigua a la nueva.',
        'Si un antivirus se llevó un archivo: restáuralo de la cuarentena y añade la carpeta de Lone Hunter a sus '
        'exclusiones.',
        'Tus partidas',
    ],
    'pt': [
        'O resumo está na área de transferência, para colar junto com o zip.',
        'Salve um relatório: um zip com o log, suas configurações e os dados deste PC (sem senhas). Entregue a quem '
        'estiver ajudando, para que veja a causa na hora.',
        'Incluídos no Lone Hunter e verificados arquivo por arquivo (gerados pelo Q2RTX a partir do código AMD '
        'FidelityFX com licença MIT).',
        'Ambos estão incluídos no Lone Hunter: fsr4vk compilado a partir do código-fonte e AMD DX12.',
        '• Faltam arquivos do FSR 4: enquanto isso o FSR 3.1 é usado. Extraia o Lone Hunter de novo (Ajuda)',
        'O AMD FSR 4 precisa do Microsoft Visual C++ Redistributable (Ajuda)',
        'Offline, só neste PC',
        'Traga seus saves de outras versões.',
        'Copiado: cole onde você pedir ajuda.',
        'O Lone Hunter roda offline e nunca se conecta à internet: sem contas, sem jogo online, sem atualizações nem '
        'downloads. Seus saves ficam na pasta de saves, e o launcher faz backups deles.',
        'O port não vem com o jogo e não pode fornecer arquivos do jogo nem ajudar a encontrá-los: use um dump de um '
        'jogo seu.',
        'Mostrar todos ({})',
        'Instale o Microsoft Visual C++ Redistributable 2015-2022 para x64 (VC_redist.x64.exe, da Microsoft). '
        'O Lone Hunter não o baixa.',
        'Faltam arquivos do Lone Hunter',
        'O pacote traz tudo o que o jogo precisa, inclusive os arquivos do FSR 4. Um deles está faltando ou foi '
        'alterado: o zip não foi extraído por completo ou um antivírus moveu um arquivo.',
        'Extraia o zip do Lone Hunter de novo em uma pasta nova e vazia.',
        'Mova sua pasta user (seus saves) e o bbport.ini da pasta antiga para a nova.',
        'Um antivírus levou um arquivo: restaure-o da quarentena e adicione a pasta do Lone Hunter às exclusões.',
        'Seus saves',
    ],
    'fr': [
        'Le résumé est dans le presse-papiers, à coller avec le zip.',
        'Enregistrez un rapport : un zip avec le journal, vos réglages et les infos de ce PC (sans mots de passe). '
        'Donnez-le à qui vous aide : la cause se voit tout de suite.',
        'Inclus avec Lone Hunter, vérifiés fichier par fichier (générés par Q2RTX à partir des sources AMD '
        'FidelityFX sous licence MIT).',
        'Les deux sont inclus avec Lone Hunter : fsr4vk compilé depuis ses sources, et AMD DX12.',
        '• Fichiers FSR 4 manquants : FSR 3.1 est utilisé en attendant. Décompressez Lone Hunter à nouveau (Aide)',
        'AMD FSR 4 a besoin de Microsoft Visual C++ Redistributable (Aide)',
        'Hors ligne, sur ce PC uniquement',
        'Récupérez vos sauvegardes d’autres versions.',
        'Copié : collez-le là où vous demandez de l’aide.',
        'Lone Hunter fonctionne hors ligne et ne se connecte jamais à internet : pas de compte, pas de jeu en ligne, '
        'pas de mises à jour ni de téléchargements. Vos sauvegardes restent dans votre dossier de sauvegardes, et le '
        'lanceur en garde des copies.',
        'Le portage ne fournit pas le jeu et ne peut ni distribuer ses fichiers ni aider à les trouver : utilisez un '
        'dump d’un jeu que vous possédez.',
        'Tout afficher ({})',
        'Installez Microsoft Visual C++ Redistributable 2015-2022 pour x64 (VC_redist.x64.exe, de Microsoft). '
        'Lone Hunter ne le télécharge pas.',
        'Des fichiers de Lone Hunter manquent',
        'Le paquet contient tout ce dont le jeu a besoin, dont les fichiers FSR 4. L’un d’eux manque ou a été '
        'modifié : le zip n’a pas été décompressé entièrement, ou un antivirus a déplacé un fichier.',
        'Décompressez à nouveau le zip de Lone Hunter dans un nouveau dossier vide.',
        'Déplacez votre dossier user (vos sauvegardes) et bbport.ini de l’ancien dossier vers le nouveau.',
        'Un antivirus a pris un fichier : restaurez-le depuis la quarantaine et ajoutez le dossier de Lone Hunter à '
        'ses exclusions.',
        'Vos sauvegardes',
    ],
    'de': [
        'Die Zusammenfassung ist in der Zwischenablage, zum Einfügen zusammen mit dem Zip.',
        'Einen Bericht speichern: ein Zip mit dem Log, deinen Einstellungen und den Angaben zu diesem PC (ohne '
        'Passwörter). Gib es dem, der dir hilft – so sieht er die Ursache sofort.',
        'In Lone Hunter enthalten und Datei für Datei geprüft (von Q2RTX aus AMDs MIT-lizenziertem '
        'FidelityFX-Quellcode erstellt).',
        'Beide sind in Lone Hunter enthalten: fsr4vk aus seinem Quellcode gebaut und AMD DX12.',
        '• FSR-4-Dateien fehlen: Solange wird FSR 3.1 verwendet. Lone Hunter neu entpacken (Hilfe)',
        'AMD FSR 4 braucht das Microsoft Visual C++ Redistributable (Hilfe)',
        'Offline, nur auf diesem PC',
        'Bring deine Spielstände aus anderen Versionen mit.',
        'Kopiert: Füge es dort ein, wo du um Hilfe bittest.',
        'Lone Hunter läuft offline und verbindet sich nie mit dem Internet: keine Konten, kein Online-Spiel, keine '
        'Updates oder Downloads. Deine Spielstände bleiben in deinem Spielstandordner, und der Launcher legt '
        'Sicherungen davon an.',
        'Der Port enthält das Spiel nicht und kann weder Spieldateien weitergeben noch beim Finden helfen: Nutze '
        'einen Dump eines Spiels, das du besitzt.',
        'Alle {} zeigen',
        'Installiere das Microsoft Visual C++ Redistributable 2015–2022 für x64 (VC_redist.x64.exe von Microsoft). '
        'Lone Hunter lädt es nicht herunter.',
        'Dateien von Lone Hunter fehlen',
        'Das Paket bringt alles mit, was das Spiel braucht, auch die FSR-4-Dateien. Eine davon fehlt oder wurde '
        'verändert: Das Zip wurde nicht vollständig entpackt, oder ein Virenscanner hat eine Datei verschoben.',
        'Entpacke das Lone-Hunter-Zip neu in einen neuen, leeren Ordner.',
        'Verschiebe deinen user-Ordner (deine Spielstände) und bbport.ini aus dem alten Ordner in den neuen.',
        'Ein Virenscanner hat eine Datei genommen: Hole sie aus der Quarantäne zurück und nimm den '
        'Lone-Hunter-Ordner in seine Ausnahmen auf.',
        'Deine Spielstände',
    ],
    'it': [
        'Il riepilogo è negli appunti, da incollare insieme allo zip.',
        'Salva un report: uno zip con il log, le tue impostazioni e i dati di questo PC (senza password). Dallo a chi '
        'ti aiuta, così vedrà subito la causa.',
        'Inclusi in Lone Hunter e verificati file per file (generati da Q2RTX dal codice AMD FidelityFX con licenza '
        'MIT).',
        'Entrambi sono inclusi in Lone Hunter: fsr4vk compilato dal suo codice sorgente e AMD DX12.',
        '• Mancano file di FSR 4: nel frattempo si usa FSR 3.1. Estrai di nuovo Lone Hunter (Aiuto)',
        'AMD FSR 4 richiede Microsoft Visual C++ Redistributable (Aiuto)',
        'Offline, solo su questo PC',
        'Porta con te i salvataggi delle altre versioni.',
        'Copiato: incollalo dove chiedi aiuto.',
        'Lone Hunter funziona offline e non si connette mai a internet: niente account, niente gioco online, niente '
        'aggiornamenti né download. I tuoi salvataggi restano nella cartella dei salvataggi e il launcher ne tiene '
        'dei backup.',
        'Il port non include il gioco e non può fornire file di gioco né aiutare a trovarli: usa il dump di un gioco '
        'che possiedi.',
        'Mostra tutti ({})',
        'Installa Microsoft Visual C++ Redistributable 2015-2022 per x64 (VC_redist.x64.exe, di Microsoft). '
        'Lone Hunter non lo scarica.',
        'Mancano file di Lone Hunter',
        'Il pacchetto contiene tutto ciò che serve al gioco, compresi i file di FSR 4. Uno manca o è stato '
        'modificato: lo zip non è stato estratto del tutto, oppure un antivirus ha spostato un file.',
        'Estrai di nuovo lo zip di Lone Hunter in una cartella nuova e vuota.',
        'Sposta la cartella user (i tuoi salvataggi) e bbport.ini dalla vecchia cartella a quella nuova.',
        'Un antivirus ha preso un file: ripristinalo dalla quarantena e aggiungi la cartella di Lone Hunter alle sue '
        'esclusioni.',
        'I tuoi salvataggi',
    ],
    'pl': [
        'Podsumowanie jest w schowku – wklej je razem z plikiem zip.',
        'Zapisz raport: plik zip z logiem, Twoimi ustawieniami i danymi tego komputera (bez haseł). Przekaż go '
        'osobie, która Ci pomaga – od razu zobaczy przyczynę.',
        'Dołączone do Lone Hunter i sprawdzane plik po pliku (zbudowane przez Q2RTX z kodu AMD FidelityFX na '
        'licencji MIT).',
        'Oba są dołączone do Lone Hunter: fsr4vk zbudowany ze źródeł oraz AMD DX12.',
        '• Brak plików FSR 4: na razie używany jest FSR 3.1. Rozpakuj Lone Hunter ponownie (Pomoc)',
        'AMD FSR 4 wymaga Microsoft Visual C++ Redistributable (Pomoc)',
        'Offline, tylko na tym komputerze',
        'Przenieś zapisy gry z innych wersji.',
        'Skopiowano: wklej tam, gdzie prosisz o pomoc.',
        'Lone Hunter działa offline i nigdy nie łączy się z internetem: bez kont, gry online, aktualizacji i '
        'pobierania. Twoje zapisy zostają w folderze zapisów, a launcher robi ich kopie zapasowe.',
        'Port nie zawiera gry i nie może udostępniać jej plików ani pomagać ich szukać: użyj zrzutu gry, którą '
        'posiadasz.',
        'Pokaż wszystkie ({})',
        'Zainstaluj Microsoft Visual C++ Redistributable 2015–2022 dla x64 (VC_redist.x64.exe od Microsoftu). '
        'Lone Hunter go nie pobiera.',
        'Brakuje plików Lone Hunter',
        'Pakiet zawiera wszystko, czego potrzebuje gra, w tym pliki FSR 4. Jednego brakuje lub został zmieniony: zip '
        'nie został w pełni rozpakowany albo antywirus przeniósł plik.',
        'Rozpakuj zip Lone Hunter ponownie do nowego, pustego folderu.',
        'Przenieś folder user (Twoje zapisy) i bbport.ini ze starego folderu do nowego.',
        'Antywirus zabrał plik: przywróć go z kwarantanny i dodaj folder Lone Hunter do jego wyjątków.',
        'Twoje zapisy',
    ],
    'tr': [
        'Özet panoda; zip ile birlikte yapıştırın.',
        'Rapor kaydedin: günlük, ayarlarınız ve bu PC’nin bilgileriyle bir zip (şifreler olmadan). Size yardım eden '
        'kişiye verin, nedeni hemen görsün.',
        'Lone Hunter ile birlikte gelir ve dosya dosya denetlenir (Q2RTX tarafından AMD’nin MIT lisanslı FidelityFX '
        'kaynağından oluşturuldu).',
        'İkisi de Lone Hunter ile birlikte gelir: kaynağından derlenen fsr4vk ve AMD DX12.',
        '• FSR 4 dosyaları eksik: bu arada FSR 3.1 kullanılıyor. Lone Hunter’ı yeniden çıkarın (Yardım)',
        'AMD FSR 4 için Microsoft Visual C++ Redistributable gerekir (Yardım)',
        'Çevrimdışı, yalnızca bu PC’de',
        'Kayıtlarınızı diğer sürümlerden getirin.',
        'Kopyalandı: yardım istediğiniz yere yapıştırın.',
        'Lone Hunter çevrimdışı çalışır ve internete hiç bağlanmaz: hesap, çevrimiçi oyun, güncelleme ya da indirme '
        'yok. Kayıtlarınız kayıt klasörünüzde kalır ve başlatıcı bunların yedeklerini tutar.',
        'Port oyunu içermez; oyun dosyası veremez ve bulunmasına yardım edemez: sahip olduğunuz bir oyunun dökümünü '
        'kullanın.',
        'Tümünü göster ({})',
        'x64 için Microsoft Visual C++ Redistributable 2015-2022’yi kurun (Microsoft’un VC_redist.x64.exe dosyası). '
        'Lone Hunter bunu indirmez.',
        'Lone Hunter dosyaları eksik',
        'Paket, FSR 4 dosyaları dahil oyunun ihtiyaç duyduğu her şeyi içerir. Biri eksik ya da değiştirilmiş: zip '
        'tamamen çıkarılmamış ya da bir antivirüs bir dosyayı taşımış.',
        'Lone Hunter zip’ini yeni ve boş bir klasöre yeniden çıkarın.',
        'user klasörünüzü (kayıtlarınız) ve bbport.ini’yi eski klasörden yenisine taşıyın.',
        'Bir antivirüs bir dosyayı aldıysa: karantinadan geri yükleyin ve Lone Hunter klasörünü istisnalarına '
        'ekleyin.',
        'Kayıtlarınız',
    ],
    'zh': [
        '摘要已复制到剪贴板，可与 zip 一起粘贴。',
        '保存报告：包含日志、你的设置和这台电脑信息的 zip（不含密码）。交给帮助你的人，他们能立即看到原因。',
        '随 Lone Hunter 附带，并逐个文件校验（由 Q2RTX 基于 AMD 以 MIT 许可发布的 FidelityFX 源代码生成）。',
        '两者都随 Lone Hunter 附带：从源代码构建的 fsr4vk，以及 AMD DX12。',
        '• 缺少 FSR 4 文件：暂时使用 FSR 3.1。请重新解压 Lone Hunter（帮助）',
        'AMD FSR 4 需要 Microsoft Visual C++ Redistributable（帮助）',
        '离线，仅在这台电脑上',
        '从其他版本带来你的存档。',
        '已复制：粘贴到你求助的地方。',
        'Lone Hunter 离线运行，从不连接互联网：没有账号、没有联机、没有更新或下载。你的存档留在存档文件夹中，'
        '启动器会为其保留备份。',
        '本移植不包含游戏，也不能提供游戏文件或帮助寻找：请使用你拥有的游戏的转储。',
        '显示全部（{}）',
        '请安装 x64 版 Microsoft Visual C++ Redistributable 2015-2022（Microsoft 的 VC_redist.x64.exe）。'
        'Lone Hunter 不会下载它。',
        'Lone Hunter 的文件缺失',
        '安装包包含游戏所需的一切，包括 FSR 4 文件。其中一个缺失或被更改：zip 未完整解压，或杀毒软件移走了文件。',
        '将 Lone Hunter 的 zip 重新解压到一个新的空文件夹。',
        '把 user 文件夹（你的存档）和 bbport.ini 从旧文件夹移到新文件夹。',
        '杀毒软件拿走了文件：从隔离区恢复它，并把 Lone Hunter 文件夹加入排除项。',
        '你的存档',
    ],
    'ja': [
        '概要はクリップボードにあります。zip と一緒に貼り付けてください。',
        'レポートを保存：ログ、設定、この PC の情報を含む zip（パスワードは含みません）。手伝ってくれる人に渡せば、'
        '原因をすぐに確認できます。',
        'Lone Hunter に同梱され、ファイルごとに検証済み（Q2RTX が AMD の MIT ライセンスの FidelityFX ソースから生成）。',
        'どちらも Lone Hunter に同梱：ソースからビルドした fsr4vk と AMD DX12。',
        '• FSR 4 のファイルがありません：その間は FSR 3.1 を使います。Lone Hunter を展開し直してください（ヘルプ）',
        'AMD FSR 4 には Microsoft Visual C++ Redistributable が必要です（ヘルプ）',
        'オフライン、この PC のみ',
        '他のバージョンからセーブデータを持ってきましょう。',
        'コピーしました：助けを求める場所に貼り付けてください。',
        'Lone Hunter はオフラインで動作し、インターネットには一切接続しません：アカウントもオンラインプレイも、'
        'アップデートやダウンロードもありません。セーブデータはセーブフォルダーに残り、ランチャーがバックアップを保管します。',
        '本ポートにゲームは含まれず、ゲームファイルの提供や入手の手助けもできません：所有するゲームのダンプを使ってください。',
        'すべて表示（{}）',
        'x64 用 Microsoft Visual C++ Redistributable 2015-2022（Microsoft の VC_redist.x64.exe）をインストールして'
        'ください。Lone Hunter はダウンロードしません。',
        'Lone Hunter のファイルがありません',
        'パッケージにはゲームに必要なものがすべて含まれており、FSR 4 のファイルもその一つです。どれかが欠けているか'
        '変更されています：zip が完全に展開されていないか、ウイルス対策ソフトがファイルを移動しました。',
        'Lone Hunter の zip を新しい空のフォルダーに展開し直してください。',
        'user フォルダー（セーブデータ）と bbport.ini を古いフォルダーから新しいフォルダーへ移してください。',
        'ウイルス対策ソフトがファイルを持ち去った場合：検疫から復元し、Lone Hunter のフォルダーを除外に追加してください。',
        'セーブデータ',
    ],
    'ko': [
        '요약이 클립보드에 있습니다. zip과 함께 붙여 넣으세요.',
        '보고서 저장: 로그, 설정, 이 PC 정보가 담긴 zip(비밀번호 제외). 도와주는 사람에게 주면 원인을 바로 볼 수 '
        '있습니다.',
        'Lone Hunter에 포함되어 있으며 파일별로 검증됩니다(Q2RTX가 AMD의 MIT 라이선스 FidelityFX 소스로 생성).',
        '둘 다 Lone Hunter에 포함되어 있습니다: 소스에서 빌드한 fsr4vk와 AMD DX12.',
        '• FSR 4 파일 없음: 그동안 FSR 3.1을 사용합니다. Lone Hunter의 압축을 다시 푸세요(도움말)',
        'AMD FSR 4에는 Microsoft Visual C++ Redistributable이 필요합니다(도움말)',
        '오프라인, 이 PC에서만',
        '다른 버전의 세이브를 가져오세요.',
        '복사됨: 도움을 요청하는 곳에 붙여 넣으세요.',
        'Lone Hunter는 오프라인으로 실행되며 인터넷에 전혀 연결하지 않습니다: 계정, 온라인 플레이, 업데이트, '
        '다운로드가 없습니다. 세이브는 세이브 폴더에 남고, 런처가 백업을 보관합니다.',
        '이 포트에는 게임이 포함되어 있지 않으며 게임 파일을 제공하거나 찾는 것을 도울 수 없습니다: 직접 소유한 '
        '게임의 덤프를 사용하세요.',
        '모두 보기({})',
        'x64용 Microsoft Visual C++ Redistributable 2015-2022(Microsoft의 VC_redist.x64.exe)를 설치하세요. '
        'Lone Hunter는 이를 다운로드하지 않습니다.',
        'Lone Hunter 파일이 없습니다',
        '패키지에는 FSR 4 파일을 포함해 게임에 필요한 모든 것이 들어 있습니다. 그중 하나가 없거나 변경되었습니다: '
        'zip 압축이 완전히 풀리지 않았거나 백신이 파일을 옮겼습니다.',
        'Lone Hunter zip의 압축을 새 빈 폴더에 다시 푸세요.',
        'user 폴더(세이브)와 bbport.ini를 이전 폴더에서 새 폴더로 옮기세요.',
        '백신이 파일을 가져갔다면: 격리에서 복원하고 Lone Hunter 폴더를 예외에 추가하세요.',
        '내 세이브',
    ],
}

for _language, _texts in TEXTS.items():
    assert len(_texts) == len(KEYS), (_language, len(_texts), len(KEYS))
    for _key, _text in zip(KEYS, _texts):
        assert _key.count('{}') == _text.count('{}'), (_language, _key)
    bbport_lang.EXTRA_TRANSLATIONS.setdefault(_language, {}).update(zip(KEYS, _texts))
