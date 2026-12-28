from sentence_transformers import SentenceTransformer


def load_embedding_model() -> SentenceTransformer:
    model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2",
        device="cpu"
    )
    return model

if __name__ == "__main__":
    model = load_embedding_model()
    print(model)

    text = "How to install Python?"

    embedding = model.encode(text)

    print(embedding)
    print(embedding.shape)
    print(type(embedding))