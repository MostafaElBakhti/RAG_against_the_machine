import fire
import sys
from pathlib import Path
from .models import MinimalSource, Chunk, BM25Index, MinimalAnswer, StudentSearchResultsAndAnswer
from .chunker import collect_chunks
from .validation import (
    validate_chunk_size,
    validate_k,
    validate_path,
    validate_query,
)
from .evaluation import evaluate
from src.tokenizer import tokenize
from .retrieval import search, search_dataset
from .bm25 import bm25_indexing, save_index, load_index, bm25_search, retrieve_sources


def index(
    max_chunk_size: int = 2000,
    raw_directory: str = "data/raw",
    output_index_path: str = "data/processed/custom_bm25/index.json"
) -> None:
    chunks = collect_chunks(raw_directory, max_chunk_size)

    documents = [item.text for item in chunks]
    sources = [item.source for item in chunks]

    tokens = [tokenize(text) for text in documents]
    scores = bm25_indexing(tokens)

    index = BM25Index(scores=scores, sources=sources)

    save_index(index, output_index_path)


def answer(
    query: str,
    k: int = 5,
    index_path: str = "data/processed/custom_bm25/index.json",
    output_path: str = "data/output/search_results_and_answer/answer.json",
) -> str:
    """Save the answer and sources to a file or to answer.json in a directory."""
    validate_query(query)
    validate_k(k)
    validate_path(index_path)
    validate_path(output_path)

    index = load_index(index_path)
    results = bm25_search(query, index.scores, k=k)
    sources = retrieve_sources(results, index)

    if sources:
        from .generation import answer_question, load_model, load_tokenizer

        tokenizer = load_tokenizer()
        model = load_model()
        answer_text = answer_question(query, sources, tokenizer, model)
    else:
        answer_text = "I couldn't find relevant context in the indexed files."

    entry = MinimalAnswer(
        question=query,
        retrieved_sources=sources,
        answer=answer_text,
    )
    response = StudentSearchResultsAndAnswer(search_results=[entry], k=k)

    path = Path(output_path)
    if (
        path.is_dir()
        or output_path.endswith(("/", "\\"))
        or (not path.suffix and not path.exists())
    ):
        path = path / "answer.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(response.model_dump_json(indent=4), encoding="utf-8")

    return f"the answer : \n {answer_text}"

from tqdm import tqdm
from .evaluation import evaluate, load_search_results

def answer_dataset(
    student_search_results_path: str,
    save_directory: str
) -> None:

    validate_path(save_directory)
    search_results = load_search_results(student_search_results_path)
    validate_k(search_results.k)

    from .generation import answer_question, load_model, load_tokenizer

    tokenizer = None 
    model = None 
    answers: list[MinimalAnswer] = []

    for entry in tqdm(search_results.search_results, desc="Generating answers"):
        if entry.retrieved_sources:
            if model is None:
                tokenizer = load_tokenizer()
                model = load_model()

            answer_text = answer_question(
                entry.question,
                entry.retrieved_sources,
                tokenizer,
                model,
            )
        else:
            answer_text = "I couldn't find relevant context in the indexed files."

        answers.append(
            MinimalAnswer(
                question_id=entry.question_id,
                question=entry.question,
                retrieved_sources=entry.retrieved_sources,
                answer=answer_text,
            )
        )

    response = StudentSearchResultsAndAnswer(
        search_results=answers,
        k=search_results.k,
    )

    filename = Path(student_search_results_path).name
    output_path = Path(save_directory) / filename
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(response.model_dump_json(indent=4), encoding="utf-8")
    print(f"Answers saved to {output_path}")

def semantic_index(
    max_chunk_size: int = 2000,
    raw_directory: str = "data/raw",
    output_directory: str = "data/processed/semantic_bge",
) -> None:

    validate_chunk_size(max_chunk_size)
    validate_path(raw_directory)
    validate_path(output_directory)

    from .bonus.embeddings import semantic_index as build_index

    build_index(max_chunk_size, raw_directory, output_directory)
        
def semantic_search(
    query: str,
    k: int = 5,
    input_index_path: str = "data/processed/semantic_bge",
    output_path: str = "data/output/semantic/search.json",
) -> None:
    from .bonus.search import search as run_search

    run_search(query, k, input_index_path, output_path)

def semantic_search_dataset(
    dataset_path: str,
    k: int = 5,
    save_directory: str = "data/output/semantic/UnansweredQuestions",
    input_index_path: str = "data/processed/semantic_bge",
) -> None:

    from .bonus.search import search_dataset as run_search_dataset

    run_search_dataset(
        dataset_path,
        k,
        save_directory,
        input_index_path,
    )

def hybrid_search(
    query: str,
    k: int = 5,
    bm25_index_path: str = "data/processed/custom_bm25/index.json",
    semantic_index_path: str = "data/processed/semantic_bge",
    output_path: str = "data/output/hybrid/search.json",
) -> None:
    from .bonus.hybrid_search import hybrid_search as run_hybrid
    run_hybrid(
        query,
        k,
        bm25_index_path,
        semantic_index_path,
        output_path,
    )


if __name__ == "__main__":
    try:
        fire.Fire({
            "index": index,
            "search": search,
            "semantic_index": semantic_index,
            "semantic_search": semantic_search,
            "search_dataset": search_dataset,
            "semantic_search_dataset": semantic_search_dataset,
            "evaluate": evaluate,
            "answer": answer,
            "answer_dataset": answer_dataset,
            "hybrid_search": hybrid_search
        })
    except (ValueError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)

