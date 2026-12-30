from .embeddings import (
    load_embedding_model,
    load_semantic_index,
    semantic_search,
)
from src.models import MinimalSearchResults, StudentSearchResults
from src.bm25 import save_search_results
from src.validation import validate_k, validate_path, validate_query
from src.models import MinimalSource
from src.retrieval import load_dataset
from pathlib import Path
from tqdm import tqdm


def search_query(
    query: str,
    model,
    embeddings,
    metadata,
    k: int = 5,
) -> list[MinimalSource]:

    parent_ids = metadata["parent_ids"]

    query_embedding = model.encode(query)

    results = semantic_search(
        query_embedding,
        embeddings,
        parent_ids,
        k=k,
    )

    sources = []

    for parent_id, score in results:
        source = metadata["sources"][parent_id]
        sources.append(MinimalSource.model_validate(source))

    return sources

def search(
    query: str,
    k: int = 5,
    input_index_path: str = "data/processed/semantic_bge",
    output_path: str = "data/output/semantic/search.json",
) -> None:

    validate_query(query)
    validate_k(k)
    validate_path(input_index_path)
    validate_path(output_path)

    model = load_embedding_model()
    embeddings, metadata = load_semantic_index(input_index_path)

    sources = search_query(
        query, model, embeddings, metadata, k
    )

    result = MinimalSearchResults(
        question=query,
        retrieved_sources=sources,
    )

    response = StudentSearchResults(
        search_results=[result],
        k=k,
    )

    save_search_results(response, output_path)

    print(f"Results saved successfully: {output_path}")


def search_dataset(
    dataset_path: str,
    k: int = 5,
    save_directory: str = "data/output/semantic/UnansweredQuestions",
    input_index_path: str = "data/processed/semantic_bge",
) -> None:

    validate_k(k)
    validate_path(save_directory)
    validate_path(input_index_path)

    dataset = load_dataset(dataset_path)

    model = load_embedding_model()
    embeddings, metadata = load_semantic_index(input_index_path)

    search_results: list[MinimalSearchResults] = []

    for question in tqdm(dataset.rag_questions, desc="Semantic search"):

        sources = search_query(
            question.question,
            model,
            embeddings,
            metadata,
            k
        )

        result = MinimalSearchResults(
            question_id=question.question_id,
            question=question.question,
            retrieved_sources=sources,
        )
        search_results.append(result)

    response = StudentSearchResults(
        search_results=search_results,
        k=k
    )

    output_path = Path(save_directory) / Path(dataset_path).name
    save_search_results(response, str(output_path))
    print(f"Results saved successfully: {output_path}")


if __name__ == "__main__":
    model = load_embedding_model()

    embeddings, metadata = load_semantic_index(
        "data/processed/semantic_bge_test"
    )

    query = "How do I start an OpenAI-compatible server?"

    sources = search_query(
        query,
        model,
        embeddings,
        metadata,
        k=3,
    )

    for source in sources:
        print(source)
