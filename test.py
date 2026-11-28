from markdown_it import MarkdownIt

content = """# Installation

Install the dependencies.

## Usage

Run the application.
"""

parser = MarkdownIt("commonmark")

tokens = parser.parse(content)

for token in tokens:
    print(token.type, token.map)