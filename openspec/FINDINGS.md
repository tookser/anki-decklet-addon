# AnkiDecklets. Расхождения, ошибки и допущения

Эти наблюдения остаются за пределами требований к поведению дополнения. Ссылки на спецификации показывают, какие функции затронуты. [Связь требований с кодом и тестами](TRACEABILITY.md) описана отдельно.

**При переносе коллекции важны обе части стопки.** В коллекции хранится список, а текст находится в папке `user_files/` установленного дополнения. По одному списку восстановить CSV нельзя. Это особенно важно при удалении дополнения и использовании команды отладки для очистки конфигурации.

## Известные ошибки из репозитория

Номера сохранены из [KNOWN-BUGS.md](../KNOWN-BUGS.md). Ожидаемое поведение из этого файла не включено в требования.

### BUG-01 После установки меню может появиться только при перезапуске

Руководство предлагает перезапустить Anki. Дополнение пытается добавить меню при загрузке модуля, если главное окно уже доступно. Установка в запущенном Anki отдельно не проверялась.

[KNOWN-BUGS.md 1–3](../KNOWN-BUGS.md#L1-L3) · [USER-GUIDE.md 9–10](../USER-GUIDE.md#L9-L10) · [USER-GUIDE.md 80](../USER-GUIDE.md#L80) · [ankidecklets/__init__.py 288–300](../ankidecklets/__init__.py#L288-L300)

[UI-01 Меню дополнения](specs/addon-interface/spec.md#requirement-ui-01-меню-дополнения)

### BUG-02 После удаления дополнения остаются записи без файлов

Автор сообщает, что удаление дополнения оставляет метаданные в коллекции, а копии CSV исчезают. Список строится по метаданным. Во временной коллекции после удаления отдельной копии запись осталась видна, а просмотр показал ошибку. Удаление самого дополнения не проверялось.

[KNOWN-BUGS.md 5–7](../KNOWN-BUGS.md#L5-L7) · [USER-GUIDE.md 70–74](../USER-GUIDE.md#L70-L74) · [stack_repository.py 23–28](../ankidecklets/csv_stack_manager/stack_repository.py#L23-L28) · [dialogs.py 379–384](../ankidecklets/ui/dialogs.py#L379-L384)

[STO-04 Сведения о стопке в коллекции](specs/stack-storage/spec.md#requirement-sto-04-сведения-о-стопке-в-коллекции) · [LIST-03 Ошибка чтения](specs/stack-browser/spec.md#requirement-list-03-ошибка-чтения)

### BUG-03 В предпросмотре файла меняется разделитель

В окне добавления файла строка `hola,привет` отобразилась с табуляцией между полями. Утилита разбирает CSV и заново соединяет поля через табуляцию. При сохранении используется проверенный исходный текст. В окне выбора для импорта запятая осталась на месте.

[KNOWN-BUGS.md 9–11](../KNOWN-BUGS.md#L9-L11) · [dialogs.py 157–166](../ankidecklets/ui/dialogs.py#L157-L166) · [file_utils.py 139–145](../ankidecklets/utils/file_utils.py#L139-L145) · [stack_manager.py 31–32](../ankidecklets/csv_stack_manager/stack_manager.py#L31-L32) · [dialogs.py 379–390](../ankidecklets/ui/dialogs.py#L379-L390)

[ADD-03 Предпросмотр исходного файла](specs/stack-creation/spec.md#requirement-add-03-предпросмотр-исходного-файла) · [STO-01 Независимая копия](specs/stack-storage/spec.md#requirement-sto-01-независимая-копия) · [LIST-02 Просмотр выбранной стопки](specs/stack-browser/spec.md#requirement-list-02-просмотр-выбранной-стопки)

## Что удалось воспроизвести

Проверки выполнены в изолированных временных каталогах. Для работы с коллекцией использовались Anki и aqt 25.9.5. Результаты относятся к этой версии и проверенным данным.

### OBS-01 Тег не добавился при успешном прямом импорте

В пустую коллекцию через `CSVImporter.import_csv` передали CSV с двумя новыми парами слов и `ImportOptions(tags=["probe-tag"])`. Метод вернул `success=True` и `imported_count=2`. Поиск `tag:probe-tag` не нашёл заметок. В выводе появилась ошибка `'Note' object cannot be interpreted as an integer`.

Обработчик принял элементы `response.log.new` за числовые идентификаторы. Исключение при добавлении тегов осталось внутри обработчика. Автотест S10 подставляет числовой элемент и не задаёт теги. Вывод касается только вызова из Python.

[csv_importer.py 100–110](../ankidecklets/csv_stack_manager/csv_importer.py#L100-L110) · [csv_importer.py 158–175](../ankidecklets/csv_stack_manager/csv_importer.py#L158-L175) · [test_stack_storage.py 122–131](../tests/test_stack_storage.py#L122-L131)

[API-03 Прямой импорт по пути](specs/csv-import-api/spec.md#requirement-api-03-прямой-импорт-по-пути) · [API-04 Результат прямого импорта](specs/csv-import-api/spec.md#requirement-api-04-результат-прямого-импорта)

### OBS-02 Статистика повторно учитывает вложенную колоду

В коллекции с одной заметкой и одной карточкой в `Study::Spanish` команда показала `2 notes`. При подсчёте `Study` уже включает карточку из `Study::Spanish`. Затем код прибавляет её ещё раз. Кроме того, функция запрашивает число карточек, а подпись говорит о заметках. Поэтому в спецификации зафиксирован только вызов команды и вывод результата.

[debug_commands.py 28–43](../ankidecklets/debug_commands.py#L28-L43) · [debug_commands.py 49–58](../ankidecklets/debug_commands.py#L49-L58) · [manual_tests.md 45](../tests/manual_tests.md#L45)

[DBG-03 Доступность команд отладки](specs/diagnostics/spec.md#requirement-dbg-03-доступность-команд-отладки)

### OBS-03 Команда очистки убирает список, но оставляет CSV

После создания двух тестовых стопок одну удалили обычной командой, затем вызвали `clean_config`. В коллекции осталось `csv_stack_manager = {}`. Файл второй стопки остался в `user_files/` и больше не виден в списке. Команда напрямую заменяет весь объект, включая другие ключи внутри него. Удаление отдельных стопок через хранилище здесь не вызывается.

Русская подпись «Отладка: сбросить настройки» может ввести в заблуждение. Параметр `debug` хранится отдельно и от этой команды не сбрасывается.

[messages.po 39–40](../ankidecklets/locales/ru/LC_MESSAGES/messages.po#L39-L40) · [debug_commands.py 78–82](../ankidecklets/debug_commands.py#L78-L82) · [stack_repository.py 16–25](../ankidecklets/csv_stack_manager/stack_repository.py#L16-L25) · [config.py 51–63](../ankidecklets/config.py#L51-L63) · [manual_tests.md 47](../tests/manual_tests.md#L47)

[DBG-05 Очистка конфигурации коллекции](specs/diagnostics/spec.md#requirement-dbg-05-очистка-конфигурации-коллекции) · [STO-08 Удаление одной стопки](specs/stack-storage/spec.md#requirement-sto-08-удаление-одной-стопки)

### OBS-04 Некоторые текстовые данные вызывают исключение при разборе

Вызов `CSVValidator.validate_content` для `a,b\rc,d\r` с одиночными символами возврата каретки вызвал `csv.Error`. В отдельном примере поле из 131 073 символов превысило лимит парсера в этом окружении. В обоих случаях метод не вернул обычный результат проверки. Обработчики добавления перехватывают исключения и выводят ошибку. Универсальный предел размера файла из этого не следует.

[validation.py 4–6](../ankidecklets/utils/validation.py#L4-L6) · [validation.py 115–135](../ankidecklets/utils/validation.py#L115-L135) · [ankidecklets/__init__.py 93–100](../ankidecklets/__init__.py#L93-L100) · [ankidecklets/__init__.py 121–128](../ankidecklets/__init__.py#L121-L128) · [ankidecklets/__init__.py 248–262](../ankidecklets/__init__.py#L248-L262)

[CSV-02 Пустой текст и управляющие символы](specs/csv-validation/spec.md#requirement-csv-02-пустой-текст-и-управляющие-символы) · [CSV-06 Подсчёт записей](specs/csv-validation/spec.md#requirement-csv-06-подсчёт-записей)

## Возможные ошибки и риски

Следующие выводы основаны на коде и отдельных проверках. Полный пользовательский сценарий для каждого риска не воспроизводился.

### RISK-01 Изменение коллекции может быть не связано с импортом

Обработчик запоминает признаки изменения заметок и карточек без проверки источника операции. Пока окно открыто, постороннее изменение в той же коллекции может обновить дату использования или вызвать вопрос об удалении. При имитации событий одного сигнала было достаточно. Подтверждение по-прежнему требуется для удаления. Одновременную работу двух операций в интерфейсе Anki не проверяли.

[ankidecklets/__init__.py 142–155](../ankidecklets/__init__.py#L142-L155) · [ankidecklets/__init__.py 162–182](../ankidecklets/__init__.py#L162-L182) · [TODO.md 21](../dev_docs/TODO.md#L21) · [INTRO.md 66](../ai_docs/INTRO.md#L66)

[IMP-05 Проверка изменений в коллекции](specs/stack-import/spec.md#requirement-imp-05-проверка-изменений-в-коллекции) · [IMP-06 Сохранение или удаление после импорта](specs/stack-import/spec.md#requirement-imp-06-сохранение-или-удаление-после-импорта)

### RISK-02 Параметры прямого импорта могут создать ложные ожидания

В `ImportOptions` есть поля `deck_id`, `import_mode`, `allow_duplicates`, `update_existing` и `is_html`. Метод `import_csv` не передаёт их в запрос. `encoding` и `delimiter` используются в программном предпросмотре. Выбор колоды в окне Anki проходит по другому пути. В TODO есть сообщение о возможном импорте в другую колоду, но связь с этим кодом не доказана.

[csv_importer.py 19–36](../ankidecklets/csv_stack_manager/csv_importer.py#L19-L36) · [csv_importer.py 88–110](../ankidecklets/csv_stack_manager/csv_importer.py#L88-L110) · [csv_importer.py 122–129](../ankidecklets/csv_stack_manager/csv_importer.py#L122-L129) · [ankidecklets/__init__.py 134–152](../ankidecklets/__init__.py#L134-L152) · [TODO.md 26](../dev_docs/TODO.md#L26) · [TODO.md 151–156](../dev_docs/TODO.md#L151-L156)

[API-01 Проверка и просмотр файла](specs/csv-import-api/spec.md#requirement-api-01-проверка-и-просмотр-файла) · [API-03 Прямой импорт по пути](specs/csv-import-api/spec.md#requirement-api-03-прямой-импорт-по-пути) · [IMP-04 Передача файла в Anki](specs/stack-import/spec.md#requirement-imp-04-передача-файла-в-anki)

### RISK-03 При ошибке прямого импорта счётчик ошибок может остаться нулевым

При передаче пути к отсутствующему файлу метод вернул `success=False`, описание сбоя и непустой список `errors`. При этом `error_count` сохранил начальное значение 0. В коде нет правила, какие ошибки следует учитывать в этом счётчике.

[csv_importer.py 44–58](../ankidecklets/csv_stack_manager/csv_importer.py#L44-L58) · [csv_importer.py 112–120](../ankidecklets/csv_stack_manager/csv_importer.py#L112-L120)

[API-04 Результат прямого импорта](specs/csv-import-api/spec.md#requirement-api-04-результат-прямого-импорта)

### RISK-04 Предпросмотр и проверка могут выбрать разные разделители

Утилита предпросмотра берёт первые 1024 символа файла. Проверка при сохранении рассматривает весь короткий текст либо первые 20 непустых строк длинного текста. Если в конце встречается другой разделитель, результаты могут разойтись. Выбор формата в штатном импорте делает Anki.

[file_utils.py 64–81](../ankidecklets/utils/file_utils.py#L64-L81) · [file_utils.py 98–114](../ankidecklets/utils/file_utils.py#L98-L114) · [file_utils.py 130–145](../ankidecklets/utils/file_utils.py#L130-L145) · [validation.py 125–128](../ankidecklets/utils/validation.py#L125-L128) · [ankidecklets/__init__.py 147–151](../ankidecklets/__init__.py#L147-L151)

[ADD-03 Предпросмотр исходного файла](specs/stack-creation/spec.md#requirement-add-03-предпросмотр-исходного-файла) · [CSV-04 Объём данных для поиска разделителя](specs/csv-validation/spec.md#requirement-csv-04-объём-данных-для-поиска-разделителя) · [IMP-04 Передача файла в Anki](specs/stack-import/spec.md#requirement-imp-04-передача-файла-в-anki)

## Расхождения в документации и коде

| Тема | Что расходится | Основание |
| --- | --- | --- |
| Число карточек | Список и запрос случайного импорта называют число «карточками». В `card_count` записано число записей CSV. Итоговое количество новых заметок и карточек зависит от импорта в Anki. | [stack_manager.py 50–57](../ankidecklets/csv_stack_manager/stack_manager.py#L50-L57) · [widgets.py 185–191](../ankidecklets/ui/widgets.py#L185-L191) · [ankidecklets/__init__.py 220–222](../ankidecklets/__init__.py#L220-L222) · [USER-GUIDE.md 83](../USER-GUIDE.md#L83) |
| Меню | В TODO указано отдельное подменю добавления. В актуальном коде три команды находятся прямо в AnkiDecklets. В INTRO сохранилось старое название настроек и отсутствует команда очистки. | [TODO.md 18](../dev_docs/TODO.md#L18) · [INTRO.md 75–84](../ai_docs/INTRO.md#L75-L84) · [ankidecklets/__init__.py 49–68](../ankidecklets/__init__.py#L49-L68) |
| Параметры и миграции | В старом плане есть настройка целевой колоды. В текущем окне доступна только отладка. В TODO отмечено удаление старого модуля настроек. Сам [файл](../ankidecklets/csv_stack_manager/settings_manager.py) остался, но весь его код закомментирован. | [PLAN-1.md 11–13](../ai_docs/PLAN-1.md#L11-L13) · [settings_dialog.py 27–47](../ankidecklets/ui/settings_dialog.py#L27-L47) · [TODO.md 7](../dev_docs/TODO.md#L7) |
| Кодировки и формат | В проекте решения упомянуты распознавание BOM, UTF-16 и сохранение разделителя в `StackInfo`. Действующий код читает файлы как UTF-8, в метаданных поля `delimiter` нет. Проверка CP1251 закомментирована. | [PLAN-5-SOLUTION.md 82–93](../ai_docs/PLAN-5-SOLUTION.md#L82-L93) · [file_utils.py 32–42](../ankidecklets/utils/file_utils.py#L32-L42) · [stack_info.py 32–39](../ankidecklets/csv_stack_manager/stack_info.py#L32-L39) · [test_plan5_validation.py 83–101](../tests/test_plan5_validation.py#L83-L101) |
| Состав данных | Идея хранить текст внутри метаданных осталась в плане. Реализация хранит CSV в отдельном файле. При сборке `user_files/` исключается из пакета. При первом обращении код может создать папку. | [PLAN-5-SOLUTION.md 89](../ai_docs/PLAN-5-SOLUTION.md#L89) · [README.md 67–69](../README.md#L67-L69) · [build.sh 9–10](../build.sh#L9-L10) · [config.py 72–76](../ankidecklets/config.py#L72-L76) · [stack_repository.py 41–49](../ankidecklets/csv_stack_manager/stack_repository.py#L41-L49) |
| Сведения о колодах | Методы `get_deck_info` и `get_all_decks` существуют в классе, но сразу вызывают `NotImplementedError`. Их нельзя считать работающими операциями API. | [csv_importer.py 131–156](../ankidecklets/csv_stack_manager/csv_importer.py#L131-L156) |

## Допущения и границы подтверждения

| Допущение | Почему оно важно | Основание |
| --- | --- | --- |
| Метаданные имеют ожидаемую структуру | Отдельно обрабатывается отсутствие `filename`. Для записей с `filename` код рассчитывает на поля, совместимые с конструктором `StackInfo`. Поведение при произвольной порче записи не определено. | [stack_repository.py 23–34](../ankidecklets/csv_stack_manager/stack_repository.py#L23-L34) · [stack_info.py 32–39](../ankidecklets/csv_stack_manager/stack_info.py#L32-L39) |
| Папка с копиями доступна для текущей установки | Путь зависит от папки дополнения, список — от открытой коллекции. В коде нет автоматического переноса CSV между устройствами. Синхронизация не проверялась. | [config.py 65–76](../ankidecklets/config.py#L65-L76) · [stack_repository.py 16–21](../ankidecklets/csv_stack_manager/stack_repository.py#L16-L21) · [USER-GUIDE.md 70–74](../USER-GUIDE.md#L70-L74) · [manual_tests.md 54–57](../tests/manual_tests.md#L54-L57) |
| Повторная запись при откате возможна | При отказе удаления файла код пытается восстановить старые метаданные. Если повторная запись тоже даст сбой, согласованность двух хранилищ не гарантирована. S11 проверяет только один отказ. | [stack_repository.py 52–64](../ankidecklets/csv_stack_manager/stack_repository.py#L52-L64) · [test_stack_storage.py 133–138](../tests/test_stack_storage.py#L133-L138) |
| Данные помещаются в память | Файл читается целиком. Валидатор собирает все записи в список, а окно выбора читает весь сохранённый текст. В проекте не указан проверенный максимальный объём CSV. | [validation.py 75–82](../ankidecklets/utils/validation.py#L75-L82) · [validation.py 125–135](../ankidecklets/utils/validation.py#L125-L135) · [dialogs.py 379–390](../ankidecklets/ui/dialogs.py#L379-L390) · [manual_tests.md 54–57](../tests/manual_tests.md#L54-L57) |
| Источники полномочий | Доступ к коллекции даёт Anki. Файловые операции выполняются с правами процесса. Проверка имени копии и запрет символических ссылок относятся к операциям со стопками. Для прямого метода импорта путь передаёт вызывающий код. | [stack_info.py 41–52](../ankidecklets/csv_stack_manager/stack_info.py#L41-L52) · [stack_repository.py 52–64](../ankidecklets/csv_stack_manager/stack_repository.py#L52-L64) · [csv_importer.py 88–94](../ankidecklets/csv_stack_manager/csv_importer.py#L88-L94) · [ankidecklets/__init__.py 185–192](../ankidecklets/__init__.py#L185-L192) |

В спецификации не включены [проект редактора стопок](../ai_docs/ai_proposal.md), корзина, автоматическая миграция, ручной выбор языка и другие [отложенные задачи](../dev_docs/TODO.md#L40-L53). В архиве нет реализации этих пользовательских функций.
