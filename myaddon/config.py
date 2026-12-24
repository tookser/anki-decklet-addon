from pathlib import Path

from anki import lang


class Config:
    ADDON_NAME = "AnkiDecklets"
    ADDON_FOLDER_NAME = Path(__file__).resolve().parent.name
    LANGUAGE = "en"
    AVAILABLE_LANGUAGES = ["ru", "ru_RU", "en", "en_US", "en_UK"]
    INTERNAL_ENCODING = 'utf-8'  # encoding for internal files
    CONFIG_KEY = "csv_stack_manager"  # key for config
    _instance = None

    def __new__(cls, *args, **kwargs):
        """singleton"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        """singleton"""
        pass

    @classmethod
    def initialize_language(cls):
        if len(lang.current_lang) in [2, 5]:
            current_lang = lang.current_lang[:2]
        else:  # not 5/2 letters codes
            cls.LANGUAGE = "en"
            return

        if current_lang in cls.AVAILABLE_LANGUAGES:
            cls.LANGUAGE = current_lang  # TODO improve
        else:
            cls.LANGUAGE = "en"

    _mw = None

    @property
    def mw(self):
        if self._mw is None:
            raise Exception("mw error")
        else:
            return self._mw

    @mw.setter
    def mw(self, mw_cand):
        self._mw = mw_cand

    @property
    def DEBUG(self) -> bool:
        settings = self.mw.addonManager.getConfig(self.ADDON_FOLDER_NAME) or {}
        return settings.get("debug") is True

    @DEBUG.setter
    def DEBUG(self, val: bool):
        if not isinstance(val, bool):
            raise Exception("DEBUG setting error")
        settings = dict(self.mw.addonManager.getConfig(self.ADDON_FOLDER_NAME) or {})
        settings.setdefault("version", 1)
        settings["debug"] = val
        self.mw.addonManager.writeConfig(self.ADDON_FOLDER_NAME, settings)

    @property
    def ADDON_FOLDER_PATH(self) -> str:
        """absolute path to addon folder"""
        addon_folder_path = Path(__file__).resolve().parent
        return str(addon_folder_path)

    @property
    def USER_FILES_FOLDER(self) -> str:
        """absolute path to user folder"""
        folder = Path(self.ADDON_FOLDER_PATH) / 'user_files'
        folder.mkdir(exist_ok=True)
        return str(folder)
