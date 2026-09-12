import csv
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class TrackerCliTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.csv = Path(self.temp.name) / "developments.csv"
        with (ROOT / "developments.csv").open(encoding="utf-8", newline="") as stream:
            reader = csv.DictReader(stream)
            self.fields = reader.fieldnames
            self.rows = list(reader)
        self.write()

    def write(self):
        with self.csv.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.DictWriter(stream, self.fields)
            writer.writeheader()
            writer.writerows(self.rows)

    def run_cli(self, *args):
        return subprocess.run([sys.executable, str(ROOT / "tracker.py"), *map(str, args)], capture_output=True, text=True, encoding="utf-8")

    def render(self, day="2026-09-12", *extra):
        return self.run_cli("render", self.csv, "--as-of", day, *extra)

    def test_sample_validates_and_renders_all_developments(self):
        self.assertEqual(self.run_cli("validate", self.csv).returncode, 0)
        result = self.render()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Records: 5", result.stdout)
        self.assertIn("order: interim", result.stdout)
        for row in self.rows:
            self.assertEqual(result.stdout.count(row["development"]), 1)
            self.assertIn(row["source_url"], result.stdout)

    def test_missing_prerequisites_remain_independently_visible(self):
        self.rows = [self.rows[0]]
        self.write()
        self.assertIn("Assign owner; Schedule review", self.render().stdout)
        self.rows[0]["owner"] = "Example reviewer"
        self.write()
        self.assertNotIn("Assign owner", self.render().stdout)
        self.assertIn("Schedule review", self.render().stdout)
        self.rows[0]["next_review_date"] = "2026-09-15"
        self.write()
        self.assertIn("Scheduled", self.render().stdout)

    def test_due_on_boundary_and_source_refresh_after_threshold(self):
        self.rows = [self.rows[0]]
        self.rows[0].update(owner="Example reviewer", next_review_date="2026-09-13", workflow_status="monitoring")
        self.write()
        self.assertNotIn("Review due", self.render("2026-09-12").stdout)
        self.assertIn("Review due", self.render("2026-09-13").stdout)
        self.assertNotIn("Refresh source", self.render("2026-09-13", "--stale-after-days", "1").stdout)
        self.assertIn("Refresh source", self.render("2026-09-14", "--stale-after-days", "1").stdout)

    def test_archived_record_does_not_raise_attention_flags(self):
        self.rows = [self.rows[0]]
        self.rows[0]["workflow_status"] = "archived"
        self.write()
        result = self.render("2027-01-01")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Archived", result.stdout)
        self.assertNotIn("Assign owner", result.stdout)
        self.assertNotIn("Refresh source", result.stdout)

    def test_asof_required_and_cannot_precede_review(self):
        self.assertEqual(self.run_cli("render", self.csv).returncode, 2)
        self.assertEqual(self.render("2026-09-11").returncode, 2)
        self.assertEqual(self.render("2026-02-30").returncode, 2)
        self.assertEqual(self.render("2026-09-12", "--stale-after-days", "-1").returncode, 2)

    def test_active_status_needs_owner_and_unknown_status_rejected(self):
        for status in ("in_review", "action_required", "implemented", "monitoring", "made_up"):
            with self.subTest(status=status):
                self.rows[0]["workflow_status"] = status
                self.write()
                self.assertEqual(self.run_cli("validate", self.csv).returncode, 2)

    def test_duplicates_bad_dates_and_empty_source_rejected(self):
        self.rows.append(self.rows[0].copy())
        self.write()
        self.assertEqual(self.run_cli("validate", self.csv).returncode, 2)
        self.rows.pop()
        for field, value in (("event_date", "2024-02-30"), ("reviewed_on", "2024-01-01"), ("next_review_date", "2026-09-11"), ("source_url", "")):
            with self.subTest(field=field):
                original = self.rows[0][field]
                self.rows[0][field] = value
                self.write()
                self.assertEqual(self.run_cli("validate", self.csv).returncode, 2)
                self.rows[0][field] = original

    def test_malformed_record_rejected(self):
        with self.csv.open("a", encoding="utf-8") as stream:
            stream.write("missing,fields\n")
        self.assertEqual(self.run_cli("validate", self.csv).returncode, 2)

    def test_render_escapes_cell_text_and_preserves_commas(self):
        self.rows[0]["review_question"] = "Review A, B | C\n<tag>"
        self.write()
        result = self.render()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Review A, B &#124; C<br>&lt;tag&gt;", result.stdout)
        self.assertNotIn("<tag>", result.stdout)

    def test_input_cannot_be_overwritten(self):
        original = self.csv.read_bytes()
        result = self.render("2026-09-12", "--output", self.csv, "--force")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(original, self.csv.read_bytes())


if __name__ == "__main__":
    unittest.main()
