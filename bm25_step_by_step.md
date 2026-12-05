# Understanding BM25S — Step by Step

A practical tutorial for **RAG against the machine**, using a small example in `test.py` to understand what BM25S does internally.

**Current stopping point:** Lucene Inverse Document Frequency (IDF). Term Frequency (TF), BM25 scoring, sparse matrices and retrieval are the next topics, not implemented in this tutorial.

## 1. Our example corpus

A corpus is a collection of documents. In our RAG project, each indexed chunk is treated as a document.

```python
documents = [
    "gpu memory gpu",
    "python memory management",
    "gpu cache"
]
```

We have three documents. Throughout this tutorial, document IDs start at zero.

## 2. Tokenization: raw text to words

Tokenization transforms text into a sequence of searchable terms (tokens).

For this simple example, `split()` is sufficient:

```python
for document in documents:
    print(document.split())
```

Output:

```text
['gpu', 'memory', 'gpu']
['python', 'memory', 'management']
['gpu', 'cache']
```

### 2.1 Regular expressions

We also experimented with a manual tokenizer to handle punctuation and lowercase text:

```python
import re


def hand_tokenize(text: str) -> list[str]:
    return re.findall(r"\w{2,}", text.lower())
```

- `re` is Python's standard regular expression module.
- `text.lower()` converts the text to lowercase.
- `r` creates a raw string, preserving backslashes for the regex engine.
- `\w` matches a Unicode alphanumeric character or underscore.
- `{2,}` requires at least two consecutive matches.
- `re.findall()` returns a list of matching strings.

Example:

```python
content = """def add(a, b):
    return a + b

def multiply(a, b):
    return a * b
"""

print(hand_tokenize(content))
```

Output:

```text
['def', 'add', 'return', 'def', 'multiply', 'return']
```

### 2.2 BM25S default tokenization

The default BM25S regex in our installed version is `r"(?u)\b\w\w+\b"`.

- `(?u)` enables Unicode matching (already the default for Python string patterns).
- `\b` matches a word boundary.
- `\w\w+` requires at least two word characters.

BM25S also lowercases text and removes English stopwords by default. Our manual regex does not reproduce stopword removal.

We tested different patterns to understand their limitations:

| Input | Default regex | `\w+` | `[\w+#]+` |
|---|---|---|---|
| `x` | — | `x` | `x` |
| `7` | — | `7` | `7` |
| `42` | `42` | `42` | `42` |
| `C++` | — | `c` | `c++` |
| `C#` | — | `c` | `c#` |
| `cuda_memory` | `cuda_memory` | `cuda_memory` | `cuda_memory` |
| `torch.cuda` | `torch`, `cuda` | `torch`, `cuda` | `torch`, `cuda` |
| `3.14` | `14` | `3`, `14` | `3`, `14` |
| `+=` | — | — | `+` |
| `==` | — | — | — |

These are regex-only results after lowercasing, with stopword removal disabled. `—` means no token.

We also discussed alternation (`|`), for example `r"c\+\+|c#|\w+"`, to match language names separately from normal words. This was an exploratory pattern, not a production change.

**Our decision:** keep BM25S's default tokenizer in `src/tokenizer.py` and use `test.py` to understand its behavior. Any production tokenizer change must be tested on retrieval quality.

```python
import bm25s
from bm25s.tokenization import Tokenized


def tokenize(texts: str | list[str]) -> Tokenized:
    """Tokenize text using BM25S default rules."""
    return bm25s.tokenize(texts)
```

## 3. Build the vocabulary manually

A vocabulary maps every unique token to a numerical ID. All documents share the same vocabulary.

```python
vocab = {}

for document in documents:
    for word in document.split():
        if word not in vocab:
            vocab[word] = len(vocab)

print(vocab)
```

Output:

```python
{'gpu': 0, 'memory': 1, 'python': 2, 'management': 3, 'cache': 4}
```

`len(vocab)` gives the next available ID. If a word already exists, we reuse its ID.

## 4. Convert words to token IDs

Each document needs its own list of token IDs. Repeated tokens must be preserved.

```python
corpus_ids = []

for document in documents:
    document_ids = []
    for word in document.split():
        document_ids.append(vocab[word])
    corpus_ids.append(document_ids)

print(corpus_ids)
```

Output:

```python
[[0, 1, 0], [2, 1, 3], [0, 4]]
```

| Document ID | Words | Token IDs |
|---:|---|---|
| 0 | gpu memory gpu | `[0, 1, 0]` |
| 1 | python memory management | `[2, 1, 3]` |
| 2 | gpu cache | `[0, 4]` |

Notice that `gpu` appears twice in document 0, so ID `0` appears twice in its list.

### Compare with BM25S

```python
from src.tokenizer import tokenize

tokens = tokenize(documents)

print(type(tokens))
print(tokens.ids)
print(tokens.vocab)
```

`Tokenized` is an object containing `ids` (a nested list) and `vocab` (a dictionary). For our small corpus, its contents match our manual implementation before indexing.

## 5. Create a BM25 instance and inspect indexing

```python
import bm25s

retriever = bm25s.BM25()
retriever.index(tokens)
```

`BM25` is a class. `retriever` references an instance that stores its own configuration and index data. Its methods access the same instance through `self`.

The `tokens` object is passed as the `corpus` parameter of `index()`. Both names reference the same object; Python does not copy it when passing the argument.

Default configuration for our example:

| Attribute | Value | Purpose |
|---|---|---|
| `k1` | 1.5 | Term frequency saturation |
| `b` | 0.75 | Document length normalization |
| `method` | `lucene` | Scoring variant |
| `idf_method` | `lucene` | IDF variant |

### 5.1 Inspect library source code

```python
import inspect

print(inspect.getfile(retriever.index))
print(inspect.signature(retriever.index))
print(inspect.getsource(retriever.index))
```

- `getfile()` shows where the method is defined.
- `signature()` shows its parameters.
- `getsource()` shows its implementation.

### 5.2 How `index()` handles our Tokenized object

In the installed BM25S code we inspected, the relevant execution path is:

```text
index(tokens)
    -> _infer_corpus_object(corpus)
    -> recognize "object" because it has ids and vocab
    -> extract corpus.ids and corpus.vocab
    -> collect unique token IDs
    -> build_index_from_ids(...)
    -> optionally add an empty token to the vocabulary
    -> store scores and vocabulary in the retriever
```

The input type check uses `hasattr(corpus, "ids")` and `hasattr(corpus, "vocab")`. It is a static method because it does not need `self`.

With our input, the library extracts:

```python
corpus_token_ids = tokens.ids
vocab_dict = tokens.vocab
unique_token_ids = list(vocab_dict.values())
```

The default `create_empty_token=True` adds `"": 5` after building the index in the version we inspected. This also modifies the dictionary referenced by `tokens.vocab`. Our manual calculations use the original five real tokens, before this addition.

The next sections reproduce the first mathematical operations of `build_index_from_ids()` without BM25S or NumPy.

## 6. Calculate corpus statistics

We need three values: number of documents, number of unique tokens, and average document length (in tokens, not characters).

```python
unique_token_ids = set()
total_tokens = 0

for document_ids in corpus_ids:
    for token_id in document_ids:
        total_tokens += 1
        unique_token_ids.add(token_id)

n_docs = len(corpus_ids)
n_vocab = len(unique_token_ids)
avg_doc_len = total_tokens / n_docs

print(n_docs)
print(n_vocab)
print(avg_doc_len)
```

Output:

```text
3
5
2.6666666666666665
```

| Document | Length (tokens) |
|---|---:|
| 0 | 3 |
| 1 | 3 |
| 2 | 2 |

Average document length = `(3 + 3 + 2) / 3 = 8 / 3`.

A set stores unique values. Unlike a list, adding the same token ID again does not create a duplicate. BM25S already has the vocabulary available, but we collected the IDs manually for practice.

This exercise assumes a nonempty corpus. A real implementation should handle an empty corpus before calculating the average.

## 7. Document Frequency (DF)

DF counts the number of **different documents** that contain a token, not its total number of occurrences.

For example, `gpu` occurs three times in our corpus, but only in two documents. Its DF is 2.

### 7.1 Remove repeated tokens within each document

```python
unique_doc_tokens = []

for document_ids in corpus_ids:
    unique_doc_tokens.append(set(document_ids))

print(unique_doc_tokens)
```

Expected contents (set display order may vary):

```python
[{0, 1}, {1, 2, 3}, {0, 4}]
```

We create a separate set for each document. Using a single set for the whole corpus would lose information about which documents contain each term.

### 7.2 Count document frequencies

```python
doc_frequencies = {}

for document_tokens in unique_doc_tokens:
    for token_id in document_tokens:
        if token_id not in doc_frequencies:
            doc_frequencies[token_id] = 1
        else:
            doc_frequencies[token_id] += 1

print(doc_frequencies)
```

Expected mapping:

```python
{0: 2, 1: 2, 2: 1, 3: 1, 4: 1}
```

| Token ID | Token | Document 0 | Document 1 | Document 2 | DF |
|---:|---|:---:|:---:|:---:|---:|
| 0 | gpu | Yes | No | Yes | 2 |
| 1 | memory | Yes | Yes | No | 2 |
| 2 | python | No | Yes | No | 1 |
| 3 | management | No | Yes | No | 1 |
| 4 | cache | No | No | Yes | 1 |

Keep `corpus_ids` unchanged. The repetitions in it will be needed later for Term Frequency (TF).

## 8. Inverse Document Frequency (IDF)

IDF gives rare terms higher weights and common terms lower weights. It measures rarity across the entire corpus.

In the following exercises, `n_docs` is the total number of documents and `df` is the document frequency of a particular token.

### 8.1 Simple inverse frequency

Start with the ratio:

```text
weight = N / DF
```

```python
idf = {}

for token_id, df in doc_frequencies.items():
    inverse_frequency = n_docs / df
    idf[token_id] = inverse_frequency

print(idf)
```

Output:

```python
{0: 1.5, 1: 1.5, 2: 3.0, 3: 3.0, 4: 3.0}
```

A rarer token receives a larger value. This is a learning step, not the Lucene IDF formula.

### 8.2 Apply a logarithm

The simple ratio can produce very large weights in a large corpus. A natural logarithm compresses the range while preserving the ordering.

```python
import math

for token_id, df in doc_frequencies.items():
    idf[token_id] = math.log(n_docs / df)

print(idf)
```

Output (rounded):

```python
{0: 0.405465, 1: 0.405465, 2: 1.098612, 3: 1.098612, 4: 1.098612}
```

For example, `math.log(1000)` is approximately `6.907755`. The logarithm makes the weight much smaller than 1000.

### 8.3 Compare documents containing and not containing a token

To understand Lucene's formula, we explored a different ratio:

```python
for token_id, df in doc_frequencies.items():
    idf[token_id] = (n_docs - df) / df

print(idf)
```

- `n_docs - df`: number of documents that do not contain the token.
- `df`: number of documents that contain it.

Output:

```python
{0: 0.5, 1: 0.5, 2: 2.0, 3: 2.0, 4: 2.0}
```

Parentheses are important. `n_docs - df / df` performs division first and is not equivalent.

### 8.4 Add smoothing constants

Add `0.5` to both the numerator and denominator:

```python
for token_id, df in doc_frequencies.items():
    idf[token_id] = (n_docs - df + 0.5) / (df + 0.5)

print(idf)
```

Output (rounded):

```python
{0: 0.6, 1: 0.6, 2: 1.666667, 3: 1.666667, 4: 1.666667}
```

Smoothing prevents the denominator from becoming zero and keeps the ratio positive for valid document frequencies.

Do not write `(n_docs - df + 0.5) / df + 0.5`: that adds `0.5` after the division instead of adding it to the denominator.

### 8.5 Add 1 and apply the natural logarithm

A logarithm of a positive number smaller than 1 is negative. Lucene adds 1 to the ratio before applying the logarithm, so IDF stays positive for valid document frequencies.

The final formula is:

```text
IDF = ln(1 + (N - DF + 0.5) / (DF + 0.5))
```

```python
for token_id, df in doc_frequencies.items():
    idf[token_id] = math.log(1 + (n_docs - df + 0.5) / (df + 0.5))

print(idf)
```

Output (rounded):

```python
{0: 0.470004, 1: 0.470004, 2: 0.980829, 3: 0.980829, 4: 0.980829}
```

| Token | DF | IDF |
|---|---:|---:|
| gpu | 2 | 0.470004 |
| memory | 2 | 0.470004 |
| python | 1 | 0.980829 |
| management | 1 | 0.980829 |
| cache | 1 | 0.980829 |

#### Example: gpu

```text
N = 3, DF = 2
IDF = ln(1 + (3 - 2 + 0.5) / (2 + 0.5))
    = ln(1 + 1.5 / 2.5)
    = ln(1.6)
    = 0.470004 (approximately)
```

#### Example: python

```text
N = 3, DF = 1
IDF = ln(1 + (3 - 1 + 0.5) / (1 + 0.5))
    = ln(1 + 2.5 / 1.5)
    = 0.980829 (approximately)
```

### 8.6 How BM25S calculates IDF internally

The source we inspected follows this path:

```text
build_index_from_ids()
    -> calculate document frequencies
    -> select IDF function using idf_method
    -> _build_idf_array(...)
        -> _score_idf_lucene(df, N) for each nonzero DF
```

`_select_idf_scorer()` returns a function object, not the result of calling the function. `_build_idf_array()` then calls the selected function for each token.

BM25S stores the results in a NumPy array indexed by token ID, typically using `float32`. We use a normal Python dictionary and Python floats for simplicity. Small rounding differences are normal. BM25S leaves IDF at zero for any zero-DF entries in the array; our dictionary only contains terms that occur in the corpus.

## 9. Complete manual implementation so far — test.py

This standalone script combines the steps we completed. It uses only Python's standard library. The whitespace splitting is intentional for our simple lowercase example; it is not a full replacement for BM25S tokenization.

```python
import math

# 1. Corpus
documents = [
    "gpu memory gpu",
    "python memory management",
    "gpu cache"
]

# 2. Build the shared vocabulary
vocab = {}

for document in documents:
    for word in document.split():
        if word not in vocab:
            vocab[word] = len(vocab)

# 3. Encode each document
corpus_ids = []

for document in documents:
    document_ids = []
    for word in document.split():
        document_ids.append(vocab[word])
    corpus_ids.append(document_ids)

# 4. Corpus statistics
unique_token_ids = set()
total_tokens = 0

for document_ids in corpus_ids:
    for token_id in document_ids:
        total_tokens += 1
        unique_token_ids.add(token_id)

n_docs = len(corpus_ids)
n_vocab = len(unique_token_ids)
avg_doc_len = total_tokens / n_docs

# 5. Document Frequency (DF)
unique_doc_tokens = []

for document_ids in corpus_ids:
    unique_doc_tokens.append(set(document_ids))

doc_frequencies = {}

for document_tokens in unique_doc_tokens:
    for token_id in document_tokens:
        if token_id not in doc_frequencies:
            doc_frequencies[token_id] = 1
        else:
            doc_frequencies[token_id] += 1

# 6. Lucene Inverse Document Frequency (IDF)
idf = {}

for token_id, df in doc_frequencies.items():
    idf[token_id] = math.log(1 + (n_docs - df + 0.5) / (df + 0.5))

# 7. Monitor the results
print("Vocabulary:", vocab)
print("Corpus IDs:", corpus_ids)
print("Number of documents:", n_docs)
print("Vocabulary size:", n_vocab)
print("Total tokens:", total_tokens)
print("Average document length:", avg_doc_len)
print("Document frequencies:", doc_frequencies)
print("IDF:", idf)
```

Run from the project root:

```bash
uv run python3 test.py
```

Expected output (IDF rounded for readability):

```text
Vocabulary: {'gpu': 0, 'memory': 1, 'python': 2, 'management': 3, 'cache': 4}
Corpus IDs: [[0, 1, 0], [2, 1, 3], [0, 4]]
Number of documents: 3
Vocabulary size: 5
Total tokens: 8
Average document length: 2.6666666666666665
Document frequencies: {0: 2, 1: 2, 2: 1, 3: 1, 4: 1}
IDF: {0: 0.470004, 1: 0.470004, 2: 0.980829, 3: 0.980829, 4: 0.980829}
```

## 10. Current progress and next step

- [x] Understand tokenization and regex behavior
- [x] Build a shared vocabulary
- [x] Generate token IDs for multiple documents
- [x] Inspect BM25 instance creation and the indexing execution path
- [x] Calculate corpus statistics
- [x] Calculate Document Frequency (DF)
- [x] Calculate Lucene Inverse Document Frequency (IDF)
- [ ] Calculate Term Frequency (TF) for each document
- [ ] Understand term frequency saturation and document length normalization
- [ ] Calculate BM25 term-document scores
- [ ] Understand sparse matrix storage
- [ ] Retrieve and rank documents

**Resume here:** Term Frequency (TF). Count the occurrences of each token in each individual document using `corpus_ids`, without converting the lists to sets. We have not implemented this step yet.

## References

- [BM25S source code](https://github.com/xhluca/bm25s)
- [BM25S tokenization implementation](https://github.com/xhluca/bm25s/blob/main/bm25s/tokenization.py)
- [Python regular expressions (`re`)](https://docs.python.org/3/library/re.html)
- [Python object inspection (`inspect`)](https://docs.python.org/3/library/inspect.html)
- [Python mathematical functions (`math`)](https://docs.python.org/3/library/math.html)

The explanations of BM25S internals are based on the installed source code we printed during our study. Other library versions may differ.
