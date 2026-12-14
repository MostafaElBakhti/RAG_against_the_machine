from .models import MinimalSource
from pathlib import Path

def extract_source_text(source: MinimalSource) -> str:
    """Extract the original text from a retrieved source."""
    path = Path(source.file_path)
    content = path.read_text(encoding="utf-8")

    return content[
        source.first_character_index:source.last_character_index
    ]




def build_context(sources: list[MinimalSource]) -> str:

    contexts: list[str] = []
    for source in sources:
        # print(source.file_path)
        text = extract_source_text(source)
        # print(text)
        output = "\n\n".join(text)
        contexts.append(f"Source : {source.file_path}\n{text}")
    return "\n\n".join(contexts)

test = [MinimalSource(
    file_path="data/raw/vllm-0.10.1/tests/worker/test_swap.py",
    first_character_index = 2290,
    last_character_index = 3040
),
MinimalSource(
    file_path="data/raw/vllm-0.10.1/tests/worker/test_swap.py",
    first_character_index = 2290,
    last_character_index = 3040
)]

build_context(test)