from anki import lang

class Config:
    ADDON_NAME = "AnkiDecklets"
    DEBUG = False
    LANGUAGE = "en"
    AVAILABLE_LANGUAGES = ["ru", "ru_RU", "en", "en_US", "en_UK"]
    INTERNAL_ENCODING = 'utf-8'  # encoding for internal files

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