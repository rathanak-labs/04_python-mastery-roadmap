import unittest


def normalize_username(value: str) -> str:
    return value.strip().casefold()


class NormalizeUsernameTests(unittest.TestCase):
    def test_trims_and_casefolds(self):
        self.assertEqual(normalize_username("  ADA "), "ada")

    def test_empty_input(self):
        self.assertEqual(normalize_username("  "), "")


if __name__ == "__main__":
    unittest.main()
