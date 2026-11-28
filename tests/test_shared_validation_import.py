import tempfile
import unittest
from collections import defaultdict
from pathlib import Path
from types import SimpleNamespace

from nepse_shared_validation import ValidationRegistry
from nepse_history_import import read_input


class SharedValidationImporterTests(unittest.TestCase):
    def test_identical_file_reuses_normalized_rows_across_paths(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            first_dir, second_dir = root / "one", root / "two"
            first_dir.mkdir()
            second_dir.mkdir()
            first = first_dir / "ABC_OHLCV.csv"
            second = second_dir / "ABC_OHLCV.csv"
            payload = b"Date,Open,High,Low,Close,Volume\n2026-11-26,10,12,9,11,100\n"
            first.write_bytes(payload)
            second.write_bytes(payload)
            registry = ValidationRegistry(root / "shared.sqlite3")
            args = SimpleNamespace(kind="ohlcv", symbol=None)
            first_result = read_input(first, args, defaultdict(dict), registry)
            second_grouped = defaultdict(dict)
            second_result = read_input(second, args, second_grouped, registry)
            self.assertFalse(first_result["validation_cache_hit"])
            self.assertTrue(second_result["validation_cache_hit"])
            self.assertEqual(second_grouped["ABC"]["2026-11-26"][3], __import__("decimal").Decimal("11"))

    def test_changed_bytes_are_revalidated(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "ABC_OHLCV.csv"
            source.write_bytes(b"Date,Open,High,Low,Close,Volume\n2026-11-26,10,12,9,11,100\n")
            registry = ValidationRegistry(root / "shared.sqlite3")
            args = SimpleNamespace(kind="ohlcv", symbol=None)
            first = read_input(source, args, defaultdict(dict), registry)
            source.write_bytes(b"Date,Open,High,Low,Close,Volume\n2026-11-26,10,12,9,10.5,100\n")
            second = read_input(source, args, defaultdict(dict), registry)
            self.assertFalse(first["validation_cache_hit"])
            self.assertFalse(second["validation_cache_hit"])

    def test_invalid_file_is_not_cached_as_valid(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "ABC_OHLCV.csv"
            source.write_bytes(b"Date,Open,High,Low,Close,Volume\n2026-11-26,10,9,11,10,100\n")
            registry = ValidationRegistry(root / "shared.sqlite3")
            args = SimpleNamespace(kind="ohlcv", symbol=None)
            for _ in range(2):
                with self.assertRaises(ValueError):
                    read_input(source, args, defaultdict(dict), registry)


if __name__ == "__main__":
    unittest.main()
