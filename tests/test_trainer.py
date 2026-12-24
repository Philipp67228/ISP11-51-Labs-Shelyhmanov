"""Тесты тренировки: trainer.py.

check_answer и pick_questions — чистые функции без ввода-вывода.
run_training тестируется с подменёнными ask_int, pick_questions и input,
поэтому порядок вопросов в тестах детерминированный.
"""
import pytest

import trainer


def make_input(values):
    iterator = iter(values)
    return lambda prompt="": next(iterator)


def run_training_with(monkeypatch, words, answers, count=2):
    monkeypatch.setattr(
        trainer, "ask_int", lambda prompt, low, high: count)
    monkeypatch.setattr(
        trainer, "pick_questions",
        lambda w, c: list(w.items())[:c])
    monkeypatch.setattr("builtins.input", make_input(answers))
    trainer.run_training(words)


class TestCheckAnswer:
    @pytest.mark.parametrize("answer,translation,expected", [
        ("яблоко", "яблоко", True),
        (" ЯБЛОКО ", "яблоко", True),
        ("груша", "яблоко", False),
        ("", "яблоко", False),
    ])
    def test_check_answer(self, answer, translation, expected):
        assert trainer.check_answer(answer, translation) is expected


class TestPickQuestions:
    def test_pick_questions_uses_sample_function(self, sample_words):
        seen = {}

        def fake_sample(items, count):
            seen["items"] = items
            seen["count"] = count
            return items[:count]

        result = trainer.pick_questions(sample_words, 2, sample=fake_sample)
        assert result == [("apple", "яблоко"), ("book", "книга")]
        assert seen["items"] == list(sample_words.items())
        assert seen["count"] == 2

    def test_pick_questions_all_words(self, sample_words):
        result = trainer.pick_questions(sample_words, len(sample_words))
        assert set(result) == set(sample_words.items())
        assert len(result) == len(sample_words)

    def test_pick_questions_single_word(self):
        result = trainer.pick_questions({"apple": "яблоко"}, 1)
        assert result == [("apple", "яблоко")]


class TestRunTraining:
    def test_empty_dictionary(self, monkeypatch, capsys):
        def fail(prompt, low, high):
            raise AssertionError("ask_int не должен вызываться при пустом словаре")

        monkeypatch.setattr(trainer, "ask_int", fail)
        trainer.run_training({})
        assert "Словарь пуст" in capsys.readouterr().out

    def test_cancelled_count(self, monkeypatch, capsys, sample_words):
        monkeypatch.setattr(
            trainer, "ask_int", lambda prompt, low, high: None)
        trainer.run_training(sample_words)
        assert capsys.readouterr().out == ""

    def test_all_answers_correct(self, monkeypatch, capsys, sample_words):
        run_training_with(monkeypatch, sample_words, ["яблоко", " КНИГА "])
        out = capsys.readouterr().out
        assert "Результат: 2 из 2." in out
        assert "Повторите слова" not in out

    def test_wrong_answer_is_reported(self, monkeypatch, capsys, sample_words):
        run_training_with(monkeypatch, sample_words, ["яблоко", "дом"])
        out = capsys.readouterr().out
        assert "Неверно. Правильно: книга" in out
        assert "Результат: 1 из 2." in out
        assert "Повторите слова: book" in out

    def test_early_exit_on_empty_answer(self, monkeypatch, capsys, sample_words):
        run_training_with(monkeypatch, sample_words, [""])
        out = capsys.readouterr().out
        assert "Результат: 0 из 0." in out
        assert "Повторите слова" not in out

    def test_early_exit_after_one_answer(self, monkeypatch, capsys, sample_words):
        run_training_with(monkeypatch, sample_words, ["яблоко", ""], count=3)
        out = capsys.readouterr().out
        assert "Результат: 1 из 1." in out
