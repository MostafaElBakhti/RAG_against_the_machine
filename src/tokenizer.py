import bm25s


def tokenize(text: str) -> list[str]:
    """Tokenize text using BM25S defaults."""
    return bm25s.tokenize(
        text,
        return_ids=False,
        show_progress=False,
    )