Anki Version 25.02.5 (29192d15)
Python 3.9.18 Qt 6.6.2 PyQt 6.6.1

```python
import subprocess

subprocess.check_call(["pip3", "install", "--upgrade", "pip"])
subprocess.check_call(["pip3", "install", "mypy", "aqt[qt6]"])
```