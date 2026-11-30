# import bm25s

# documents = [
#     "gpu memory gpu",
#     "python memory management",
#     "gpu cache"
# ]

# tokens = bm25s.tokenize(
#     documents,
#     return_ids=False,
#     show_progress=False
# )

# retriever = bm25s.BM25()
# retriever.index(tokens)

# query = "GPU cache"

# query_tokens = bm25s.tokenize(
#     query,
#     return_ids=False,
#     show_progress=False
# )

# print(query_tokens)

# results, scores = retriever.retrieve(
#     query_tokens,
#     k=2
# )

# print(results)
# print(scores)

# for doc_id, score in zip(results[0], scores[0]):
#     print("Document ID:", doc_id)
#     print("Text:", documents[doc_id])
#     print("Score:", score)
#     print("-" * 40)


import bm25s

# documents = [
#     "gpu memory gpu",
#     "python memory management",
#     "gpu cache"
# ]

# tokens = bm25s.tokenize(documents)
# # tokens = bm25s.tokenize(documents,return_ids=False,show_progress=False)


# retriever = bm25s.BM25()
# retriever.index(tokens)

# token_id = retriever.vocab_dict["gpu"]

# # print(tokens)
# print(token_id)
# print(retriever.scores)
# start = retriever.scores["indptr"][token_id]
# end = retriever.scores["indptr"][token_id + 1]
# print(retriever.scores["data"][start:end])
# # print(retriever.vocab_dict)
# # print(retriever.scores)



documents = [
    "The GPU is responsible for parallel computation. "
    "GPU memory stores tensors, model weights, and intermediate "
    "results. Efficient GPU memory management improves performance.",

    "Python uses automatic memory management to allocate and "
    "release objects. The Python garbage collector removes "
    "unused objects and helps prevent memory leaks.",

    "GPU cache is a small and fast memory component that stores "
    "frequently accessed data. The cache reduces memory latency "
    "and improves GPU computation speed.",

    "The CPU executes instructions and manages system processes. "
    "Unlike a GPU, the CPU is optimized for sequential tasks "
    "and complex control flow."
]
# [0 , 2 , 0 , 1 , 1 , 1 , 2]
#  0   1   2   3   4   5   6  7
#   0 , 2 , 4 , 5 , 6 , 7
tokens = bm25s.tokenize(documents)

retriever = bm25s.BM25()
retriever.index(tokens)

token_id = retriever.vocab_dict['gpu']
start = retriever.scores['indptr'][token_id]
end = retriever.scores['indptr'][token_id + 1]

doc_ids = retriever.scores['indices'][start:end]
scores = retriever.scores['data'][start:end]

# print(doc_ids)
# print(scores)

# for doc_id , score in zip(doc_ids, scores):
#     print(documents[doc_id], score)
    
    
query = "How does GPU cache improve memory performance?"
query_tokens = bm25s.tokenize(query)
# print(query_tokens)

results , _scores = retriever.retrieve(query_tokens, k=3)

# print(results)
# print(_scores)

# print(retriever.scores['data'][results])

for test1 , test2 in zip(results[0], _scores[0]):
    print(documents[test1])
    print(test2)