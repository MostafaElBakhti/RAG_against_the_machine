import ast
import sys
from markdown_it import MarkdownIt
from pathlib import Path
from .models import Chunk, MinimalSource


def validate_chunk_size(max_chunk_size: int) -> None:
    """Validate the type and range of the chunk size."""

    if type(max_chunk_size) is not int:
        raise ValueError("max_chunk_size must be an integer")

    if not 1 <= max_chunk_size <= 2000:
        raise ValueError(
            "max_chunk_size must be between 1 and 2000"
        )

# TODO: Validate max_chunk_size here so direct calls reject invalid sizes.
# TODO: Prefer whitespace boundaries to avoid splitting words or identifiers;
# use a hard character split only when a single token exceeds the size limit.
def fixed_size_chunks(
    content: str, max_chunk_size: int
) -> list[tuple[int, int]]:
    """ Split content into fixed-size chunks. """

    ranges: list[tuple[int, int]] = []

    for start in range(0, len(content), max_chunk_size):
        end = min(start + max_chunk_size, len(content))
        ranges.append((start, end))

    return ranges

def line_starts(content: str) -> list[int]:
    starts: list[int] = [0]

    for index, character in enumerate(content):
        if character == "\n":
            starts.append(index + 1)

        elif character == "\r":
            if index + 1 == len(content):
                starts.append(index + 1)
            elif content[index + 1] != "\n":
                starts.append(index + 1)

    if starts[-1] != len(content):
        starts.append(len(content))

    return starts


def pack_ranges(
    content: str,
    ranges: list[tuple[int,int]],
    max_chunk_size: int
) -> list[tuple[int,int]]:
    
    chunks: list[tuple[int, int]] = []
    
    current_start: int | None = None
    current_end: int = 0
    
    for start, end in ranges:
        
        if end - start > max_chunk_size:
            if current_start is not None:
                chunks.append((current_start, current_end))
                current_start = None
                current_end = 0

            block = content[start:end]
            block_starts = line_starts(block)

            line_ranges: list[tuple[int, int]] = []

            for i in range(len(block_starts) - 1):
                line_start = start + block_starts[i]
                line_end = start + block_starts[i + 1]

                line_ranges.append((line_start, line_end))

            if len(line_ranges) == 1:
                for local_start, local_end in fixed_size_chunks(
                    block, max_chunk_size
                ):
                    chunks.append(
                        (start + local_start, start + local_end)
                    )
                continue
            
            smaller_chunks = pack_ranges(
                content, line_ranges, max_chunk_size
            )

            chunks.extend(smaller_chunks)
        elif current_start is None:
            current_start = start 
            current_end = end
            
        elif end - current_start <= max_chunk_size:
            current_end = end
            
        else:
            chunks.append((current_start, current_end))
            current_start = start
            current_end = end
            
    if current_start is not None:
        chunks.append((current_start, current_end))
        
    return chunks

# TODO: Call validate_chunk_size directly and let ValueError reach the caller,
# as the other chunkers do. The current handler prints the error and continues
# with an invalid size; leave error reporting and exiting to the CLI.
def python_chunks(
    content: str, max_chunk_size: int
) -> list[tuple[int, int]]:
    """ Split Python code into chunks based on function definitions and max_chunk_size. """
    try:
        validate_chunk_size(max_chunk_size)
    except ValueError as error:
        print(f"Error: {error}")
        sys.exit(1)
    
    try:
        tree = ast.parse(content)
    except (SyntaxError, ValueError, RecursionError) as error:
        print(f"AST parsing failed: {error}", file=sys.stderr)
        return pack_ranges(
            content, [(0, len(content))], max_chunk_size
        )
    # tree = ast.parse(content)
    starts = line_starts(content)

    cuts: set[int] = {0, len(content)}

    for node in tree.body:
        
        lineno = node.lineno
        
        if isinstance(
            node, (ast.FunctionDef , ast.AsyncFunctionDef, ast.ClassDef)
        ) :
            if node.decorator_list:
                lineno = node.decorator_list[0].lineno
        
        start = starts[lineno - 1]
        cuts.add(start)

    sorted_cuts = sorted(cuts)

    ranges: list[tuple[int, int]] = []

    for i in range(len(sorted_cuts) - 1):
        start = sorted_cuts[i]
        end = sorted_cuts[i + 1]

        ranges.append((start, end))

    return pack_ranges(content, ranges, max_chunk_size)


def markdown_chunks(
    content: str, max_chunk_size: int
) -> list[tuple[int, int]]:
    """Split Markdown content using its structural boundaries."""

    validate_chunk_size(max_chunk_size)

    parser = MarkdownIt("commonmark")
    tokens = parser.parse(content)

    starts = line_starts(content)
    cuts: set[int] = {0, len(content)}

    previous_type = None

    for token in tokens:
        if token.map is None:
            continue

        if token.level != 0:
            continue

        start = starts[token.map[0]]
        end = starts[token.map[1]]

        if not (
            previous_type == "heading_open"
            and token.type == "paragraph_open"
        ):
            cuts.add(start)

        if token.type == "fence":
            cuts.add(end)

        previous_type = token.type

    sorted_cuts = sorted(cuts)

    ranges: list[tuple[int, int]] = []

    for i in range(len(sorted_cuts) - 1):
        start = sorted_cuts[i]
        end = sorted_cuts[i + 1]

        ranges.append((start, end))

    return pack_ranges(content, ranges, max_chunk_size)



def generic_text_chunks(
    content: str, max_chunk_size: int
) -> list[tuple[int, int]]:
    """Split generic text using blank-line boundaries."""

    validate_chunk_size(max_chunk_size)

    starts = line_starts(content)
    cuts: set[int] = {0, len(content)}

    previous_blank = False

    for i in range(len(starts) - 1):
        start = starts[i]
        end = starts[i + 1]

        line = content[start:end]

        is_blank = line.strip() == ""

        if previous_blank and not is_blank:
            cuts.add(start)

        previous_blank = is_blank

    sorted_cuts = sorted(cuts)

    ranges: list[tuple[int, int]] = []

    for i in range(len(sorted_cuts) - 1):
        start = sorted_cuts[i]
        end = sorted_cuts[i + 1]

        ranges.append((start, end))

    return pack_ranges(content, ranges, max_chunk_size)




def collect_chunks(
    raw_directory: str = "data/raw",
    max_chunk_size: int = 2000,
) -> list[Chunk]:

    directory = Path(raw_directory)

    validate_chunk_size(max_chunk_size)

    if not directory.is_dir():
        raise ValueError(f"Invalid directory: {directory}")

    chunks: list[Chunk] = []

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
    return chunks