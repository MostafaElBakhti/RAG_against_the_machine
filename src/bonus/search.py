from .embeddings import (
    load_embedding_model,
    load_semantic_index,
    semantic_search,
)


if __name__ == "__main__":
    model = load_embedding_model()

    embeddings , metadata = load_semantic_index(
        "data/processed/semantic"
    )

    query = "How do I start an OpenAI-compatible server?"
    query_embedding = model.encode(query)
    results = semantic_search(
        query_embedding,
        embeddings,
        k=3,
    )

    for chunk_id, score in results:
        source = metadata["sources"][chunk_id]

        print(f"Score: {score:.3f}")
        print(source)