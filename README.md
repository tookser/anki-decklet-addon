# AnkiDecklets

## User help

### What is it?

Anki addon allowing adding csv into inner storage to import them into decks later.

![Window of AnkiDecklet addon. Menu to select stack on the left side, 3-lines csv on the right side, import/cancel buttons, Delete after import checkbox.](images/screen1.jpg)

![Animated AnkiDecklets demo.](images/ankidecklets-demo.gif)

### Why?

So you can add data to an intermediate storage first, instead of importing it directly to a deck. This can be useful, for example, for studying foreign language word sets one by one.

### How?

**See [user guide](USER-GUIDE.md).**

### Glossary:

- **stack** - a UTF-8 CSV file in the add-on's `user_files/` directory. A stack holds data for a future import into an Anki deck. The collection keeps only its metadata.
- **add stack** - add a stack to the list of stacks. No deck is modified.
- **import stack** - use one of the stacks to import its data into a deck (with the standard import dialog).

## Info for developers

Anki Version 25.02.5 (29192d15)
Python 3.9.18 Qt 6.6.2 PyQt 6.6.1

after bugfix (see [file](ankidecklets/ui/signals.py))
Anki Version 26.11 (3bd44804)
Python 3.13.18 Qt 6.11.2 Chromium 140

https://docs.ankiweb.net/addons/editor-setup

Before development (virtual env):

```python
import subprocess

subprocess.check_call(["pip3", "install", "--upgrade", "pip"])
subprocess.check_call(["pip3", "install", "mypy", "aqt[qt6]"])
```

```sh
pip3 install pytest
```

To format translation files:

```sh
msgfmt file.po -o file.mo
```

---

```sh
./run_mypy.sh
```

```sh
./run_tests.sh
```

use `dev/pre-commit` pre-commit hook.

### Storage

Adding `lesson.01.csv` creates `user_files/lesson.01_<uuid>.csv`. You can move or delete the original afterward. Text input uses the stack title as the filename stem. Clipboard input uses `clipboard`. The import dialog opens the stored CSV directly. Keep `user_files/` when moving or backing up the add-on.

## AI usage declaration

AI/LLM was used to create early prototype of this program, and to translate comments etc. into English. Some traces of it can be seen in the `csv_stack_manager/` folder, beware.

## License

Copyright © 2026 Ivan Belashkin

This project is licensed under the Apache License 2.0.
See the [LICENSE](LICENSE) file for details.
