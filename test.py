import bm25s
from src.tokenizer import tokenize

documents = [
    "GPU memory management",
    "Python threading",
    "GPU cache allocation"
]

tokenized_corpus = [
    tokenize(document) for document in documents
]

print(tokenized_corpus)

retriever = bm25s.BM25()

retriever.index(tokenized_corpus)

print("Index created successfully")