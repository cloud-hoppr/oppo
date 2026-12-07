import re
from datetime import date, datetime
import math

class DataClass:
    _DATE_FORMATS = ("%Y.%m.%d", "%Y-%m-%d", "%Y/%m/%d")
    _MIN_TEMP = -100.0
    _MAX_TEMP = 100.0

    def __init__(self, temperature, location, date):
        self.__temperature = self._validate_temperature(temperature)
        self.__location = self._validate_location(location)
        self.__date = self._validate_date(date)

    @classmethod
    def _validate_temperature(cls, temperature) -> float:
        if isinstance(temperature, bool) or not isinstance(temperature, (int, float)):
            raise ValueError("Температура должна быть числом.")
        value = float(temperature)
        if math.isnan(value) or math.isinf(value):
            raise ValueError("Температура не может быть не числом или бесконечностью.")
        if not (cls._MIN_TEMP <= value <= cls._MAX_TEMP):
            raise ValueError(
                f"Температура {value} выходит за допустимый диапазон "
                f"[{cls._MIN_TEMP}, {cls._MAX_TEMP}]."
            )
        return value

    @staticmethod
    def _validate_location(location) -> str:
        if not isinstance(location, str) or not location.strip():
            raise ValueError("Локация должна быть непустой строкой.")
        return location.strip()

    @classmethod
    def _validate_date(cls, value) -> date:
        if isinstance(value, datetime):
            raise ValueError("Ожидается дата (date), а не datetime.")
        if isinstance(value, date):
            return value
        if isinstance(value, str):
            raw = value.strip()
            for fmt in cls._DATE_FORMATS:
                try:
                    return datetime.strptime(raw, fmt).date()
                except ValueError:
                    continue
        raise ValueError(f"Некорректная дата: {value!r}")

    def get_temperature(self) -> float:
        return self.__temperature

    def get_location(self) -> str:
        return self.__location

    def get_date(self) -> date:
        return self.__date

    def __str__(self) -> str:
        if self.__temperature > 0:
            temperature_str = f"{self.__temperature:+g}"
        else:
            temperature_str = f"{self.__temperature:g}"
        return f"{temperature_str} °C; {self.__location}; {self.__date}"

    def __repr__ (self) -> str:
        return f"DataClass(temperature={self.__temperature}, location='{self.__location}', date='{self.__date}')"

def analyzefile(filename):
    items: list[DataClass] = []

    with open(filename, encoding="utf-8") as file:
        for line in file:
            temperature_match = re.search(r'(-?\+?\d+\.\d+)', line)
            location_match = re.search(r'"([^"]+)"', line)
            date_match = re.search(r'(\d{4}[-./]\d{2}[-./]\d{2})', line)

            if temperature_match and location_match and date_match:
                temperature_float = float(temperature_match.group(1))
                location = location_match.group(1)
                date_str = date_match.group(1)

                normalized_date = re.sub(r'[-./]', '.', date_str)

                date_obj = datetime.strptime(normalized_date, '%Y.%m.%d').date()

                weather_obj = DataClass(temperature_float, location, date_obj)
                items.append(weather_obj)
            else:
                print(f'Не удалось распарсить строку: {line}')

    return items

if __name__ == '__main__':

    weather = analyzefile("temperatures.txt")

    if not weather:
        print("Не удалось загрузить данные из файла.")
        exit()

    while True:
        print("\n" + "=" * 40)
        print(" МЕНЮ УПРАВЛЕНИЯ ДАННЫМИ О ПОГОДЕ")
        print("=" * 40)
        print("1. Показать все записи")
        print("2. Фильтрация")
        print("0. Выход")
        print("-" * 40)

        choice = input("Выберите режим (0-2): ").strip()

        if choice == "1":
            print("\n--- Сортировка ---")
            weather.sort(key=lambda x: x.get_temperature())
            for item in weather:
                print(item)

        elif choice == "2":
            print("\n--- Фильтрация ---")
            user_date_str = input(
                'Введите дату для поиска в формате ГГГГ.ММ.ДД: '
            ).strip()

            try:
                search_date = datetime.strptime(user_date_str, '%Y.%m.%d').date()

                filtered_items = [
                    item for item in weather if item.get_date() == search_date
                ]

                if filtered_items:
                    print(
                        f'\nНайдено записей за {user_date_str}: {len(filtered_items)}'
                    )
                for item in filtered_items:
                    print(item)
                else:
                    print(f'\nЗапрашиваемая дата ({user_date_str}) не найдена в данных.')

            except ValueError:
                print(
                    'Ошибка: Неверный формат даты! Пожалуйста, используйте формат'
                    ' ГГГГ.ММ.ДД.'
                )

        elif choice == "0":
            print("Выход из программы.")
            break
        else:
            print("Неверный ввод. Пожалуйста, выберите 0, 1 или 2.")