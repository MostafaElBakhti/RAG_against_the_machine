from src.chunker import generic_text_chunks

tests = {
    "Empty content": "",
    "Whitespace only": "  \n\n\t\n",
    "Leading blank lines": "\n\nHello\n",
    "Trailing blank lines": "Hello\n\n\n",
    "No blank lines": "Line one\nLine two\nLine three",
    "Oversized line": "abcdefghijklmnopqrstuvwxyz",
    "Unicode": "Café\n\nBonjour 🌍\n",
    "CRLF": "Hello\r\n\r\nWorld\r\n",
    "CR": "Hello\r\rWorld\r",
}

max_size = 10

for name, content in tests.items():
    print("\nTest:", name)

    ranges = generic_text_chunks(content, max_size)

    for start, end in ranges:
        print(start, end, repr(content[start:end]))

    assert "".join(
        content[start:end] for start, end in ranges
    ) == content

    assert all(
        0 <= start < end <= len(content)
        and end - start <= max_size
        for start, end in ranges
    )

    print("Test passed")