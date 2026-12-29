# Text Statistics CLI

A small Python command-line tool that reports word, character, and line counts for a UTF-8 text file or standard input. It also estimates reading time.

## Requirements

Python 3.7 or newer. The tool uses only the Python standard library.

## Usage

Analyze a file:

```sh
python text_stats.py article.txt
```

Read from standard input:

```sh
python text_stats.py < article.txt
```

Choose a reading speed in words per minute (the default is 200):

```sh
python text_stats.py --words-per-minute 250 article.txt
```

Print machine-readable JSON for scripts and other tools:

```sh
python text_stats.py --format json article.txt
```

The JSON object contains `words`, `characters`, `characters_without_whitespace`, `lines`, and `reading_minutes`.

## Python API

Import `analyze_text` to get the same counts from Python code:

```python
from text_stats import analyze_text

stats = analyze_text("A short example.")
print(stats.words)
```
