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
from src.models import BM25Index, StudentSearchResults
from pathlib import Path
from src.models import MinimalSource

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


def bm25_search(query , scores, k: int = 5) -> list[tuple[int, float]] :
    query_tokens = tokenize(query)
    # print(query_tokens)
    document_scores = {}
    for token in query_tokens:
        if token in scores:
            for document_id ,score in scores[token].items():
                document_scores[document_id] = (
                    document_scores.get(document_id, 0) + score
                )
    
    document_scores_list = list(document_scores.items())
    
    sorted_document_scores = sorted(
        document_scores_list,
        key=lambda item: item[1],
        reverse=True)
    return sorted_document_scores[:k]


# gpu      id     score
# {'gpu': {0: 0.4515318708910997, 1: 0.4515318708910997}
    


def save_index(index: BM25Index, index_path: str) -> None:
    """Save the BM25 index to a JSON file."""
    path = Path(index_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        f.write(index.model_dump_json(indent=4))



def retrieve_sources(
    results: list[tuple[int, float]],
    index: BM25Index
) -> list[MinimalSource]:
    """Convert ranked document IDs into source locations."""
    retrieved_sources: list[MinimalSource] = []

    for document_id, _ in results:
        source = index.sources[document_id]
        retrieved_sources.append(source)

    return retrieved_sources


def load_index(index_path: str) -> BM25Index:

    path = Path(index_path)
    content = path.read_text(encoding="utf-8")
    return BM25Index.model_validate_json(content)


def save_search_results(
    results: StudentSearchResults,
    output_path: str
) -> None:
    """Save the search results to a JSON file."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        f.write(results.model_dump_json(indent=4))






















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