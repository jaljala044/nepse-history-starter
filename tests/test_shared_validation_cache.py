import sys
import tempfile
import unittest
from collections import defaultdict
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import nepse_history_import as importer
from nepse_shared_validation import ValidationRegistry


class SharedValidationCacheIntegrationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.file = self.root / "NABIL_OHLCV.csv"
        self.file.write_text(
            "Date,Open,High,Low,Close,Volume\n"
            "2026-11-20,500,510,490,505,1000\n",
            encoding="utf-8",
        )
        self.registry = ValidationRegistry(self.root / "shared" / "registry.sqlite3")
        self.args = SimpleNamespace(kind="ohlcv", symbol=None)

    def tearDown(self):
        self.temp.cleanup()

    def test_identical_file_reuses_normalized_rows_without_reparsing(self):
        first_grouped = defaultdict(dict)
        first = importer.read_input(self.file, self.args, first_grouped, self.registry)
        self.assertFalse(first["validation_cache_hit"])
        self.assertEqual(len(first_grouped["NABIL"]), 1)

        second_grouped = defaultdict(dict)
        with patch.object(importer, "csv_rows", side_effect=AssertionError("should use cache")):
            second = importer.read_input(self.file, self.args, second_grouped, self.registry)
        self.assertTrue(second["validation_cache_hit"])
        self.assertEqual(first_grouped, second_grouped)

    def test_changed_file_bytes_are_revalidated(self):
        grouped = defaultdict(dict)
        importer.read_input(self.file, self.args, grouped, self.registry)
        self.file.write_text(
            "Date,Open,High,Low,Close,Volume\n"
            "2026-11-20,500,515,490,510,1200\n",
            encoding="utf-8",
        )
        changed_grouped = defaultdict(dict)
        changed = importer.read_input(self.file, self.args, changed_grouped, self.registry)
        self.assertFalse(changed["validation_cache_hit"])
        self.assertEqual(changed_grouped["NABIL"]["2026-11-20"][-1], importer.Decimal("1200"))

if __name__ == "__main__":
    unittest.main()
