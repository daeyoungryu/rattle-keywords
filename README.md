# rattle-keywords

Find exact case-sensitive words in ASCII text. The input is a pair containing
an iterable of keywords and one text string. Matches retain their original order
and repeated occurrences. Duplicate dictionary entries give one hit per match.

```python
from rattle_keywords import extract_keywords

terms = ["job", "job_1", "OK"]
assert extract_keywords((terms, "job_1: OK job_10 ok job")) == ["job_1", "OK", "job"]
```

A word consists of ASCII letters, decimal digits and underscores. Every other
ASCII character separates words. The supported FlashText subset excludes
multiword phrases, case folding, aliases and custom boundaries. Text may
contain up to 4 MiB of ASCII. A dictionary may contain up to 8,192 entries
of 1 to 64 characters and 65,536 keyword characters in total.

The checked helper maps ASCII word characters to distinct trie slots and
other values to a separator. Tests check whole-word matching, punctuation,
prefixes and final tokens against FlashText and Python regular expressions.

The benchmark builds a 128-term dictionary on each call and scans 8 or
100,000 space-separated tokens. The reference uses FlashText in case-sensitive
mode. A separate standard-library comparison filters ASCII word tokens with a set.

## Install

Use Python 3.10 or newer on Linux x86-64 with AVX2. For a source build, install the [pinned rattleup toolchain](https://github.com/mikamika06/rattleup/releases/tag/rattle-3237c1496) and put its `bin` directory on PATH. The expected SHA-256 of `rattle-x86_64-linux.tar.zst` is `71fce15c5c67b74e81a5236d9e5d1a3018adb6ad7244cd82bafa6cd810b3d78f`. Use the compiler and standard library from this same unofficial distribution.

From this directory in a virtual environment, run

```sh
python -m pip install .
```

The wheel contains a dedicated worker and its notices. It requires neither the compiler nor any other Python package at runtime. Use batches of trusted local data. Each call that reaches the worker starts a fresh process. Small inputs can be faster in Python.

## Test

The test extra installs reference implementations. Use CPython 3.12 for these tests. Some reference libraries require a newer version than the runtime minimum.

```sh
python -m pip install '.[test]'
python -I -m pytest --import-mode=importlib -q test_api.py
```

The compiler checks 9 local postconditions in `main.rt`. The contracts apply to the annotated helpers. Tests cover the surrounding algorithm, Python conversion and worker protocol. The build runs `rattle-run --proved --release`. A successful build does not establish end-to-end correctness.

Run `python -I bench.py` after installing the test dependencies to compare the reference and installed worker on both bundled inputs. Each timed call includes the Python adapter and process startup.

This standalone distribution uses the binary protocol of [rattle-seqmetrics](https://github.com/daeyoungryu/rattle-seqmetrics/tree/d42950976fb83b676985e085d0d16c4b4dd2bd37). It has its own source, distribution name and executable. The project source is MIT licensed. Bundled runtime components retain their own notices.

## Runtime attribution

Rattle  
Copyright 2026 Anthropic PBC

This product includes software developed at Anthropic PBC.
