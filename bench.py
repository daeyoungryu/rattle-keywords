"""FlashText keyword extraction with 128 dictionary terms and 8 or 100,000 tokens."""

import re
from random import Random

from flashtext import KeywordProcessor


def inputs(small: bool):
    rng = Random(9085)
    words = [f"job_{k:04d}" for k in range(128)]
    tokens = [f"job_{rng.randrange(640):04d}" for _ in range(8 if small else 100_000)]
    return words, " ".join(tokens)


def reference(data):
    keywords, text = data
    processor = KeywordProcessor(case_sensitive=True)
    for word in keywords:
        processor.add_keyword(word)
    return processor.extract_keywords(text)


def baseline(data):
    keywords, text = data
    allowed = set(keywords)
    return [word for word in re.findall(r"\w+", text, re.ASCII) if word in allowed]


if __name__ == "__main__":
    from statistics import median
    from time import perf_counter_ns

    import pytest
    from rattle_keywords import extract_keywords

    for small in (True, False):
        data = inputs(small)
        expected = reference(data)
        funcs = [reference, extract_keywords] + [
            globals()[key] for key in ["other", "baseline"] if key in globals()
        ]
        times = {f.__name__: [] for f in funcs}
        for i in range(13):
            for f in funcs if i % 2 else reversed(funcs):
                t = perf_counter_ns()
                answer = f(data)
                ms = (perf_counter_ns() - t) / 1e6
                if answer != expected:
                    assert answer == pytest.approx(expected, abs=1e-12, rel=1e-12)
                if i:
                    times[f.__name__].append(ms)
        print(
            "small" if small else "large",
            "median ms",
            {key: median(vals) for key, vals in times.items()},
        )
