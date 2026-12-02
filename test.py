import bm25s

retriever = bm25s.BM25.load(
    "data/processed/bm25",
    load_corpus=True
)
print(retriever.corpus)


