"""Тесты бизнес-логики словаря: dictionary.py (без консоли и файлов)."""
import pytest

import dictionary


class TestNormalize:
    @pytest.mark.parametrize("raw,expected", [
        ("  Apple ", "apple"),
        ("КОШКА", "кошка"),
        ("apple", "apple"),
        ("", ""),
        ("   ", ""),
    ])
    def test_normalize(self, raw, expected):
        assert dictionary.normalize(raw) == expected


class TestAddWord:
    def test_add_new_word(self, sample_words):
        assert dictionary.add_word(sample_words, "dog", "собака") == "added"
        assert sample_words["dog"] == "собака"
        assert len(sample_words) == 5

    def test_add_normalizes_word_and_translation(self):
        words = {}
        assert dictionary.add_word(words, "  Cat ", " КошКА ") == "added"
        assert words == {"cat": "кошка"}

    def test_add_to_empty_dictionary(self):
        words = {}
        assert dictionary.add_word(words, "apple", "яблоко") == "added"
        assert words == {"apple": "яблоко"}

    def test_update_existing_word(self, sample_words):
        assert dictionary.add_word(sample_words, "apple", "груша") == "updated"
        assert sample_words["apple"] == "груша"
        assert len(sample_words) == 4

    def test_update_is_case_insensitive(self, sample_words):
        assert dictionary.add_word(sample_words, "APPLE", "груша") == "updated"
        assert sample_words["apple"] == "груша"
        assert "APPLE" not in sample_words

    @pytest.mark.parametrize("word,translation", [
        ("", "кошка"),
        ("   ", "кошка"),
        ("cat", ""),
        ("cat", "   "),
        ("", ""),
    ])
    def test_add_empty_data_is_rejected(self, sample_words, word, translation):
        before = dict(sample_words)
        assert dictionary.add_word(sample_words, word, translation) == "empty"
        assert sample_words == before


class TestRemoveWord:
    def test_remove_existing(self, sample_words):
        assert dictionary.remove_word(sample_words, "cat") is True
        assert "cat" not in sample_words

    def test_remove_normalizes_query(self, sample_words):
        assert dictionary.remove_word(sample_words, "  CAT ") is True
        assert "cat" not in sample_words

    def test_remove_missing_word(self, sample_words):
        assert dictionary.remove_word(sample_words, "dog") is False
        assert len(sample_words) == 4

    def test_remove_from_empty_dictionary(self):
        assert dictionary.remove_word({}, "apple") is False

    def test_remove_empty_query(self, sample_words):
        assert dictionary.remove_word(sample_words, "   ") is False
        assert len(sample_words) == 4


class TestFindWords:
    def test_find_by_word_substring(self, sample_words):
        assert dictionary.find_words(sample_words, "app") == [("apple", "яблоко")]

    def test_find_by_translation_substring(self, sample_words):
        assert dictionary.find_words(sample_words, "кош") == [("cat", "кошка")]

    def test_find_is_case_insensitive(self, sample_words):
        assert dictionary.find_words(sample_words, "APP") == [("apple", "яблоко")]
        assert dictionary.find_words(sample_words, "ЯБЛ") == [("apple", "яблоко")]

    def test_find_results_are_sorted(self, sample_words):
        assert dictionary.find_words(sample_words, "a") == [
            ("apple", "яблоко"),
            ("cat", "кошка"),
        ]

    def test_find_missing_word(self, sample_words):
        assert dictionary.find_words(sample_words, "zzz") == []

    @pytest.mark.parametrize("query", ["", "   "])
    def test_find_empty_query(self, sample_words, query):
        assert dictionary.find_words(sample_words, query) == []

    def test_find_in_empty_dictionary(self):
        assert dictionary.find_words({}, "apple") == []

    def test_find_single_element(self):
        words = {"apple": "яблоко"}
        assert dictionary.find_words(words, "apple") == [("apple", "яблоко")]
        assert dictionary.find_words(words, "book") == []


class TestSortedItems:
    def test_sorted_items_empty(self):
        assert dictionary.sorted_items({}) == []

    def test_sorted_items_single(self):
        assert dictionary.sorted_items({"apple": "яблоко"}) == [("apple", "яблоко")]

    def test_sorted_items_are_sorted_by_word(self, sample_words):
        result = dictionary.sorted_items(sample_words)
        assert [word for word, _ in result] == ["apple", "book", "cat", "house"]
