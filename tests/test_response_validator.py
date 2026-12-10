"""Yanıt doğrulama testleri."""

import unittest

from src.collabpersona.response_validator import (
    InvalidNumberError,
    validate_number,
)


class ValidateNumberTests(unittest.TestCase):
    """validate_number işlevinin temel davranışlarını test eder."""

    def test_accepts_numbers_from_one_to_one_hundred(self) -> None:
        self.assertEqual(validate_number("1"), 1)
        self.assertEqual(validate_number(" 100\n"), 100)
        self.assertEqual(validate_number("42"), 42)

    def test_rejects_text_and_out_of_range_values(self) -> None:
        invalid_responses = ("0", "101", "42.0", "Cevap: 42", "")
        for response in invalid_responses:
            with self.subTest(response=response):
                with self.assertRaises(InvalidNumberError):
                    validate_number(response)


if __name__ == "__main__":
    unittest.main()

