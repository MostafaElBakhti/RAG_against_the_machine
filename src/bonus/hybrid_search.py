

from src.retrieval import load_index
from src.validation import validate_k, validate_query, validate_path
from src.bm25 import bm25_search, retrieve_sources
from .embeddings import load_embedding_model, semantic_search, load_semantic_index
from src.models import MinimalSearchResults, StudentSearchResults
from src.bm25 import save_search_results

def rrf_algo(bm25_result , semantic_result, k = 5) -> list[tuple]:

    rrf_scores = {}

    for results in (bm25_result, semantic_result):
        for rank, (parent_id, _) in enumerate(results, start=1):
            score = 1 / (60 + rank)
            rrf_scores[parent_id] = rrf_scores.get(parent_id, 0) + score
    results = list(rrf_scores.items())
    results.sort(key=lambda item : item[1], reverse=True)
    return results[:k]

# bm25_result = [(10, 25.4), (7, 18.2), (3, 12.1), (77, 13)]
# semantic_result = [(7, 0.95), (3, 0.87), (10, 0.76)]

# print(rrf_algo(bm25_result, semantic_result, 3))


def hybrid_search(
    query: str,
    k: int ,
    bm25_index_path: str,
    semantic_index_path: str,
    output_path: str
):
    validate_query(query)
    validate_k(k)
    validate_path(bm25_index_path)
    validate_path(semantic_index_path)
    validate_path(output_path)

    bm25_index = load_index(bm25_index_path)
    child_embeddings, metadata = load_semantic_index(semantic_index_path)

    query_embedding = load_embedding_model().encode(query)
    bm25_result = bm25_search(query , bm25_index.scores ,k )
    semantic_result = semantic_search(query_embedding , child_embeddings , metadata["parent_ids"] , k )


    hybrid_results = rrf_algo(
        bm25_result=bm25_result, 
        semantic_result=semantic_result,
        k=k
        )

    sources = retrieve_sources(hybrid_results, bm25_index)
    # print(f"\n\n\n")
    # print(source[0].model_dump())
    # print(f"\n\n\n")
    # # print(hybrid_results[:k])

    result = MinimalSearchResults(
        question=query,
        retrieved_sources=sources
    )

    response = StudentSearchResults(
        search_results=[result],
        k=k
    )
    save_search_results(response, output_path)
    print(f"Hybrid search results saved to {output_path}")

    


if __name__ == "__main__":
    hybrid_search(
        query="How do I start an OpenAI-compatible server?",
        k=5,
        bm25_index_path="data/processed/custom_bm25/index.json",
        semantic_index_path="data/processed/semantic_bge",
        output_path="data/output/hybrid/search.json"
    )