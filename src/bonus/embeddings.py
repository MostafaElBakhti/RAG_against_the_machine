from sentence_transformers import SentenceTransformer
import numpy as np
from pathlib import Path
from src.chunker import collect_chunks
from src.models import Chunk, MinimalSource
import json 
from .semantic_chunker import build_children, count_tokens
import time




def load_embedding_model() -> SentenceTransformer:
    model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2",
        device="cpu"
    )
    return model


def cosine_similarity(a, b):
    return np.dot(a, b) / (
        np.linalg.norm(a) * np.linalg.norm(b)
    )

def semantic_search(
    query_embedding,
    child_embeddings,
    parent_ids,
    k: int = 5
):
    parent_scores = {}

    for child_id, child_embedding in enumerate(child_embeddings):
        score = cosine_similarity(
            query_embedding,
            child_embedding
        )

        parent_id = parent_ids[child_id]

        if parent_id not in parent_scores:
            parent_scores[parent_id] = float(score)

        elif score > parent_scores[parent_id]:
            parent_scores[parent_id] = float(score)

    results = list(parent_scores.items())

    results.sort(key=lambda item: item[1], reverse=True)

    return results[:k]


def save_semantic_index(chunks, child_embeddings, parent_ids, directory: str):
    path = Path(directory)
    path.mkdir(parents=True, exist_ok=True)

    np.save(path / "embeddings.npy", child_embeddings)

    metadata = {
        "model_name": "sentence-transformers/all-MiniLM-L6-v2",
        "parent_ids": parent_ids,
        "sources": [
            chunk.source.model_dump()
            for chunk in chunks
        ],
    }

    (path / "metadata.json").write_text(
        json.dumps(metadata, indent=4 ),
        encoding="utf-8"
    )


def load_semantic_index(directory: str):
    path = Path(directory)

    embeddings = np.load(
        path / "embeddings.npy",
        allow_pickle=False
    )
    metadata = json.loads(
        (path / "metadata.json").read_text(encoding="utf-8")
    )

    return embeddings, metadata


def semantic_index(
    max_chunk_size: int = 2000,
    raw_directory: str = "data/raw",
    output_directory: str = "data/processed/semantic"
) -> None:

    chunks = collect_chunks(raw_directory, max_chunk_size)

    if not chunks:
        raise ValueError("No chunks found.")

    model = load_embedding_model()

    child_texts, parent_ids = build_children(model, chunks)


    start = time.perf_counter()
    child_embeddings = model.encode(
        child_texts,
        batch_size=128,
        show_progress_bar=True,
    )
    end = time.perf_counter()
    print(f"Encoding time: {end - start:.2f} seconds")
    print(f"Embeddings shape: {child_embeddings.shape}")

    save_semantic_index(
        chunks,
        child_embeddings,
        parent_ids,
        output_directory,
    )


if __name__ == "__main__":
    semantic_index(
        raw_directory="data/raw/vllm-0.10.1/docs/getting_started",
        output_directory="data/processed/semantic_test",
    )