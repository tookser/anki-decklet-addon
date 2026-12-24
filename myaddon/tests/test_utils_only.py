"""
Simplified test script for checking CSV utilities.
"""

from pathlib import Path

import pytest

BASE_DIR = Path(__file__).parent
DATA_FILE_1 = BASE_DIR / "data" / "test_csv_comma.csv"
DATA_FILE_2 = BASE_DIR / "data" / "test_csv_tab.csv"

from utils.file_utils import detect_encoding, detect_delimiter, read_csv_preview, count_csv_rows, validate_csv_file
from utils.validation import CSVValidator


@pytest.mark.parametrize(
    "file_path, file_name",
    [
        (DATA_FILE_1, "test_csv_comma.csv"),
        (DATA_FILE_2, "test_csv_tab.csv"),
    ]
)
def test_file_utils(file_path, file_name):
    """Test file utilities."""

    print(f"=== Testing file: {file_name} ===")

    # Encoding detection
    encoding = detect_encoding(file_path)
    print(f"Encoding: {encoding}")

    # Delimiter detection
    delimiter = detect_delimiter(file_path)
    print(f"Delimiter: '{delimiter}'")

    # Reading the preview
    preview_lines = read_csv_preview(file_path, max_lines=5)
    # print(f"Preview ({enc}, '{delim}'):")
    for i, line in enumerate(preview_lines, 1):
        print(f"  {i}: {line}")

    # Counting rows
    row_count = count_csv_rows(file_path)
    print(f"Row count: {row_count}")

    # File validation
    is_valid, message = validate_csv_file(file_path)
    print(f"Validation: {'Success' if is_valid else 'Error'}")
    if not is_valid:
        print(f"  Message: {message}")

    print()



@pytest.mark.parametrize(
    "file_path, file_name",
    [
        (DATA_FILE_1, "test_csv_comma.csv"),
        (DATA_FILE_2, "test_csv_tab.csv"),
    ]
)
def test_validation(file_path, file_name):
    """Test validation."""

    print(f"=== Testing validation: {file_name} ===")

    validator = CSVValidator()
    result = validator.validate_file(file_path)

    print(f"Validation: {'Success' if result.is_valid else 'Error'}")
    print(f"Encoding: {result.encoding}")
    print(f"Delimiter: '{result.delimiter}'")
    print(f"Row count: {result.row_count}")
    print(f"Column count: {result.column_count}")

    if result.errors:
        print("Errors:")
        for error in result.errors:
            print(f"  - {error}")

    if result.warnings:
        print("Warnings:")
        for warning in result.warnings:
            print(f"  - {warning}")

    print()


if __name__ == "__main__":
    # Test the tab-separated file
    test_file_utils("../test_csv_tab.csv", "test_csv_tab.csv")
    test_validation("../test_csv_tab.csv", "test_csv_tab.csv")

    # Test the comma-separated file
    test_file_utils("../test_csv_comma.csv", "test_csv_comma.csv")
    test_validation("../test_csv_comma.csv", "test_csv_comma.csv")
