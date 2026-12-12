def validate_k(k: int) -> None:
    """Validate the requested number of results."""
    if type(k) is not int or k <= 0:
        raise ValueError("k must be a positive integer.")


def validate_query(query: str) -> None:
    """Validate the search query."""
    if not isinstance(query, str) or not query.strip():
        raise ValueError("Query must be a non-empty string.")


def validate_chunk_size(max_chunk_size: int) -> None:
    """Validate the maximum chunk size."""
    if type(max_chunk_size) is not int or not 1 <= max_chunk_size <= 2000:
        raise ValueError("Chunk size must be an integer between 1 and 2000.")


def validate_path(path: str) -> None:
    """Validate a path provided by the user."""
    if not isinstance(path, str) or not path.strip():
        raise ValueError("Path must be a non-empty string.")