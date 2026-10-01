from typing import List, Optional

from csv_stack_manager.stack_info import StackInfo


class StackInfoDecorated:
    """Self Info with warnings"""
    def __init__(self, stack_info: StackInfo, warnings: Optional[List[str]] = None):
        self._stack_info = stack_info
        self._warnings = warnings

    @property
    def warnings(self):
        return self._warnings

    @property
    def stack_info(self):
        return self._stack_info