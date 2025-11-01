import json
import os
import tempfile
from typing import Any
from unittest.mock import Mock, patch

import pytest

from src.utils import HHClient, JobSearchApp, Vacancy, VacancyFileManager


class TestVacancy:
    def test_vacancy_creation(self) -> Any:
        vacancy = Vacancy(
            id="123", name="Python Developer", salary_from=100000, salary_to=150000, salary_currency="RUB"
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
            id="123", name="Python Developer", salary_from=100000, salary_to=150000, salary_currency="RUB"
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
        }

        vacancy = Vacancy.from_dict(data)

        assert vacancy.id == "123"
        assert vacancy.name == "Python Developer"
        assert vacancy.salary_from == 100000
        assert vacancy.salary_to == 150000
        assert vacancy.salary_currency == "RUB"

    #    @pytest.fixture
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


class TestVacancyFileManager:
    @pytest.fixture
    def temp_file(self) -> Any:
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump([], f)
        yield f.name
        os.unlink(f.name)

    @pytest.fixture
    def sample_vacancy(self) -> Any:
        return {"id": "123", "name": "Python Developer", "salary": {"from": 100000, "to": 150000, "currency": "RUB"}}

    def test_add_vacancy(self, temp_file, sample_vacancy) -> Any:
        manager = VacancyFileManager(temp_file)
        result = manager.add(sample_vacancy)
        assert result is True
        assert manager.get_count() == 1

    def test_duplicate_vacancy(self, temp_file, sample_vacancy) -> Any:
        manager = VacancyFileManager(temp_file)
        first_result = manager.add(sample_vacancy)
        second_result = manager.add(sample_vacancy)
        assert first_result is True
        assert second_result is False
        assert manager.get_count() == 1

    def test_delete_vacancy(self, temp_file, sample_vacancy) -> Any:
        manager = VacancyFileManager(temp_file)
        manager.add(sample_vacancy)
        result = manager.delete("123")
        assert result is True
        assert manager.get_count() == 0

    def test_delete_nonexistent_vacancy(self, temp_file) -> Any:
        manager = VacancyFileManager(temp_file)
        result = manager.delete("nonexistent")
        assert result is False

    def test_read_all_vacancies(self, temp_file, sample_vacancy) -> Any:
        manager = VacancyFileManager(temp_file)
        vacancy2 = {"id": "456", "name": "Data Scientist"}
        manager.add(sample_vacancy)
        manager.add(vacancy2)
        vacancies = manager.read_all()
        assert len(vacancies) == 2
        assert vacancies[0]["id"] == "123"
        assert vacancies[1]["id"] == "456"

    def test_clear_all(self, temp_file, sample_vacancy) -> Any:
        manager = VacancyFileManager(temp_file)
        manager.add(sample_vacancy)
        assert manager.get_count() == 1
        manager.clear_all()
        assert manager.get_count() == 0


class TestUserFileManager:
    @pytest.fixture
    def temp_file(self) -> Any:
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump([], f)
        yield f.name
        os.unlink(f.name)

    def test_invalid_user_validation(self, temp_file) -> Any:
        manager = VacancyFileManager(temp_file)
        invalid_user1 = {"email": "john@example.com"}
        invalid_user2 = {"name": "John", "email": "not-an-email"}
        invalid_user3 = {"name": "John"}
        assert manager.add(invalid_user1) is False
        assert manager.add(invalid_user2) is False
        assert manager.add(invalid_user3) is False


class TestJobSearchApp:
    @pytest.fixture
    def app(self) -> Any:
        app = JobSearchApp()
        app.client = Mock()
        app.file_manager = Mock()
        app.current_vacancies = []
        return app

    def test_save_vacancies(self, app) -> Any:
        mock_vacancy = Mock()
        mock_vacancy.to_dict.return_value = {"id": "123", "name": "Test Job"}
        app.current_vacancies = [mock_vacancy]
        app.file_manager.clear_all.return_value = None
        app.file_manager.add_multiple.return_value = 1
        app._save_vacancies()
        app.file_manager.clear_all.assert_called_once()
        app.file_manager.add_multiple.assert_called_once_with([{"id": "123", "name": "Test Job"}])

    def test_delete_vacancies(self, app) -> Any:
        mock_vacancies = [Mock() for _ in range(3)]
        for i, vac in enumerate(mock_vacancies):
            vac.name = f"Job {i}"
        app.current_vacancies = mock_vacancies
        with patch("builtins.input", return_value="2"):
            app._delete_vacancies()
        assert len(app.current_vacancies) == 2
        assert app.current_vacancies[0].name == "Job 0"
        assert app.current_vacancies[1].name == "Job 2"



class TestHHClient:
    @pytest.fixture
    def hh_client(self) -> Any:
        return HHClient("test@example.com")

    @pytest.fixture
    def mock_api_response(self) -> Any:
        return {
            "items": [
                {
                    "id": "123",
                    "name": "Python Developer",
                    "salary": {"from": 100000, "to": 150000, "currency": "RUB"},
                    "employer": {"name": "Tech Corp"},
                    "area": {"name": "Moscow"},
                    "alternate_url": "https://hh.ru/vacancy/123",
                },
                {
                    "id": "456",
                    "name": "Data Scientist",
                    "salary": None,
                    "employer": {"name": "Data Inc"},
                    "area": {"name": "Remote"},
                    "alternate_url": "https://hh.ru/vacancy/456",
                },
            ],
            "pages": 2,
        }

    def test_parse_vacancy_with_salary(self, hh_client: HHClient) -> Any:
        raw_data = {
            "id": "123",
            "name": "Python Developer",
            "salary": {"from": 100000, "to": 150000, "currency": "RUB"},
            "employer": {"name": "Tech Corp"},
            "area": {"name": "Moscow"},
            "alternate_url": "https://example.com/123",
        }
        vacancy = hh_client._parse_vacancy(raw_data)
        assert vacancy.id == "123"
        assert vacancy.name == "Python Developer"
        assert vacancy.salary_from == 100000
        assert vacancy.salary_to == 150000
        assert vacancy.salary_currency == "RUB"

    def test_parse_vacancy_with_none_salary(self, hh_client: HHClient) -> Any:
        raw_data = {
            "id": "456",
            "name": "Data Scientist",
            "salary": None,
            "employer": {"name": "Data Inc"},
            "area": {"name": "Remote"},
            "alternate_url": "https://example.com/456",
        }
        vacancy = hh_client._parse_vacancy(raw_data)
        assert vacancy.id == "456"
        assert vacancy.name == "Data Scientist"
        assert vacancy.salary_from == 0
        assert vacancy.salary_to == 0
        assert vacancy.has_salary is True

    @patch("src.utils.requests.get")
    def test_load_vacancies_api_error(self, mock_get, hh_client):
        mock_response = Mock()
        mock_response.status_code = 400
        mock_get.return_value = mock_response
        vacancies = hh_client.load_vacancies("Python")
        assert vacancies == []
