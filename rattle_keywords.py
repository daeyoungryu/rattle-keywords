"""Find case-sensitive ASCII whole-word keywords."""

from __future__ import annotations

import os
import struct
import subprocess
from collections.abc import Iterable
from pathlib import Path

_MAX_BYTES = 16 * 1024 * 1024


class InvalidInput(RuntimeError):
    """An input record failed validation in the worker."""


def _engine() -> Path:
    path = os.getenv("RATTLE_KEYWORDS_BIN")

    if path:
        return Path(path).resolve()
    name = "_rattle_keywords_data"
    binary = Path(__file__).with_name(name) / "worker"
    if not binary.is_file():
        from importlib.metadata import distribution

        binary = Path(distribution("rattle-keywords").locate_file(name)) / "worker"
    return binary


def _send(request: bytearray) -> bytes:
    if not request:
        return b""
    binary = _engine()
    if not binary.is_file():
        raise FileNotFoundError("Install the wheel or set RATTLE_KEYWORDS_BIN")
    run = subprocess.run(
        [str(binary)], check=False, input=request, capture_output=True, timeout=120
    )
    if run.returncode == 2:
        raise InvalidInput("Rattle worker failed with exit code 2")
    if run.returncode:
        raise RuntimeError(f"Rattle worker failed with exit code {run.returncode}")
    return run.stdout


def extract_keywords(data: tuple[Iterable[str], str]) -> list[str]:
    """Return complete dictionary words in text order, including repeat hits."""
    keywords, text = data
    if isinstance(keywords, (str, bytes)) or not isinstance(text, str):
        raise TypeError("Expected (iterable of words, text string)")
    if len(text) > 4 * 1024 * 1024 or not text.isascii():
        raise ValueError("Expected ASCII text up to 4 MiB")

    request = bytearray(12)
    words = []
    letters = 0
    for word in keywords:
        if not isinstance(word, str):
            raise TypeError("Each keyword must be a string")
        if not 1 <= len(word) <= 64 or not word.isascii():
            raise ValueError("Keywords must be 1 to 64 ASCII word characters")
        letters += len(word)
        if len(words) >= 8192 or letters > 65_536:
            raise ValueError("At most 8,192 words and 65,536 total keyword characters")
        words.append(word)
        request.extend(struct.pack("<I", len(word)))
        request.extend(word.encode("utf-32-le"))

    if not words:
        return []
    n = len(request) // 4 - 3
    m = (len(text) + 3) // 4
    if len(request) + m * 4 > _MAX_BYTES:
        raise ValueError("Keyword batch exceeds 16 MiB")
    struct.pack_into("<III", request, 0, 25, n, m)
    request.extend(text.encode("ascii"))
    request.extend(bytes(m * 4 - len(text)))
    try:
        result = _send(request)
    except InvalidInput as exc:
        raise ValueError(
            "Use only ASCII letters, digits or underscores in keywords"
        ) from exc
    if len(result) % 4 or len(result) // 4 > (len(text) + 1) // 2:
        raise RuntimeError("Unexpected keyword response length")
    try:
        return [words[i] for (i,) in struct.iter_unpack("<I", result)]
    except IndexError as exc:
        raise RuntimeError("Unexpected keyword index") from exc


__all__ = ["extract_keywords"]
