import fire
import sys
from pathlib import Path
from .models import MinimalSource, Chunk
from .tokenizer import tokenize
from .chunker import (
    validate_chunk_size,
    python_chunks,
    markdown_chunks,
    generic_text_chunks,
)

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
            
            # assert "".join(
            #     content[start:end] for start, end in ranges
            # ) == content

            # assert all(
            #     0 <= start < end <= len(content)
            #     and end - start <= max_chunk_size
            #     for start, end in ranges
            # )

            # assert all(
            #     ranges[i][1] == ranges[i + 1][0]
            #     for i in range(len(ranges) - 1)
            # )
            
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
           
            # print(source.model_dump())
            # print(indexed_chunk.model_dump())
            # print(f"File: {file_path}")
            # print(f"Start: {start}, End: {end}")
            # print(chunk)
    for chunk in chunks[:3]:
        tokens = tokenize(chunk.text)

        print("Original text:", chunk.text)
        print("Tokens:", tokens)
        print("-" * 30)

    print(f"chunks length: {len(chunks)}")
    # print(chunks[0].model_dump())
    # print("*" * 30)


if __name__ == "__main__":
    fire.Fire({
        "index" : index
        })

