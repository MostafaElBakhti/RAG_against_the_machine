# import bm25s

# retriever = bm25s.BM25.load(
#     "data/processed/bm25",
#     load_corpus=True
# )
# print(retriever.corpus)


# import uuid
# from pydantic import BaseModel, Field



# id_ = uuid.uuid4()
# id_str = str(id_)
# def gen_id():
#     return str(uuid.uuid4())

# class MinimalSearchResults(BaseModel):
#     question_id: str = Field(default_factory=gen_id)
#     # test_question_id: str = uuid.uuid4() ## this field use default=
#     # question_id: str = Field(default_factory=lambda: str(uuid.uuid4())) ## this field use default_factory
#     # question: str

# test = MinimalSearchResults()
# print(type(test.question_id))
# print(test.question_id)



import sys


print("Program started")
print("Error: Invalid argument")
print("Program finished")