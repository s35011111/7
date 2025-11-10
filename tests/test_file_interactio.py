import json
import os
import tempfile
from typing import Any
from unittest.mock import Mock, patch

import pytest

from src.file_interactio import JobSearchApp, VacancyFileManager


class TestVacancyFileManager:
    @pytest.fixture
    def temp_file(self) -> Any:
        with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
            json.dump([], f)
        yield f.name
        os.unlink(f.name)

    @pytest.fixture
    def sample_vacancy(self) -> Any:
        return {
            "id": "123",
            "name": "Python Developer",
            "salary": {"from": 100000, "to": 150000, "currency": "RUB"},
        }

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

    def test_read_data(self):
        manager = VacancyFileManager("temp_file.json")
        data = manager._read_data()
        assert data == []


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
        app.file_manager.add_multiple.assert_called_once_with(
            [{"id": "123", "name": "Test Job"}]
        )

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

    def test_main_menu(self, monkeypatch, capsys, app):
        monkeypatch.setattr("builtins.input", lambda: "1")
        result = app._main_menu()
        captured = capsys.readouterr()
        assert result == "1"
        assert (
            captured.out
            == "\n--- МЕНЮ ---\n1. Искать на HH.ru информацию\n2. Показать уже имеющуюся инфомацию\n3. Удалить\n4. Сохранить\n5. Загрузить из файла\n6. Выход\nВыберите (1-6):\n"
        )

    def test_setup(self, monkeypatch, capsys, app):
        monkeypatch.setattr("builtins.input", lambda: "")
        monkeypatch.setattr("builtins.input", lambda: "")
        result = app._setup()
        captured = capsys.readouterr()
        assert result is None
        assert (
            captured.out
            == "Введите email для работы HH.ru API: \nВведите имя файла для сохранения данных (по умолчанию: jobs.json): \nДанные получены!\n\n"
        )

    """    def test_run(self, monkeypatch, capsys, app):
        monkeypatch.setattr('builtins.input', lambda:"1")
        monkeypatch.setattr('builtins.input', lambda:"1")
        result=app.run()
        captured=capsys.readouterr()
        assert result=="1"
        assert captured.out=="\n--- МЕНЮ ---\n1. Искать на HH.ru информацию\n2. Показать уже имеющуюся инфомацию\n3. Удалить\n4. Сохранить\n5. Загрузить из файла\n6. Выход\nВыберите (1-6):\n"

"""
