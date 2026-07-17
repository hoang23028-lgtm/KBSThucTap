import unittest

from src.formatting import format_number, format_percent


class FormattingTests(unittest.TestCase):
    def test_removes_trailing_zeroes(self):
        self.assertEqual(format_number(75.0, 1), "75")
        self.assertEqual(format_number(75.5, 1), "75.5")
        self.assertEqual(format_number(0.120, 3), "0.12")

    def test_formats_percent_without_dot_zero(self):
        self.assertEqual(format_percent(0.96), "96%")
        self.assertEqual(format_percent(0.965), "96.5%")
        self.assertEqual(format_percent("—"), "—")


if __name__ == "__main__":
    unittest.main()
