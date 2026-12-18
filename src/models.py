from pydantic import BaseModel, Field
import uuid

class MinimalSource(BaseModel):
    file_path: str
    first_character_index: int
    last_character_index: int 

class Chunk(BaseModel):
    source : MinimalSource
    text: str

def gen_id():
    return str(uuid.uuid4())

class MinimalSearchResults(BaseModel):
    question_id: str = Field(default_factory=gen_id)
    question: str
    retrieved_sources: list[MinimalSource]

class StudentSearchResults(BaseModel):
    search_results: list[MinimalSearchResults]
    k: int


class UnansweredQuestion(BaseModel):
    question_id: str = Field(default_factory=gen_id)
    question: str

class AnsweredQuestion(UnansweredQuestion):
    sources: list[MinimalSource]
    answer: str


class RagDataset(BaseModel):
    rag_questions: list[AnsweredQuestion | UnansweredQuestion]


class BM25Index(BaseModel):
    scores: dict[str, dict[int, float]]
    sources: list[MinimalSource]

class MinimalAnswer(MinimalSearchResults):
    answer: str

class StudentSearchResultsAndAnswer(BaseModel):
    search_results: list[MinimalAnswer]
    k: int