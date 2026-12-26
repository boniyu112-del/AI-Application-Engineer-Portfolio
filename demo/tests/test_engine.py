import sqlite3
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from engine import execute_batch


class EngineTests(unittest.TestCase):

    def setUp(self):
        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.db = Path(self.temp.name) / "test.db"

    def run_batch(self, site="SITE-A", batch="BATCH-001"):
        return execute_batch(
            self.db, site, batch, "inventory"
        )

    def test_first_execution(self):
        self.assertEqual(
            self.run_batch()["status"], "COMPLETED"
        )

    def test_duplicate_records_removed(self):
        self.assertEqual(
            len(self.run_batch()["records"]), 2
        )

    def test_duplicate_batch_skipped(self):
        self.run_batch()
        self.assertEqual(
            self.run_batch()["status"], "SKIPPED"
        )

    def test_site_isolation(self):
        self.run_batch("SITE-A")
        self.assertEqual(
            self.run_batch("SITE-B")["status"],
            "COMPLETED",
        )

    def test_invalid_workflow(self):
        with self.assertRaises(ValueError):
            execute_batch(
                self.db, "SITE-A", "BATCH-001", "invalid"
            )

    def test_failure_rollback(self):
        with patch(
            "workflows.inventory.run",
            side_effect=RuntimeError("Synthetic failure"),
        ):
            with self.assertRaises(RuntimeError):
                self.run_batch()

        with sqlite3.connect(self.db) as connection:
            count = connection.execute(
                "SELECT COUNT(*) FROM batches"
            ).fetchone()[0]

        self.assertEqual(count, 0)

        self.assertEqual(
            self.run_batch()["status"], "COMPLETED"
        )


if __name__ == "__main__":
    unittest.main()
