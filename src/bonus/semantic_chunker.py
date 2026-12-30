from sentence_transformers import SentenceTransformer

def count_tokens(model: SentenceTransformer, text: str) -> int:
    tokens = model.tokenizer.encode(
        text,
        truncation=False,
        add_special_tokens=True
    )

    return len(tokens)

def split_parent_chunk(
        model: SentenceTransformer,
        text: str
) -> list[str]:

    token_count = count_tokens(model, text)

    # Keep the 256-token retrieval threshold even when the encoder supports more.
    if token_count <= 256:
        return [text]

    encoded = model.tokenizer(
        text,
        add_special_tokens=False,
        truncation=False,
        return_offsets_mapping=True
    )

    offsets = encoded["offset_mapping"]
    # print(offsets)

    children = []
    max_tokens = 240
    for i in range(0, len(offsets), max_tokens):
        start = offsets[i][0]

        if i + max_tokens < len(offsets):
            end = offsets[i + max_tokens][0]
        else: 
            end = len(text)

        child_text = text[start:end]
        children.append(child_text)

    return children 

def build_children(model, chunks):

    child_texts = []
    parent_ids = []

    for parent_id, chunk in enumerate(chunks):
        children = split_parent_chunk(model, chunk.text)  ## list of child

        for child in children:
            child_texts.append(child)
            parent_ids.append(parent_id)

    return child_texts, parent_ids

if __name__ == "__main__":
    from .embeddings import load_embedding_model

    model = load_embedding_model()

    text = "How do I install Python?" * 100
    split_parent_chunk(model, text)

    # print(count_tokens(model, text))
    # print(model.max_seq_length)
