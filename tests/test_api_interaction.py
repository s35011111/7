from typing import Any
from unittest.mock import Mock, patch

import pytest

from src.api_interaction import HHClient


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

    @patch("src.api_interaction.requests.get")
    def test_load_vacancies_api_error(self, mock_get, hh_client):
        mock_response = Mock()
        mock_response.status_code = 400
        mock_get.return_value = mock_response
        vacancies = hh_client.load_vacancies("Python")
        assert vacancies == []
