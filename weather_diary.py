import json
import os
from datetime import datetime
from abc import ABC, abstractmethod
import matplotlib.pyplot as plt
from typing import List, Optional


class WeatherType(ABC):
    """Абстрактный базовый класс для типов погоды"""

    @abstractmethod
    def get_description(self) -> str:
        pass

    @abstractmethod
    def get_icon(self) -> str:
        pass


class SunnyWeather(WeatherType):
    def get_description(self) -> str:
        return "Солнечно"

    def get_icon(self) -> str:
        return "☀️"


class RainyWeather(WeatherType):
    def get_description(self) -> str:
        return "Дождливо"

    def get_icon(self) -> str:
        return "🌧️"


class CloudyWeather(WeatherType):
    def get_description(self) -> str:
        return "Облачно"

    def get_icon(self) -> str:
        return "☁️"


class SnowyWeather(WeatherType):
    def get_description(self) -> str:
        return "Снежно"

    def get_icon(self) -> str:
        return "❄️"


class WeatherEntry:
    """Класс для хранения информации о погоде за один день"""

    def __init__(self, date: datetime, temperature: float, weather_type: WeatherType, precipitation: float):
        self._date = date
        self._temperature = temperature
        self._weather_type = weather_type
        self._precipitation = precipitation

    # Геттеры и сеттеры (инкапсуляция)
    @property
    def date(self) -> datetime:
        return self._date

    @date.setter
    def date(self, value: datetime):
        self._date = value

    @property
    def temperature(self) -> float:
        return self._temperature

    @temperature.setter
    def temperature(self, value: float):
        if value < -100 or value > 60:
            raise ValueError("Температура должна быть в диапазоне от -100 до +60 градусов")
        self._temperature = value

    @property
    def weather_type(self) -> WeatherType:
        return self._weather_type

    @weather_type.setter
    def weather_type(self, value: WeatherType):
        self._weather_type = value

    @property
    def precipitation(self) -> float:
        return self._precipitation

    @precipitation.setter
    def precipitation(self, value: float):
        if value < 0:
            raise ValueError("Количество осадков не может быть отрицательным")
        self._precipitation = value

    def to_dict(self) -> dict:
        """Преобразование в словарь для JSON"""
        weather_type_map = {
            "SunnyWeather": "Солнечно",
            "RainyWeather": "Дождливо",
            "CloudyWeather": "Облачно",
            "SnowyWeather": "Снежно"
        }
        weather_type_name = self._weather_type.__class__.__name__

        return {
            "date": self._date.strftime("%Y-%m-%d"),
            "temperature": self._temperature,
            "weather_type": weather_type_map.get(weather_type_name, "Солнечно"),
            "precipitation": self._precipitation
        }

    @classmethod
    def from_dict(cls, data: dict):
        """Создание объекта из словаря"""
        date = datetime.strptime(data["date"], "%Y-%m-%d")
        temperature = data["temperature"]
        precipitation = data["precipitation"]

        weather_type_map = {
            "Солнечно": SunnyWeather(),
            "Дождливо": RainyWeather(),
            "Облачно": CloudyWeather(),
            "Снежно": SnowyWeather()
        }
        weather_type = weather_type_map.get(data["weather_type"], SunnyWeather())

        return cls(date, temperature, weather_type, precipitation)

    def __str__(self) -> str:
        return (f"{self._date.strftime('%Y-%m-%d')} | "
                f"🌡️ {self._temperature}°C | "
                f"{self._weather_type.get_icon()} {self._weather_type.get_description()} | "
                f"💧 {self._precipitation} мм")


class WeatherDiary:
    """Основной класс для управления дневником погоды"""

    def __init__(self, filename: str = "weather_data.json"):
        self._entries: List[WeatherEntry] = []
        self._filename = filename
        self._load_data()

    def _load_data(self):
        """Загрузка данных из JSON файла"""
        if os.path.exists(self._filename):
            try:
                with open(self._filename, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self._entries = [WeatherEntry.from_dict(entry) for entry in data]
                print(f"Загружено {len(self._entries)} записей")
            except Exception as e:
                print(f"Ошибка загрузки данных: {e}")
                self._entries = []

    def _save_data(self):
        """Сохранение данных в JSON файл"""
        try:
            with open(self._filename, 'w', encoding='utf-8') as f:
                data = [entry.to_dict() for entry in self._entries]
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Ошибка сохранения данных: {e}")

    def add_entry(self, date: datetime, temperature: float, weather_type_str: str, precipitation: float):
        """Добавление новой записи"""
        # Проверка на существующую дату
        if any(entry.date.strftime("%Y-%m-%d") == date.strftime("%Y-%m-%d") for entry in self._entries):
            raise ValueError("Запись на эту дату уже существует")

        # Создание объекта погоды
        weather_type_map = {
            "солнечно": SunnyWeather(),
            "дождливо": RainyWeather(),
            "облачно": CloudyWeather(),
            "снежно": SnowyWeather()
        }

        weather_type = weather_type_map.get(weather_type_str.lower())
        if not weather_type:
            raise ValueError("Неверный тип погоды. Доступные варианты: солнечно, дождливо, облачно, снежно")

        entry = WeatherEntry(date, temperature, weather_type, precipitation)
        self._entries.append(entry)
        self._entries.sort(key=lambda x: x.date)
        self._save_data()
        print("✅ Запись успешно добавлена!")

    def view_entries(self, filter_date: Optional[str] = None, filter_temp_min: Optional[float] = None,
                     filter_temp_max: Optional[float] = None) -> List[WeatherEntry]:
        """Просмотр записей с фильтрацией"""
        filtered = self._entries.copy()

        # Фильтрация по дате
        if filter_date:
            try:
                filter_date_obj = datetime.strptime(filter_date, "%Y-%m-%d")
                filtered = [e for e in filtered if e.date.strftime("%Y-%m-%d") == filter_date]
            except ValueError:
                print("❌ Неверный формат даты. Используйте ГГГГ-ММ-ДД")
                return []

        # Фильтрация по температуре
        if filter_temp_min is not None:
            filtered = [e for e in filtered if e.temperature >= filter_temp_min]
        if filter_temp_max is not None:
            filtered = [e for e in filtered if e.temperature <= filter_temp_max]

        return filtered

    def delete_entry(self, date_str: str) -> bool:
        """Удаление записи по дате"""
        try:
            date_obj = datetime.strptime(date_str, "%Y-%m-%d")
            initial_count = len(self._entries)
            self._entries = [e for e in self._entries if e.date.strftime("%Y-%m-%d") != date_str]

            if len(self._entries) < initial_count:
                self._save_data()
                print(f"✅ Запись на {date_str} удалена")
                return True
            else:
                print(f"❌ Запись на {date_str} не найдена")
                return False
        except ValueError:
            print("❌ Неверный формат даты. Используйте ГГГГ-ММ-ДД")
            return False

    def plot_temperature_graph(self):
        """Построение графика температуры"""
        if not self._entries:
            print("❌ Нет данных для построения графика")
            return

        dates = [entry.date for entry in self._entries]
        temperatures = [entry.temperature for entry in self._entries]

        plt.figure(figsize=(12, 6))
        plt.plot(dates, temperatures, marker='o', linestyle='-', linewidth=2, markersize=6, color='red')
        plt.title('График температуры по дням', fontsize=16, fontweight='bold')
        plt.xlabel('Дата', fontsize=12)
        plt.ylabel('Температура (°C)', fontsize=12)
        plt.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()

        # Добавление значений на график
        for i, (date, temp) in enumerate(zip(dates, temperatures)):
            plt.annotate(f'{temp}°C', (date, temp), textcoords="offset points",
                         xytext=(0, 10), ha='center', fontsize=9)

        plt.show()

    def display_statistics(self):
        """Отображение статистики"""
        if not self._entries:
            print("❌ Нет данных для статистики")
            return

        temps = [e.temperature for e in self._entries]
        precipitations = [e.precipitation for e in self._entries]

        print("\n" + "=" * 50)
        print("📊 СТАТИСТИКА ПОГОДЫ")
        print("=" * 50)
        print(f"📅 Всего записей: {len(self._entries)}")
        print(f"🌡️ Средняя температура: {sum(temps) / len(temps):.1f}°C")
        print(f"🔥 Максимальная температура: {max(temps)}°C")
        print(f"❄️ Минимальная температура: {min(temps)}°C")
        print(f"💧 Среднее количество осадков: {sum(precipitations) / len(precipitations):.1f} мм")
        print(f"💧 Максимум осадков: {max(precipitations)} мм")
        print("=" * 50)


def validate_date(date_str: str) -> Optional[datetime]:
    """Валидация даты"""
    try:
        return datetime.strptime(date_str, "%Y-%m-%d")
    except ValueError:
        return None


def validate_temperature(temp_str: str) -> Optional[float]:
    """Валидация температуры"""
    try:
        temp = float(temp_str)
        if -100 <= temp <= 60:
            return temp
        else:
            print("❌ Температура должна быть в диапазоне от -100 до +60 градусов")
            return None
    except ValueError:
        print("❌ Неверный формат температуры. Введите число")
        return None


def validate_precipitation(prec_str: str) -> Optional[float]:
    """Валидация осадков"""
    try:
        prec = float(prec_str)
        if prec >= 0:
            return prec
        else:
            print("❌ Количество осадков не может быть отрицательным")
            return None
    except ValueError:
        print("❌ Неверный формат. Введите число")
        return None


def print_menu():
    """Вывод меню"""
    print("\n" + "=" * 50)
    print("📔 WEATHER DIARY - Дневник погоды")
    print("=" * 50)
    print("1. ➕ Добавить запись")
    print("2. 📋 Просмотреть все записи")
    print("3. 🔍 Фильтрация записей")
    print("4. 🗑️ Удалить запись")
    print("5. 📈 Построить график температуры")
    print("6. 📊 Показать статистику")
    print("7. 💾 Сохранить данные")
    print("8. 🚪 Выход")
    print("=" * 50)


def main():
    """Главная функция"""
    diary = WeatherDiary()

    while True:
        print_menu()
        choice = input("\nВыберите действие (1-8): ").strip()

        if choice == '1':
            # Добавление записи
            print("\n--- Добавление новой записи ---")

            # Ввод даты
            while True:
                date_str = input("Введите дату (ГГГГ-ММ-ДД): ")
                date = validate_date(date_str)
                if date:
                    break

            # Ввод температуры
            while True:
                temp_str = input("Введите температуру (°C): ")
                temp = validate_temperature(temp_str)
                if temp is not None:
                    break

            # Ввод типа погоды
            while True:
                weather_type = input("Введите тип погоды (солнечно/дождливо/облачно/снежно): ")
                if weather_type.lower() in ["солнечно", "дождливо", "облачно", "снежно"]:
                    break
                print("❌ Неверный тип погоды")

            # Ввод осадков
            while True:
                prec_str = input("Введите количество осадков (мм): ")
                prec = validate_precipitation(prec_str)
                if prec is not None:
                    break

            try:
                diary.add_entry(date, temp, weather_type, prec)
            except ValueError as e:
                print(f"❌ Ошибка: {e}")

        elif choice == '2':
            # Просмотр всех записей
            entries = diary.view_entries()
            if entries:
                print("\n📋 ВСЕ ЗАПИСИ:")
                print("-" * 60)
                for i, entry in enumerate(entries, 1):
                    print(f"{i}. {entry}")
                print("-" * 60)
            else:
                print("❌ Нет записей")

        elif choice == '3':
            # Фильтрация
            print("\n--- Фильтрация записей ---")
            filter_date = input("Фильтр по дате (ENTER для пропуска): ").strip()
            filter_min = input("Минимальная температура (ENTER для пропуска): ").strip()
            filter_max = input("Максимальная температура (ENTER для пропуска): ").strip()

            filter_min_float = float(filter_min) if filter_min else None
            filter_max_float = float(filter_max) if filter_max else None

            entries = diary.view_entries(filter_date if filter_date else None,
                                         filter_min_float, filter_max_float)

            if entries:
                print(f"\n🔍 НАЙДЕНО ЗАПИСЕЙ: {len(entries)}")
                print("-" * 60)
                for i, entry in enumerate(entries, 1):
                    print(f"{i}. {entry}")
                print("-" * 60)
            else:
                print("❌ Записи не найдены")

        elif choice == '4':
            # Удаление записи
            date_str = input("Введите дату для удаления (ГГГГ-ММ-ДД): ")
            diary.delete_entry(date_str)

        elif choice == '5':
            # Построение графика
            diary.plot_temperature_graph()

        elif choice == '6':
            # Статистика
            diary.display_statistics()

        elif choice == '7':
            # Сохранение
            diary._save_data()
            print("✅ Данные сохранены")

        elif choice == '8':
            # Выход
            print("👋 До свидания!")
            break

        else:
            print("❌ Неверный выбор. Попробуйте снова.")

        input("\nНажмите Enter для продолжения...")


if __name__ == "__main__":
    main()