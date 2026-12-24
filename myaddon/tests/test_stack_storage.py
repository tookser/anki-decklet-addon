# type: ignore
"""Run directly with Python to test storage without starting Anki."""
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
if __name__ == "__main__":
    sys.modules["anki"] = Mock(lang=SimpleNamespace(current_lang="en"))
    sys.modules["anki.collection"] = Mock(Collection=object, ImportCsvRequest=SimpleNamespace)
    sys.modules["aqt.qt"] = Mock(QApplication=Mock())

from config import Config
from csv_stack_manager import CSVImporter, ImportOptions, StackManager


class StorageTests(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.files = self.root / "user_files"
        addon = patch.object(Config, "ADDON_FOLDER_PATH", str(self.root))
        addon.start()
        self.addCleanup(addon.stop)

        self.config = {Config().CONFIG_KEY: {"other": 42, "stacks": []}}
        self.col = Mock(get_config=self.config.get, set_config=self.config.__setitem__)
        self.manager = StackManager(self.col)
        self.repo = self.manager.repository

    def test_file_is_independent_and_preserves_extension(self):
        source = self.root / "Урок 1.en.CSV"
        data = "cat,кот\r\ndog,пёс\r\n".encode()
        source.write_bytes(data)
        stack = self.manager.add_stack("My title", str(source)).stack_info
        self.assertEqual(stack.file_path, self.files / f"Урок 1.en_{stack.id}.CSV")
        self.assertEqual(stack.file_path.read_bytes(), data)
        source.unlink()
        meta = self.config[Config().CONFIG_KEY]
        self.assertEqual(meta["other"], 42)
        self.assertEqual(set(meta["stacks"][0]),
                         {"id", "name", "filename", "added_date", "card_count", "last_used"})
        reopened = StackManager(self.col)
        self.assertEqual(reopened.get_stack(stack.id), stack)
        self.assertEqual(reopened.preview_import(stack.id), (["cat\tкот", "dog\tпёс"], True))

    def test_repeated_add_and_delete_only_one_copy(self):
        source = self.root / "names.csv"
        source.write_bytes(b"a,b")
        first = self.manager.add_stack("names", str(source)).stack_info
        source.write_bytes(b"c,d")
        second = self.manager.add_stack("names", str(source)).stack_info
        self.assertNotEqual(first.id, second.id)
        self.assertEqual(first.file_path.read_bytes(), b"a,b")
        self.assertTrue(self.repo.remove_stack(first.id))
        self.assertFalse(first.file_path.exists())
        self.assertEqual(second.file_path.read_bytes(), b"c,d")
        self.assertEqual(source.read_bytes(), b"c,d")
        self.assertEqual(self.repo.get_list_stacks(), [second])

    def test_text_and_clipboard(self):
        result = self.manager.add_stack_from_text("Мой урок", "a,b\nc,")
        self.assertTrue(result.warnings)
        stack = result.stack_info
        self.assertEqual(stack.filename, f"Мой урок_{stack.id}.csv")
        with patch("csv_stack_manager.stack_manager.get_clipboard", return_value="x\ty"):
            clip = self.manager.add_stack_from_clipboard().stack_info
        self.assertEqual(clip.filename, f"clipboard_{clip.id}.csv")
        self.assertEqual(clip.file_path.read_bytes(), b"x\ty")
        self.assertEqual(set(self.files.iterdir()), {stack.file_path, clip.file_path})

    def test_text_title_is_safe_and_bounded(self):
        name = '../A:B\\C?*' + 'ёж' * 200
        stack = self.manager.add_stack_from_text(name, "a,b").stack_info
        self.assertEqual(stack.name, name)
        self.assertEqual(stack.file_path.parent, self.files)
        self.assertLessEqual(len(stack.filename.encode()), 255)
        self.assertTrue(stack.filename.endswith(f"_{stack.id}.csv"))
        self.assertEqual(stack.file_path.read_bytes(), b"a,b")

    def test_invalid_text_creates_nothing(self):
        with self.assertRaises(ValueError):
            self.manager.add_stack_from_text("empty", "\n ")
        self.assertFalse(self.repo.has_stacks())
        self.assertFalse(self.files.exists())

    def test_existing_file_even_without_metadata_is_untouched(self):
        self.files.mkdir()
        existing = self.files / "example_fixed.csv"
        existing.write_bytes(b"keep")
        with patch("uuid.uuid4", return_value="fixed"), self.assertRaises(FileExistsError):
            self.manager.add_stack_from_text("example", "a,b")
        self.assertEqual(existing.read_bytes(), b"keep")
        self.assertFalse(self.repo.has_stacks())

    def test_duplicate_id_is_rejected_even_with_a_different_name(self):
        stack = self.manager.add_stack_from_text("first", "a,b").stack_info
        with patch("uuid.uuid4", return_value=stack.id), self.assertRaises(ValueError):
            self.manager.add_stack_from_text("second", "c,d")
        self.assertEqual(list(self.files.iterdir()), [stack.file_path])
        self.assertEqual(stack.file_path.read_bytes(), b"a,b")

    def test_config_failure_leaves_no_orphan(self):
        with patch.object(self.col, "set_config", side_effect=RuntimeError), self.assertRaises(RuntimeError):
            self.manager.add_stack_from_text("abc", "a,b")
        self.assertEqual(list(self.files.iterdir()), [])
        self.assertFalse(self.repo.has_stacks())

    def test_list_and_usage_do_not_open_csv(self):
        stack = self.manager.add_stack_from_text("test", "x,y").stack_info
        with patch.object(Path, "open", side_effect=AssertionError):
            self.assertEqual(self.manager.get_random_stack(), stack)
            self.assertTrue(self.manager.update_stack_usage(stack.id))
            self.assertIsNotNone(self.manager.get_stack(stack.id).last_used)
        stack.file_path.unlink()
        self.assertEqual(self.manager.preview_import(stack.id), ([], False))
        self.assertTrue(self.repo.remove_stack(stack.id))

    def test_direct_import_uses_existing_path(self):
        stack = self.manager.add_stack_from_text("intro", "a,b").stack_info
        path = str(stack.file_path)
        self.col.import_csv.return_value.log = SimpleNamespace(new=[1], updated=[], duplicate=[])
        with patch("csv_stack_manager.csv_importer.ImportCsvRequest", SimpleNamespace):
            result = CSVImporter(self.col).import_csv(path, ImportOptions())
        self.assertTrue(result.success)
        self.col.get_csv_metadata.assert_called_once_with(path=path, delimiter=None)
        self.assertEqual(self.col.import_csv.call_args.args[0].path, path)
        self.assertEqual(stack.file_path.read_bytes(), b"a,b")

    def test_delete_failure_restores_metadata(self):
        stack = self.manager.add_stack_from_text("first", "a,b").stack_info
        with patch.object(Path, "unlink", side_effect=PermissionError), self.assertRaises(PermissionError):
            self.repo.remove_stack(stack.id)
        self.assertEqual(self.manager.get_stack(stack.id), stack)
        self.assertEqual(stack.file_path.read_bytes(), b"a,b")

    def test_metadata_cannot_target_external_files(self):
        stack = self.manager.add_stack_from_text("test", "a,b").stack_info
        outside = self.root / stack.filename
        outside.write_bytes(b"keep")
        self.config[Config().CONFIG_KEY]["stacks"][0]["filename"] = "../" + stack.filename
        with self.assertRaises(ValueError):
            self.repo.remove_stack(stack.id)
        self.assertEqual(outside.read_bytes(), b"keep")
        self.assertEqual(stack.file_path.read_bytes(), b"a,b")

    def test_old_format_is_ignored(self):
        self.config[Config().CONFIG_KEY]["stacks"].append({"id": "old", "file_path": "old.csv"})
        self.assertFalse(self.repo.has_stacks())
        self.assertIsNone(self.manager.get_random_stack())
        self.assertIsNone(self.manager.get_stack("old"))


if __name__ == "__main__":
    unittest.main()
