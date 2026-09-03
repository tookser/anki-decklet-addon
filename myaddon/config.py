from anki import lang

class Config:
    ADDON_NAME = "AnkiDecklets"
    DEBUG = False
    LANGUAGE = "en"
    AVAILABLE_LANGUAGES = ["ru", "ru_RU", "en", "en_US", "en_UK"]

    @classmethod
    def initialize_language(cls):
        if lang.current_lang in cls.AVAILABLE_LANGUAGES:
            cls.LANGUAGE = lang.current_lang[:2]  # TODO improve
        else:
            cls.LANGUAGE = "en"