#!/usr/bin/env python3
"""
Простой тест для проверки работы логгера.
"""

import sys
import os

# Добавляем путь к myaddon в sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from logger_builder.logger_builder import get_logger


def test_logger():
    """Тестируем работу логгера."""
    # Создаем логгер
    logger = get_logger("test_logger")
    
    # Проверяем, что логгер создан
    assert logger is not None, "Логгер не был создан"
    assert  "test_logger" in logger.name, f"Имя логгера неверно: {logger.name}"
    
    # Проверяем, что у логгера есть обработчик
    assert len(logger.handlers) > 0, "У логгера нет обработчиков"

    # Проверяем, что обработчик выводит в stdout
    handler = logger.handlers[0]
    import sys
    from logging import StreamHandler
    assert isinstance(handler, StreamHandler), "Обработчик не является StreamHandler"
    assert handler.stream == sys.stdout, "Обработчик не выводит в stdout"
    
    # Тестируем логирование
    print("\nТестирование логгера:")
    logger.info("Информационное сообщение")
    logger.warning("Предупреждение")
    logger.error("Сообщение об ошибке")
    
    print("\nЛоггер работает корректно!")


if __name__ == "__main__":
    test_logger()