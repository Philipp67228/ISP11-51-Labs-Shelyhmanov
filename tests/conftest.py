"""Общие фикстуры для тестов словаря."""
import os
import sys

import pytest

# Модули приложения лежат в корне репозитория, тесты импортируют их оттуда.
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)


@pytest.fixture
def sample_words():
    """Словарь из примера в README, создаётся заново для каждого теста."""
    return {
        "apple": "яблоко",
        "book": "книга",
        "cat": "кошка",
        "house": "дом",
    }
