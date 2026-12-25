import logging
import sys

from config import Config


def get_logger(name: str) -> logging.Logger:
    """
    Creates and configures a logger with the specified name.
    
    Args:
        name: Logger name (a prefix will be added to it)
        
    Returns:
        Configured logger that outputs logs to stdout
    """
    # Create the logger
    logger = logging.getLogger(Config().ADDON_NAME + "_" + name)
    
    # Check that the logger is not yet configured (avoid duplicating handlers)
    if not logger.handlers:
        # Set the logging level
        logger.setLevel(logging.DEBUG)
        
        # Create a handler for stdout output
        handler = logging.StreamHandler(sys.stdout)
        
        # Create a formatter
        formatter = logging.Formatter(
            '%(asctime)s — %(filename)s:%(lineno)d — %(levelname)s: %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S',
        )
        
        # Apply the formatter to the handler
        handler.setFormatter(formatter)
        
        # Add the handler to the logger
        logger.addHandler(handler)
    
    return logger
