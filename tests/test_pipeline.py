import sys, tempfile, unittest, sqlite3
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"src"))
from generate_data import generate
from pipeline import execute, timestamp

class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);self.source=self.root/"input.csv";self.db=self.root/"out.db"
        generate(self.source,30)
    def run_pipeline(self):
        return execute(self.source,self.db,None)
    def test_reconciliation(self):
        r=self.run_pipeline()
        self.assertEqual((r["raw_rows"],r["accepted_rows"],r["rejected_rows"],r["staged_rows"]),(34,31,3,30))
        self.assertTrue(r["reconciliation_passed"])
    def test_idempotency(self):
        self.assertFalse(self.run_pipeline()["already_processed"])
        self.assertTrue(self.run_pipeline()["already_processed"])
    def test_newest_version(self):
        self.run_pipeline()
        with sqlite3.connect(self.db) as c:
            self.assertEqual(c.execute("SELECT cents FROM staging WHERE id='TXN-000005'").fetchone()[0],2740)
    def test_deterministic(self):
        other=self.root/"other.csv";generate(other,30)
        self.assertEqual(self.source.read_bytes(),other.read_bytes())
    def test_timezone(self):
        self.assertEqual(timestamp("2026-11-01T04:30:00+04:30"),timestamp("2026-11-01T00:00:00+00:00"))
    def test_naive_timestamp(self):
        with self.assertRaises(ValueError): timestamp("2026-11-01T00:00:00")
