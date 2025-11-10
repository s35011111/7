import json
import os
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, List

from src.api_interaction import HHClient
from src.vacancy_intr import Vacancy

BASE_DIR = Path(__file__).resolve().parent.parent


class JSONFileManager(ABC):
    """Абстрактный класс для класса управления файлами"""

    @abstractmethod
    def _read_data(self) -> List[Dict[str, Any]]:
        pass

    @abstractmethod
    def _write_data(self, data: List[Dict[str, Any]]) -> Any:
        pass

    @abstractmethod
    def add(self, item: Dict[str, Any]) -> bool:
        pass

    @abstractmethod
    def delete(self, identifier: Any) -> bool:
        pass


class VacancyFileManager(JSONFileManager):
    """класс для управления файлами"""

    def __init__(self, filename: str):
        self._filename = filename
        self._ensure_file_exists()

    @property
    def filename(self) -> str:
        return self._filename

    def _ensure_file_exists(self) -> Any:
        """Проверка существования файла"""
        if not os.path.exists(self._filename):
            with open(self._filename, "w", encoding="utf-8") as f:
                json.dump([], f, ensure_ascii=False, indent=2)

    def _read_data(self) -> List[Dict[str, Any]]:
        """Взять информацию из файла"""
        try:
            with open(self._filename, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def _write_data(self, data: List[Dict[str, Any]]) -> Any:
        """Отправить информацию в файл"""
        with open(self._filename, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def read_all(self) -> List[Dict[str, Any]]:
        """Прочитать все"""
        return self._read_data()

    def add(self, item: Dict[str, Any]) -> bool:
        """Добавить в список с данными"""
        if not self._validate_item(item):
            return False
        data = self._read_data()
        new_id = self._get_item_identifier(item)
        if any(self._get_item_identifier(existing) ==
               new_id for existing in data):
            return False
        data.append(item)
        self._write_data(data)
        return True

    def add_multiple(self, items: List[Dict[str, Any]]) -> int:
        """Добавить несколько вакансий"""
        return sum(1 for item in items if self.add(item))

    def delete(self, identifier: Any) -> bool:
        """удалить"""
        data = self._read_data()
        new_data = [
            item for item in data
            if self._get_item_identifier(item) != identifier
        ]
        if len(new_data) < len(data):
            self._write_data(new_data)
            return True
        return False

    def clear_all(self) -> Any:
        self._write_data([])

    def get_count(self) -> int:
        return len(self._read_data())

    def _get_item_identifier(self, item: Dict[str, Any]) -> str:
        return item.get("id", "")

    def _validate_item(self, item: Dict[str, Any]) -> bool:
        return bool(item.get("id") and item.get("name"))


class JobSearchApp:
    """Вызывает остальные классы и запрашивает информацию у пользователя"""

    def __init__(self) -> None:
        self.client = None
        self.file_manager = None
        self.current_vacancies = []

    def run(self) -> Any:
        """Основная функция взаимодействия с пользователем"""
        print("=== ПРИЛОЖЕНИЕ ПО ПОИСКУ ИНФОРМАЦИИ ===\n")
        self._setup()

        while True:
            choice = self._main_menu()
            if choice == "1":
                self._search_vacancies()
            elif choice == "2":
                self._show_vacancies()
            elif choice == "3":
                self._delete_vacancies()
            elif choice == "4":
                self._save_vacancies()
            elif choice == "5":
                self._load_vacancies()
            elif choice == "6":
                break
            else:
                print("недопустимый ответ")

    def _setup(self) -> Any:
        """Функция получающая от пользователя
        информацию о email и файле хранения данных"""
        print("Введите email для работы HH.ru API: ")
        email = input().strip()
        if not email:
            email = "test@example.com"
        self.client = HHClient(email)
        print("Введите имя файла для сохранения данных (по умолчанию: jobs.json): ")
        filename = input().strip()
        if not filename:
            filename = BASE_DIR / "data/jobs.json"
        else:
            filename = str(BASE_DIR / "data" / filename)
        self.file_manager = VacancyFileManager(filename)
        print("Данные получены!\n")

    def _main_menu(self) -> str:
        """Основное меню"""
        print("\n--- МЕНЮ ---")
        print("1. Искать на HH.ru информацию")
        print("2. Показать уже имеющуюся инфомацию")
        print("3. Удалить")
        print("4. Сохранить")
        print("5. Загрузить из файла")
        print("6. Выход\nВыберите (1-6):")
        return input().strip()

    def _search_vacancies(self) -> Any:
        """Поиск лучших вакансий"""
        print("Введите ключевое слово: ")
        keyword = input().strip()
        if not keyword:
            print("Ключевое слово обязательно!")
            return

        try:
            print("Сколько лучших вакансий нужно? (по умолчанию: 10): ")
            count = int(input() or "10")
        except ValueError:
            count = 10
        vacancies = self.client.load_vacancies(keyword)
        if not vacancies:
            print("Ничего не найдено!")
            return
        with_salary = [v for v in vacancies if v.has_salary]
        if not with_salary:
            print("Вакансиий с зарплатой не найдено!")
            return
        sorted_vacancies = sorted(with_salary, reverse=True)
        self.current_vacancies = sorted_vacancies[:count]
        print(
            f"\n=== САМЫЕ ВЫСОКООПЛАЧЕВАЕМЫЕ РАБОТЫ - {len(self.current_vacancies)} шт.  ==="
        )
        for i, vac in enumerate(self.current_vacancies, 1):
            print(f"{i}. {vac}")

    def _show_vacancies(self) -> None:
        """Показать вакансии"""
        if not self.current_vacancies:
            print("Информация не загрузилась!")
            return
        print(f"\n=== СУЩЕСТВУЮЩЕЕ ЗАПИСИ ({len(self.current_vacancies)}) ===")
        for i, vac in enumerate(self.current_vacancies, 1):
            print(f"{i}. {vac}")

    def _delete_vacancies(self) -> None:
        """Удалить вакансии"""
        if not self.current_vacancies:
            print("Для удаления ничего нет!")
            return

        self._show_vacancies()
        choice = input(
            "\nВведите номер того что нужно удалить (например, 1,3) или 'all': "
        ).strip()

        if choice.lower() == "all":
            self.current_vacancies = []
            print("Все удалено!")
            return

        try:
            indices = [int(x.strip()) - 1 for x in choice.split(",")]
            for i in sorted(indices, reverse=True):
                if 0 <= i < len(self.current_vacancies):
                    deleted = self.current_vacancies.pop(i)
                    print(f"Удалено: {deleted.name}")
        except ValueError:
            print("Недопустимый ответ!")

    def _save_vacancies(self) -> Any:
        """Сохранить вакансии"""
        if not self.current_vacancies:
            print("Нечего сохранять!")
            return
        vacancy_dicts = [vac.to_dict() for vac in self.current_vacancies]
        self.file_manager.clear_all()
        saved_count = self.file_manager.add_multiple(vacancy_dicts)
        print(f"Сохранено {saved_count} записей в {self.file_manager.filename}")

    def _load_vacancies(self) -> Any:
        """Загрузить вакансии"""
        vacancy_dicts = self.file_manager.read_all()

        if not vacancy_dicts:
            print("Ничего не найдено!")
            return
        self.current_vacancies = [
            Vacancy.from_dict(vac_dict) for vac_dict in vacancy_dicts
        ]
        print(
            f"Загрузить {len(self.current_vacancies)} записи из {self.file_manager.filename}"
        )
        self._show_vacancies()
