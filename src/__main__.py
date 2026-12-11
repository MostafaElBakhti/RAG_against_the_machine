import fire
import sys
from pathlib import Path
from .models import MinimalSearchResults, MinimalSource, Chunk, BM25Index, StudentSearchResults
from .chunker import (
    validate_chunk_size,
    python_chunks,
    markdown_chunks,
    generic_text_chunks,
)

# from src.bm25 import bm25_algo
from src.tokenizer import tokenize
# import bm25s
from .retrieval import search
from .bm25 import bm25_indexing, bm25_search, save_index, retrieve_sources, save_search_results

def index(max_chunk_size: int = 2000) -> None:
    directory = Path("data/raw")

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
                file_path=str(file_path),
                first_character_index=start,
                last_character_index=end
                )

            indexed_chunk = Chunk(
                source= source,
                text= chunk
            )
            chunks.append(indexed_chunk)

    # print(f"chunks length: {len(chunks)}")
    # print(chunks[:2])
    documents = [item.text for item in chunks[:2]]
    # print(documents[:2])
    sources = [item.source for item in chunks[:2]]
    # print(sources[:2])

    tokens = [tokenize(text) for text in documents]
    # print(tokens[:2])
    scores = bm25_indexing(tokens)
    index = BM25Index(scores=scores, sources=sources)

    save_index(index, "data/processed/custom_bm25/index.json")
    # print(index.model_dump_json(indent=4))

    results = bm25_search("gpu cache", index.scores, k=5)


    retrieved_sources = retrieve_sources(results, index)

    print(retrieved_sources)

    minimal_search_results = MinimalSearchResults(
        question="gpu cache",
        retrieved_sources=retrieved_sources
    )

    student_search_results = StudentSearchResults(
        search_results=[minimal_search_results],
        k=5
    )

    save_search_results(student_search_results, "data/processed/custom_bm25/search_results.json")
    # print(retrieved_sources)
    # chunks_item = [item.text for item in chunks[:2] ]
    # print(chunks_item)
    # tokens = tokenize(documents)
    # retriever = bm25s.BM25()
    # retriever.index(tokens)

    
    


if __name__ == "__main__":
    fire.Fire({
        "index" : index,
        "search": search
        })














    # selected_chunks = chunks

    # documents = [item.text for item in selected_chunks]

    # retriever = bm25_algo(documents)

    # chunk_dicts = [item.model_dump() for item in selected_chunks]

    # retriever.save("data/processed/bm25", corpus=chunk_dicts)