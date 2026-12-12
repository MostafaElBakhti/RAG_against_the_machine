import fire
import sys
from pathlib import Path
from .models import MinimalSource, Chunk, BM25Index
from .chunker import (
    python_chunks,
    markdown_chunks,
    generic_text_chunks,
)
from .evaluation import evaluate
from src.tokenizer import tokenize
from .retrieval import search, search_dataset
from .bm25 import bm25_indexing, save_index
from .validation import validate_chunk_size

def index(
    max_chunk_size: int = 2000,
    raw_directory: str = "data/raw",
    index_path: str = "data/processed/custom_bm25/index.json"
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

    save_index(index, index_path)
    


if __name__ == "__main__":
    try:
        fire.Fire({
            "index": index,
            "search": search,
            "search_dataset": search_dataset,
            "evaluate": evaluate
        })
    except (ValueError, OSError) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)














    # selected_chunks = chunks

    # documents = [item.text for item in selected_chunks]

    # retriever = bm25_algo(documents)

    # chunk_dicts = [item.model_dump() for item in selected_chunks]

    # retriever.save("data/processed/bm25", corpus=chunk_dicts)