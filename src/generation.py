from .models import MinimalSource
from pathlib import Path
from transformers import AutoTokenizer, AutoModelForCausalLM
import torch


def extract_source_text(source: MinimalSource) -> str:
    """Extract the original text from a retrieved source."""
    path = Path(source.file_path)
    content = path.read_text(encoding="utf-8")

    return content[
        source.first_character_index:source.last_character_index
    ]




def build_context(sources: list[MinimalSource]) -> str:

    contexts: list[str] = []
    for source in sources:
        text = extract_source_text(source)
        contexts.append(f"Source : {source.file_path}\n{text}")
    return "\n\n".join(contexts)


def build_prompt(query: str, context: str) -> str:

    return f"""
    You are an assistant answering questions about the vLLM codebase.

    Answer the question using only the provided context.
    If the context is insufficient, say so.
    Do not invent information.
    Provide a clear and concise answer.

    context:
    {context}

    Question:
    {query}

    Answer:
    """.strip()

test = [MinimalSource(
    file_path="data/raw/vllm-0.10.1/tests/worker/test_swap.py",
    first_character_index = 2290,
    last_character_index = 3040
),
MinimalSource(
    file_path="data/raw/vllm-0.10.1/tests/worker/test_swap.py",
    first_character_index = 2290,
    last_character_index = 3040
)]

# text = build_context(test)
# test = build_prompt("what is the turn of gpu", text)
# print(test)


def load_tokenizer():
    tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen3-0.6B")
    return tokenizer

def load_model():
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = AutoModelForCausalLM.from_pretrained(
        "Qwen/Qwen3-0.6B"
    )
    model.to(device)
    
    return model

# tokenizer = load_tokenizer()
# model = load_model()


def format_prompt(tokenizer, prompt: str) -> str:
    messags = {
        "role": "user",
        "content": prompt
    }

    inputs = tokenizer.apply_chat_template(
        messags,
        tokenize=False,
        enable_thinking=False,
        add_generation_prompt=True
    )

    return inputs


def prepare_inputs(tokenizer, model, prompt) :
    inputs = tokenizer(
        prompt,
        return_tensors="pt",
        add_special_tokens=False
    )

    return inputs.to(model.device)


def generate_tokens(model, inputs, max_new_tokens: int = 512):
    with torch.inference_mode():
        output_ids = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens
        )

    return output_ids