import gettext
from pathlib import Path

from config import Config

# Путь к папке locales
LOCALES_DIR = Path(__file__).parent.parent / "locales"
print(LOCALES_DIR)
DOMAIN = "messages"  # Имя вашего .mo файла (без расширения)

class Translator:
    def __init__(self, lang='ru'):
        self.set_lang(lang)

    def set_lang(self, lang: str):
        self.translator = gettext.translation(
            domain=DOMAIN,
            localedir=LOCALES_DIR,
            languages=[lang],
            fallback=False,
            codeset='utf-8',
        )


_translator = Translator()
_translator.set_lang(Config().LANGUAGE)

#
_ = _translator.translator.gettext
_n = _translator.translator.ngettext
if __name__ == '__main__':
    # 1. gettext
    print(_("Hello world!"))  # Выведет: Привет, Мир!
    assert _("Hello world!") == "Привет, Мир!"

    for count in [1, 2, 5]:
        text = _n(
            "You have {count} new message.", "You have {count} new messages.", count
        ).format(count=count)
        print(text)
