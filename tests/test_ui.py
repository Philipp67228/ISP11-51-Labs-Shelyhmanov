"""Тесты консольного интерфейса: ui.py.

Ввод подменяется через monkeypatch, вывод проверяется через capsys —
настоящая консоль в тестах не нужна.
"""
import ui


def make_input(values):
    iterator = iter(values)
    return lambda prompt="": next(iterator)


def test_print_words_empty(capsys):
    ui.print_words([])
    assert capsys.readouterr().out.strip() == "Ничего не найдено."


def test_print_words_formats_table(capsys):
    ui.print_words([("apple", "яблоко"), ("book", "книга")])
    out = capsys.readouterr().out
    assert "1. apple" in out
    assert "2. book" in out
    assert "яблоко" in out
    assert out.strip().endswith("Всего: 2")


def test_print_words_single_item(capsys):
    ui.print_words([("apple", "яблоко")])
    out = capsys.readouterr().out
    assert "1. apple" in out
    assert "Всего: 1" in out


def test_ask_int_valid(monkeypatch):
    monkeypatch.setattr("builtins.input", make_input(["3"]))
    assert ui.ask_int("Число? ", 1, 5) == 3


def test_ask_int_boundaries(monkeypatch):
    monkeypatch.setattr("builtins.input", make_input(["1", "5"]))
    assert ui.ask_int("Число? ", 1, 5) == 1
    assert ui.ask_int("Число? ", 1, 5) == 5


def test_ask_int_empty_cancels(monkeypatch):
    monkeypatch.setattr("builtins.input", make_input([""]))
    assert ui.ask_int("Число? ", 1, 5) is None


def test_ask_int_retries_on_invalid_input(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", make_input(["abc", "99", "2.5", "3"]))
    assert ui.ask_int("Число? ", 1, 5) == 3
    out = capsys.readouterr().out
    assert "Нужно ввести целое число." in out
    assert "Число должно быть от 1 до 5." in out
