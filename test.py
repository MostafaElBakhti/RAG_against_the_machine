from src.tokenizer import tokenize
import bm25s

documents = [
    "gpu memory gpu",
    "python memory management",
    "gpu cache"
]
# print(documents)
tokens = tokenize(documents)
# # print(tokens)

# vocab = {}

# for item in documents:
#     for word in item.split():
#         if word not in vocab:
#             vocab[word] = len(vocab)
    
# print(vocab)

# corpus_ids = []
# for item in documents:
#     document = []
#     for word in item.split():
#         document.append(vocab[word])
#     corpus_ids.append(document)
    
# print(corpus_ids)

# # test = [ [item] for item in documents ]
# # print(test)

# retriever = bm25s.BM25()
# retriever.index(tokens)

# import bm25s
import inspect

retriever = bm25s.BM25()

# # print(inspect.getfile(retriever.index))
# # print(inspect.signature(retriever.index))
# # print(retriever._infer_corpus_object(tokens))
# # print(inspect.getsource(retriever.index))
# print(inspect.getsource(retriever.build_index_from_ids))


corpus_ids = [
    [0, 1, 0],
    [2, 1, 3],
    [0, 4]
]

# print(len(corpus_ids))

unique_token_ids = set()
counter = 0
for item in corpus_ids:
    for num in item :
        counter += 1
        unique_token_ids.add(num)
            
# print(n_vocab)
# print(len(unique_token_ids))

avg_doc_len = counter / len(corpus_ids)
# print(avg_doc_len)

unique_doc_tokens = []

for item in corpus_ids:
    # print(set(item))
    unique_doc_tokens.append(set(item))
    
doc_frequencies = {}
for item in unique_doc_tokens:
    for token_id in item:
        if token_id not in doc_frequencies:
            doc_frequencies[token_id] = 1
        else:
            doc_frequencies[token_id] += 1
            
# print(doc_frequencies)
n_docs = len(corpus_ids)
idf = {}
import math
for token_id, df in doc_frequencies.items():
    res = math.log(1 + ((n_docs - df + 0.5) / (df + 0.5)))
    idf[token_id] = res

# print(idf)
# corpus_ids = [
#     [0, 1, 0],
#     [2, 1, 3],
#     [0, 4]
# ]

term_frequencies = []
document_lengths = []
k1 = 1.5
saturated_term_frequencies = []

for item in corpus_ids:
    token_counts = {}
    document_lengths.append(len(item))
    for num in item:
        if num not in token_counts:
            token_counts[num] = 1
        else:
            token_counts[num] += 1
    term_frequencies.append(token_counts)
print(term_frequencies)
print(document_lengths)