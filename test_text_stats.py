import csv
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from text_stats import analyze_text

SCRIPT = Path(__file__).with_name("text_stats.py")


class AnalyzeTextTests(unittest.TestCase):
    def test_counts_words_characters_lines_and_paragraphs(self):
        stats = analyze_text("Hello world\n\nsecond line")
        self.assertEqual(stats.words, 4)
        self.assertEqual(stats.characters, 24)
        self.assertEqual(stats.characters_without_whitespace, 20)
        self.assertEqual(stats.lines, 3)
        self.assertEqual(stats.paragraphs, 2)
        self.assertEqual(stats.reading_minutes, 1)

    def test_paragraphs_ignore_extra_blank_lines(self):
        stats = analyze_text("first\n \n\nsecond")
        self.assertEqual(stats.paragraphs, 2)

    def test_empty_text_has_zero_counts(self):
        stats = analyze_text("")
        self.assertEqual(stats.words, 0)
        self.assertEqual(stats.characters, 0)
        self.assertEqual(stats.lines, 0)
        self.assertEqual(stats.paragraphs, 0)
        self.assertEqual(stats.reading_minutes, 0)

    def test_reading_speed_must_be_positive(self):
        with self.assertRaises(ValueError):
            analyze_text("some text", words_per_minute=0)


class CsvCliTests(unittest.TestCase):
    def run_cli(self, *arguments):
        return subprocess.run(
            [sys.executable, str(SCRIPT), *arguments],
            input="one two",
            capture_output=True,
            text=True,
        )

    def test_csv_output_includes_header_by_default(self):
        result = self.run_cli("--format", "csv")
        rows = list(csv.reader(io.StringIO(result.stdout)))
        self.assertEqual(result.returncode, 0)
        self.assertEqual(rows[0][0], "words")
        self.assertEqual(rows[1][0], "2")

    def test_csv_no_header_outputs_only_values(self):
        result = self.run_cli("--format", "csv", "--csv-no-header")
        rows = list(csv.reader(io.StringIO(result.stdout)))
        self.assertEqual(result.returncode, 0)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][0], "2")

    def test_csv_no_header_requires_csv_format(self):
        result = self.run_cli("--csv-no-header")
        self.assertEqual(result.returncode, 2)
        self.assertIn("requires --format csv", result.stderr)

    def test_csv_no_header_rejects_json_format(self):
        result = self.run_cli("--format", "json", "--csv-no-header")
        self.assertEqual(result.returncode, 2)
        self.assertIn("requires --format csv", result.stderr)

    def test_json_output_contains_statistics(self):
        result = self.run_cli("--format", "json")
        report = json.loads(result.stdout)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(report["words"], 2)
        self.assertEqual(report["characters"], 7)

    def test_reading_time_rounds_partial_minutes_up(self):
        result = self.run_cli("--format", "json", "--words-per-minute", "2")
        report = json.loads(result.stdout)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(report["reading_minutes"], 1)

    def test_version_flag_reports_cli_version(self):
        result = self.run_cli("--version")
        self.assertEqual(result.returncode, 0)
        self.assertIn("0.1.0", result.stdout)

    def test_non_utf8_input_uses_selected_encoding(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "article.txt"
            source.write_bytes("café".encode("cp1252"))
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "--encoding", "cp1252", str(source)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0)
            self.assertIn("Words: 1", result.stdout)
            self.assertIn("Characters: 4", result.stdout)

    def test_unknown_encoding_returns_clear_error(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "article.txt"
            source.write_text("hello", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "--encoding", "no-such-encoding", str(source)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("no-such-encoding", result.stderr)

    def test_missing_input_file_returns_clear_error(self):
        with tempfile.TemporaryDirectory() as directory:
            missing = Path(directory) / "does-not-exist.txt"
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(missing)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("does-not-exist.txt", result.stderr)

    def test_output_cannot_replace_input_file(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "source.txt"
            source.write_text("keep this text", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(source), "--output", str(source)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("must not overwrite the input file", result.stderr)
            self.assertEqual(source.read_text(encoding="utf-8"), "keep this text")

    def test_output_creates_missing_parent_directories(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "nested" / "reports" / "summary.txt"
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "--output", str(output)],
                input="one two",
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0)
            self.assertTrue(output.is_file())
            self.assertIn("Words: 2", output.read_text(encoding="utf-8"))

    def test_json_report_can_be_written_to_output_file(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "report.json"
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "--format", "json", "--output", str(output)],
                input="one two",
                capture_output=True,
                text=True,
            )
            report = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(result.returncode, 0)
            self.assertEqual(report["words"], 2)
            self.assertEqual(result.stdout, "")


    def test_help_lists_main_options(self):
        result = self.run_cli("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("--format", result.stdout)
        self.assertIn("--output", result.stdout)

    def test_empty_stdin_reports_zero_counts(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT)],
            input="",
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("Words: 0", result.stdout)
        self.assertIn("Characters: 0", result.stdout)

    def test_empty_stdin_json_reports_zero_words(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--format", "json"],
            input="",
            capture_output=True,
            text=True,
        )
        report = json.loads(result.stdout)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(report["words"], 0)
        self.assertEqual(report["characters"], 0)

    def test_json_output_includes_paragraph_statistics(self):
        result = self.run_cli("--format", "json")
        report = json.loads(result.stdout)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(report["lines"], 1)
        self.assertEqual(report["paragraphs"], 1)

    def test_reading_time_uses_custom_speed(self):
        result = self.run_cli("--format", "json", "--words-per-minute", "1")
        report = json.loads(result.stdout)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(report["reading_minutes"], 2)

    def test_csv_header_and_data_have_matching_columns(self):
        result = self.run_cli("--format", "csv")
        rows = list(csv.reader(io.StringIO(result.stdout)))
        self.assertEqual(result.returncode, 0)
        self.assertEqual(len(rows), 2)
        self.assertEqual(len(rows[0]), len(rows[1]))

    def test_utf8_file_input_works_by_default(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "article.txt"
            source.write_text("café", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(source)],
                capture_output=True,
                text=True,
            )
        self.assertEqual(result.returncode, 0)
        self.assertIn("Characters: 4", result.stdout)

    def test_json_includes_whitespace_free_character_count(self):
        result = self.run_cli("--format", "json")
        report = json.loads(result.stdout)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(report["characters_without_whitespace"], 5)

    def test_csv_without_header_keeps_all_statistics(self):
        result = self.run_cli("--format", "csv", "--csv-no-header")
        rows = list(csv.reader(io.StringIO(result.stdout)))
        self.assertEqual(result.returncode, 0)
        self.assertEqual(len(rows), 1)
        self.assertEqual(len(rows[0]), 6)

    def test_invalid_format_is_rejected(self):
        result = self.run_cli("--format", "xml")
        self.assertEqual(result.returncode, 2)
        self.assertIn("invalid choice", result.stderr)

    def test_fast_reading_speed_still_rounds_up(self):
        result = self.run_cli("--format", "json", "--words-per-minute", "4")
        report = json.loads(result.stdout)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(report["reading_minutes"], 1)

    def test_file_input_can_write_text_report_to_file(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "article.txt"
            output = Path(directory) / "summary.txt"
            source.write_text("one two", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(source), "--output", str(output)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0)
            self.assertEqual(result.stdout, "")
            self.assertIn("Words: 2", output.read_text(encoding="utf-8"))

    def test_csv_reading_minutes_match_json_value(self):
        result = self.run_cli("--format", "csv")
        rows = list(csv.reader(io.StringIO(result.stdout)))
        self.assertEqual(result.returncode, 0)
        reading_minutes = rows[0].index("reading_minutes")
        self.assertEqual(rows[1][reading_minutes], "1")

    def test_empty_stdin_csv_outputs_zero_statistics(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--format", "csv"],
            input="",
            capture_output=True,
            text=True,
        )
        rows = list(csv.reader(io.StringIO(result.stdout)))
        self.assertEqual(result.returncode, 0)
        self.assertEqual(rows[1][0], "0")
        self.assertTrue(all(value == "0" for value in rows[1]))

    def test_zero_reading_speed_is_rejected_by_cli(self):
        result = self.run_cli("--words-per-minute", "0")
        self.assertEqual(result.returncode, 2)
        self.assertIn("words-per-minute", result.stderr)

    def test_help_includes_reading_speed_option(self):
        result = self.run_cli("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("--words-per-minute", result.stdout)

    def test_json_file_input_reports_file_statistics(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "article.txt"
            source.write_text("one two three", encoding="utf-8")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), "--format", "json", str(source)],
                capture_output=True,
                text=True,
            )
        report = json.loads(result.stdout)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(report["words"], 3)

    def test_default_text_report_includes_paragraph_count(self):
        result = self.run_cli()
        self.assertEqual(result.returncode, 0)
        self.assertIn("Paragraphs: 1", result.stdout)

    def test_text_report_counts_multiple_paragraphs(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT)],
            input="first paragraph\n\nsecond paragraph",
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("Paragraphs: 2", result.stdout)

    def test_empty_text_report_has_zero_paragraphs(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT)],
            input="",
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("Paragraphs: 0", result.stdout)

    def test_csv_includes_whitespace_free_character_count(self):
        result = self.run_cli("--format", "csv")
        rows = list(csv.reader(io.StringIO(result.stdout)))
        self.assertEqual(result.returncode, 0)
        count_column = rows[0].index("characters_without_whitespace")
        self.assertEqual(rows[1][count_column], "5")















































    def test_json_reports_multiple_paragraphs(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--format", "json"],
            input="first paragraph\n\nsecond paragraph",
            capture_output=True,
            text=True,
        )
        report = json.loads(result.stdout)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(report["paragraphs"], 2)

    def test_csv_reports_multiple_paragraphs(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--format", "csv"],
            input="first\n\nsecond",
            capture_output=True,
            text=True,
        )
        rows = list(csv.reader(io.StringIO(result.stdout)))
        self.assertEqual(result.returncode, 0)
        paragraph_column = rows[0].index("paragraphs")
        self.assertEqual(rows[1][paragraph_column], "2")

    def test_negative_reading_speed_is_rejected_by_cli(self):
        result = self.run_cli("--words-per-minute", "-1")
        self.assertEqual(result.returncode, 2)
        self.assertIn("words-per-minute", result.stderr)

    def test_json_custom_speed_counts_all_words(self):
        result = subprocess.run(
            [sys.executable, str(SCRIPT), "--format", "json", "--words-per-minute", "2"],
            input="one two three four",
            capture_output=True,
            text=True,
        )
        report = json.loads(result.stdout)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(report["reading_minutes"], 2)

    def test_json_empty_input_has_zero_paragraphs(self):
        result = subprocess.run([sys.executable, str(SCRIPT), "--format", "json"], input="", capture_output=True, text=True)
        report = json.loads(result.stdout)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(report["paragraphs"], 0)

    def test_csv_empty_input_has_one_zero_data_row(self):
        result = subprocess.run([sys.executable, str(SCRIPT), "--format", "csv"], input="", capture_output=True, text=True)
        rows = list(csv.reader(io.StringIO(result.stdout)))
        self.assertEqual(result.returncode, 0)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1][0], "0")

    def test_help_documents_encoding_option(self):
        result = self.run_cli("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("--encoding", result.stdout)

    def test_json_includes_all_statistic_fields(self):
        result = self.run_cli("--format", "json")
        report = json.loads(result.stdout)
        expected = {"words", "characters", "characters_without_whitespace", "lines", "paragraphs", "reading_minutes"}
        self.assertEqual(result.returncode, 0)
        self.assertEqual(set(report), expected)

    def test_text_report_includes_reading_minutes(self):
        result = self.run_cli()
        self.assertEqual(result.returncode, 0)
        self.assertIn("Reading time:", result.stdout)

    def test_csv_header_names_all_statistics(self):
        result = self.run_cli("--format", "csv")
        rows = list(csv.reader(io.StringIO(result.stdout)))
        expected = ["words", "characters", "characters_without_whitespace", "lines", "paragraphs", "reading_minutes"]
        self.assertEqual(result.returncode, 0)
        self.assertEqual(rows[0], expected)

    def test_csv_header_names_all_statistics(self):
        result = self.run_cli("--format", "csv")
        rows = list(csv.reader(io.StringIO(result.stdout)))
        expected = ["words", "characters", "characters_without_whitespace", "lines", "paragraphs", "reading_minutes"]
        self.assertEqual(result.returncode, 0)
        self.assertEqual(rows[0], expected)





















if __name__ == "__main__":
    unittest.main()
