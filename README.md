# Text Statistics CLI

A small Python command-line tool that reports word, character, line, and paragraph counts for text files or standard input. It also estimates reading time.

## Requirements

Python 3.7 or newer. The tool uses only the Python standard library.

## Usage

Analyze a UTF-8 file:

```sh
python text_stats.py article.txt
```

Read from standard input:

```sh
python text_stats.py < article.txt
```

Choose an encoding for a file when it is not UTF-8:

```sh
python text_stats.py --encoding cp1252 article.txt
```

Choose a reading speed in words per minute (the default is 200):

```sh
python text_stats.py --words-per-minute 250 article.txt
```

Print machine-readable JSON or CSV for scripts and other tools:

```sh
python text_stats.py --format json article.txt
python text_stats.py --format csv article.txt
```

Omit the CSV header row for values-only pipelines:

```sh
python text_stats.py --format csv --csv-no-header article.txt
```

Save a report to a file instead of printing it to the terminal:

```sh
python text_stats.py --format csv --output report.csv article.txt
```

Reports include `words`, `characters`, `characters_without_whitespace`, `lines`, `paragraphs`, and `reading_minutes`.

Show the CLI version:

```sh
python text_stats.py --version
```

## Python API

Import `analyze_text` to get the same counts from Python code:

```python
from text_stats import analyze_text

stats = analyze_text("A short example.")
print(stats.words)
```
## Counting behavior
Words are separated by whitespace, and character totals include spaces unless you read the `characters_without_whitespace` field. Paragraph counts include non-empty blocks separated by blank lines.
## Piping text from another command
The tool reads standard input, so you can pass text from another command directly into the analyzer. For example, on macOS or Linux:
```sh
cat article.txt | python text_stats.py --format json
```
On Windows PowerShell, use `Get-Content` to send a file through standard input:
```powershell
Get-Content article.txt | python text_stats.py --format json
```
Add `-Raw` to read the file as a single string before it is piped:
```powershell
Get-Content -Raw article.txt | python text_stats.py --format json
```


When an `--output` path contains missing parent folders, the CLI creates them before writing the report.
When saving a report with `--output`, the destination must differ from the input file. The CLI rejects a matching path to prevent replacing the source text.
The `--csv-no-header` option requires `--format csv`.
