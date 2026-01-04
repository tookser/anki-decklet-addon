"""
Упрощённый автономный тест для проверки реализации PLAN-2.md.
"""
import sys
import os
import tempfile
import shutil
import csv

# Добавляем путь к модулю дополнения
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.validation import CSVValidator
from utils.file_utils import detect_encoding, detect_delimiter, read_csv_preview, count_csv_rows, validate_csv_file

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
        
        # Тестируем чтение содержимого файлов
        print("\n1. Тестирование чтения содержимого файла с табуляцией:")
        try:
            encoding = detect_encoding(test_file_tab)
            print(f"  ✓ Кодировка определена: {encoding}")
            
            with open(test_file_tab, 'r', encoding=encoding) as file:
                content = file.read()
                print(f"  ✓ Содержимое файла прочитано")
                print(f"  Длина содержимого: {len(content)} символов")
                print(f"  Первые 100 символов: {repr(content[:100])}")
        except Exception as e:
            print(f"  ✗ Ошибка при чтении файла: {e}")
        
        print("\n2. Тестирование чтения содержимого файла с запятой:")
        try:
            encoding = detect_encoding(test_file_comma)
            print(f"  ✓ Кодировка определена: {encoding}")
            
            with open(test_file_comma, 'r', encoding=encoding) as file:
                content = file.read()
                print(f"  ✓ Содержимое файла прочитано")
                print(f"  Длина содержимого: {len(content)} символов")
                print(f"  Первые 100 символов: {repr(content[:100])}")
        except Exception as e:
            print(f"  ✗ Ошибка при чтении файла: {e}")

def test_import_from_saved_content():
    """Тестирование импорта из сохранённого содержимого."""
    print("\n=== Тестирование импорта из сохранённого содержимого ===")
    
    # Создаём временную директорию для тестов
    with tempfile.TemporaryDirectory() as temp_dir:
        # Копируем тестовые файлы во временную директорию
        test_file_tab = os.path.join(temp_dir, "test_tab.csv")
        shutil.copy("../test_csv_tab.csv", test_file_tab)
        
        # Читаем содержимое файла
        print("\n1. Чтение содержимого файла:")
        try:
            encoding = detect_encoding(test_file_tab)
            with open(test_file_tab, 'r', encoding=encoding) as file:
                content = file.read()
                print(f"  ✓ Содержимое файла прочитано")
                print(f"  Длина содержимого: {len(content)} символов")
        except Exception as e:
            print(f"  ✗ Ошибка при чтении файла: {e}")
            return
        
        # Создаём временный файл из содержимого
        print("\n2. Создание временного файла из содержимого:")
        try:
            temp_file = os.path.join(temp_dir, "temp_from_content.csv")
            with open(temp_file, 'w', encoding='utf-8') as file:
                file.write(content)
            print(f"  ✓ Временный файл создан: {temp_file}")
        except Exception as e:
            print(f"  ✗ Ошибка при создании временного файла: {e}")
            return
        
        # Проверяем, что временный файл корректен
        print("\n3. Проверка корректности временного файла:")
        try:
            is_valid, message = validate_csv_file(temp_file)
            print(f"  Валидация: {'Успешно' if is_valid else 'Ошибка'}")
            if not is_valid:
                print(f"  Сообщение: {message}")
            
            # Считываем количество строк
            row_count = count_csv_rows(temp_file)
            print(f"  Количество строк: {row_count}")
            
            # Получаем предпросмотр
            preview_lines, enc, delim = read_csv_preview(temp_file, max_lines=3)
            print(f"  Предпросмотр ({enc}, '{delim}'):")
            for i, line in enumerate(preview_lines, 1):
                print(f"    {i}: {line}")
        except Exception as e:
            print(f"  ✗ Ошибка при проверке временного файла: {e}")
        
        # Тестируем работу с содержимым напрямую
        print("\n4. Тестирование работы с содержимым напрямую:")
        try:
            validator = CSVValidator()
            result = validator.validate_content(content)
            print(f"  Валидация содержимого: {'Успешно' if result.is_valid else 'Ошибка'}")
            print(f"  Количество строк: {result.row_count}")
            print(f"  Количество колонок: {result.column_count}")
            if result.errors:
                for error in result.errors:
                    print(f"    - {error}")
        except Exception as e:
            print(f"  ✗ Ошибка при валидации содержимого: {e}")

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
        
        # Полный цикл: чтение файла → сохранение содержимого → валидация
        print("\n1. Полный цикл для файла с табуляцией:")
        try:
            # Чтение файла и сохранение содержимого
            encoding = detect_encoding(test_file_tab)
            with open(test_file_tab, 'r', encoding=encoding) as file:
                content = file.read()
            print(f"  ✓ Файл прочитан, содержимое сохранено")
            print(f"  Длина содержимого: {len(content)} символов")
            
            # Валидация содержимого
            validator = CSVValidator()
            result = validator.validate_content(content)
            print(f"  ✓ Валидация содержимого: {'Успешно' if result.is_valid else 'Ошибка'}")
            print(f"  Количество строк: {result.row_count}")
            print(f"  Количество колонок: {result.column_count}")
            
            # Создание временного файла из содержимого
            temp_file = os.path.join(temp_dir, "temp_from_content.csv")
            with open(temp_file, 'w', encoding='utf-8') as file:
                file.write(content)
            print(f"  ✓ Временный файл создан из содержимого")
            
            # Валидация временного файла
            is_valid, message = validate_csv_file(temp_file)
            print(f"  ✓ Валидация временного файла: {'Успешно' if is_valid else 'Ошибка'}")
            
        except Exception as e:
            print(f"  ✗ Исключение: {e}")
        
        print("\n2. Полный цикл для файла с запятой:")
        try:
            # Чтение файла и сохранение содержимого
            encoding = detect_encoding(test_file_comma)
            with open(test_file_comma, 'r', encoding=encoding) as file:
                content = file.read()
            print(f"  ✓ Файл прочитан, содержимое сохранено")
            print(f"  Длина содержимого: {len(content)} символов")
            
            # Валидация содержимого
            validator = CSVValidator()
            result = validator.validate_content(content)
            print(f"  ✓ Валидация содержимого: {'Успешно' if result.is_valid else 'Ошибка'}")
            print(f"  Количество строк: {result.row_count}")
            print(f"  Количество колонок: {result.column_count}")
            
            # Создание временного файла из содержимого
            temp_file = os.path.join(temp_dir, "temp_from_content.csv")
            with open(temp_file, 'w', encoding='utf-8') as file:
                file.write(content)
            print(f"  ✓ Временный файл создан из содержимого")
            
            # Валидация временного файла
            is_valid, message = validate_csv_file(temp_file)
            print(f"  ✓ Валидация временного файла: {'Успешно' if is_valid else 'Ошибка'}")
            
        except Exception as e:
            print(f"  ✗ Исключение: {e}")

if __name__ == "__main__":
    print("Начало автономного тестирования реализации PLAN-2.md")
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