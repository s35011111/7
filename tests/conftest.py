import pytest
import tempfile
import json
import os


@pytest.fixture
def sample_vacancy_data():

    return {
        "id": "test_123",
        "name": "Test Developer",
        "salary_from": 100000,
        "salary_to": 150000,
        "salary_currency": "RUB",
        "employer": {"name": "Test Corp"},
        "area": {"name": "Test City"},
        "link": "https://example.com/test",
    }
