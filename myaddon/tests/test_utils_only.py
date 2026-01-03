"""
Упрощенный тестовый скрипт для проверки утилит работы с CSV.
"""
import sys
import os

# Добавляем путь к модулю дополнения
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.file_utils import detect_encoding, detect_delimiter, read_csv_preview, count_csv_rows, validate_csv_file
from utils.validation import CSVValidator

def test_file_utils(file_path, file_name):
    """Тестирование утилит для работы с файлами."""
    
    print(f"=== Тестирование файла: {file_name} ===")
    
    # Определение кодировки
    encoding = detect_encoding(file_path)
    print(f"Кодировка: {encoding}")
    
    # Определение разделителя
    delimiter = detect_delimiter(file_path)
    print(f"Разделитель: '{delimiter}'")
    
    # Чтение предпросмотра
    preview_lines, enc, delim = read_csv_preview(file_path, max_lines=5)
    print(f"Предпросмотр ({enc}, '{delim}'):")
    for i, line in enumerate(preview_lines, 1):
        print(f"  {i}: {line}")
    
    # Подсчет строк
    row_count = count_csv_rows(file_path)
    print(f"Количество строк: {row_count}")
    
    # Валидация файла
    is_valid, message = validate_csv_file(file_path)
    print(f"Валидация: {'Успешно' if is_valid else 'Ошибка'}")
    if not is_valid:
        print(f"  Сообщение: {message}")
    
    print()

def test_validation(file_path, file_name):
    """Тестирование валидации."""
    
    print(f"=== Тестирование валидации: {file_name} ===")
    
    validator = CSVValidator()
    result = validator.validate_file(file_path)
    
    print(f"Валидация: {'Успешно' if result.is_valid else 'Ошибка'}")
    print(f"Кодировка: {result.encoding}")
    print(f"Разделитель: '{result.delimiter}'")
    print(f"Количество строк: {result.row_count}")
    print(f"Количество колонок: {result.column_count}")
    
    if result.errors:
        print("Ошибки:")
        for error in result.errors:
            print(f"  - {error}")
    
    if result.warnings:
        print("Предупреждения:")
        for warning in result.warnings:
            print(f"  - {warning}")
    
    print()

if __name__ == "__main__":
    # Тестирование файла с табуляцией
    test_file_utils("../test_csv_tab.csv", "test_csv_tab.csv")
    test_validation("../test_csv_tab.csv", "test_csv_tab.csv")
    
    # Тестирование файла с запятой
    test_file_utils("../test_csv_comma.csv", "test_csv_comma.csv")
    test_validation("../test_csv_comma.csv", "test_csv_comma.csv")