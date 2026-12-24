"""Тесты обработчиков главного меню: main.py.

Загрузка/сохранение подменяются моками, ввод — через monkeypatch,
поэтому тесты не читают и не пишут настоящий data/words.json.
"""
import main


def make_input(values):
    iterator = iter(values)
    return lambda prompt="": next(iterator)


class TestHandleAdd:
    def test_add_new_word(self, monkeypatch, capsys):
        words = {}
        monkeypatch.setattr("builtins.input", make_input(["Cat", " кошка "]))
        assert main.handle_add(words) is True
        assert words == {"cat": "кошка"}
        assert "Слово добавлено." in capsys.readouterr().out

    def test_add_existing_word_updates_translation(self, monkeypatch, capsys):
        words = {"apple": "яблоко"}
        monkeypatch.setattr("builtins.input", make_input(["APPLE", "груша"]))
        assert main.handle_add(words) is True
        assert words == {"apple": "груша"}
        assert "перевод обновлён" in capsys.readouterr().out

    def test_add_empty_word_is_rejected(self, monkeypatch, capsys):
        words = {}
        monkeypatch.setattr("builtins.input", make_input(["", "кошка"]))
        assert main.handle_add(words) is False
        assert words == {}
        assert "не могут быть пустыми" in capsys.readouterr().out


class TestHandleRemove:
    def test_remove_existing(self, monkeypatch, capsys, sample_words):
        monkeypatch.setattr("builtins.input", make_input([" CAT "]))
        assert main.handle_remove(sample_words) is True
        assert "cat" not in sample_words
        assert "Слово удалено." in capsys.readouterr().out

    def test_remove_missing(self, monkeypatch, capsys, sample_words):
        monkeypatch.setattr("builtins.input", make_input(["dog"]))
        assert main.handle_remove(sample_words) is False
        assert "Такого слова нет." in capsys.readouterr().out


class TestHandleSearch:
    def test_search_found(self, monkeypatch, capsys, sample_words):
        monkeypatch.setattr("builtins.input", make_input(["кош"]))
        main.handle_search(sample_words)
        out = capsys.readouterr().out
        assert "cat" in out
        assert "Всего: 1" in out

    def test_search_not_found(self, monkeypatch, capsys, sample_words):
        monkeypatch.setattr("builtins.input", make_input(["zzz"]))
        main.handle_search(sample_words)
        assert "Ничего не найдено." in capsys.readouterr().out


def test_main_loop_exit_and_invalid_choice(monkeypatch, capsys):
    monkeypatch.setattr(
        main.storage, "load_words", lambda path: {"apple": "яблоко"})
    saved = []
    monkeypatch.setattr(
        main.storage, "save_words",
        lambda path, words: saved.append(dict(words)) or True)
    choices = iter(["9", "1", "0"])
    monkeypatch.setattr(main.ui, "show_menu", lambda: next(choices))

    main.main()

    out = capsys.readouterr().out
    assert "Загружено слов: 1" in out
    assert "Нет такого пункта меню." in out
    assert "apple" in out
    assert saved  # данные сохраняются при выходе
