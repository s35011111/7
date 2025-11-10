from typing import Any
from src.vacancy_intr import Vacancy


class TestVacancy:
    def test_vacancy_creation(self) -> Any:
        vacancy = Vacancy(
            id="123",
            name="Python Developer",
            salary_from=100000,
            salary_to=150000,
            salary_currency="RUB",
        )
        assert vacancy.id == "123"
        assert vacancy.name == "Python Developer"
        assert vacancy.salary_from == 100000
        assert vacancy.salary_to == 150000
        assert vacancy.salary_currency == "RUB"

    def test_vacancy_without_salary(self) -> Any:
        vacancy = Vacancy(id="456", name="Developer")
        assert vacancy.id == "456"
        assert vacancy.name == "Developer"
        assert vacancy.salary_from == 0
        assert vacancy.salary_to == 0
        assert vacancy.has_salary is True

    def test_avg_salary_calculation(self) -> Any:
        vacancy1 = Vacancy(id="1", name="Job1", salary_from=100000, salary_to=150000)
        assert vacancy1.avg_salary == 125000
        vacancy2 = Vacancy(id="2", name="Job2", salary_from=100000)
        assert vacancy2.avg_salary == 100000
        vacancy3 = Vacancy(id="3", name="Job3", salary_to=150000)
        assert vacancy3.avg_salary == 150000
        vacancy4 = Vacancy(id="4", name="Job4")
        assert vacancy4.avg_salary == 0

    def test_salary_comparison(self) -> Any:
        high_salary = Vacancy(id="1", name="High", salary_from=200000)
        medium_salary = Vacancy(id="2", name="Medium", salary_from=100000)
        low_salary = Vacancy(id="3", name="Low", salary_from=50000)
        assert high_salary > medium_salary
        assert medium_salary > low_salary
        assert not low_salary > high_salary
        assert low_salary < medium_salary
        assert medium_salary < high_salary
        assert not high_salary < low_salary

    def test_to_dict_method(self) -> Any:
        vacancy = Vacancy(
            id="123",
            name="Python Developer",
            salary_from=100000,
            salary_to=150000,
            salary_currency="RUB",
        )
        result = vacancy.to_dict()
        assert result["id"] == "123"
        assert result["name"] == "Python Developer"
        assert result["salary_from"] == 100000
        assert result["salary_to"] == 150000
        assert result["salary_currency"] == "RUB"

    def test_from_dict_method(self) -> Any:
        data = {
            "id": "123",
            "name": "Python Developer",
            "salary_from": 100000,
            "salary_to": 150000,
            "salary_currency": "RUB",
            "employer": "abc-org",
            "area": "1",
            "link": "abc-org.ru",
        }

        vacancy = Vacancy.from_dict(data)

        assert vacancy.id == "123"
        assert vacancy.name == "Python Developer"
        assert vacancy.salary_from == 100000
        assert vacancy.salary_to == 150000
        assert vacancy.salary_currency == "RUB"
        assert vacancy.employer == "abc-org"
        assert vacancy.area == "1"
        assert vacancy.link == "abc-org.ru"

    def test_str(self, capsys):
        data = Vacancy(
            "123",
            "Python Developer",
            100000,
            150000,
            "RUB",
        )

        print(data)
        captured = capsys.readouterr()
        assert captured.out == "Python Developer - от 100000 до 150000 RUB\n"

    def test_validate(self):
        data = Vacancy(
            "123",
            "Python Developer",
            -100000,
            -150000,
            "RUB",
        )
        assert data.salary_from == 0
        assert data.salary_to == 0
