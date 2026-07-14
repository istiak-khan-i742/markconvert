"""
ai_service.py — Level 3 AI Study Tools

Sends converted markdown to the Claude API and generates:
  - summary      : a concise summary
  - questions    : likely exam / important questions
  - flashcards   : Q/A flashcard pairs
  - mcq          : multiple-choice questions with an answer key
  - notes        : condensed structured study notes

Requires an ANTHROPIC_API_KEY (set it in backend/.env — see .env.example).
"""

import os
import json
import re
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

MODEL = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-5")
MAX_INPUT_CHARS = 18000  # keep prompt size (and cost) reasonable

_client = None


def get_client() -> Anthropic:
    global _client
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError(
            "ANTHROPIC_API_KEY not set. Copy backend/.env.example to backend/.env "
            "and add your key from https://console.anthropic.com/settings/keys"
        )
    if _client is None:
        _client = Anthropic(api_key=api_key)
    return _client


PROMPTS = {
    "summary": """You are a study assistant. Read the document below and write a concise,
well-structured summary (250-400 words) covering the key ideas, in the same language the
source document is mostly written in (Bengali or English).

Respond with ONLY valid JSON, no preamble, no markdown fences:
{{"summary": "..."}}

DOCUMENT:
{content}""",

    "questions": """You are an exam-prep assistant. Read the document below and generate the
8-12 most likely important exam questions a student should prepare for, ordered from most to
least likely to appear. Match the language of the source document.

Respond with ONLY valid JSON, no preamble, no markdown fences:
{{"questions": ["question 1", "question 2", ...]}}

DOCUMENT:
{content}""",

    "flashcards": """You are a study assistant. Read the document below and create 10-15
flashcards (front = term/question, back = concise answer) covering the most testable concepts.
Match the language of the source document.

Respond with ONLY valid JSON, no preamble, no markdown fences:
{{"flashcards": [{{"front": "...", "back": "..."}}, ...]}}

DOCUMENT:
{content}""",

    "mcq": """You are an exam-prep assistant. Read the document below and write 8 multiple-choice
questions, each with exactly 4 options and one correct answer. Match the language of the source
document.

Respond with ONLY valid JSON, no preamble, no markdown fences:
{{"mcqs": [{{"question": "...", "options": ["A", "B", "C", "D"], "answer_index": 0}}, ...]}}

DOCUMENT:
{content}""",

    "notes": """You are a study assistant. Read the document below and produce condensed,
well-organized study notes in markdown (use headings, bullet points, and bold key terms).
Keep it dense but scannable — this is a last-minute revision sheet. Match the language of the
source document.

Respond with ONLY valid JSON, no preamble, no markdown fences:
{{"notes": "markdown content here"}}

DOCUMENT:
{content}""",
}

VALID_MODES = set(PROMPTS.keys())


def _extract_json(text: str) -> dict:
    """Claude sometimes wraps JSON in ```json fences despite instructions; strip them."""
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    return json.loads(cleaned)


def generate(mode: str, markdown_content: str) -> dict:
    if mode not in VALID_MODES:
        raise ValueError(f"Invalid mode '{mode}'. Must be one of {sorted(VALID_MODES)}")

    content = markdown_content[:MAX_INPUT_CHARS]
    truncated = len(markdown_content) > MAX_INPUT_CHARS

    prompt = PROMPTS[mode].format(content=content)
    client = get_client()

    response = client.messages.create(
        model=MODEL,
        max_tokens=4000,
        messages=[{"role": "user", "content": prompt}],
    )

    raw_text = "".join(block.text for block in response.content if block.type == "text")

    try:
        parsed = _extract_json(raw_text)
    except json.JSONDecodeError as e:
        raise RuntimeError(f"Model did not return valid JSON: {e}\nRaw: {raw_text[:300]}")

    parsed["_truncated_input"] = truncated
    return parsed
