from pathlib import Path
from typing import Any, Dict, Optional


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
        self._salary_from = self._validate(salary_from)
        self._salary_to = self._validate(salary_to)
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

    def _validate(self, value):
        if not isinstance(value, (int, float)):
            return 0
        if value <= 0:
            return 0
        return value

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
