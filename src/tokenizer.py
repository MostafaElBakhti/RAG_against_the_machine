import bm25s
from bm25s.tokenization import Tokenized


def tokenize(texts: str | list[str]) -> Tokenized:
    """Tokenize text using BM25S default rules."""
    return bm25s.tokenize(texts)