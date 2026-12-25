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
    messages = [
        {"role": "user", "content": prompt}
    ]

    inputs = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        enable_thinking=False,
        add_generation_prompt=True
    )

    return inputs


def prepare_inputs(tokenizer, model, formatted_prompt) :
    inputs = tokenizer(
        formatted_prompt,
        return_tensors="pt",
        add_special_tokens=False
    )

    return inputs.to(model.device)


def generate_tokens(model, inputs, max_new_tokens: int = 512):
    with torch.inference_mode():
        output_ids = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            # do_sample=False
        )

    return output_ids


def answer_question(
    query: str,
    sources: list[MinimalSource],
    tokenizer,
    model
) -> str:

    # context = build_context(sources[:1])3
    context = build_context(sources)
    prompt = build_prompt(query, context)
    formatted_prompt = format_prompt(tokenizer, prompt)

    inputs = prepare_inputs(tokenizer, model, formatted_prompt)
    output_ids = generate_tokens(model, inputs)

    generated_ids = output_ids[0][inputs["input_ids"].shape[1]:]

    return tokenizer.decode(generated_ids, skip_special_tokens=True)
