# import sys
# import bm25s
# from pathlib import Path
# from pydantic import ValidationError
# from .tokenizer import tokenize
# from .models import (
#     MinimalSource,
#     MinimalSearchResults,
#     StudentSearchResults,
#     RagDataset
# )

# def load_index(index_path: str) -> bm25s.BM25 | None:
#     """Load and validate the saved BM25 index."""

#     try:
#         retriever = bm25s.BM25.load(
#             index_path,
#             load_corpus=True
#         )

#         if retriever.corpus is None:
#             print("Error: Saved corpus is missing",
#                   file=sys.stderr)
#             return None

#         if len(retriever.corpus) != retriever.scores["num_docs"]:
#             print("Error: Index and corpus size mismatch",
#                   file=sys.stderr)
#             return None

#     except FileNotFoundError:
#         print("Error: Index not found. Run index first.",
#               file=sys.stderr)
#         return None

#     except (OSError, ValueError, KeyError, TypeError) as error:
#         print(f"Error: Cannot load index: {error}",
#               file=sys.stderr)
#         return None

#     return retriever

# def retrieve_sources(
#     retriever: bm25s.BM25,
#     query: str,
#     k: int
# ) -> list[MinimalSource] | None:
#     """Retrieve and validate the top-k sources."""

#     try:
#         if k > retriever.scores["num_docs"]:
#             print("Error: k exceeds the number of indexed documents",
#                   file=sys.stderr)
#             return None

#         query_tokens = tokenize(query)

#         if not any(
#             word and word in retriever.vocab_dict
#             for word in query_tokens.vocab
#         ):
#             print("No matching query terms found",
#                   file=sys.stderr)
#             return []

#         results, _ = retriever.retrieve(
#             query_tokens,
#             k=k
#         )

#         sources = [
#             MinimalSource.model_validate(item["source"])
#             for item in results[0]
#         ]


#     except (ValueError, TypeError, IndexError, KeyError) as error:
#         print(f"Error: Retrieval failed: {error}",
#               file=sys.stderr)
#         return None

#     return sources
    
    
# def save_results(
#     results: StudentSearchResults,
#     output_path: str
# ) -> bool:
#     try:
#         json_output = results.model_dump_json(indent=4)
#         path = Path(output_path)
#         path.parent.mkdir(parents=True, exist_ok=True)
#         path.write_text(json_output, encoding="utf-8")

#     except (OSError, ValueError) as error:
#         print(f"Error: Cannot save search results: {error}",
#               file=sys.stderr)
#         return False
    
#     return True

    
# def search(
#     query: str,
#     k: int = 5,
#     output_path: str = "data/output/search_results/search.json",
#     index_path: str = "data/processed/bm25"
# ) -> None:
#     """Retrieve the top-k relevant chunks and save the results."""

#     if not isinstance(query, str):
#         print("Error: query must be a string", file=sys.stderr)
#         return

#     if not query.strip():
#         print("Error: query cannot be empty", file=sys.stderr)
#         return

#     if type(k) is not int:
#         print("Error: k must be an integer", file=sys.stderr)
#         return

#     if k <= 0:
#         print("Error: k must be positive", file=sys.stderr)
#         return

#     if not isinstance(output_path, str):
#         print("Error: output_path must be a string", file=sys.stderr)
#         return

#     if not output_path.strip():
#         print("Error: output_path cannot be empty", file=sys.stderr)
#         return

#     retriever = load_index(index_path)
    
#     if retriever is None :
#         return

#     try:

#         sources = retrieve_sources(retriever, query, k)
        
#         if sources is None:
#             return
        
#         search_result = MinimalSearchResults(
#             question=query,
#             retrieved_sources=sources
#         )

#         student_search_result = StudentSearchResults(
#             search_results=[search_result],
#             k=k
#         )

#         saved = save_results(student_search_result, output_path)

#         if saved:
#             print("success")
#         else:
#             return 
#     except (ValueError, TypeError, IndexError, KeyError) as error:
#         print(f"Error: Retrieval failed: {error}",
#               file=sys.stderr)
#         return



# def load_dataset(dataset_path: str) -> RagDataset | None:

#     if not isinstance(dataset_path, str):
#         print("Error: dataset_path must be a string")
#         return None

#     if not dataset_path.strip():
#         print("Error: dataset_path cannot be empty")
#         return None

#     try :
#         path = Path(dataset_path)
#         output = path.read_text(encoding="utf-8")
#         # print(output)
#         rag_dataset = RagDataset.model_validate_json(output)
#     except (OSError, UnicodeDecodeError, ValidationError) as error:
#         print(f"error {error}")
#         return None

#     return rag_dataset
    

# # test = load_dataset("data/datasets_public/public/UnansweredQuestions/dataset_docs_public.json")
# # print(test)


# def search_dataset(
#     dataset_path: str,
#     k: int = 5,
#     save_directory: str = "data/output/search_results/UnansweredQuestions",
#     index_path: str = "data/processed/bm25"
# ) -> None:

#     # i will skip validation now 
#     dataset = load_dataset(dataset_path)
#     if dataset is None:
#         return 

#     if not dataset.rag_questions:
#         print("Error: dataset is empty")
#         return
#     print(len(dataset.rag_questions))

#     retriever = load_index(index_path)
#     if retriever is None :
#         return 
#     if k > retriever.scores["num_docs"]:
#         return

#     print(retriever.scores["num_docs"])
#     search_results: list[MinimalSearchResults] = []
#     for question in dataset.rag_questions:
#         question_text = question.question
#         sources = retrieve_sources(retriever,question_text,k)   
#         if sources is None:
#             print(f"error {question.question_id}")
#             return 
#         search_result = MinimalSearchResults(
#             question_id=question.question_id,
#             question=question_text,
#             retrieved_sources=sources
#         )        
#         print(question_text)
#         search_results.append(search_result)
#         print(len(sources))
    
#     print(len(search_results))

#     student_search_results = StudentSearchResults(search_results=search_results, k=k)
#     output_path = Path(save_directory) / Path(dataset_path).name
#     print(output_path)
#     saved = save_results(student_search_results, str(output_path))

#     if saved:
#         print(f"Processed questions: {len(search_results)}")
#         print(f"Results saved successfully: {output_path}")
from src.bm25 import load_index, bm25_search, retrieve_sources, save_search_results
from src.models import MinimalSearchResults, StudentSearchResults, RagDataset
from pathlib import Path
from tqdm import tqdm

from src.validation import validate_k, validate_path, validate_query

def search(
    query: str,
    k: int = 5,
    index_path: str = "data/processed/custom_bm25/index.json",
    output_path: str = "data/output/search_results/search.json"
) -> None:

    validate_query(query)
    validate_k(k)
    validate_path(index_path)
    validate_path(output_path)

    index = load_index(index_path)
    results = bm25_search(query,index.scores,k)
    retrieved_sources = retrieve_sources(results, index)
    minimal_search_res = MinimalSearchResults(
        question=query,
        retrieved_sources=retrieved_sources
    )
    student_search_res = StudentSearchResults(
        search_results=[minimal_search_res],
        k=k
    )

    save_search_results(student_search_res, output_path)
    print(f"results saved successfully: {output_path}")

def load_dataset(dataset_path: str) -> RagDataset:

    validate_path(dataset_path)

    path = Path(dataset_path)
    content = path.read_text(encoding="utf-8")
    return RagDataset.model_validate_json(content)

def search_dataset(
    dataset_path: str,
    k: int = 5,
    save_directory: str = "data/output/search_results/UnansweredQuestions",
    index_path: str = "data/processed/custom_bm25/index.json"
) -> None:

    dataset = load_dataset(dataset_path)
    index = load_index(index_path)

    search_results: list[MinimalSearchResults] = []
    for chunk in tqdm(dataset.rag_questions, desc="Retrieving sources"):
        results = bm25_search(chunk.question, index.scores,k)
        retrieved_sources = retrieve_sources(results, index)
        minimal_search_result = MinimalSearchResults(
            question_id=chunk.question_id,
            question=chunk.question,
            retrieved_sources= retrieved_sources
        )
        search_results.append(minimal_search_result)
        # print(search_results)
    # print(len(search_results))

    student_search_result = StudentSearchResults(
        search_results=search_results,
        k=k
    )
    output_path = Path(save_directory) / Path(dataset_path).name
    save_search_results(student_search_result, str(output_path))

