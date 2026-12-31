#!/usr/bin/env python3
"""Sort local files by type and optionally validate JSON and CSV files."""

import argparse
import csv
import json
import shutil
from pathlib import Path

CATEGORY_BY_EXTENSION = {
    ".json": "JSON", ".csv": "CSV", ".txt": "Text", ".md": "Text",
    ".log": "Text", ".pdf": "Documents", ".doc": "Documents",
    ".docx": "Documents", ".odt": "Documents", ".rtf": "Documents",
    ".xls": "Spreadsheets", ".xlsx": "Spreadsheets", ".ods": "Spreadsheets",
    ".ppt": "Presentations", ".pptx": "Presentations", ".odp": "Presentations",
    ".png": "Images", ".jpg": "Images", ".jpeg": "Images", ".gif": "Images",
    ".bmp": "Images", ".svg": "Images", ".webp": "Images",
    ".mp3": "Audio", ".wav": "Audio", ".flac": "Audio",
    ".mp4": "Video", ".mov": "Video", ".mkv": "Video",
    ".zip": "Archives", ".tar": "Archives", ".gz": "Archives",
    ".7z": "Archives", ".rar": "Archives",
    ".py": "Code", ".js": "Code", ".ts": "Code", ".html": "Code",
    ".css": "Code", ".java": "Code", ".c": "Code", ".cpp": "Code",
    ".cs": "Code", ".go": "Code", ".rs": "Code",
}


def category_for(path):
    """Return a human-friendly category for a file."""
    return CATEGORY_BY_EXTENSION.get(path.suffix.lower(), "Other")


def unique_destination(destination):
    """Return an unused path without overwriting an existing file."""
    if not destination.exists():
        return destination
    counter = 1
    while True:
        candidate = destination.parent / f"{destination.stem}_{counter}{destination.suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def sort_directory(directory):
    """Move direct child files into category folders; never overwrite files."""
    directory = Path(directory).expanduser().resolve()
    if not directory.exists():
        raise FileNotFoundError(f"Directory does not exist: {directory}")
    if not directory.is_dir():
        raise NotADirectoryError(f"Not a directory: {directory}")

    moved = []
    for source in sorted(directory.iterdir()):
        if not source.is_file():
            continue
        category_dir = directory / category_for(source)
        category_dir.mkdir(exist_ok=True)
        destination = unique_destination(category_dir / source.name)
        shutil.move(str(source), str(destination))
        moved.append((source, destination))
    return moved


def validate_json(path):
    """Validate JSON syntax. Return (success, message)."""
    try:
        with Path(path).open("r", encoding="utf-8") as handle:
            json.load(handle)
    except (json.JSONDecodeError, UnicodeDecodeError) as error:
        return False, f"Invalid JSON: {error}"
    except OSError as error:
        return False, f"Could not read file: {error}"
    return True, "Valid JSON"


def validate_csv(path):
    """Validate CSV syntax and ensure its header is present and usable."""
    try:
        with Path(path).open("r", encoding="utf-8-sig", newline="") as handle:
            reader = csv.reader(handle, strict=True)
            header = next(reader, None)
            if header is None:
                return False, "CSV is empty; a header row is required"
            if not header or any(not column.strip() for column in header):
                return False, "CSV header contains a missing/blank column name"
            if len(set(header)) != len(header):
                return False, "CSV header contains duplicate column names"
            for _row in reader:
                pass
    except (csv.Error, UnicodeDecodeError) as error:
        return False, f"Invalid CSV: {error}"
    except OSError as error:
        return False, f"Could not read file: {error}"
    return True, "Valid CSV"


def validate_file(path):
    """Validate JSON or CSV; return None for unsupported extensions."""
    path = Path(path)
    if path.suffix.lower() == ".json":
        return validate_json(path)
    if path.suffix.lower() == ".csv":
        return validate_csv(path)
    return None


def parse_file(path):
    """Load JSON or CSV data; CSV rows are returned as dictionaries."""
    path = Path(path)
    if path.suffix.lower() == ".json":
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)
    if path.suffix.lower() == ".csv":
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            return list(csv.DictReader(handle))
    raise ValueError(f"Unsupported file type for parsing: {path.suffix or '(none)'}")


def validate_directory(directory):
    """Validate JSON and CSV files recursively under a directory."""
    results = []
    for path in sorted(Path(directory).rglob("*")):
        if path.is_file() and path.suffix.lower() in {".json", ".csv"}:
            results.append((path, *validate_file(path)))
    return results


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Sort files into type-based folders and validate JSON/CSV."
    )
    parser.add_argument("directory", nargs="?", default=".",
                        help="directory to sort (default: current directory)")
    parser.add_argument("--validate", action="store_true",
                        help="validate JSON and CSV files after sorting")
    args = parser.parse_args(argv)

    try:
        moved = sort_directory(args.directory)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    print(f"Moved {len(moved)} file(s).")
    for _source, destination in moved:
        print(f"  -> {destination.relative_to(Path(args.directory).expanduser().resolve())}")

    if args.validate:
        results = validate_directory(args.directory)
        if not results:
            print("No JSON or CSV files found to validate.")
        else:
            failures = 0
            for path, valid, message in results:
                status = "OK" if valid else "ERROR"
                print(f"[{status}] {path}: {message}")
                if not valid:
                    failures += 1
            print(f"Validated {len(results)} file(s); {failures} error(s).")
            return 1 if failures else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
