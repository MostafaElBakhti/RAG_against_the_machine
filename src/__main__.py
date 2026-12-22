import fire
import sys
from pathlib import Path
from .models import MinimalSource, Chunk, BM25Index, MinimalAnswer, StudentSearchResultsAndAnswer
from .chunker import (
    python_chunks,
    markdown_chunks,
    generic_text_chunks,
)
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
    directory = Path(raw_directory)

    try:
        validate_chunk_size(max_chunk_size)
    except ValueError as error:
        print(f"Error: {error}")
        sys.exit(1)
    
    if not directory.is_dir():
        print(f"Error: invalid directory: {directory}")
        sys.exit(1)
        
    chunks : list[Chunk] = []

    for file_path in directory.rglob("*"):
        
        if not file_path.is_file():
            continue
        
        try:
            content = file_path.read_text(encoding="utf-8")

        except UnicodeDecodeError:
            continue

        except OSError as error:
            print(f"Cannot read {file_path}: {error}")
            continue
        
        if "\x00" in content or not content.strip():
            continue

        if file_path.suffix.lower() == ".py":
            ranges = python_chunks(content, max_chunk_size)

        elif file_path.suffix.lower() == ".md":
            ranges = markdown_chunks(content, max_chunk_size)

        else:
            ranges = generic_text_chunks(content, max_chunk_size)
            
        for start, end in ranges:
            
            chunk = content[start:end]

            source = MinimalSource(
                # file_path=str(file_path),
                file_path=file_path.as_posix(),
                first_character_index=start,
                last_character_index=end
                )

            indexed_chunk = Chunk(
                source= source,
                text= chunk
            )
            chunks.append(indexed_chunk)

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
    """Generate an answer and save it with its sources."""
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
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(response.model_dump_json(indent=4), encoding="utf-8")

    return answer_text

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
        
    

if __name__ == "__main__":
    try:
        fire.Fire({
            "index": index,
            "search": search,
            "search_dataset": search_dataset,
            "evaluate": evaluate,
            "answer": answer,
            "answer_dataset": answer_dataset
        })
    except (ValueError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)













# from tqdm import tqdm
# from .evaluation import evaluate, load_search_results

# Then add the function above the Fire setup:

# def answer_dataset(
#     student_search_results_path: str,
#     save_directory: str,
# ) -> None:
#     """Generate answers from saved search results."""
#     validate_path(save_directory)
#     search_results = load_search_results(student_search_results_path)
#     validate_k(search_results.k)

#     from .generation import answer_question, load_model, load_tokenizer

#     tokenizer = None
#     model = None
#     answers: list[MinimalAnswer] = []

#     for entry in tqdm(search_results.search_results, desc="Generating answers"):
#         if entry.retrieved_sources:
#             if model is None:
#                 tokenizer = load_tokenizer()
#                 model = load_model()

#             answer_text = answer_question(
#                 entry.question,
#                 entry.retrieved_sources,
#                 tokenizer,
#                 model,
#             )
#         else:
#             answer_text = "I couldn't find relevant context in the indexed files."

#         answers.append(
#             MinimalAnswer(
#                 question_id=entry.question_id,
#                 question=entry.question,
#                 retrieved_sources=entry.retrieved_sources,
#                 answer=answer_text,
#             )
#         )

#     response = StudentSearchResultsAndAnswer(
#         search_results=answers,
#         k=search_results.k,
#     )

#     filename = Path(student_search_results_path).name
#     output_path = Path(save_directory) / filename
#     output_path.parent.mkdir(parents=True, exist_ok=True)
#     output_path.write_text(response.model_dump_json(indent=4), encoding="utf-8")
#     print(f"Answers saved to {output_path}")




    # selected_chunks = chunks

    # documents = [item.text for item in selected_chunks]

    # retriever = bm25_algo(documents)

    # chunk_dicts = [item.model_dump() for item in selected_chunks]

    # retriever.save("data/processed/bm25", corpus=chunk_dicts)