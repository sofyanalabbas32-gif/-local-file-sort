# local-file-sort

A lightweight, zero-dependency Python utility for sorting files into folders by
type, checking basic JSON/CSV validity, and loading JSON or CSV data in small
developer scripts. It uses only the Python standard library.

## Requirements

- Python 3.8 or newer
- No third-party packages

## Installation

Clone or download this repository, then run the script directly:

```bash
python file_sort.py /path/to/folder
```

No installation step or package manager is required. On systems where `python`
is not the Python 3 command, use `python3` instead.

## CLI usage

Sort files in the current directory:

```bash
python file_sort.py
```

Sort a specific directory:

```bash
python file_sort.py ./downloads
```

Sort and validate JSON/CSV files:

```bash
python file_sort.py ./data --validate
```

Files are moved into folders such as `JSON/`, `CSV/`, `Images/`,
`Documents/`, `Code/`, and `Other/`. Existing folders are preserved. If a
destination filename already exists, a numeric suffix is added (for example,
`report_1.csv`) rather than overwriting it.

The `--validate` option checks JSON syntax and checks CSV files for a readable,
non-empty header with nonblank, unique column names. It also reads remaining
CSV rows to detect malformed quoting. Validation errors are printed and cause
the command to exit with status code `1`.

## Python API

```python
from file_sort import parse_file, sort_directory, validate_file

moved = sort_directory("./downloads")
result = validate_file("./data/sample.json")
data = parse_file("./data/sample.csv")
```

`parse_file()` returns a decoded Python object for JSON, or a list of
header-keyed dictionaries for CSV. CSV values remain strings.

## Tests

Run the built-in unit tests from the project directory:

```bash
python -m unittest -v
```

## Roadmap

- Optional extension-to-folder configuration.
- Dry-run mode to preview moves before applying them.
- More detailed CSV validation, including optional expected-column schemas.
- Structured summary output for automation and CI workflows.

## License

MIT. See [LICENSE](LICENSE).
