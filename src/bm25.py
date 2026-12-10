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
import math
from src.tokenizer import tokenize


tokens = [
    [ 'gpu' ,'contributing', 'align', 'vllm'],
    ['everyone', 'width', 'vllm', 'gpu'],
    ['everyone', 'width', 'vllm']
]

def bm25_indexing(tokens: list[list[str]]):
    term_fr = [dict(Counter(item)) for item in tokens]
    # print(term_fr)
    document_frequencies = {}
    for doc in tokens:
        for token in set(doc):
            document_frequencies[token] = (
                document_frequencies.get(token, 0) + 1
            )

    # print(document_frequencies)
    document_lengths = [ len(chunk) for chunk in tokens ]
    document_count = len(tokens)

    avgdl = sum(document_lengths) / document_count if document_count else 0

    # IDF measures how rare a word is across documents.
    idf = {}
    for token , df in document_frequencies.items():
        idf[token] = math.log(
            1 + (document_count - df + 0.5) / (df + 0.5)
        )
    # print(idf)



    # /******************************
    k1 = 1.5
    b = 0.75
    results = {}

    for index, token_counts in enumerate(term_fr):
        doc_length = document_lengths[index]

        for token, tf in token_counts.items():

            score = idf[token] * (
                tf * (k1 + 1)
                / (tf + k1 * (1 - b + b * doc_length / avgdl))
            )
            if token not in results:
                results[token] = {}
            results[token][index] = score

    # print(f"score {results}")
    return results


def bm25_search(query , index) :
    query_tokens = tokenize(query)
    print(query_tokens)
    document_scores = {}
    for idx ,token in enumerate(query_tokens):
        if token in index:
            for id ,score in index[token].items():
                print(id , score)


    
index = bm25_indexing(tokens)
query = "GPU width"

bm25_search(query,index)































    # term_frequencies = [dict(Counter(chunk)) for chunk in tokens]
    # [
    #     {'gpu': 1, 'contributing': 1, 'align': 1, 'vllm': 1},
    #     {'everyone': 1, 'width': 1, 'vllm': 1, 'gpu': 1},
    #     {'everyone': 1, 'width': 1, 'vllm': 1}
    # ]
    # document_lengths = [len(chunk) for chunk in tokens]
    # # print(term_frequencies)
    # # print(document_lengths)
    
    # document_frequencies = {}
    # for chunk in tokens:
    #     for token in set(chunk):
    #         document_frequencies[token] = (
    #             document_frequencies.get(token,0) + 1
    #         )
    # document_count = len(tokens)
    # print(document_frequencies)
    # avgdl = (sum(document_lengths)) / document_count 
    # print(f"idf {avgdl}")