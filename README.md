Anki Version 25.02.5 (29192d15)
Python 3.9.18 Qt 6.6.2 PyQt 6.6.1

```python
import subprocess

subprocess.check_call(["pip3", "install", "--upgrade", "pip"])
subprocess.check_call(["pip3", "install", "mypy", "aqt[qt6]"])
```

Модель импорта:

Файл
Разделитель полей
Allow HTML in fields (да/нет)

Note type
Deck
Existing notes (Duplicate/Update/...)
Match Scope (?)
Tag all notes
Tag updated notes

Field mapping
mapping поля/tags -> колонка (или None), колонки могут дублироваться