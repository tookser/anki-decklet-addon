#!/usr/bin/env python3
"""
A simple test for checking that the logger works.
"""

import sys
import os

# Add the myaddon path to sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from logger_builder.logger_builder import get_logger


def test_logger():
    """Test the logger's operation."""
    # Create the logger
    logger = get_logger("test_logger")
    
    # Check that the logger was created
    assert logger is not None, "Logger was not created"
    assert  "test_logger" in logger.name, f"Logger name is incorrect: {logger.name}"
    
    # Check that the logger has a handler
    assert len(logger.handlers) > 0, "Logger has no handlers"

    # Check that the handler writes to stdout
    handler = logger.handlers[0]
    import sys
    from logging import StreamHandler
    assert isinstance(handler, StreamHandler), "Handler is not a StreamHandler"
    assert handler.stream == sys.stdout, "Handler does not write to stdout"
    
    # Test logging
    print("\nLogger testing:")
    logger.info("Informational message")
    logger.warning("Warning")
    logger.error("Error message")
    
    print("\nLogger works correctly!")


if __name__ == "__main__":
    test_logger()
