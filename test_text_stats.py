import unittest

from text_stats import analyze_text


class AnalyzeTextTests(unittest.TestCase):
    def test_counts_words_characters_lines_and_paragraphs(self):
        stats = analyze_text("Hello world\n\nsecond line")

        self.assertEqual(stats.words, 4)
        self.assertEqual(stats.characters, 24)
        self.assertEqual(stats.characters_without_whitespace, 20)
        self.assertEqual(stats.lines, 3)
        self.assertEqual(stats.paragraphs, 2)
        self.assertEqual(stats.reading_minutes, 1)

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


if __name__ == "__main__":
    unittest.main()
