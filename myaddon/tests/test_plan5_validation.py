"""
Тесты PLAN-5: валидация CSV при создании стопки.
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.file_utils import detect_encoding_from_bytes, detect_delimiter_from_content
from utils.validation import CSVValidator

validator = CSVValidator()


def test_empty_content_is_invalid():
    for content in ["", "\n", "   \n  "]:
        result = validator.validate_content(content)
        assert not result.is_valid
        assert result.errors
        assert "empty" in result.errors[0].lower()


def test_single_line_text_is_valid():
    result = validator.validate_content("hello world")
    assert result.is_valid
    assert result.warnings == []
    assert result.delimiter == ","
    assert result.row_count == 1
    assert result.column_count == 1


def test_prose_multiline_warns_about_separator():
    result = validator.validate_content("foo\nbar\nbaz")
    assert result.is_valid
    assert any("separator was not detected" in w for w in result.warnings)
    assert not any("different number of columns" in w for w in result.warnings)


def test_simple_comma_csv():
    result = validator.validate_content("front,back")
    assert result.is_valid
    assert result.warnings == []
    assert result.delimiter == ","
    assert result.row_count == 1
    assert result.column_count == 2


def test_semicolon_and_tab_delimiters():
    result_semi = validator.validate_content("a;b")
    assert result_semi.is_valid
    assert result_semi.delimiter == ";"
    result_tab = validator.validate_content("a\tb")
    assert result_tab.is_valid
    assert result_tab.delimiter == "\t"


def test_lines_without_delimiters_are_not_ragged():
    result = validator.validate_content("foo\nbar\nbaz")
    assert result.is_valid
    assert result.row_count == 3


def test_ragged_row_warns():
    result = validator.validate_content("a,b\nc,d,e")
    assert result.is_valid
    assert any("rows 2" in w and "different number of columns" in w for w in result.warnings)


def test_quoted_cells_with_newline():
    result = validator.validate_content('a,"b,c"\nd,"e\nf"')
    assert result.is_valid
    assert result.warnings == []
    assert result.row_count == 2
    assert result.column_count == 2


def test_empty_cells_warn():
    result = validator.validate_content("a,b\nc,")
    assert result.is_valid
    assert any("rows 2" in w and "empty cells" in w for w in result.warnings)


def test_cp1251_detection_and_validate_file():
    text = "кошка,кот\nсобака,пёс\nмышь,мышь"
    raw = text.encode("cp1251")

    encoding = detect_encoding_from_bytes(raw)
    assert encoding is not None
    assert raw.decode(encoding) == text

    with tempfile.TemporaryDirectory() as temp_dir:
        file_path = os.path.join(temp_dir, "cp1251.csv")
        with open(file_path, "wb") as file:
            file.write(raw)

        result = validator.validate_file(file_path)
        assert result.is_valid
        assert result.warnings == []
        assert result.row_count == 3
        assert result.column_count == 2
        assert result.encoding


def test_png_bytes_are_invalid():
    png = (b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR"
           b"\x00\x00\x00\x0a\x00\x00\x00\x0a\x08\x06\x00\x00\x00")

    with tempfile.TemporaryDirectory() as temp_dir:
        file_path = os.path.join(temp_dir, "image.csv")
        with open(file_path, "wb") as file:
            file.write(png)

        result = validator.validate_file(file_path)
        assert not result.is_valid


def test_control_characters_are_invalid():
    result = validator.validate_content("abc\x00def")
    assert not result.is_valid
    assert "control characters" in result.errors[0]


def test_too_many_columns_warns():
    result = validator.validate_content(",".join(f"c{i}" for i in range(15)))
    assert result.is_valid
    assert result.column_count == 15
    assert any("Too many columns" in w for w in result.warnings)


def test_sniffer_disagreement_falls_back_to_comma():
    assert detect_delimiter_from_content("a;b\nc;d\ne,f") is None

    result = validator.validate_content("a;b\nc;d\ne,f")
    assert result.is_valid
    assert result.delimiter == ","
    assert any("separator was not detected" in w for w in result.warnings)


def test_stack_info_delimiter_serialization():
    from csv_stack_manager.stack_info import StackInfo

    data = {
        "id": "test-id",
        "name": "test",
        "file_path": "/tmp/test.csv",
        "content": "a,b",
        "added_date": "2026-10-01T00:00:00",
        "card_count": 1,
        "delimiter": ";",
    }
    stack = StackInfo.from_dict(data)
    assert stack.delimiter == ";"

    legacy = {k: v for k, v in data.items() if k != "delimiter"}
    assert StackInfo.from_dict(legacy).delimiter is None
