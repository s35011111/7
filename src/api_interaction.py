from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, Dict, List

import requests

from src.vacancy_intr import Vacancy

BASE_DIR = Path(__file__).resolve().parent.parent


class AbstractApiClient(ABC):
    """Абстрактный класс для парсера"""

    @abstractmethod
    def load_vacancies(self, keyword: str) -> Any:
        pass


class HHClient(AbstractApiClient):
    """Загружет и обрабатывает информацию"""

    def __init__(self, email: str):
        self._email = email
        self._url = "https://api.hh.ru/vacancies"
        self._headers = {"User-Agent": f"JobSearch/1.0 ({email})"}

    def load_vacancies(
        self, keyword: str, area: int = 1, per_page: int = 20
    ) -> List[Vacancy]:
        """Загрузить данные из интернета"""
        vacancies = []
        params = {"text": keyword, "area": area,
                  "per_page": per_page, "page": 0}
        print(f"Поиск на HH.ru по слову '{keyword}'...")
        while params["page"] < 5:
            try:
                response = requests.get(
                    self._url, params=params, headers=self._headers, timeout=10
                )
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
