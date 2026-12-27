# AnkiDecklets. Связь требований с кодом и тестами

В восьми спецификациях **49 требований**. Для них описано **123 сценария**. У каждого требования есть ссылка на реализацию. Отдельно собраны [расхождения, ошибки и допущения](FINDINGS.md).

Основа разбора — исходный архив `archive.zip`. Идентификатор из заголовка архива — `217d5e6ee2f172fb3af499d3b32f55c3b303fc7c0b1b423b23122526e75c087f`. Чтобы открыть код и тесты по относительным ссылкам, поместите папку `openspec/` в корень этой версии репозитория. Номера строк относятся к этому снимку.

## Что проверено

Команда `python -m pytest -q -p no:cacheprovider` завершилась успешно. Прошли **33 из 33** тестовых случаев. В 27 есть явные проверки результата. Ещё шесть вызывают код и печатают результат, поэтому они помогают заметить исключения, но не подтверждают правильность вывода.

Окружение проверки — Python 3.12.16, Anki и aqt 25.9.5, pytest 8.4.2, Qt в режиме `offscreen`. В [процессе выпуска](../.github/workflows/release.yml#L20-L40) указан Python 3.9.16. Полный запуск приложения с ручным прохождением всех пунктов [списка проверок](../tests/manual_tests.md) не проводился.

У **29 из 49** требований есть хотя бы одна связанная автоматическая проверка результата. Для 14 других требований есть пункты ручной проверки. Ещё для шести прямых проверок в репозитории нет. Одна связь с тестом может охватывать только часть требования.

| Спецификация | Требований | Сценариев | С проверкой результата |
| --- | --- | --- | --- |
| [Создание стопок](specs/stack-creation/spec.md) | 7 | 18 | 5 |
| [Проверка данных CSV](specs/csv-validation/spec.md) | 8 | 21 | 7 |
| [Хранение стопок](specs/stack-storage/spec.md) | 8 | 22 | 8 |
| [Список и просмотр стопок](specs/stack-browser/spec.md) | 5 | 13 | 1 |
| [Импорт стопок через Anki](specs/stack-import/spec.md) | 6 | 16 | 3 |
| [Импорт CSV из Python](specs/csv-import-api/spec.md) | 4 | 8 | 4 |
| [Интерфейс дополнения](specs/addon-interface/spec.md) | 3 | 7 | 0 |
| [Настройки и диагностика](specs/diagnostics/spec.md) | 8 | 18 | 1 |
| **Всего** | 49 | 123 | 29 |

## Как читать таблицы

Ссылка в первом столбце ведёт к требованию. Каждый сценарий содержит исходные условия (`GIVEN`), действие (`WHEN`) и наблюдаемый результат (`THEN`). Метка `MUST` обозначает правило текущей версии.

- **S, V, L** — тесты с проверками результата для хранилища, CSV и журнала соответственно. Ссылки ведут к функциям тестов. [Указатель тестов](#указатель-тестов) содержит их полные имена.
- **C, U** — вызовы из тестов, которые выводят данные без сравнения с ожидаемым результатом.
- **Ручная** — номера строк в `tests/manual_tests.md`. Они указывают, что предложено проверить вручную.
- **Нет** — прямой проверки этого требования в репозитории не найдено. Дополнительные наблюдения при разборе указаны отдельно.

## Границы описания

Точки входа — меню Anki и [интерфейс Python](../ankidecklets/csv_stack_manager/__init__.py#L7-L20). Собственных HTTP-маршрутов, таблиц SQL, миграций базы, учётных записей и ролей в дополнении нет. Действия с колодами выполняет Anki. Сборка и выпуск относятся к разработке и не входят в пользовательские функции.

Дополнение проверяет путь к файлу и обрабатывает отказы системы в чтении и удалении. Они описаны в CSV-01, STO-06, STO-08 и LIST-03. Подтверждение удаления выражает выбор пользователя. Флажок отладки меняет видимость команд. Ни один из этих механизмов не устанавливает роль пользователя.

### Где хранятся данные

| Данные | Место и формат | Реализация |
| --- | --- | --- |
| Содержимое стопки | Один CSV в `user_files/` установленного дополнения. Файл кодируется в UTF-8. | [config.py 72–76](../ankidecklets/config.py#L72-L76) · [stack_repository.py 36–50](../ankidecklets/csv_stack_manager/stack_repository.py#L36-L50) |
| Список стопок | В текущей коллекции по ключу `csv_stack_manager` хранится объект с массивом `stacks`. | [config.py 12](../ankidecklets/config.py#L12) · [stack_repository.py 16–25](../ankidecklets/csv_stack_manager/stack_repository.py#L16-L25) |
| Одна запись | `id` — строка UUID, `name` — название, `filename` — имя файла, `added_date` — дата и время ISO, `card_count` — целое число записей CSV, `last_used` — дата и время ISO либо `null`. | [stack_info.py 32–39](../ankidecklets/csv_stack_manager/stack_info.py#L32-L39) · [stack_manager.py 50–57](../ankidecklets/csv_stack_manager/stack_manager.py#L50-L57) · [stack_repository.py 66–74](../ankidecklets/csv_stack_manager/stack_repository.py#L66-L74) |
| Настройки дополнения | Через `addonManager` по имени папки установки. Начальные значения — `version=1` и `debug=false`. | [config.json 1–4](../ankidecklets/config.json#L1-L4) · [config.py 51–63](../ankidecklets/config.py#L51-L63) |

## Создание стопок

| Требование | Реализация | Проверки | Что охвачено и чего не хватает |
| --- | --- | --- | --- |
| [ADD-01 Сохранение без импорта](specs/stack-creation/spec.md#requirement-add-01-сохранение-без-импорта) | [ankidecklets/__init__.py 79–99](../ankidecklets/__init__.py#L79-L99) · [ankidecklets/__init__.py 106–128](../ankidecklets/__init__.py#L106-L128) · [ankidecklets/__init__.py 234–262](../ankidecklets/__init__.py#L234-L262) · [stack_manager.py 24–59](../ankidecklets/csv_stack_manager/stack_manager.py#L24-L59) · [stack_repository.py 36–50](../ankidecklets/csv_stack_manager/stack_repository.py#L36-L50) | [S1](../tests/test_stack_storage.py#L34-L48) · [S3](../tests/test_stack_storage.py#L64-L73) · [Ручная 11–13](../tests/manual_tests.md#L11-L13) | Тесты проверяют сохранение. Изменения в колодах отдельно не проверяются. |
| [ADD-02 Выбор файла и названия](specs/stack-creation/spec.md#requirement-add-02-выбор-файла-и-названия) | [dialogs.py 61–85](../ankidecklets/ui/dialogs.py#L61-L85) · [dialogs.py 94–142](../ankidecklets/ui/dialogs.py#L94-L142) · [dialogs.py 173–180](../ankidecklets/ui/dialogs.py#L173-L180) | [Ручная 11](../tests/manual_tests.md#L11) | В списке ручных проверок есть добавление файла. Условия доступности кнопки не уточнены. |
| [ADD-03 Предпросмотр исходного файла](specs/stack-creation/spec.md#requirement-add-03-предпросмотр-исходного-файла) | [dialogs.py 78–88](../ankidecklets/ui/dialogs.py#L78-L88) · [dialogs.py 144–171](../ankidecklets/ui/dialogs.py#L144-L171) · [file_utils.py 117–145](../ankidecklets/utils/file_utils.py#L117-L145) · [file_utils.py 210–232](../ankidecklets/utils/file_utils.py#L210-L232) | [C1](../tests/test_csv_import_test.py#L17-L47) · [U1](../tests/test_utils_only.py#L24-L53) · [Ручная 11](../tests/manual_tests.md#L11) | Тесты утилит печатают результат. Они не проверяют окно и текст сообщения. |
| [ADD-04 Проверка пути при добавлении](specs/stack-creation/spec.md#requirement-add-04-проверка-пути-при-добавлении) | [stack_manager.py 24–32](../ankidecklets/csv_stack_manager/stack_manager.py#L24-L32) · [ankidecklets/__init__.py 89–100](../ankidecklets/__init__.py#L89-L100) | [S1](../tests/test_stack_storage.py#L34-L48) · [Ручная 11](../tests/manual_tests.md#L11) | Автотест проверяет расширение в верхнем регистре. Ошибки пути не покрыты. |
| [ADD-05 Ввод текста](specs/stack-creation/spec.md#requirement-add-05-ввод-текста) | [dialogs.py 255–271](../ankidecklets/ui/dialogs.py#L255-L271) · [ankidecklets/__init__.py 116–128](../ankidecklets/__init__.py#L116-L128) · [stack_manager.py 34–35](../ankidecklets/csv_stack_manager/stack_manager.py#L34-L35) · [messages.po 242–243](../ankidecklets/locales/ru/LC_MESSAGES/messages.po#L242-L243) | [S3](../tests/test_stack_storage.py#L64-L73) · [S5](../tests/test_stack_storage.py#L84-L88) · [Ручная 13](../tests/manual_tests.md#L13) | Проверяются данные и отказ при пустом тексте. Подстановка имени происходит в окне. |
| [ADD-06 Добавление из буфера обмена](specs/stack-creation/spec.md#requirement-add-06-добавление-из-буфера-обмена) | [ankidecklets/__init__.py 234–262](../ankidecklets/__init__.py#L234-L262) · [csv_importer.py 178–181](../ankidecklets/csv_stack_manager/csv_importer.py#L178-L181) · [stack_manager.py 37–42](../ankidecklets/csv_stack_manager/stack_manager.py#L37-L42) · [messages.po 124–125](../ankidecklets/locales/ru/LC_MESSAGES/messages.po#L124-L125) | [S3](../tests/test_stack_storage.py#L64-L73) · [Ручная 12](../tests/manual_tests.md#L12) | В автотесте источник текста заменён. Диалоги, отсутствие буфера и пустой буфер не проверяются. |
| [ADD-07 Результат проверки при сохранении](specs/stack-creation/spec.md#requirement-add-07-результат-проверки-при-сохранении) | [ankidecklets/__init__.py 71–76](../ankidecklets/__init__.py#L71-L76) · [ankidecklets/__init__.py 93–100](../ankidecklets/__init__.py#L93-L100) · [ankidecklets/__init__.py 121–128](../ankidecklets/__init__.py#L121-L128) · [ankidecklets/__init__.py 248–262](../ankidecklets/__init__.py#L248-L262) · [stack_manager.py 44–59](../ankidecklets/csv_stack_manager/stack_manager.py#L44-L59) | [S3](../tests/test_stack_storage.py#L64-L73) · [S5](../tests/test_stack_storage.py#L84-L88) | Проверяются предупреждение и отказ при пустом вводе. Порядок сообщений виден в коде. |

## Проверка данных CSV

| Требование | Реализация | Проверки | Что охвачено и чего не хватает |
| --- | --- | --- | --- |
| [CSV-01 Чтение файла](specs/csv-validation/spec.md#requirement-csv-01-чтение-файла) | [validation.py 72–99](../ankidecklets/utils/validation.py#L72-L99) · [file_utils.py 32–42](../ankidecklets/utils/file_utils.py#L32-L42) · [stack_manager.py 31–32](../ankidecklets/csv_stack_manager/stack_manager.py#L31-L32) | [V10](../tests/test_plan5_validation.py#L104-L114) · [S1](../tests/test_stack_storage.py#L34-L48) · [C2](../tests/test_csv_import_test.py#L50-L75) · [U2](../tests/test_utils_only.py#L64-L88) | Есть проверки UTF-8 и двоичного файла. Нет отдельного теста отказа в доступе. |
| [CSV-02 Пустой текст и управляющие символы](specs/csv-validation/spec.md#requirement-csv-02-пустой-текст-и-управляющие-символы) | [validation.py 20–21](../ankidecklets/utils/validation.py#L20-L21) · [validation.py 111–123](../ankidecklets/utils/validation.py#L111-L123) · [stack_manager.py 44–48](../ankidecklets/csv_stack_manager/stack_manager.py#L44-L48) | [V1](../tests/test_plan5_validation.py#L15-L20) · [V5](../tests/test_plan5_validation.py#L48-L54) · [V11](../tests/test_plan5_validation.py#L117-L120) · [S5](../tests/test_stack_storage.py#L84-L88) | Проверены пустой ввод, нулевой символ и табуляция. Остальные коды заданы в выражении проверки. |
| [CSV-03 Выбор разделителя](specs/csv-validation/spec.md#requirement-csv-03-выбор-разделителя) | [file_utils.py 17–19](../ankidecklets/utils/file_utils.py#L17-L19) · [file_utils.py 84–114](../ankidecklets/utils/file_utils.py#L84-L114) · [validation.py 125–128](../ankidecklets/utils/validation.py#L125-L128) | [V4](../tests/test_plan5_validation.py#L39-L45) · [V5](../tests/test_plan5_validation.py#L48-L54) · [V13](../tests/test_plan5_validation.py#L130-L136) | Проверены три разделителя и конфликт. Для вертикальной черты отдельного теста нет. |
| [CSV-04 Объём данных для поиска разделителя](specs/csv-validation/spec.md#requirement-csv-04-объём-данных-для-поиска-разделителя) | [file_utils.py 17–19](../ankidecklets/utils/file_utils.py#L17-L19) · [file_utils.py 98–114](../ankidecklets/utils/file_utils.py#L98-L114) · [validation.py 125–135](../ankidecklets/utils/validation.py#L125-L135) | Нет | Границы 1999 и 2000 символов проверены отдельно при анализе. |
| [CSV-05 Запятая по умолчанию](specs/csv-validation/spec.md#requirement-csv-05-запятая-по-умолчанию) | [file_utils.py 112–114](../ankidecklets/utils/file_utils.py#L112-L114) · [validation.py 125–135](../ankidecklets/utils/validation.py#L125-L135) · [validation.py 152–157](../ankidecklets/utils/validation.py#L152-L157) | [V2](../tests/test_plan5_validation.py#L23-L29) · [V3](../tests/test_plan5_validation.py#L32-L36) · [V6](../tests/test_plan5_validation.py#L57-L60) · [V13](../tests/test_plan5_validation.py#L130-L136) | Проверены одиночная строка, несколько строк и разные разделители. |
| [CSV-06 Подсчёт записей](specs/csv-validation/spec.md#requirement-csv-06-подсчёт-записей) | [validation.py 128–135](../ankidecklets/utils/validation.py#L128-L135) · [stack_manager.py 50–57](../ankidecklets/csv_stack_manager/stack_manager.py#L50-L57) | [V4](../tests/test_plan5_validation.py#L39-L45) · [V6](../tests/test_plan5_validation.py#L57-L60) · [V8](../tests/test_plan5_validation.py#L69-L74) | Проверены число полей и перенос внутри кавычек. |
| [CSV-07 Проверка столбцов и ячеек](specs/csv-validation/spec.md#requirement-csv-07-проверка-столбцов-и-ячеек) | [validation.py 63–70](../ankidecklets/utils/validation.py#L63-L70) · [validation.py 133–150](../ankidecklets/utils/validation.py#L133-L150) · [stack_manager.py 44–59](../ankidecklets/csv_stack_manager/stack_manager.py#L44-L59) | [V7](../tests/test_plan5_validation.py#L63-L66) · [V9](../tests/test_plan5_validation.py#L77-L80) · [V12](../tests/test_plan5_validation.py#L123-L127) · [S3](../tests/test_stack_storage.py#L64-L73) | Тесты охватывают 15 столбцов, разную длину записей и пустую ячейку. Граница 10 и 11 проверена отдельно. |
| [CSV-08 Номера записей в предупреждениях](specs/csv-validation/spec.md#requirement-csv-08-номера-записей-в-предупреждениях) | [validation.py 47–55](../ankidecklets/utils/validation.py#L47-L55) · [validation.py 141–150](../ankidecklets/utils/validation.py#L141-L150) | [V7](../tests/test_plan5_validation.py#L63-L66) · [V9](../tests/test_plan5_validation.py#L77-L80) | В тестах проверен номер 2. Для длинного списка автотеста нет. |

## Хранение стопок

| Требование | Реализация | Проверки | Что охвачено и чего не хватает |
| --- | --- | --- | --- |
| [STO-01 Независимая копия](specs/stack-storage/spec.md#requirement-sto-01-независимая-копия) | [config.py 11–12](../ankidecklets/config.py#L11-L12) · [config.py 65–76](../ankidecklets/config.py#L65-L76) · [stack_manager.py 24–58](../ankidecklets/csv_stack_manager/stack_manager.py#L24-L58) · [stack_repository.py 36–50](../ankidecklets/csv_stack_manager/stack_repository.py#L36-L50) | [S1](../tests/test_stack_storage.py#L34-L48) · [S2](../tests/test_stack_storage.py#L50-L62) · [S3](../tests/test_stack_storage.py#L64-L73) | Тесты сравнивают байты, проверяют CRLF, табуляцию и независимость копий. |
| [STO-02 Имя сохранённого файла](specs/stack-storage/spec.md#requirement-sto-02-имя-сохранённого-файла) | [stack_manager.py 24–57](../ankidecklets/csv_stack_manager/stack_manager.py#L24-L57) · [stack_info.py 23–29](../ankidecklets/csv_stack_manager/stack_info.py#L23-L29) | [S1](../tests/test_stack_storage.py#L34-L48) · [S3](../tests/test_stack_storage.py#L64-L73) | Проверены все три источника. |
| [STO-03 Ограничения имени файла](specs/stack-storage/spec.md#requirement-sto-03-ограничения-имени-файла) | [stack_info.py 20–29](../ankidecklets/csv_stack_manager/stack_info.py#L20-L29) · [stack_manager.py 50–57](../ankidecklets/csv_stack_manager/stack_manager.py#L50-L57) | [S4](../tests/test_stack_storage.py#L75-L82) | Проверены длинное имя с кириллицей, папка, название и суффикс. Подстановка `stack` не проверена. |
| [STO-04 Сведения о стопке в коллекции](specs/stack-storage/spec.md#requirement-sto-04-сведения-о-стопке-в-коллекции) | [config.py 12](../ankidecklets/config.py#L12) · [stack_info.py 32–39](../ankidecklets/csv_stack_manager/stack_info.py#L32-L39) · [stack_manager.py 50–58](../ankidecklets/csv_stack_manager/stack_manager.py#L50-L58) · [stack_repository.py 16–25](../ankidecklets/csv_stack_manager/stack_repository.py#L16-L25) · [stack_repository.py 52–74](../ankidecklets/csv_stack_manager/stack_repository.py#L52-L74) | [S1](../tests/test_stack_storage.py#L34-L48) · [S9](../tests/test_stack_storage.py#L112-L120) | Проверены набор полей, сохранение другого ключа, чтение и обновление даты. |
| [STO-05 Старые записи](specs/stack-storage/spec.md#requirement-sto-05-старые-записи) | [stack_repository.py 16–47](../ankidecklets/csv_stack_manager/stack_repository.py#L16-L47) · [stack_manager.py 67–69](../ankidecklets/csv_stack_manager/stack_manager.py#L67-L69) | [S13](../tests/test_stack_storage.py#L150-L154) | Проверены поиск, случайный выбор и отсутствие доступных стопок. Нет проверки, что при добавлении старые записи сохраняются. |
| [STO-06 Проверка пути к копии](specs/stack-storage/spec.md#requirement-sto-06-проверка-пути-к-копии) | [stack_info.py 20](../ankidecklets/csv_stack_manager/stack_info.py#L20) · [stack_info.py 41–52](../ankidecklets/csv_stack_manager/stack_info.py#L41-L52) · [stack_repository.py 52–62](../ankidecklets/csv_stack_manager/stack_repository.py#L52-L62) · [dialogs.py 379–384](../ankidecklets/ui/dialogs.py#L379-L384) · [ankidecklets/__init__.py 147–151](../ankidecklets/__init__.py#L147-L151) | [S12](../tests/test_stack_storage.py#L140-L148) | Автотест проверяет попытку выйти из папки при удалении. Ссылку, расширение и чужой идентификатор проверили отдельно. |
| [STO-07 Защита от перезаписи](specs/stack-storage/spec.md#requirement-sto-07-защита-от-перезаписи) | [stack_repository.py 36–50](../ankidecklets/csv_stack_manager/stack_repository.py#L36-L50) | [S6](../tests/test_stack_storage.py#L90-L97) · [S7](../tests/test_stack_storage.py#L99-L104) · [S8](../tests/test_stack_storage.py#L106-L110) | Проверены оба конфликта и сбой сохранения метаданных. Ошибка записи текста отдельно не моделируется. |
| [STO-08 Удаление одной стопки](specs/stack-storage/spec.md#requirement-sto-08-удаление-одной-стопки) | [stack_repository.py 52–64](../ankidecklets/csv_stack_manager/stack_repository.py#L52-L64) | [S2](../tests/test_stack_storage.py#L50-L62) · [S9](../tests/test_stack_storage.py#L112-L120) · [S11](../tests/test_stack_storage.py#L133-L138) · [Ручная 37–38](../tests/manual_tests.md#L37-L38) | Проверены независимые копии, пропавший файл и отказ в удалении. |

## Список и просмотр стопок

| Требование | Реализация | Проверки | Что охвачено и чего не хватает |
| --- | --- | --- | --- |
| [LIST-01 Список и счётчик](specs/stack-browser/spec.md#requirement-list-01-список-и-счётчик) | [widgets.py 172–206](../ankidecklets/ui/widgets.py#L172-L206) · [stack_info.py 12–17](../ankidecklets/csv_stack_manager/stack_info.py#L12-L17) · [stack_repository.py 23–25](../ankidecklets/csv_stack_manager/stack_repository.py#L23-L25) | [Ручная 32–35](../tests/manual_tests.md#L32-L35) | В списке ручных проверок есть счётчик и подписи. Порядок сортировки не проверяется. |
| [LIST-02 Просмотр выбранной стопки](specs/stack-browser/spec.md#requirement-list-02-просмотр-выбранной-стопки) | [widgets.py 136–146](../ankidecklets/ui/widgets.py#L136-L146) · [widgets.py 255–265](../ankidecklets/ui/widgets.py#L255-L265) · [dialogs.py 318–327](../ankidecklets/ui/dialogs.py#L318-L327) · [dialogs.py 347–364](../ankidecklets/ui/dialogs.py#L347-L364) · [dialogs.py 366–395](../ankidecklets/ui/dialogs.py#L366-L395) · [stack_info.py 12–17](../ankidecklets/csv_stack_manager/stack_info.py#L12-L17) | [Ручная 32–35](../tests/manual_tests.md#L32-L35) | В ручных проверках есть просмотр. Метод `StackManager.preview_import` из автотестов здесь не вызывается. |
| [LIST-03 Ошибка чтения](specs/stack-browser/spec.md#requirement-list-03-ошибка-чтения) | [dialogs.py 366–395](../ankidecklets/ui/dialogs.py#L366-L395) · [widgets.py 255–265](../ankidecklets/ui/widgets.py#L255-L265) · [stack_info.py 41–52](../ankidecklets/csv_stack_manager/stack_info.py#L41-L52) | Нет | Отсутствующий файл проверен отдельно в окне Qt. В S9 проверяется другой способ просмотра. |
| [LIST-04 Подтверждение ручного удаления](specs/stack-browser/spec.md#requirement-list-04-подтверждение-ручного-удаления) | [widgets.py 249–253](../ankidecklets/ui/widgets.py#L249-L253) · [widgets.py 267–290](../ankidecklets/ui/widgets.py#L267-L290) · [dialogs.py 397–421](../ankidecklets/ui/dialogs.py#L397-L421) | [Ручная 37–38](../tests/manual_tests.md#L37-L38) | Есть ручные проверки удаления и отказа. Разные цели кнопки и меню в них не указаны. |
| [LIST-05 Результат ручного удаления](specs/stack-browser/spec.md#requirement-list-05-результат-ручного-удаления) | [dialogs.py 418–451](../ankidecklets/ui/dialogs.py#L418-L451) · [widgets.py 162–179](../ankidecklets/ui/widgets.py#L162-L179) · [widgets.py 199–206](../ankidecklets/ui/widgets.py#L199-L206) · [signals.py 10–15](../ankidecklets/ui/signals.py#L10-L15) · [stack_repository.py 52–64](../ankidecklets/csv_stack_manager/stack_repository.py#L52-L64) | [S2](../tests/test_stack_storage.py#L50-L62) · [S11](../tests/test_stack_storage.py#L133-L138) · [Ручная 37–38](../tests/manual_tests.md#L37-L38) | Автотесты проверяют хранилище. Обновление окна и сообщения в них не проверяются. |

## Импорт стопок через Anki

| Требование | Реализация | Проверки | Что охвачено и чего не хватает |
| --- | --- | --- | --- |
| [IMP-01 Пустой список](specs/stack-import/spec.md#requirement-imp-01-пустой-список) | [ankidecklets/__init__.py 185–190](../ankidecklets/__init__.py#L185-L190) · [ankidecklets/__init__.py 209–215](../ankidecklets/__init__.py#L209-L215) · [stack_repository.py 23–28](../ankidecklets/csv_stack_manager/stack_repository.py#L23-L28) · [stack_manager.py 67–69](../ankidecklets/csv_stack_manager/stack_manager.py#L67-L69) | [S13](../tests/test_stack_storage.py#L150-L154) · [Ручная 39](../tests/manual_tests.md#L39) | В автотесте проверен список из старых записей. Сообщение в нём не проверяется. |
| [IMP-02 Импорт выбранной стопки](specs/stack-import/spec.md#requirement-imp-02-импорт-выбранной-стопки) | [ankidecklets/__init__.py 192–206](../ankidecklets/__init__.py#L192-L206) · [dialogs.py 357–364](../ankidecklets/ui/dialogs.py#L357-L364) · [dialogs.py 453–463](../ankidecklets/ui/dialogs.py#L453-L463) · [stack_repository.py 30–34](../ankidecklets/csv_stack_manager/stack_repository.py#L30-L34) | [Ручная 19–20](../tests/manual_tests.md#L19-L20) · [Ручная 36](../tests/manual_tests.md#L36) | Есть ручные проверки обычного импорта и двойного щелчка. Исчезновение записи не проверяется. |
| [IMP-03 Случайный выбор](specs/stack-import/spec.md#requirement-imp-03-случайный-выбор) | [stack_manager.py 67–69](../ankidecklets/csv_stack_manager/stack_manager.py#L67-L69) · [stack_repository.py 23–25](../ankidecklets/csv_stack_manager/stack_repository.py#L23-L25) · [ankidecklets/__init__.py 209–231](../ankidecklets/__init__.py#L209-L231) | [S9](../tests/test_stack_storage.py#L112-L120) · [S13](../tests/test_stack_storage.py#L150-L154) · [Ручная 21–22](../tests/manual_tests.md#L21-L22) · [Ручная 28](../tests/manual_tests.md#L28) | Тесты проверяют выбор из одной стопки и отсутствие доступных записей. Подтверждение есть в ручном списке. |
| [IMP-04 Передача файла в Anki](specs/stack-import/spec.md#requirement-imp-04-передача-файла-в-anki) | [ankidecklets/__init__.py 134–155](../ankidecklets/__init__.py#L134-L155) · [ankidecklets/__init__.py 199–206](../ankidecklets/__init__.py#L199-L206) · [ankidecklets/__init__.py 226–231](../ankidecklets/__init__.py#L226-L231) · [stack_info.py 41–52](../ankidecklets/csv_stack_manager/stack_info.py#L41-L52) | [Ручная 19–23](../tests/manual_tests.md#L19-L23) | Проверки охватывают оба варианта и другую колоду. S10 относится только к прямому вызову из Python. |
| [IMP-05 Проверка изменений в коллекции](specs/stack-import/spec.md#requirement-imp-05-проверка-изменений-в-коллекции) | [ankidecklets/__init__.py 139–166](../ankidecklets/__init__.py#L139-L166) | [Ручная 27–28](../tests/manual_tests.md#L27-L28) | Вручную предусмотрена отмена. Смена коллекции и события проверены отдельно с заменой окна Anki. |
| [IMP-06 Сохранение или удаление после импорта](specs/stack-import/spec.md#requirement-imp-06-сохранение-или-удаление-после-импорта) | [dialogs.py 339–341](../ankidecklets/ui/dialogs.py#L339-L341) · [ankidecklets/__init__.py 162–182](../ankidecklets/__init__.py#L162-L182) · [ankidecklets/__init__.py 223–227](../ankidecklets/__init__.py#L223-L227) · [stack_manager.py 64–65](../ankidecklets/csv_stack_manager/stack_manager.py#L64-L65) · [stack_repository.py 52–74](../ankidecklets/csv_stack_manager/stack_repository.py#L52-L74) | [S9](../tests/test_stack_storage.py#L112-L120) · [Ручная 19–22](../tests/manual_tests.md#L19-L22) · [Ручная 27–28](../tests/manual_tests.md#L27-L28) | S9 проверяет запись даты без чтения CSV. Варианты ответа дополнительно проверены на имитации сигналов. |

## Импорт CSV из Python

| Требование | Реализация | Проверки | Что охвачено и чего не хватает |
| --- | --- | --- | --- |
| [API-01 Проверка и просмотр файла](specs/csv-import-api/spec.md#requirement-api-01-проверка-и-просмотр-файла) | [csv_stack_manager/__init__.py 7–20](../ankidecklets/csv_stack_manager/__init__.py#L7-L20) · [csv_importer.py 76–86](../ankidecklets/csv_stack_manager/csv_importer.py#L76-L86) · [csv_importer.py 122–129](../ankidecklets/csv_stack_manager/csv_importer.py#L122-L129) · [file_utils.py 117–145](../ankidecklets/utils/file_utils.py#L117-L145) · [validation.py 72–99](../ankidecklets/utils/validation.py#L72-L99) | [S1](../tests/test_stack_storage.py#L34-L48) · [C1](../tests/test_csv_import_test.py#L17-L47) · [U1](../tests/test_utils_only.py#L24-L53) | S1 проверяет вывод через менеджер. Ограничение числа записей есть в вызовах без проверки результата. |
| [API-02 Просмотр по идентификатору](specs/csv-import-api/spec.md#requirement-api-02-просмотр-по-идентификатору) | [stack_manager.py 71–81](../ankidecklets/csv_stack_manager/stack_manager.py#L71-L81) · [csv_importer.py 122–129](../ankidecklets/csv_stack_manager/csv_importer.py#L122-L129) · [file_utils.py 136–145](../ankidecklets/utils/file_utils.py#L136-L145) | [S1](../tests/test_stack_storage.py#L34-L48) · [S9](../tests/test_stack_storage.py#L112-L120) | Проверены чтение копии при удалённом исходнике и отсутствие файла копии. |
| [API-03 Прямой импорт по пути](specs/csv-import-api/spec.md#requirement-api-03-прямой-импорт-по-пути) | [csv_importer.py 88–95](../ankidecklets/csv_stack_manager/csv_importer.py#L88-L95) · [csv_stack_manager/__init__.py 10–19](../ankidecklets/csv_stack_manager/__init__.py#L10-L19) | [S10](../tests/test_stack_storage.py#L122-L131) | Проверены путь и вызов определения формата. Коллекция и тип запроса в автотесте заменены. |
| [API-04 Результат прямого импорта](specs/csv-import-api/spec.md#requirement-api-04-результат-прямого-импорта) | [csv_importer.py 44–58](../ankidecklets/csv_stack_manager/csv_importer.py#L44-L58) · [csv_importer.py 88–120](../ankidecklets/csv_stack_manager/csv_importer.py#L88-L120) | [S10](../tests/test_stack_storage.py#L122-L131) | Автотест проверяет признак успеха, но не значения счётчиков. Результаты и ошибку проверили во временной коллекции. |

## Интерфейс дополнения

| Требование | Реализация | Проверки | Что охвачено и чего не хватает |
| --- | --- | --- | --- |
| [UI-01 Меню дополнения](specs/addon-interface/spec.md#requirement-ui-01-меню-дополнения) | [ankidecklets/__init__.py 35–68](../ankidecklets/__init__.py#L35-L68) · [ankidecklets/__init__.py 288–300](../ankidecklets/__init__.py#L288-L300) · [messages.po 15–28](../ankidecklets/locales/ru/LC_MESSAGES/messages.po#L15-L28) · [messages.po 516–520](../ankidecklets/locales/ru/LC_MESSAGES/messages.po#L516-L520) | [Ручная 3–7](../tests/manual_tests.md#L3-L7) | Ручная проверка запуска не перечисляет все команды. |
| [UI-02 Язык интерфейса](specs/addon-interface/spec.md#requirement-ui-02-язык-интерфейса) | [ankidecklets/__init__.py 11–14](../ankidecklets/__init__.py#L11-L14) · [config.py 6–10](../ankidecklets/config.py#L6-L10) · [config.py 25–36](../ankidecklets/config.py#L25-L36) · [localization_manager.py 6–13](../ankidecklets/localization/localization_manager.py#L6-L13) · [messages.po 15–28](../ankidecklets/locales/ru/LC_MESSAGES/messages.po#L15-L28) | Нет | В репозитории нет тестов выбора языка. При анализе проверены коды языка и скомпилированный каталог. |
| [UI-03 Начальный размер окон](specs/addon-interface/spec.md#requirement-ui-03-начальный-размер-окон) | [dialogs.py 25–26](../ankidecklets/ui/dialogs.py#L25-L26) · [dialogs.py 47–52](../ankidecklets/ui/dialogs.py#L47-L52) · [dialogs.py 199–203](../ankidecklets/ui/dialogs.py#L199-L203) · [dialogs.py 293–298](../ankidecklets/ui/dialogs.py#L293-L298) · [ui_utils.py 6–21](../ankidecklets/utils/ui_utils.py#L6-L21) | Нет | В репозитории нет автотеста геометрии. Размеры указаны для вызова `resize`, до ограничений оконной системы. |

## Настройки и диагностика

| Требование | Реализация | Проверки | Что охвачено и чего не хватает |
| --- | --- | --- | --- |
| [DBG-01 Режим отладки](specs/diagnostics/spec.md#requirement-dbg-01-режим-отладки) | [config.py 6–9](../ankidecklets/config.py#L6-L9) · [config.py 51–54](../ankidecklets/config.py#L51-L54) · [config.json 1–4](../ankidecklets/config.json#L1-L4) · [settings_dialog.py 54–57](../ankidecklets/ui/settings_dialog.py#L54-L57) | [Ручная 49–52](../tests/manual_tests.md#L49-L52) | Вручную предусмотрено переключение режима. Обработка отсутствующего ключа и строки проверена отдельно. |
| [DBG-02 Сохранение настроек](specs/diagnostics/spec.md#requirement-dbg-02-сохранение-настроек) | [settings_dialog.py 34–67](../ankidecklets/ui/settings_dialog.py#L34-L67) · [config.py 56–63](../ankidecklets/config.py#L56-L63) | [Ручная 51–52](../tests/manual_tests.md#L51-L52) | В списке есть ручная проверка смены режима. Сохранение остальных полей проверили отдельно. |
| [DBG-03 Доступность команд отладки](specs/diagnostics/spec.md#requirement-dbg-03-доступность-команд-отладки) | [ankidecklets/__init__.py 49–68](../ankidecklets/__init__.py#L49-L68) · [ankidecklets/__init__.py 288–295](../ankidecklets/__init__.py#L288-L295) · [settings_dialog.py 34](../ankidecklets/ui/settings_dialog.py#L34) · [config.md 1–4](../ankidecklets/config.md#L1-L4) · [debug_commands.py 15–58](../ankidecklets/debug_commands.py#L15-L58) | [Ручная 45–47](../tests/manual_tests.md#L45-L47) · [Ручная 51–52](../tests/manual_tests.md#L51-L52) | Ручные проверки затрагивают все три команды. Точность показателя статистики не подтверждена. |
| [DBG-04 Тестовые стопки](specs/diagnostics/spec.md#requirement-dbg-04-тестовые-стопки) | [debug_commands.py 61–75](../ankidecklets/debug_commands.py#L61-L75) · [stack_manager.py 34–35](../ankidecklets/csv_stack_manager/stack_manager.py#L34-L35) · [stack_manager.py 44–59](../ankidecklets/csv_stack_manager/stack_manager.py#L44-L59) | [Ручная 46](../tests/manual_tests.md#L46) | Есть ручная проверка создания двух стопок. |
| [DBG-05 Очистка конфигурации коллекции](specs/diagnostics/spec.md#requirement-dbg-05-очистка-конфигурации-коллекции) | [ankidecklets/__init__.py 64–68](../ankidecklets/__init__.py#L64-L68) · [debug_commands.py 78–82](../ankidecklets/debug_commands.py#L78-L82) · [config.py 12](../ankidecklets/config.py#L12) · [stack_repository.py 16–28](../ankidecklets/csv_stack_manager/stack_repository.py#L16-L28) | [Ручная 47](../tests/manual_tests.md#L47) | Ручная проверка требует только отсутствия ошибок. Последствия очистки разобраны в FINDINGS.md. |
| [DBG-06 Вывод журнала](specs/diagnostics/spec.md#requirement-dbg-06-вывод-журнала) | [logger_builder.py 7–40](../ankidecklets/logger_builder/logger_builder.py#L7-L40) · [config.py 7](../ankidecklets/config.py#L7) | [L1](../tests/test_logger.py#L9-L34) · [Ручная 7](../tests/manual_tests.md#L7) | Автотест проверяет имя, наличие обработчика и stdout. Повторное обращение не проверяется. |
| [DBG-07 Журнал импорта](specs/diagnostics/spec.md#requirement-dbg-07-журнал-импорта) | [ankidecklets/__init__.py 139–145](../ankidecklets/__init__.py#L139-L145) · [ankidecklets/__init__.py 158–182](../ankidecklets/__init__.py#L158-L182) · [ankidecklets/__init__.py 204–206](../ankidecklets/__init__.py#L204-L206) · [ankidecklets/__init__.py 229–231](../ankidecklets/__init__.py#L229-L231) | Нет | В тестах репозитория нет проверок сообщений импорта. Ветви обработки сигналов проверены отдельно. |
| [DBG-08 Отладочное сообщение при вводе текста](specs/diagnostics/spec.md#requirement-dbg-08-отладочное-сообщение-при-вводе-текста) | [dialogs.py 259–268](../ankidecklets/ui/dialogs.py#L259-L268) · [ankidecklets/__init__.py 116–124](../ankidecklets/__init__.py#L116-L124) · [config.py 51–54](../ankidecklets/config.py#L51-L54) · [config.md 1–2](../ankidecklets/config.md#L1-L2) | Нет | В репозитории нет отдельной проверки. Вызов сообщения проверен в Qt с заменой `showInfo`. |

## Указатель тестов

Коды в таблицах нужны для коротких ссылок. У одной параметризованной функции может быть несколько запусков.

### test_stack_storage.py

| Код | Тест | Связанные требования |
| --- | --- | --- |
| S1 | [`StorageTests.test_file_is_independent_and_preserves_extension`](../tests/test_stack_storage.py#L34-L48) | ADD-01, ADD-04, CSV-01, STO-01, STO-02, STO-04, API-01, API-02 |
| S2 | [`StorageTests.test_repeated_add_and_delete_only_one_copy`](../tests/test_stack_storage.py#L50-L62) | STO-01, STO-08, LIST-05 |
| S3 | [`StorageTests.test_text_and_clipboard`](../tests/test_stack_storage.py#L64-L73) | ADD-01, ADD-05, ADD-06, ADD-07, CSV-07, STO-01, STO-02 |
| S4 | [`StorageTests.test_text_title_is_safe_and_bounded`](../tests/test_stack_storage.py#L75-L82) | STO-03 |
| S5 | [`StorageTests.test_invalid_text_creates_nothing`](../tests/test_stack_storage.py#L84-L88) | ADD-05, ADD-07, CSV-02 |
| S6 | [`StorageTests.test_existing_file_even_without_metadata_is_untouched`](../tests/test_stack_storage.py#L90-L97) | STO-07 |
| S7 | [`StorageTests.test_duplicate_id_is_rejected_even_with_a_different_name`](../tests/test_stack_storage.py#L99-L104) | STO-07 |
| S8 | [`StorageTests.test_config_failure_leaves_no_orphan`](../tests/test_stack_storage.py#L106-L110) | STO-07 |
| S9 | [`StorageTests.test_list_and_usage_do_not_open_csv`](../tests/test_stack_storage.py#L112-L120) | STO-04, STO-08, IMP-03, IMP-06, API-02 |
| S10 | [`StorageTests.test_direct_import_uses_existing_path`](../tests/test_stack_storage.py#L122-L131) | API-03, API-04 |
| S11 | [`StorageTests.test_delete_failure_restores_metadata`](../tests/test_stack_storage.py#L133-L138) | STO-08, LIST-05 |
| S12 | [`StorageTests.test_metadata_cannot_target_external_files`](../tests/test_stack_storage.py#L140-L148) | STO-06 |
| S13 | [`StorageTests.test_old_format_is_ignored`](../tests/test_stack_storage.py#L150-L154) | STO-05, IMP-01, IMP-03 |

### test_plan5_validation.py

| Код | Тест | Связанные требования |
| --- | --- | --- |
| V1 | [`test_empty_content_is_invalid`](../tests/test_plan5_validation.py#L15-L20) | CSV-02 |
| V2 | [`test_single_line_text_is_valid`](../tests/test_plan5_validation.py#L23-L29) | CSV-05 |
| V3 | [`test_prose_multiline_warns_about_separator`](../tests/test_plan5_validation.py#L32-L36) | CSV-05 |
| V4 | [`test_simple_comma_csv`](../tests/test_plan5_validation.py#L39-L45) | CSV-03, CSV-06 |
| V5 | [`test_semicolon_and_tab_delimiters`](../tests/test_plan5_validation.py#L48-L54) | CSV-02, CSV-03 |
| V6 | [`test_lines_without_delimiters_are_not_ragged`](../tests/test_plan5_validation.py#L57-L60) | CSV-05, CSV-06 |
| V7 | [`test_ragged_row_warns`](../tests/test_plan5_validation.py#L63-L66) | CSV-07, CSV-08 |
| V8 | [`test_quoted_cells_with_newline`](../tests/test_plan5_validation.py#L69-L74) | CSV-06 |
| V9 | [`test_empty_cells_warn`](../tests/test_plan5_validation.py#L77-L80) | CSV-07, CSV-08 |
| V10 | [`test_png_bytes_are_invalid`](../tests/test_plan5_validation.py#L104-L114) | CSV-01 |
| V11 | [`test_control_characters_are_invalid`](../tests/test_plan5_validation.py#L117-L120) | CSV-02 |
| V12 | [`test_too_many_columns_warns`](../tests/test_plan5_validation.py#L123-L127) | CSV-07 |
| V13 | [`test_sniffer_disagreement_falls_back_to_comma`](../tests/test_plan5_validation.py#L130-L136) | CSV-03, CSV-05 |

### test_logger.py

| Код | Тест | Связанные требования |
| --- | --- | --- |
| L1 | [`test_logger`](../tests/test_logger.py#L9-L34) | DBG-06 |

### test_csv_import_test.py

| Код | Тест | Связанные требования |
| --- | --- | --- |
| C1 | [`test_file_utils`](../tests/test_csv_import_test.py#L17-L47) | ADD-03, API-01 |
| C2 | [`test_validation`](../tests/test_csv_import_test.py#L50-L75) | CSV-01 |

### test_utils_only.py

| Код | Тест | Связанные требования |
| --- | --- | --- |
| U1 | [`test_file_utils`](../tests/test_utils_only.py#L24-L53) | ADD-03, API-01 |
| U2 | [`test_validation`](../tests/test_utils_only.py#L64-L88) | CSV-01 |

## Дополнительные проверки при разборе

Эти проверки выполнены отдельно от тестов репозитория. Для работы с данными использовались временные каталоги и отдельные коллекции Anki. Исходные файлы проекта и тестов не менялись.

| Область | Как проверяли | Результат |
| --- | --- | --- |
| CSV-03, CSV-04, CSV-07, CSV-08 | Проверки функций разбора с вертикальной чертой в качестве разделителя, текстами длиной 1999 и 2000 символов, 10 и 11 столбцами, 11 незаполненными ячейками в разных записях. | Два поля. Проверка учла строку 21 в тексте из 1999 символов и только первые 20 непустых строк в тексте из 2000. Для 11 столбцов появилось предупреждение. В длинном списке номеров появился суффикс `+1`. |
| STO-06 | Проверка имён с чужим идентификатором, расширением `.txt` и символической ссылкой. | Получены отказы до чтения содержимого. Корректное имя принято. |
| ADD-02, ADD-03, ADD-05, LIST-02–05 | Окна Qt без показа на экране. Выбор файла и ответы на вопросы заданы программно. | Проверены подстановка названия, предпросмотр, пустой начальный выбор, исчезновение CSV, отказ от удаления и обновление списка после подтверждения. |
| IMP-05, IMP-06, DBG-07 | Штатное окно импорта заменено имитацией. В обработчик по очереди переданы события об изменении карточек и заметок. Проверены отсутствие изменений, смена коллекции и оба ответа об удалении. | В первых двух случаях запрос не появился и дата сохранилась. При наличии изменений отказ обновил дату, согласие удалило копию и запись. После закрытия окна обработчик снят. |
| API-01, API-03, API-04 | Прямой вызов в Anki 25.9.5. Файл с двумя записями, повторный импорт того же файла и путь к отсутствующему файлу. | При лимите в одну запись проверены обе. Первый импорт дал две новые заметки, второй — два дубликата. При отсутствии файла метод вернул ошибку. |
| UI-02, DBG-01, DBG-02, DBG-08 | Проверка выбора языка, каталога `messages.mo` и окон Qt. Менеджер настроек и вывод сообщения заменены при проверке. | Коды `ru` и `ru_RU` дали русский язык, `de` — английский. Строка `"true"` не включила отладку. Другие ключи при записи сохранились. При включённой отладке показан введённый текст. |
| DBG-03–05 | Запуск отладочных команд во временной коллекции. | Созданы две стопки с тремя и одной записями. Отдельно воспроизведены расхождения в статистике и при очистке. Подробности в [отчёте](FINDINGS.md). |

## Повторная проверка

Из корня репозитория с установленными зависимостями можно запустить проверку формата OpenSpec и тесты проекта. Для проверки формата использован OpenSpec 2.4.2.

```sh
openspec validate --specs --strict --no-interactive
QT_QPA_PLATFORM=offscreen python -m pytest -q -p no:cacheprovider
```
