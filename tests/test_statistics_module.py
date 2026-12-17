import unittest
from statistics_module import calculate_statistics


class TestStatisticsModule(unittest.TestCase):
    def test_known_values(self):
        res = calculate_statistics([1, 2, 3, 4])
        self.assertAlmostEqual(res["mean"], 2.5)
        self.assertAlmostEqual(res["variance"], 1.6666666666666667)
        self.assertAlmostEqual(res["median"], 2.5)

    def test_median_odd_count(self):
        res = calculate_statistics([5, 1, 3])
        self.assertAlmostEqual(res["mean"], 3.0)
        self.assertAlmostEqual(res["median"], 3.0)

    def test_empty_list(self):
        with self.assertRaises(ValueError):
            calculate_statistics([])

    def test_single_value(self):
        with self.assertRaises(ValueError):
            calculate_statistics([7.0])


if __name__ == "__main__":
    unittest.main(verbosity=2)
