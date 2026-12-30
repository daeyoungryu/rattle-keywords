import random
import re
import string

import pytest
from flashtext import KeywordProcessor
from rattle_keywords import extract_keywords


def check(words, text):
    processor = KeywordProcessor(case_sensitive=True)
    for term in words:
        processor.add_keyword(term)
    matches = extract_keywords((iter(words), text))
    assert matches == processor.extract_keywords(text)
    allowed = set(words)
    assert matches == [s for s in re.findall("\\w+", text, re.ASCII) if s in allowed]


def test_overlaps_and_repeats():
    words = ["Job", "J", "Job_A", "Job", "_", "3"]
    text = "job Job/A:Job_A 3 _ Job. Job_ _Job JobA xJob Job"
    assert extract_keywords((words, text)) == ["Job", "Job_A", "3", "_", "Job", "Job"]
    check(words, text)


def test_alphabet_and_all_separators():
    alphabet = string.ascii_letters + string.digits + "_"
    check(list(alphabet), " ".join(alphabet))
    check(["a", "z", "_"], " ".join(("a" + chr(k) + "z" for k in range(128))))


@pytest.mark.parametrize("size", [0, 1, 2, 3, 4, 5, 63, 64])
def test_trailing_word(size):
    check(["x" * max(1, size)], "x" * size)


def test_empty_dictionary():
    assert extract_keywords(([], "nothing here")) == []


def test_random_case():
    rng = random.Random(614)
    words = ["a", "alpha", "ALPHA", "alpha1", "al", "0", "_", "A0_1"]
    pool = words + ["al_", "alpha_a", "A", "_A0_1", "1_0", "none", "Z"]
    text = "".join(
        (
            rng.choice(pool) + rng.choice(["", "-", " ", ",", "!", "\n", "\t", "\x00"])
            for _ in range(7000)
        )
    )
    check(words, text)


@pytest.mark.parametrize(
    "case",
    [
        ([""], "abc"),
        (["a b"], ""),
        (["a-b"], "a-b"),
        (["한"], "x"),
        (["a"], "한"),
        (["z" * 65], "z"),
        (["z"] * 8193, "z"),
        (["a" * 64] * 1025, "a"),
        (["x"], "a" * (4 * 1024 * 1024 + 1)),
    ],
)
def test_values(case):
    with pytest.raises(ValueError):
        extract_keywords(case)


@pytest.mark.parametrize("case", [("word", "word"), ([True], "a"), (["word"], b"word")])
def test_types(case):
    with pytest.raises(TypeError):
        extract_keywords(case)


def test_reject_foreign_operation():
    import struct

    import pytest
    import rattle_keywords as local

    with pytest.raises(local.InvalidInput):
        local._send(bytearray(struct.pack("<III", 9999, 0, 0)))
