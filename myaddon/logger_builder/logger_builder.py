import logging
import sys
from typing import Optional

from config import Config


def get_logger(name: str) -> logging.Logger:
    """
    Создает и настраивает логгер с указанным именем.
    
    Args:
        name: Имя логгера (к нему прибавится префикс)
        
    Returns:
        Настроенный логгер, выводящий логи в stdout
    """
    # Создаем логгер
    logger = logging.getLogger(Config().ADDON_NAME + "_" + name)
    
    # Проверяем, что логгер еще не настроен (избегаем дублирования обработчиков)
    if not logger.handlers:
        # Устанавливаем уровень логирования
        logger.setLevel(logging.DEBUG)
        
        # Создаем обработчик для вывода в stdout
        handler = logging.StreamHandler(sys.stdout)
        
        # Создаем форматтер
        formatter = logging.Formatter(
            '%(asctime)s — %(filename)s:%(lineno)d — %(levelname)s: %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S',
        )
        
        # Применяем форматтер к обработчику
        handler.setFormatter(formatter)
        
        # Добавляем обработчик к логгеру
        logger.addHandler(handler)
    
    return logger