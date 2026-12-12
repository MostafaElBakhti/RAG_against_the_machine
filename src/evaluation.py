from .models import RagDataset, StudentSearchResults, AnsweredQuestion
from .retrieval import load_dataset
from pathlib import Path
from .validation import validate_path
from .models import MinimalSource


def calculate_iou(
    expected_start: int,
    expected_end: int,
    retrieved_start: int,
    retrieved_end: int
) -> float:

    union_start = min(expected_start, retrieved_start)
    union_end = max(expected_end, retrieved_end)
    union_size = union_end - union_start

    intersection_start = max(expected_start, retrieved_start)
    intersection_end = min(expected_end, retrieved_end)

    if intersection_start >= intersection_end:
        return 0.0

    intersection_size = intersection_end - intersection_start

    return intersection_size / union_size



def sources_match(
    expected: MinimalSource,
    retrieved: MinimalSource
) -> bool:
    if expected.file_path != retrieved.file_path :
        return False

    result = calculate_iou(
        expected.first_character_index,
        expected.last_character_index,
        retrieved.first_character_index,
        retrieved.last_character_index
        )
    return result > 0.05

def calculate_recall(
    expected_sources: list[MinimalSource],
    retrieved_sources: list[MinimalSource],
    k: int = 5
) -> float:

    if not expected_sources:
        return 0.0

    found_sources = 0
    for expected in expected_sources:
        for retrieved in retrieved_sources[:k]:
            if sources_match(expected, retrieved):
                found_sources += 1
                break
    return found_sources / len(expected_sources)


def calculate_dataset_recall(
    dataset: RagDataset,
    student_results: StudentSearchResults,
    k: int = 5
) -> float:

    results_by_id: dict[str, list[MinimalSource]] = {}
    for result in student_results.search_results:
        results_by_id[result.question_id] = result.retrieved_sources

    total_recall = 0.0
    evaluated_questions = 0

    for question in dataset.rag_questions:
        if not isinstance(question, AnsweredQuestion):
            continue

        expected_sources = question.sources

        retrieved_sources = results_by_id.get(
            question.question_id, []
        )

        recall = calculate_recall(
            expected_sources,
            retrieved_sources,
            k
        )
        total_recall += recall
        evaluated_questions += 1

    if evaluated_questions == 0:
        return 0.0

    return total_recall / evaluated_questions

def load_search_results(
    student_search_results_path: str
) -> StudentSearchResults:

    validate_path(student_search_results_path)

    path = Path(student_search_results_path)
    content = path.read_text(encoding="utf-8")
    return StudentSearchResults.model_validate_json(content)


def evaluate(
    student_search_results_path: str,
    dataset_path: str
) -> None:

    dataset = load_dataset(dataset_path)
    student_search_results = load_search_results(student_search_results_path)
    k = student_search_results.k
    result = calculate_dataset_recall(dataset, student_search_results, k)

    print(f"Recall@{k}: {result:.2%}")

# expected = MinimalSource(
#     file_path="data/raw/gpu.py",
#     first_character_index=100,
#     last_character_index=300
# )

# retrieved = MinimalSource(
#     file_path="data/raw/gpu.py",
#     first_character_index=200,
#     last_character_index=400
# )