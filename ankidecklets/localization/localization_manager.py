import gettext
from pathlib import Path

from config import Config

LOCALES_DIR = Path(__file__).parent.parent / "locales"

# English is the source language. Missing catalogs fall back to source strings.
_translator = gettext.translation(
    "messages", localedir=str(LOCALES_DIR), languages=[Config().LANGUAGE], fallback=True
)
_ = _translator.gettext
_n = _translator.ngettext

if __name__ == '__main__':
    # 1. gettext
    print(_("Hello world!"))  # Prints: Привет, Мир!
    assert _("Hello world!") == "Привет, Мир!"  # works when ru set in config

    for count in [1, 2, 5]:
        text = _n(
            "You have {count} new message.", "You have {count} new messages.", count
        ).format(count=count)
        print(text)
