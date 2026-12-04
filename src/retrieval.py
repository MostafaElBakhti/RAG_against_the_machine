import sys
import bm25s
from pathlib import Path

from .tokenizer import tokenize
from .models import (
    MinimalSource,
    MinimalSearchResults,
    StudentSearchResults,
)

def load_index(index_path: str) -> bm25s.BM25 | None:
    """Load and validate the saved BM25 index."""

    try:
        retriever = bm25s.BM25.load(
            index_path,
            load_corpus=True
        )

        if retriever.corpus is None:
            print("Error: Saved corpus is missing",
                  file=sys.stderr)
            return None

        if len(retriever.corpus) != retriever.scores["num_docs"]:
            print("Error: Index and corpus size mismatch",
                  file=sys.stderr)
            return None

    except FileNotFoundError:
        print("Error: Index not found. Run index first.",
              file=sys.stderr)
        return None

    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Error: Cannot load index: {error}",
              file=sys.stderr)
        return None

    return retriever

def retrieve_sources(
    retriever: bm25s.BM25,
    query: str,
    k: int
) -> list[MinimalSource] | None:
    """Retrieve and validate the top-k sources."""

    try:
        if k > retriever.scores["num_docs"]:
            print("Error: k exceeds the number of indexed documents",
                  file=sys.stderr)
            return None

        query_tokens = tokenize(query)

        if not any(
            word and word in retriever.vocab_dict
            for word in query_tokens.vocab
        ):
            print("No matching query terms found",
                  file=sys.stderr)
            return None

        results, _ = retriever.retrieve(
            query_tokens,
            k=k
        )

        sources = [
            MinimalSource.model_validate(item["source"])
            for item in results[0]
        ]

        return sources

    except (ValueError, TypeError, IndexError, KeyError) as error:
        print(f"Error: Retrieval failed: {error}",
              file=sys.stderr)
        return None
    
    
def save_results(
    results: StudentSearchResults,
    output_path: str
) -> bool:
    try:
        json_output = results.model_dump_json(indent=4)
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json_output, encoding="utf-8")

    except (OSError, ValueError) as error:
        print(f"Error: Cannot save search results: {error}",
              file=sys.stderr)
        return False
    
    return True

    
def search(
    query: str,
    k: int = 5,
    output_path: str = "data/output/search_results/search.json",
    index_path: str = "data/processed/bm25"
) -> None:
    """Retrieve the top-k relevant chunks and save the results."""

    if not isinstance(query, str):
        print("Error: query must be a string", file=sys.stderr)
        return

    if not query.strip():
        print("Error: query cannot be empty", file=sys.stderr)
        return

    if type(k) is not int:
        print("Error: k must be an integer", file=sys.stderr)
        return

    if k <= 0:
        print("Error: k must be positive", file=sys.stderr)
        return

    if not isinstance(output_path, str):
        print("Error: output_path must be a string", file=sys.stderr)
        return

    if not output_path.strip():
        print("Error: output_path cannot be empty", file=sys.stderr)
        return

    retriever = load_index(index_path)
    
    if retriever is None :
        return

    try:

        sources = retrieve_sources(retriever, query, k)
        
        if sources is None:
            return
        
        search_result = MinimalSearchResults(
            question=query,
            retrieved_sources=sources
        )

        student_search_result = StudentSearchResults(
            search_results=[search_result],
            k=k
        )

        saved = save_results(student_search_result, output_path)

        if saved:
            print("success")
        else:
            return 
    except (ValueError, TypeError, IndexError, KeyError) as error:
        print(f"Error: Retrieval failed: {error}",
              file=sys.stderr)
        return