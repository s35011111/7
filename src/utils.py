import json
import os
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, List, Optional

import requests
BASE_DIR = Path(__file__).resolve().parent.parent

class Vacancy:
    """Организует информацию о вакансиях"""

    __slots__ = (
        "_id",
        "_name",
        "_salary_from",
        "_salary_to",
        "_salary_currency",
        "_employer",
        "_area",
        "_link",
        "_description",
        "_requirements",
    )

    def __init__(
        self,
        id: str,
        name: str,
        salary_from: Optional[float] = None,
        salary_to: Optional[float] = None,
        salary_currency: Optional[str] = None,
        employer: Optional[Dict] = None,
        area: Optional[Dict] = None,
        link: str = "",
        description: str = "",
        requirements: str = "",
    ):
        self._id = str(id)
        self._name = name
        self._salary_from = salary_from
        self._salary_to = salary_to
        self._salary_currency = salary_currency
        self._employer = employer or {}
        self._area = area or {}
        self._link = link
        self._description = description
        self._requirements = requirements

    @property
    def id(self) -> str:
        return self._id

    @property
    def name(self) -> str:
        return self._name

    @property
    def salary_from(self) -> Optional[float]:
        return self._salary_from

    @property
    def salary_to(self) -> Optional[float]:
        return self._salary_to

    @property
    def salary_currency(self) -> Optional[str]:
        return self._salary_currency

    @property
    def employer(self) -> Dict:
        return self._employer

    @property
    def area(self) -> Dict:
        return self._area

    @property
    def link(self) -> str:
        return self._link

    @property
    def has_salary(self) -> bool:
        return self._salary_from is not None or self._salary_to is not None

    @property
    def avg_salary(self) -> Optional[float]:
        """Вычисление средней"""
        if self._salary_from and self._salary_to:
            return (self._salary_from + self._salary_to) / 2
        return self._salary_from or self._salary_to

    def __lt__(self, other: "Vacancy") -> bool:
        """Сравниение зарплат"""
        return (self.avg_salary or 0) < (other.avg_salary or 0)

    def __gt__(self, other: "Vacancy") -> bool:
        return (self.avg_salary or 0) > (other.avg_salary or 0)

    def to_dict(self) -> Dict[str, Any]:
        """Переводит объект в словарь"""
        return {
            "id": self._id,
            "name": self._name,
            "salary_from": self._salary_from,
            "salary_to": self._salary_to,
            "salary_currency": self._salary_currency,
            "employer": self._employer,
            "area": self._area,
            "link": self._link,
            "description": self._description,
            "requirements": self._requirements,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Vacancy":
        """Получение из словаря"""
        return cls(
            id=data["id"],
            name=data["name"],
            salary_from=data.get("salary_from"),
            salary_to=data.get("salary_to"),
            salary_currency=data.get("salary_currency"),
            employer=data.get("employer", {}),
            area=data.get("area", {}),
            link=data.get("link", ""),
            description=data.get("description", ""),
            requirements=data.get("requirements", ""),
        )

    def __str__(self) -> str:
        salary = "Not specified"
        if self.has_salary:
            parts = []
            if self._salary_from:
                parts.append(f"от {self._salary_from}")
            if self._salary_to:
                parts.append(f"до {self._salary_to}")
            salary = " ".join(parts)
            if self._salary_currency:
                salary += f" {self._salary_currency}"
        return f"{self._name} - {salary}"


class JSONFileManager(ABC):
    """Абстрактный класс для класса управления файлами"""

    @property
    @abstractmethod
    def filename(self) -> str:
        pass

    @abstractmethod
    def _ensure_file_exists(self)->Any:
        pass

    @abstractmethod
    def _read_data(self) -> List[Dict[str, Any]]:
        pass

    @abstractmethod
    def _write_data(self, data: List[Dict[str, Any]])->Any:
        pass

    @abstractmethod
    def _get_item_identifier(self, item: Dict[str, Any]) -> str:
        pass

    @abstractmethod
    def _validate_item(self, item: Dict[str, Any]) -> bool:
        pass

    @abstractmethod
    def read_all(self) -> List[Dict[str, Any]]:
        pass

    @abstractmethod
    def add(self, item: Dict[str, Any]) -> bool:
        pass

    @abstractmethod
    def add_multiple(self, items: List[Dict[str, Any]]) -> int:
        pass

    @abstractmethod
    def delete(self, identifier: Any) -> bool:
        pass

    @abstractmethod
    def clear_all(self)->Any:
        pass

    @abstractmethod
    def get_count(self) -> int:
        pass


class VacancyFileManager(JSONFileManager):
    """класс для управления файлами"""

    def __init__(self, filename: str):
        self._filename = filename
        self._ensure_file_exists()

    @property
    def filename(self) -> str:
        return self._filename

    def _ensure_file_exists(self)->Any:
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

    def _write_data(self, data: List[Dict[str, Any]])->Any:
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
        if any(self._get_item_identifier(existing) == new_id for existing in data):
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
        new_data = [item for item in data if self._get_item_identifier(item) != identifier]
        if len(new_data) < len(data):
            self._write_data(new_data)
            return True
        return False

    def clear_all(self)->Any:
        self._write_data([])

    def get_count(self) -> int:
        return len(self._read_data())

    def _get_item_identifier(self, item: Dict[str, Any]) -> str:
        return item.get("id", "")

    def _validate_item(self, item: Dict[str, Any]) -> bool:
        return bool(item.get("id") and item.get("name"))


class AbstractParser(ABC):
    """Абстрактный класс для парсера"""

    @abstractmethod
    def load_vacancies(self, keyword: str)->Any:
        pass

    @abstractmethod
    def _parse_vacancy(self, item: Dict[str, Any]) -> Vacancy:
        pass


class HHClient(AbstractParser):
    """Загружет и обрабатывает информацию"""

    def __init__(self, email: str):
        self._email = email
        self._url = "https://api.hh.ru/vacancies"
        self._headers = {"User-Agent": f"JobSearch/1.0 ({email})"}

    def load_vacancies(self, keyword: str, area: int = 1, per_page: int = 20) -> List[Vacancy]:
        """Загрузить данные из интернета"""
        vacancies = []
        params = {"text": keyword, "area": area, "per_page": per_page, "page": 0}
        print(f"Поиск на HH.ru по слову '{keyword}'...")
        while params["page"] < 5:
            try:
                response = requests.get(self._url, params=params, headers=self._headers, timeout=10)
                if response.status_code != 200:
                    print(f"API error: {response.status_code}")
                    break
                data = response.json()
                items = data["items"]
                if not items:
                    break
                for item in items:
                    vacancy = self._parse_vacancy(item)
                    vacancies.append(vacancy)
                print(f"Страница {params['page'] + 1}: {len(items)} данных")
                params["page"] += 1
            except Exception as e:
                print(f"Error: {e} ")
                break
        return vacancies

    def _parse_vacancy(self, item: Dict[str, Any]) -> Vacancy:
        """Обработать и записать в класс"""
        salary_data = item.get("salary", {})
        if salary_data is None:
            salary_data_from = None
            salary_data_to = None
            salary_data_curency = None
        else:
            salary_data_from = salary_data.get("from")
            salary_data_to = salary_data.get("to")
            salary_data_curency = salary_data.get("currency")
        return Vacancy(
            id=item.get("id", ""),
            name=item.get("name", "Unknown"),
            salary_from=salary_data_from,
            salary_to=salary_data_to,
            salary_currency=salary_data_curency,
            employer=item.get("employer", {}),
            area=item.get("area", {}),
            link=item.get("alternate_url", ""),
            description=item.get("description", ""),
            requirements=item.get("snippet", {}).get("requirement", ""),
        )


class JobSearchApp:
    """Вызывает остальные классы и запрашивает информацию у пользователя"""

    def __init__(self)->None:
        self.client = None
        self.file_manager = None
        self.current_vacancies = []

    def run(self)->Any:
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

    def _setup(self)-> Any:
        """Функция получающая от пользователя информацию о email и файле хранения данных"""
        email = input("Введите email для работы HH.ru API: ").strip()
        if not email:
            email = "test@example.com"
        self.client = HHClient(email)
        filename = input("Введите имя файла для сохранения данных (по умолчанию: jobs.json): ").strip()
        if not filename:
            filename = BASE_DIR/"data/jobs.json"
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
        print("6. Выход")
        return input("Выберите (1-6): ").strip()

    def _search_vacancies(self)->Any:
        """Поиск лучших вакансий"""
        keyword = input("Введите ключевое слово: ").strip()
        if not keyword:
            print("Ключевое слово обязательно!")
            return

        try:
            count = int(input("Сколько лучших вакансий нужно? (по умолчанию: 10): ") or "10")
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
        print(f"\n=== САМЫЕ ВЫСОКООПЛАЧЕВАЕМЫЕ РАБОТЫ - {len(self.current_vacancies)} шт.  ===")
        for i, vac in enumerate(self.current_vacancies, 1):
            print(f"{i}. {vac}")

    def _show_vacancies(self)-> None:
        """Показать вакансии"""
        if not self.current_vacancies:
            print("Информация не загрузилась!")
            return
        print(f"\n=== СУЩЕСТВУЮЩЕЕ ЗАПИСИ ({len(self.current_vacancies)}) ===")
        for i, vac in enumerate(self.current_vacancies, 1):
            print(f"{i}. {vac}")

    def _delete_vacancies(self)-> None:
        """Удалить вакансии"""
        if not self.current_vacancies:
            print("Для удаления ничего нет!")
            return

        self._show_vacancies()
        choice = input("\nВведите номер того что нужно удалить (например, 1,3) или 'all': ").strip()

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

    def _save_vacancies(self)->Any:
        """Сохранить вакансии"""
        if not self.current_vacancies:
            print("Нечего сохранять!")
            return
        vacancy_dicts = [vac.to_dict() for vac in self.current_vacancies]
        self.file_manager.clear_all()
        saved_count = self.file_manager.add_multiple(vacancy_dicts)
        print(f"Сохранено {saved_count} записей в {self.file_manager.filename}")

    def _load_vacancies(self)-> Any:
        """Загрузить вакансии"""
        vacancy_dicts = self.file_manager.read_all()

        if not vacancy_dicts:
            print("Ничего не найдено!")
            return
        self.current_vacancies = [Vacancy.from_dict(vac_dict) for vac_dict in vacancy_dicts]
        print(f"Загрузить {len(self.current_vacancies)} записи из {self.file_manager.filename}")
        self._show_vacancies()
