
"""Structured flashcard generation."""

import json

from langchain_core.prompts import ChatPromptTemplate

from core.llm import llm


flash_prompt = ChatPromptTemplate.from_template("""
You are an expert teacher. Create exactly 15 concise study flashcards using
only the study material below.

Return only a valid JSON array. Do not use Markdown fences or add any text
before or after the JSON. Each item must use this exact shape:
{{"front": "A question or concept", "back": "The concise answer or explanation"}}

Study material:
{context}
""")


def _parse_flashcards(content: str) -> list[dict]:
    """Parse and validate flashcards returned by the model."""
    content = str(content).strip()
    if content.startswith("```"):
        content = content.split("\n", 1)[1].rsplit("```", 1)[0].strip()
    try:
        flashcards = json.loads(content)
    except json.JSONDecodeError as error:
        raise ValueError("The flashcards could not be formatted. Please generate them again.") from error

    if not isinstance(flashcards, list) or len(flashcards) != 15:
        raise ValueError("The flashcard set needs 15 cards. Please generate it again.")
    if any(not isinstance(card, dict) or not card.get("front") or not card.get("back") for card in flashcards):
        raise ValueError("One or more flashcards were incomplete. Please generate them again.")
    return flashcards


def generate_flashcards(context: str) -> list[dict]:
    """Generate flashcards for the interactive Streamlit UI."""
    response = (flash_prompt | llm).invoke({"context": context})
    return _parse_flashcards(response.content)


def flashcards_to_markdown(flashcards: list[dict]) -> str:
    """Format flashcards for TXT, PDF, and DOCX downloads."""
    return "\n\n---\n\n".join(
        f"## Flashcard {number}\nFront: {card['front']}\n\nBack: {card['back']}"
        for number, card in enumerate(flashcards, start=1)
    )
