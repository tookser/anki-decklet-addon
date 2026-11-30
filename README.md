Anki Version 25.02.5 (29192d15)
Python 3.9.18 Qt 6.6.2 PyQt 6.6.1

## for develop

https://docs.ankiweb.net/addons/editor-setup

```python
import subprocess

subprocess.check_call(["pip3", "install", "--upgrade", "pip"])
subprocess.check_call(["pip3", "install", "mypy", "aqt[qt6]"])
```

## User help draft

### Glossary:

- **stack** - a `csv`/`tsv`/`dsv` file with data to import. Stack is stored in configuration. **Note:** "stack" is not an Anki deck.
- **add stack** - add a stack to the list of stacks. No deck is modified.
- **import stack** - use one of the stacks to import its data into a deck (with the standard import dialog).

### Why?

So you can add data to an intermediate storage first, instead of importing it directly to a deck. This can be useful,
for example, for studying foreign language word sets one by one.

## AI usage declaration

AI/LLM was used to create early prototype of this program, and to translate comments etc. into English. Some traces of it can be seen in the `csv_stack_manager/` folder, beware.