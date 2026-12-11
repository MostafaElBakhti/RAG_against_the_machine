import re



# def tokenize(texts: str | list[str]) -> list[list[str]]:
#     if isinstance(texts, str):
#         texts = [texts]

#     tokenized_documents = []

#     for text in texts:
#         tokens = re.findall(r"\w{2,}", text.lower())
#         tokenized_documents.append(tokens)

#     return tokenized_documents


# print(tokenize(documents))
text = "C C++ C# x = 1" 

# def tokenize(text: str) -> list[str]:
#     return re.findall(r"\w{2,}", text.lower())
# def tokenize(text: str) -> list[str]:
#     return re.findall(r"\w+", text.lower())

# print(tokenize(text))