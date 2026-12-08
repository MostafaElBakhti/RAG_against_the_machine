import bm25s

# def bm25_algo(documents: list[str]) -> bm25s.BM25:
#     """Build and return a BM25 index."""
#     tokens = bm25s.tokenize(documents)
    
#     retriever = bm25s.BM25()
#     retriever.index(tokens)
    
#     print("BM25 index created successfully")
#     print("Indexed documents:", retriever.scores["num_docs"])
#     print("Vocabulary size:", len(retriever.vocab_dict))
    
#     return retriever
from collections import Counter
tokens = [
    [ 'gpu' ,'contributing', 'align', 'vllm'],
    ['everyone', 'width', 'vllm', 'gpu'],
    ['everyone', 'width', 'vllm']
]

def bm25_indexing(tokens: list[list[str]]):
    term_frequencies = [dict(Counter(chunk)) for chunk in tokens]
    [
        {'gpu': 1, 'contributing': 1, 'align': 1, 'vllm': 1},
        {'everyone': 1, 'width': 1, 'vllm': 1, 'gpu': 1},
        {'everyone': 1, 'width': 1, 'vllm': 1}
    ]
    document_lengths = [len(chunk) for chunk in tokens]
    # print(term_frequencies)
    # print(document_lengths)
    
    document_frequencies = {}
    for chunk in tokens:
        for token in set(chunk):
            document_frequencies[token] = (
                document_frequencies.get(token,0) + 1
            )
    document_count = len(tokens)
    print(document_frequencies)
    avgdl = (sum(document_lengths)) / document_count 
    print(f"idf {avgdl}")
    
    # for token, frequencie in term_frequencies:
        
    
bm25_indexing(tokens)