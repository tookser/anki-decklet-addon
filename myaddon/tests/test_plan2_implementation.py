"""
Комплексный тест для проверки реализации PLAN-2.md.
"""
import sys
import os
import tempfile
import shutil

# Добавляем путь к модулю дополнения
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from csv_stack_manager.stack_info import StackInfo
from csv_stack_manager import AddonSettings
from csv_stack_manager.stack_manager import StackManager, StackStorage
from csv_stack_manager.csv_importer import CSVImporter, ImportOptions, ImportMode
from utils.validation import CSVValidator
from utils.file_utils import detect_encoding, detect_delimiter, read_csv_preview, count_csv_rows, validate_csv_file

# Мок-объект для коллекции Anki
class MockCollection:
    def __init__(self):
        self.config = {}
        self.decks = [
            {"id": 1, "name": "Default"},
            {"id": 2, "name": "Test Deck"}
        ]
    
    def get_config(self, key, default=None):
        return self.config.get(key, default)
    
    def set_config(self, key, value):
        self.config[key] = value
    
    def get_csv_metadata(self, path):
        # Возвращаем простые метаданные для теста
        return {
            # "delimiter": delimiter,
            "has_header": True,
            "columns": ["front", "back", "extra"]
        }
    
    def import_csv(self, request):
        # Мок-ответ для импорта
        class MockResponse:
            def __init__(self):
                self.log = MockLog()
        
        class MockLog:
            def __init__(self):
                self.new = 5  # Количество новых карточек
                self.updated = 0
                self.skipped = 0
                self.duplicates = 0
        
        return MockResponse()

def test_csv_content_saving():
    """Тестирование сохранения содержимого CSV-файла."""
    print("=== Тестирование сохранения содержимого CSV-файла ===")
    
    # Создаём временную директорию для тестов
    with tempfile.TemporaryDirectory() as temp_dir:
        # Копируем тестовые файлы во временную директорию
        test_file_tab = os.path.join(temp_dir, "test_tab.csv")
        test_file_comma = os.path.join(temp_dir, "test_comma.csv")
        
        shutil.copy("../test_csv_tab.csv", test_file_tab)
        shutil.copy("../test_csv_comma.csv", test_file_comma)
        
        # Создаём мок-коллекцию и менеджер стопок
        collection = MockCollection()
        manager = StackManager(collection)
        
        # Тестируем добавление стопки с файлом с табуляцией
        print("\n1. Тестирование добавления стопки с файлом с табуляцией:")
        try:
            stack = manager.add_stack("Test Stack Tab", test_file_tab)
            print(f"  ✓ Стопка добавлена успешно")
            print(f"  ID: {stack.id}")
            print(f"  Имя: {stack.name}")
            print(f"  Путь: {stack.file_path}")
            print(f"  Количество карточек: {stack.card_count}")
            
            # Проверяем, что содержимое сохранено
            if stack.content:
                print(f"  ✓ Содержимое файла сохранено в стопке")
                print(f"  Длина содержимого: {len(stack.content)} символов")
                
                # Проверяем, что содержимое корректно считано
                with open(test_file_tab, 'r', encoding=detect_encoding(test_file_tab)) as f:
                    original_content = f.read()
                
                if stack.content == original_content:
                    print(f"  ✓ Содержимое в стопке совпадает с содержимым файла")
                else:
                    print(f"  ✗ Содержимое в стопке отличается от содержимого файла")
                    print(f"    Оригинал: {repr(original_content[:50])}...")
                    print(f"    В стопке: {repr(stack.content[:50])}...")
            else:
                print(f"  ✗ Содержимое файла не сохранено в стопке")
                
        except Exception as e:
            print(f"  ✗ Ошибка при добавлении стопки: {e}")
        
        # Тестируем добавление стопки с файлом с запятой
        print("\n2. Тестирование добавления стопки с файлом с запятой:")
        try:
            stack = manager.add_stack("Test Stack Comma", test_file_comma)
            print(f"  ✓ Стопка добавлена успешно")
            print(f"  ID: {stack.id}")
            print(f"  Имя: {stack.name}")
            print(f"  Путь: {stack.file_path}")
            print(f"  Количество карточек: {stack.card_count}")
            
            # Проверяем, что содержимое сохранено
            if stack.content:
                print(f"  ✓ Содержимое файла сохранено в стопке")
                print(f"  Длина содержимого: {len(stack.content)} символов")
                
                # Проверяем, что содержимое корректно считано
                with open(test_file_comma, 'r', encoding=detect_encoding(test_file_comma)) as f:
                    original_content = f.read()
                
                if stack.content == original_content:
                    print(f"  ✓ Содержимое в стопке совпадает с содержимым файла")
                else:
                    print(f"  ✗ Содержимое в стопке отличается от содержимого файла")
                    print(f"    Оригинал: {repr(original_content[:50])}...")
                    print(f"    В стопке: {repr(stack.content[:50])}...")
            else:
                print(f"  ✗ Содержимое файла не сохранено в стопке")
                
        except Exception as e:
            print(f"  ✗ Ошибка при добавлении стопки: {e}")
        
        # Проверяем сохранение и загрузку стопок
        print("\n3. Тестирование сохранения и загрузки стопок:")
        try:
            # Сохраняем стопки
            manager.storage.save_stacks(manager.stacks)
            print(f"  ✓ Стопки сохранены в хранилище")
            
            # Создаём новый менеджер и загружаем стопки
            new_manager = StackManager(collection)
            print(f"  ✓ Создан новый менеджер стопок")
            
            # Проверяем, что стопки загружены
            if len(new_manager.stacks) >= 2:
                print(f"  ✓ Загружено {len(new_manager.stacks)} стопок")
                
                # Проверяем, что содержимое сохранено после перезагрузки
                for stack in new_manager.stacks:
                    if stack.content:
                        print(f"  ✓ Содержимое сохранено для стопки '{stack.name}'")
                    else:
                        print(f"  ✗ Содержимое отсутствует для стопки '{stack.name}'")
            else:
                print(f"  ✗ Загружено недостаточно стопок: {len(new_manager.stacks)}")
                
        except Exception as e:
            print(f"  ✗ Ошибка при сохранении/загрузке стопок: {e}")

def test_import_from_saved_content():
    """Тестирование импорта из сохранённого содержимого."""
    print("\n=== Тестирование импорта из сохранённого содержимого ===")
    
    # Создаём временную директорию для тестов
    with tempfile.TemporaryDirectory() as temp_dir:
        # Копируем тестовые файлы во временную директорию
        test_file_tab = os.path.join(temp_dir, "test_tab.csv")
        shutil.copy("../test_csv_tab.csv", test_file_tab)
        
        # Создаём мок-коллекцию и менеджер стопок
        collection = MockCollection()
        manager = StackManager(collection)
        
        # Добавляем стопку
        print("\n1. Добавление стопки:")
        try:
            stack = manager.add_stack("Test Stack Import", test_file_tab)
            print(f"  ✓ Стопка добавлена успешно")
            print(f"  ID: {stack.id}")
            print(f"  Содержимое сохранено: {'Да' if stack.content else 'Нет'}")
        except Exception as e:
            print(f"  ✗ Ошибка при добавлении стопки: {e}")
            return
        
        # Тестируем импорт из сохранённого содержимого
        print("\n2. Тестирование импорта из сохранённого содержимого:")
        try:
            options = ImportOptions(deck_id=1, import_mode=ImportMode.APPEND)
            result = manager.import_stack(stack.id, deck_id=1, import_mode=ImportMode.APPEND)
            
            if result.success:
                print(f"  ✓ Импорт выполнен успешно")
                print(f"  Сообщение: {result.message}")
                print(f"  Импортировано карточек: {result.imported_count}")
                print(f"  Обновлено карточек: {result.updated_count}")
            else:
                print(f"  ✗ Ошибка при импорте: {result.message}")
                if result.errors:
                    for error in result.errors:
                        print(f"    - {error}")
        except Exception as e:
            print(f"  ✗ Исключение при импорте: {e}")
        
        # Тестируем импорт с отсутствующим файлом, но с сохранённым содержимым
        print("\n3. Тестирование импорта с отсутствующим файлом:")
        try:
            # Удаляем файл
            os.remove(test_file_tab)
            print(f"  ✓ Файл {test_file_tab} удалён")
            
            # Пытаемся импортировать стопку (должно использоваться сохранённое содержимое)
            result = manager.import_stack(stack.id, deck_id=1, import_mode=ImportMode.APPEND)
            
            if result.success:
                print(f"  ✓ Импорт выполнен успешно с использованием сохранённого содержимого")
                print(f"  Сообщение: {result.message}")
                print(f"  Импортировано карточек: {result.imported_count}")
            else:
                print(f"  ✗ Ошибка при импорте: {result.message}")
                if result.errors:
                    for error in result.errors:
                        print(f"    - {error}")
        except Exception as e:
            print(f"  ✗ Исключение при импорте с отсутствующим файлом: {e}")
        
        # Тестируем импорт с отсутствующим содержимым
        print("\n4. Тестирование импорта с отсутствующим содержимым:")
        try:
            # Восстанавливаем файл
            shutil.copy("../test_csv_tab.csv", test_file_tab)
            print(f"  ✓ Файл {test_file_tab} восстановлен")
            
            # Очищаем содержимое в стопке
            stack.content = ""
            manager.storage.save_stacks(manager.stacks)
            print(f"  ✓ Содержимое стопки очищено")
            
            # Пытаемся импортировать стопку (должен использоваться файл на диске)
            result = manager.import_stack(stack.id, deck_id=1, import_mode=ImportMode.APPEND)
            
            if result.success:
                print(f"  ✓ Импорт выполнен успешно с использованием файла на диске")
                print(f"  Сообщение: {result.message}")
                print(f"  Импортировано карточек: {result.imported_count}")
            else:
                print(f"  ✗ Ошибка при импорте: {result.message}")
                if result.errors:
                    for error in result.errors:
                        print(f"    - {error}")
        except Exception as e:
            print(f"  ✗ Исключение при импорте с отсутствующим содержимым: {e}")

def test_simplified_validation():
    """Тестирование упрощённой валидации."""
    print("\n=== Тестирование упрощённой валидации ===")
    
    # Создаём временную директорию для тестов
    with tempfile.TemporaryDirectory() as temp_dir:
        # Копируем тестовые файлы во временную директорию
        test_file_tab = os.path.join(temp_dir, "test_tab.csv")
        test_file_comma = os.path.join(temp_dir, "test_comma.csv")
        empty_file = os.path.join(temp_dir, "empty.csv")
        
        shutil.copy("../test_csv_tab.csv", test_file_tab)
        shutil.copy("../test_csv_comma.csv", test_file_comma)
        
        # Создаём пустой файл
        with open(empty_file, 'w') as f:
            pass
        
        validator = CSVValidator()
        
        # Тестируем базовую валидацию
        print("\n1. Тестирование базовой валидации:")
        
        # Валидный файл
        print("\n1.1 Валидный файл с табуляцией:")
        result = validator.validate_file_basic(test_file_tab)
        print(f"  Результат: {'Успешно' if result.is_valid else 'Ошибка'}")
        if result.errors:
            for error in result.errors:
                print(f"    - {error}")
        
        # Валидный файл с запятой
        print("\n1.2 Валидный файл с запятой:")
        result = validator.validate_file_basic(test_file_comma)
        print(f"  Результат: {'Успешно' if result.is_valid else 'Ошибка'}")
        if result.errors:
            for error in result.errors:
                print(f"    - {error}")
        
        # Пустой файл
        print("\n1.3 Пустой файл:")
        result = validator.validate_file_basic(empty_file)
        print(f"  Результат: {'Успешно' if result.is_valid else 'Ошибка'}")
        if result.errors:
            for error in result.errors:
                print(f"    - {error}")
        
        # Несуществующий файл
        print("\n1.4 Несуществующий файл:")
        result = validator.validate_file_basic("nonexistent.csv")
        print(f"  Результат: {'Успешно' if result.is_valid else 'Ошибка'}")
        if result.errors:
            for error in result.errors:
                print(f"    - {error}")
        
        # Тестируем расширенную валидацию (отключена по умолчанию)
        print("\n2. Тестирование расширенной валидации:")
        
        # Базовая валидация (по умолчанию)
        print("\n2.1 Базовая валидация (по умолчанию):")
        result = validator.validate_file(test_file_tab)
        print(f"  Результат: {'Успешно' if result.is_valid else 'Ошибка'}")
        print(f"  Количество строк: {result.row_count}")
        print(f"  Количество колонок: {result.column_count}")
        if result.errors:
            for error in result.errors:
                print(f"    - {error}")
        if result.warnings:
            for warning in result.warnings:
                print(f"    - {warning}")
        
        # Расширенная валидация (включена)
        print("\n2.2 Расширенная валидация (включена):")
        result = validator.validate_file(test_file_tab, enable_extended_validation=True)
        print(f"  Результат: {'Успешно' if result.is_valid else 'Ошибка'}")
        print(f"  Количество строк: {result.row_count}")
        print(f"  Количество колонок: {result.column_count}")
        print(f"  Кодировка: {result.encoding}")
        print(f"  Разделитель: '{result.delimiter}'")
        if result.errors:
            for error in result.errors:
                print(f"    - {error}")
        if result.warnings:
            for warning in result.warnings:
                print(f"    - {warning}")
        
        # Тестируем валидацию содержимого из строки
        print("\n3. Тестирование валидации содержимого из строки:")
        
        # Валидное содержимое
        print("\n3.1 Валидное содержимое:")
        with open(test_file_tab, 'r', encoding=detect_encoding(test_file_tab)) as f:
            content = f.read()
        
        result = validator.validate_content(content)
        print(f"  Результат: {'Успешно' if result.is_valid else 'Ошибка'}")
        print(f"  Количество строк: {result.row_count}")
        print(f"  Количество колонок: {result.column_count}")
        if result.errors:
            for error in result.errors:
                print(f"    - {error}")
        
        # Пустое содержимое
        print("\n3.2 Пустое содержимое:")
        result = validator.validate_content("")
        print(f"  Результат: {'Успешно' if result.is_valid else 'Ошибка'}")
        if result.errors:
            for error in result.errors:
                print(f"    - {error}")

def test_integration():
    """Интеграционное тестирование полного цикла."""
    print("\n=== Интеграционное тестирование полного цикла ===")
    
    # Создаём временную директорию для тестов
    with tempfile.TemporaryDirectory() as temp_dir:
        # Копируем тестовые файлы во временную директорию
        test_file_tab = os.path.join(temp_dir, "test_tab.csv")
        test_file_comma = os.path.join(temp_dir, "test_comma.csv")
        
        shutil.copy("../test_csv_tab.csv", test_file_tab)
        shutil.copy("../test_csv_comma.csv", test_file_comma)
        
        # Создаём мок-коллекцию и менеджер стопок
        collection = MockCollection()
        manager = StackManager(collection)
        
        # Полный цикл: добавление стопки → сохранение содержимого → импорт из хранилища
        print("\n1. Полный цикл для файла с табуляцией:")
        try:
            # Добавление стопки
            stack = manager.add_stack("Integration Test Tab", test_file_tab)
            print(f"  ✓ Стопка добавлена: {stack.name}")
            print(f"  Содержимое сохранено: {'Да' if stack.content else 'Нет'}")
            
            # Импорт из сохранённого содержимого
            result = manager.import_stack(stack.id, deck_id=1, import_mode=ImportMode.APPEND)
            if result.success:
                print(f"  ✓ Импорт выполнен успешно")
                print(f"  Импортировано карточек: {result.imported_count}")
            else:
                print(f"  ✗ Ошибка при импорте: {result.message}")
        except Exception as e:
            print(f"  ✗ Исключение: {e}")
        
        print("\n2. Полный цикл для файла с запятой:")
        try:
            # Добавление стопки
            stack = manager.add_stack("Integration Test Comma", test_file_comma)
            print(f"  ✓ Стопка добавлена: {stack.name}")
            print(f"  Содержимое сохранено: {'Да' if stack.content else 'Нет'}")
            
            # Импорт из сохранённого содержимого
            result = manager.import_stack(stack.id, deck_id=1, import_mode=ImportMode.APPEND)
            if result.success:
                print(f"  ✓ Импорт выполнен успешно")
                print(f"  Импортировано карточек: {result.imported_count}")
            else:
                print(f"  ✗ Ошибка при импорте: {result.message}")
        except Exception as e:
            print(f"  ✗ Исключение: {e}")
        
        # Тестирование работы с несколькими стопками
        print("\n3. Тестирование работы с несколькими стопками:")
        try:
            # Проверяем, что у нас есть как минимум две стопки
            if len(manager.stacks) >= 2:
                print(f"  ✓ В хранилище {len(manager.stacks)} стопок")
                
                # Импортируем первую стопку
                first_stack = manager.stacks[0]
                result = manager.import_stack(first_stack.id, deck_id=1, import_mode=ImportMode.APPEND)
                if result.success:
                    print(f"  ✓ Первая стопка импортирована: {first_stack.name}")
                else:
                    print(f"  ✗ Ошибка при импорте первой стопки: {result.message}")
                
                # Импортируем вторую стопку
                second_stack = manager.stacks[1]
                result = manager.import_stack(second_stack.id, deck_id=1, import_mode=ImportMode.APPEND)
                if result.success:
                    print(f"  ✓ Вторая стопка импортирована: {second_stack.name}")
                else:
                    print(f"  ✗ Ошибка при импорте второй стопки: {result.message}")
                
                # Тестируем выбор случайной стопки
                random_stack = manager.get_random_stack()
                if random_stack:
                    print(f"  ✓ Случайная стопка выбрана: {random_stack.name}")
                    
                    # Импортируем случайную стопку
                    result = manager.import_stack(random_stack.id, deck_id=1, import_mode=ImportMode.APPEND)
                    if result.success:
                        print(f"  ✓ Случайная стопка импортирована")
                    else:
                        print(f"  ✗ Ошибка при импорте случайной стопки: {result.message}")
                else:
                    print(f"  ✗ Не удалось выбрать случайную стопку")
            else:
                print(f"  ✗ Недостаточно стопок в хранилище: {len(manager.stacks)}")
        except Exception as e:
            print(f"  ✗ Исключение при работе с несколькими стопками: {e}")

if __name__ == "__main__":
    print("Начало комплексного тестирования реализации PLAN-2.md")
    print("=" * 60)
    
    try:
        test_csv_content_saving()
        test_import_from_saved_content()
        test_simplified_validation()
        test_integration()
        
        print("\n" + "=" * 60)
        print("Тестирование завершено")
    except Exception as e:
        print(f"\nКритическая ошибка при выполнении тестов: {e}")
        import traceback
        traceback.print_exc()