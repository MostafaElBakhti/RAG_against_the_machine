from sentence_transformers import SentenceTransformer
import numpy as np
from pathlib import Path
from src.chunker import markdown_chunks
from src.models import Chunk, MinimalSource
import json 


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

def semantic_search(query_embedding, chunk_embeddings, k: int = 5):
    results = []
    for chunk_id, chunk_embedding in enumerate(chunk_embeddings):
        score = cosine_similarity(query_embedding, chunk_embedding)
        results.append((chunk_id, float(score)))
    results.sort(key=lambda item: item[1], reverse=True)

    return results[:k]

def save_semantic_index(chunks, embeddings, directory: str):
    path = Path(directory)
    path.mkdir(parents=True, exist_ok=True)

    np.save(path / "embeddings.npy", embeddings)

    metadata = {
        "model_name": "sentence-transformers/all-MiniLM-L6-v2",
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


if __name__ == "__main__":
    model = load_embedding_model()
    path = Path(
        "data/raw/vllm-0.10.1/docs/getting_started/quickstart.md"
    )

    content = path.read_text(encoding="utf-8")

    ranges = markdown_chunks(content, max_chunk_size=1000)

    chunks = []

    for start, end in ranges:
        chunk = Chunk(
            text=content[start:end],
            source=MinimalSource(
                file_path=path.as_posix(),
                first_character_index=start,
                last_character_index=end,
            ),
        )
        chunks.append(chunk)

    texts = [
        "Install Python.",   # texts[0]
        "Cook pasta.",       # texts[1]
        "Start a server.",   # texts[2]
    ]

    texts = [chunk.text for chunk in chunks]
    chunk_embeddings = model.encode(texts)

    save_semantic_index(
        chunks, 
        chunk_embeddings,
        "data/processed/semantic"
        )


    query = "How do I start an OpenAI-compatible server?"
    query_embeddings = model.encode(query)




    results = semantic_search(
        query_embedding=query_embeddings,
        chunk_embeddings=chunk_embeddings,
        k = 3
    )

    for chunk_id, score in results:
        chunk = chunks[chunk_id]

        print(f"\nScore: {score:.3f}")
        print(chunk.source)
        print(chunk.text)