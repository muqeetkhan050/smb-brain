import pytest

from smb_brain.chunking import chunk_text


def test_small_example():
    assert chunk_text("abcdefghij", size=4, overlap=1) == ["abcd", "defg", "ghij"]


def test_short_text_is_one_chunk():
    assert chunk_text("hello", size=10, overlap=2) == ["hello"]


def test_empty_text_gives_no_chunks():
    assert chunk_text("", size=10, overlap=2) == []


def test_no_chunk_is_bigger_than_size():
    chunks = chunk_text("x" * 2500, size=1000, overlap=200)
    assert all(len(chunk) <= 1000 for chunk in chunks)


def test_overlap_must_be_smaller_than_size():
    with pytest.raises(ValueError):
        chunk_text("abc", size=5, overlap=5)
