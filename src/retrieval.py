import sys
import bm25s
from .tokenizer import tokenize
from .models import MinimalSource, MinimalSearchResults, StudentSearchResults

def search(query: str, k: int = 5) -> None:
    """Retrieve the top-k relevant chunks."""

    if not isinstance(query, str):
        print("Error: query must be a string")
        return

    if not query.strip():
        print("Error: query cannot be empty")
        return

    if type(k) is not int:
        print("Error: k must be an integer")
        return

    if k <= 0:
        print("Error: k must be positive")
        return

    try:
        retriever = bm25s.BM25.load(
            "data/processed/bm25",
            load_corpus=True
        )

    except FileNotFoundError:
        print("Error: Index not found. Run index first.")
        return

    except (OSError, ValueError, KeyError) as error:
        print(f"Error: Cannot load index: {error}",
              file=sys.stderr)
        return

    if retriever.corpus is None:
        print("Error: Saved corpus is missing")
        return

    if len(retriever.corpus) != retriever.scores["num_docs"]:
        print("Error: Index and corpus size mismatch")
        return

    if k > retriever.scores["num_docs"]:
        print("Error: k exceeds the number of indexed documents")
        return

    query_tokens = tokenize(query)

    if not any(
        word and word in retriever.vocab_dict
        for word in query_tokens.vocab
    ):
        print("No matching query terms found")
        return

    try:
        results, scores = retriever.retrieve(
            query_tokens,
            k=k
        )

        sources = [
            MinimalSource.model_validate(item["source"])
            for item in results[0]
        ]
        # list[MinimalSource]

        search_result = MinimalSearchResults(
            question=query, 
            retrieved_sources=sources
            )

        student_search_result = StudentSearchResults(
            search_results= [search_result] ,
            k=k
        )
        print(student_search_result)
    except (ValueError, TypeError, IndexError, KeyError) as error:
        print(f"Error: Retrieval failed: {error}")
        return

    print(search_result)

    # for result, score in zip(results[0],scores[0] ):
    #     print("the text is : ", result["text"])
    #     print("the source is :", result["source"])
    #     print("the score is :", score)
    #     print(sources)
    #     print(type(sources))
    #     print(type(sources[0]))
    #     print("*" * 60)

