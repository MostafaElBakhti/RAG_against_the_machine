from src.tokenizer import tokenize

print(tokenize("Hello, World!"))
print(tokenize("def get_model(model_name):"))
print(tokenize("GPU GPU gpu"))
print(tokenize(""))
print(tokenize("!@#$"))