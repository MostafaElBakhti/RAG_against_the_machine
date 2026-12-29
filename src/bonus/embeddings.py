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

    texts = [
        "How to install Python?",
        "Steps to set up Python.",
        "How to cook pizza?",
        "who is messi ?"
    ]

    embedding = model.encode(texts)

    print(embedding)
    # print(embedding.shape)
    # print(type(embedding))