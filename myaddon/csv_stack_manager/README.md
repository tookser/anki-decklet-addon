# Модуль импорта CSV для менеджера стопок

## Обзор

Модуль импорта CSV предоставляет функциональность для импорта CSV-файлов в Anki с автоматическим определением параметров файла и валидацией структуры.

## Структура модуля

### Основные классы

#### CSVImporter
Основной класс для импорта CSV-файлов в Anki.

**Методы:**
- `validate_file(file_path)` - Валидация CSV файла
- `import_csv(file_path, options)` - Импорт CSV файла в Anki
- `preview_import(file_path, options)` - Создание предпросмотра импорта
- `get_deck_info(deck_id)` - Получение информации о колоде
- `get_all_decks()` - Получение списка всех колод

#### ImportOptions
Класс для хранения опций импорта.

**Параметры:**
- `deck_id` - ID целевой колоды
- `import_mode` - Режим импорта (APPEND, UPDATE, REPLACE)
- `encoding` - Кодировка файла (None для автоопределения)
- `delimiter` - Разделитель (None для автоопределения)
- `is_html` - Содержит ли файл HTML
- `allow_duplicates` - Разрешать дубликаты
- `update_existing` - Обновлять существующие карточки
- `tags` - Теги для добавления к карточкам

#### ImportResult
Класс для хранения результатов импорта.

**Поля:**
- `success` - Успешность импорта
- `message` - Сообщение о результате
- `imported_count` - Количество импортированных карточек
- `updated_count` - Количество обновленных карточек
- `skipped_count` - Количество пропущенных карточек
- `error_count` - Количество ошибок
- `errors` - Список ошибок

#### ImportMode
Перечисление режимов импорта:
- `APPEND` - Добавлять к существующим карточкам
- `UPDATE` - Обновлять существующие карточки
- `REPLACE` - Заменять существующие карточки

### Утилиты

#### file_utils.py
Функции для работы с CSV-файлами:
- `detect_encoding(file_path)` - Определение кодировки файла
- `detect_delimiter(file_path, encoding)` - Определение разделителя
- `read_csv_preview(file_path, max_lines)` - Чтение предпросмотра
- `count_csv_rows(file_path)` - Подсчет строк в файле
- `validate_csv_file(file_path)` - Базовая валидация файла

#### validation.py
Классы для валидации CSV-файлов:
- `ValidationResult` - Результат валидации
- `CSVValidator` - Валидатор CSV-файлов
- `validate_csv_structure(file_path)` - Простая функция валидации

## Использование

### Базовый импорт

```python
from csv_stack_manager import CSVImporter, ImportOptions, ImportMode
from aqt import mw

# Создание импортера
importer = CSVImporter(mw.col)

# Настройка опций импорта
options = ImportOptions(
    deck_id=1,  # ID колоды
    import_mode=ImportMode.APPEND,
    tags=["csv_import"]  # Теги для карточек
)

# Импорт файла
result = importer.import_csv("path/to/file.csv", options)

if result.success:
    print(f"Импортировано карточек: {result.imported_count}")
else:
    print(f"Ошибка импорта: {result.message}")
```

### Предпросмотр импорта

```python
# Создание предпросмотра
preview_lines, validation_result = importer.preview_import("path/to/file.csv", options)

if validation_result.is_valid:
    print("Предпросмотр:")
    for line in preview_lines:
        print(line)
else:
    print("Ошибки валидации:")
    for error in validation_result.errors:
        print(f"- {error}")
```

### Работа с менеджером стопок

```python
from csv_stack_manager import StackManager

# Создание менеджера стопок
stack_manager = StackManager(mw.col)

# Добавление новой стопки
stack = stack_manager.add_stack("Название стопки", "path/to/file.csv")

# Импорт стопки
result = stack_manager.import_stack(stack.id)

if result.success:
    print(f"Стопка '{stack.name}' успешно импортирована")
```

## Особенности

### Автоопределение параметров

Модуль автоматически определяет:
- Кодировку файла (с помощью chardet)
- Разделитель CSV (запятая, точка с запятой, табуляция и т.д.)

### Валидация

При валидации проверяются:
- Минимальное количество колонок (по умолчанию 2)
- Максимальное количество колонок (по умолчанию 10)
- Незакрытые HTML теги
- Потенциально проблемные символы

### Обработка ошибок

Модуль обрабатывает следующие типы ошибок:
- Файловые ошибки (файл не найден, нет прав на чтение)
- Ошибки формата (некорректный CSV)
- Ошибки импорта (проблемы с кодировкой, дубликаты)

## Интеграция с Anki

Модуль использует следующие компоненты Anki API:
- `Collection` для работы с коллекцией
- `ImportCsvRequest` для импорта CSV
- `DeckNameId` для работы с колодами

## Тестирование

Для тестирования утилит работы с файлами можно использовать скрипт `test_utils_only.py`:

```bash
cd myaddon
python3 test_utils_only.py
```

Этот скрипт проверяет:
- Определение кодировки и разделителя
- Чтение предпросмотра
- Подсчет строк
- Валидацию структуры