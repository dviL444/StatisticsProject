import unittest
from visualization_module import text_histogram


class TestVisualizationModule(unittest.TestCase):
    def test_histogram_size_and_counts(self):
        values = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        lines = text_histogram(values, bins=5)
        self.assertEqual(len(lines), 5)
        total = sum(int(line.split("(")[-1].rstrip(")")) for line in lines)
        self.assertEqual(total, len(values))

    def test_equal_values(self):
        lines = text_histogram([5, 5, 5], bins=3)
        self.assertEqual(len(lines), 3)

    def test_empty_values(self):
        with self.assertRaises(ValueError):
            text_histogram([])

    def test_invalid_bins(self):
        with self.assertRaises(ValueError):
            text_histogram([1, 2, 3], bins=0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
