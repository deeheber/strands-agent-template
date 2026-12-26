"""Tests for custom tools."""

import pytest

from src.tools.custom_tools import letter_counter, unit_converter


@pytest.mark.parametrize(
    "value,source,target,expected",
    [
        (100, "c", "f", 212),
        (32, "f", "c", 0),
        (1e308, "f", "c", 5.555555555555556e307),
        (1, "mi", "km", 1.609344),
        (1.609344, "km", "mi", 1),
        (1, "lb", "kg", 0.45359237),
        (0.45359237, "kg", "lb", 1),
        (12.5, " KM ", "km", 12.5),
    ],
)
def test_unit_converter(value, source, target, expected):
    assert unit_converter(value, source, target) == pytest.approx(expected)


@pytest.mark.parametrize(
    "value,source,target,message",
    [
        (1, "meters", "km", "Supported units"),
        (1, "km", "meters", "Supported units"),
        (1, "km", "kg", "different measurement categories"),
        (float("nan"), "c", "f", "Value must be finite"),
        (float("inf"), "km", "km", "Value must be finite"),
        (1e308, "c", "f", "Conversion result must be finite"),
        (1.2e308, "mi", "km", "Conversion result must be finite"),
        (1e308, "kg", "lb", "Conversion result must be finite"),
    ],
)
def test_unit_converter_rejects_invalid_conversion(value, source, target, message):
    with pytest.raises(ValueError, match=message):
        unit_converter(value, source, target)


@pytest.mark.parametrize(
    "word,letter,expected",
    [
        ("hello", "l", 2),
        ("Hello", "h", 1),
        ("hello", "H", 1),
        ("hello", "x", 0),
        ("a.b", ".", 1),
    ],
)
def test_letter_counter(word, letter, expected):
    assert letter_counter(word, letter) == expected


@pytest.mark.parametrize("letter", ["", "ll"])
def test_letter_counter_rejects_non_single_character(letter):
    with pytest.raises(ValueError, match="must be a single character"):
        letter_counter("hello", letter)
