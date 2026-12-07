import unittest
import tempfile
from pathlib import Path
from datetime import date

from main import DataClass, analyzefile

class TestDataClass(unittest.TestCase):
    def setUp(self):
        self.weather = DataClass(
            23.5,
            "Москва, Центральный округ",
            date(2026, 1, 5)
        )

    def test_get_temperature(self):
        self.assertEqual(self.weather.get_temperature(), 23.5)

    def test_get_location(self):
        self.assertEqual(self.weather.get_location(), "Москва, Центральный округ")

    def test_get_date(self):
        self.assertEqual(self.weather.get_date(), date(2026, 1, 5))

    def test_str(self):
        self.assertEqual(str(self.weather), "+23.5 °C; Москва, Центральный округ; 2026-01-05")

    def test_repr(self):self.assertEqual(repr(self.weather), "DataClass(temperature=23.5, location='Москва, Центральный округ', date='2026-01-05')")

    def test_valid_date_from_string(self):
        obj = DataClass(-5.0, "Казань", "2026/02/14")
        self.assertEqual(obj.get_date(), date(2026, 2, 14))

    def test_invalid_temperature_raises(self):
        with self.assertRaises(ValueError):
            DataClass("23.5", "Москва", date(2026, 1, 5))

        with self.assertRaises(ValueError):
            DataClass(True, "Москва", date(2026, 1, 5))

        with self.assertRaises(ValueError):
            DataClass(250.0, "Москва", date(2026, 1, 5))

    def test_invalid_location_raises(self):
        with self.assertRaises(ValueError):
            DataClass(10.0, "", date(2026, 1, 5))

        with self.assertRaises(ValueError):
            DataClass(10.0, "   ", date(2026, 1, 5))

        with self.assertRaises(ValueError):
            DataClass(10.0, 123, date(2026, 1, 5))

    def test_invalid_date_raises(self):
        with self.assertRaises(ValueError):
            DataClass(10.0, "Москва", "2026.13.45")

        with self.assertRaises(ValueError):
            DataClass(10.0, "Москва", "05-01-2026")


class TestAnalyzeFile(unittest.TestCase):

    def test_read_valid_file(self):
        test_data = (
            '"Москва, Центральный округ" +23.5 2026.01.05\n'
            '-12.4 "Екатеринбург, Улица Ленина, 10" 2026.06.30\n'
            '"Сочи, Пляжный датчик №3" 0.0 2025/12/15\n'
            '"Санкт-Петербург, Невский пр." -25.0 2024-11-20\n'
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "test_temperatures.txt"
            file_path.write_text(test_data, encoding="utf-8")

            result = analyzefile(str(file_path))

        self.assertEqual(len(result), 4)

        self.assertEqual(result[0].get_temperature(), 23.5)
        self.assertEqual(result[1].get_temperature(), -12.4)
        self.assertEqual(result[2].get_temperature(), 0)
        self.assertEqual(result[3].get_temperature(), -25)

        self.assertEqual(result[0].get_location(), "Москва, Центральный округ")
        self.assertEqual(result[1].get_location(), "Екатеринбург, Улица Ленина, 10")
        self.assertEqual(result[2].get_location(), "Сочи, Пляжный датчик №3")
        self.assertEqual(result[3].get_location(), "Санкт-Петербург, Невский пр.")

        self.assertEqual(result[0].get_date(), date(2026, 1, 5))
        self.assertEqual(result[1].get_date(), date(2026, 6, 30))
        self.assertEqual(result[2].get_date(), date(2025, 12, 15))
        self.assertEqual(result[3].get_date(), date(2024, 11, 20))

    def test_read_empty_file(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            file_path = Path(temp_dir) / "empty.txt"
            file_path.write_text("", encoding="utf-8")

            result = analyzefile(str(file_path))

        self.assertEqual(result, [])

if __name__ == "__main__":
    unittest.main()

# python -m unittest -v test_main.py