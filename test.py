import bm25s

documents = [
    "gpu memory gpu",
    "python memory management",
    "gpu cache"
]

tokens = bm25s.tokenize(
    documents,
    return_ids=False,
    show_progress=False
)

retriever = bm25s.BM25()
retriever.index(tokens)

query = "GPU cache"

query_tokens = bm25s.tokenize(
    query,
    return_ids=False,
    show_progress=False
)

print(query_tokens)

results, scores = retriever.retrieve(
    query_tokens,
    k=2
)

print(results)
print(scores)

for doc_id, score in zip(results[0], scores[0]):
    print("Document ID:", doc_id)
    print("Text:", documents[doc_id])
    print("Score:", score)
    print("-" * 40)