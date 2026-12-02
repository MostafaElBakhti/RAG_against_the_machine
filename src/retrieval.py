import bm25s
from .tokenizer import tokenize


def search(query: str, k: int = 5) -> None:
    """Retrieve the top-k relevant chunks."""

    if not query.strip():
        print("Error: query cannot be empty")
        return

    if k <= 0:
        print("Error: k must be positive")
        return

    retriever = bm25s.BM25.load(
        "data/processed/bm25",
        load_corpus=True
    )

    if k > retriever.scores["num_docs"]:
        print("Error: k exceeds the number of indexed documents")
        return

    query_tokens = tokenize(query)

    results, scores = retriever.retrieve(
        query_tokens,
        k=k
    )

    for result, score in zip(results[0], scores[0]):
        print("Text:", result["text"])
        print("Source:", result["source"])
        print("Score:", score)
        print("*" * 50)