"""Тесты хранилища: storage.py.

Файловые тесты используют фикстуру tmp_path — временные файлы pytest
удаляет сам после теста, поэтому тесты не зависят от data/words.json.
Ошибки чтения/записи дополнительно проверяются моками.
"""
import json
from unittest import mock

import storage


class TestLoadWords:
    def test_load_missing_file(self, tmp_path):
        assert storage.load_words(str(tmp_path / "nope.json")) == {}

    def test_load_existing_file(self, tmp_path):
        path = tmp_path / "words.json"
        path.write_text(
            json.dumps({"apple": "яблоко", "cat": "кошка"}, ensure_ascii=False),
            encoding="utf-8",
        )
        assert storage.load_words(str(path)) == {"apple": "яблоко", "cat": "кошка"}

    def test_load_corrupted_file_moves_it_to_bak(self, tmp_path, capsys):
        path = tmp_path / "words.json"
        path.write_text("{not json", encoding="utf-8")

        assert storage.load_words(str(path)) == {}

        assert not path.exists()
        assert (tmp_path / "words.json.bak").read_text(encoding="utf-8") == "{not json"
        assert "повреждён" in capsys.readouterr().out

    def test_load_non_object_json(self, tmp_path):
        path = tmp_path / "words.json"
        path.write_text("[1, 2, 3]", encoding="utf-8")

        assert storage.load_words(str(path)) == {}
        assert (tmp_path / "words.json.bak").exists()

    def test_load_skips_empty_keys_and_values(self, tmp_path):
        path = tmp_path / "words.json"
        path.write_text(
            json.dumps(
                {"apple": "яблоко", "": "пусто", "book": "  ", "cat": "кошка"},
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        assert storage.load_words(str(path)) == {"apple": "яблоко", "cat": "кошка"}

    def test_load_converts_values_to_strings(self, tmp_path):
        path = tmp_path / "words.json"
        path.write_text('{"count": 5}', encoding="utf-8")
        assert storage.load_words(str(path)) == {"count": "5"}

    def test_load_oserror_returns_empty(self, tmp_path, capsys):
        path = tmp_path / "words.json"
        with mock.patch("storage.os.path.exists", return_value=True), \
                mock.patch("builtins.open", side_effect=OSError("нет доступа")):
            assert storage.load_words(str(path)) == {}
        assert "Не удалось прочитать" in capsys.readouterr().out


class TestSaveWords:
    def test_save_load_roundtrip(self, tmp_path):
        path = tmp_path / "words.json"
        words = {"apple": "яблоко", "cat": "кошка"}

        assert storage.save_words(str(path), words) is True
        assert storage.load_words(str(path)) == words

    def test_save_writes_readable_unicode(self, tmp_path):
        path = tmp_path / "words.json"
        storage.save_words(str(path), {"apple": "яблоко"})

        text = path.read_text(encoding="utf-8")
        assert "яблоко" in text  # ensure_ascii=False, без \\uXXXX

    def test_save_empty_dictionary(self, tmp_path):
        path = tmp_path / "words.json"
        assert storage.save_words(str(path), {}) is True
        assert storage.load_words(str(path)) == {}

    def test_save_creates_parent_directories(self, tmp_path):
        path = tmp_path / "nested" / "deep" / "words.json"
        assert storage.save_words(str(path), {"apple": "яблоко"}) is True
        assert storage.load_words(str(path)) == {"apple": "яблоко"}

    def test_save_overwrites_previous_content(self, tmp_path):
        path = tmp_path / "words.json"
        storage.save_words(str(path), {"apple": "яблоко"})
        storage.save_words(str(path), {"book": "книга"})
        assert storage.load_words(str(path)) == {"book": "книга"}

    def test_save_oserror_returns_false(self, tmp_path, capsys):
        path = tmp_path / "words.json"
        with mock.patch("builtins.open", side_effect=OSError("disk full")):
            assert storage.save_words(str(path), {"apple": "яблоко"}) is False
        assert "Ошибка записи" in capsys.readouterr().out
