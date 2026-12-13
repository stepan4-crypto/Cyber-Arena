"""Tests for the SQLAlchemy repository."""

import tempfile
import unittest
from contextlib import chdir
from pathlib import Path

from src.repository_sql import SQLRepository


class SQLRepositoryTests(unittest.TestCase):
    def test_sqlite_creates_missing_database_directory(self):
        with tempfile.TemporaryDirectory() as temp_dir, chdir(temp_dir):
            repository = SQLRepository("sqlite:///data/cyber_arena.db")
            try:
                self.assertTrue(Path("data/cyber_arena.db").is_file())
                self.assertEqual(repository.get_all(), [])
            finally:
                repository._engine.dispose()


if __name__ == "__main__":
    unittest.main()