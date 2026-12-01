import bm25s

def bm25_algo(documents: list[str]) -> bm25s.BM25:
    """Build and return a BM25 index."""
    tokens = bm25s.tokenize(documents)
    
    retriever = bm25s.BM25()
    retriever.index(tokens)
    
    print("BM25 index created successfully")
    print("Indexed documents:", retriever.scores["num_docs"])
    print("Vocabulary size:", len(retriever.vocab_dict))
    
    return retriever