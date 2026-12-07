import bm25s
from bm25s.tokenization import Tokenized
import re

# def tokenize(texts: str | list[str]) -> Tokenized:
#     """Tokenize text using BM25S default rules."""
#     return bm25s.tokenize(texts)

# def tokenize(text) -> list[str]:
#     return re.findall( r"\w{2,}", text.lower())

def tokenize(text: str) -> list[str]:
    tokens: list[str] = []

    for word in re.findall(r"\w+", text):
        full = word.lower()
        tokens.append(full)

        # HTTPServer → HTTP_Server
        split = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1_\2", word)

        # getUser → get_User
        split = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", split)

        parts = split.lower().split("_")

        # Avoid counting an unsplit word twice.
        tokens.extend(part for part in parts if part and part != full)

    return tokens

text = "hello world again , 1 "

print(tokenize(text))