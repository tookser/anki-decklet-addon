import os
from pathlib import Path
from typing import List, Optional

from anki.collection import Collection

from config import Config
from csv_stack_manager import StackInfo
from logger_builder import get_logger

logger = get_logger('stack_repository')


class StackRepository:
    """
    Class for stack management (CRUD)
    """

    def __init__(self, collection: Collection):
        """
        Args:
            collection:
        """
        self.col = collection

    def _get_all_meta(self) -> list:
        """load all metadata
        ['CONFIG_KEY'] -> ['stacks']"""
        return self.col.get_config(Config().CONFIG_KEY, {}).get('stacks', [])

    def _save_all_meta(self, meta: list) -> None:
        """save all metadata
        ['CONFIG_KEY'] -> ['stacks']
        """
        current = self.col.get_config(Config().CONFIG_KEY, {})
        current['stacks'] = meta
        self.col.set_config(Config().CONFIG_KEY, current)

    @staticmethod
    def _get_filename_by_id(id: str) -> str:
        return str(Path(Config().USER_FILES_FOLDER) / (id + '.csv'))

    def _get_content_by_id(self, id: str) -> str:
        """get content by id"""
        try:
            with open(
                    self._get_filename_by_id(id),
                    encoding=Config().INTERNAL_ENCODING) as f:
                content = f.read()
            return content
        except FileNotFoundError:
            raise ValueError("no such file")

    def get_list_stacks(self) -> List[StackInfo]:
        """
        List of all the stacks

        Returns:
            list of existing StackInfo
        """
        meta = self._get_all_meta()
        logger.info(meta)
        logger.info(type(meta))
        for stck in meta:
            stck['content'] = self._get_content_by_id(stck['id'])
        return [StackInfo.from_dict(stck) for stck in meta]

    def has_stacks(self) -> bool:
        return bool(self._get_all_meta())

    def get_stack_by_id(self, id: str) -> Optional[StackInfo]:
        """
        get stack info

        Args:
            id: stack id

        Returns: StackInfo or None
        """
        for entry in self._get_all_meta():
            if entry["id"] == id:
                return StackInfo.from_dict({**entry, "content": self._get_content_by_id(id)})
        return None

    def add_stack(self, stack: StackInfo):
        """
        save new stack

        Args:
            stack: stackinfo
        """
        if self.get_stack_by_id(stack.id) is not None:
            raise ValueError('duplicated ids')
        meta = self._get_all_meta()
        meta.append(stack.to_dict_without_content())

        with open(self._get_filename_by_id(stack.id),
                  "w",
                  encoding=Config().INTERNAL_ENCODING) as f:
            f.write(stack.content)

        self._save_all_meta(meta)

    def remove_stack(self, stack_id: str) -> bool:
        """
        remove stack by id

        Args:
            stack_id: stack id

        Returns:
            True if deleted, False if not found
        """
        meta = self._get_all_meta()
        for i, stack in enumerate(meta):
            if stack['id'] == stack_id:
                del meta[i]
                os.remove(self._get_filename_by_id(stack_id))
                self._save_all_meta(meta)
                return True
        return False

    def _get_stack_position(self, id: str) -> Optional[int]:
        stacks = self.get_list_stacks()
        for i in range(len(stacks)):
            if stacks[i].id == id:
                return i
        else:
            return None

    def save_usage(self, stack: StackInfo) -> bool:
        """Update metadata without rewriting the stored CSV."""
        meta = self._get_all_meta()
        for entry in meta:
            if entry["id"] == stack.id:
                entry["last_used"] = stack.last_used
                self._save_all_meta(meta)
                return True
        return False

    def update_stack(self, stack):
        stack_existed = self.get_stack_by_id(stack.id)
        if stack_existed is None:
            raise ValueError("stack with this id doesn't exist")

        stack_position = self._get_stack_position(stack.id)
        if stack_position is None:
            raise ValueError("Strange error")

        meta = self._get_all_meta()
        meta[stack_position] = stack.to_dict_without_content()
        self._save_all_meta(meta)

        with open(self._get_filename_by_id(stack.id),
                  "w",
                  encoding=Config().INTERNAL_ENCODING) as f:
            f.write(stack.content)
