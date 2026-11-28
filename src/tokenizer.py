import re


def tokenize(text: str) -> list[str]:
    """Convert text into searchable tokens."""
    return re.findall(r"\w+", text.lower())