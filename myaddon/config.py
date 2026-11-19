from anki import lang


class Config:
    ADDON_NAME = "AnkiDecklets"
    ADDON_FOLDER = 'myaddon'
    LANGUAGE = "en"
    AVAILABLE_LANGUAGES = ["ru", "ru_RU", "en", "en_US", "en_UK"]
    INTERNAL_ENCODING = 'utf-8'  # encoding for internal files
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
        if self.mw.addonManager.getConfig(self.ADDON_FOLDER).get("debug", False):
            return True
        else:
            return False

    @DEBUG.setter
    def DEBUG(self, val: bool):
        if not isinstance(val, bool):
            raise Exception("DEBUG setting error")
        self.mw.addonManager.writeConfig(self.ADDON_FOLDER, {"debug": val})
