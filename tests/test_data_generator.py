import unittest
from data_generator import generate_data


class TestDataGenerator(unittest.TestCase):
    def test_normal_count(self):
        data = generate_data(count=10, seed=1, low=0, high=10)
        self.assertEqual(len(data), 10)
        self.assertTrue(all(0 <= x <= 10 for x in data))

    def test_seed_reproducibility(self):
        a = generate_data(count=15, seed=42)
        b = generate_data(count=15, seed=42)
        self.assertEqual(a, b)

    def test_count_one_boundary(self):
        data = generate_data(count=1, seed=3)
        self.assertEqual(len(data), 1)

    def test_invalid_count(self):
        with self.assertRaises(ValueError):
            generate_data(count=0)

    def test_invalid_range(self):
        with self.assertRaises(ValueError):
            generate_data(count=5, low=10, high=1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
