def chunk_text(text: str, size: int = 1000, overlap: int = 200) -> list[str]:
    """Split text into chunks of `size` characters, each overlapping the previous by `overlap`."""
    if overlap >= size:
        raise ValueError("overlap must be smaller than size")

    chunks = []
    start = 0

    while start < len(text):
        end = start + size
        chunks.append(text[start:end])

        if end >= len(text):
            break

        start = start + (size - overlap)

    return chunks