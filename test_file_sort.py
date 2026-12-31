"""Unit tests for local-file-sort."""

import json
import tempfile
import unittest
from pathlib import Path

from file_sort import parse_file, sort_directory, validate_csv, validate_json


class FileSortTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.directory = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_sorts_files_into_type_folders(self):
        (self.directory / "records.json").write_text('{"ok": true}', encoding="utf-8")
        (self.directory / "notes.txt").write_text("hello", encoding="utf-8")
        moved = sort_directory(self.directory)
        self.assertEqual(len(moved), 2)
        self.assertTrue((self.directory / "JSON" / "records.json").is_file())
        self.assertTrue((self.directory / "Text" / "notes.txt").is_file())

    def test_duplicate_filename_is_not_overwritten(self):
        (self.directory / "JSON").mkdir()
        (self.directory / "JSON" / "records.json").write_text(
            '{"existing": true}', encoding="utf-8"
        )
        (self.directory / "records.json").write_text(
            '{"new": true}', encoding="utf-8"
        )
        sort_directory(self.directory)
        self.assertEqual(
            json.loads((self.directory / "JSON" / "records.json").read_text()),
            {"existing": True},
        )
        self.assertEqual(
            json.loads((self.directory / "JSON" / "records_1.json").read_text()),
            {"new": True},
        )

    def test_valid_and_invalid_json(self):
        good = self.directory / "good.json"
        bad = self.directory / "bad.json"
        good.write_text('{"name": "Ada"}', encoding="utf-8")
        bad.write_text('{"name": ', encoding="utf-8")
        self.assertTrue(validate_json(good)[0])
        self.assertFalse(validate_json(bad)[0])

    def test_csv_requires_nonblank_header(self):
        good = self.directory / "good.csv"
        bad = self.directory / "bad.csv"
        good.write_text("name,age\nAda,36\n", encoding="utf-8")
        bad.write_text("name,,age\nAda,1,36\n", encoding="utf-8")
        self.assertTrue(validate_csv(good)[0])
        self.assertFalse(validate_csv(bad)[0])

    def test_parse_csv_returns_dictionaries(self):
        path = self.directory / "people.csv"
        path.write_text("name,age\nAda,36\n", encoding="utf-8")
        self.assertEqual(parse_file(path), [{"name": "Ada", "age": "36"}])


if __name__ == "__main__":
    unittest.main()
