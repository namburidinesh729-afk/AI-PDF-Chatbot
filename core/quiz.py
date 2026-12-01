
"""Structured multiple-choice quiz generation."""

import json

from langchain_core.prompts import ChatPromptTemplate

from core.llm import llm


quiz_prompt = ChatPromptTemplate.from_template("""
You are an expert teacher. Create exactly 10 multiple-choice questions using
only the study material below.

Return only a valid JSON array. Do not use Markdown fences or add any text
before or after the JSON. Each item must use this exact shape:
{{
  "question": "Question text",
  "options": {{"A": "Option A", "B": "Option B", "C": "Option C", "D": "Option D"}},
  "answer": "A",
  "explanation": "A short explanation based on the study material"
}}

Every question must have four plausible options and exactly one correct answer.

Study material:
{context}
""")


def _parse_quiz(content: str) -> list[dict]:
    """Parse and validate the model response before displaying a quiz."""
    content = str(content).strip()
    if content.startswith("```"):
        content = content.split("\n", 1)[1].rsplit("```", 1)[0].strip()

    try:
        quiz = json.loads(content)
    except json.JSONDecodeError as error:
        raise ValueError("The quiz could not be formatted. Please generate it again.") from error

    if not isinstance(quiz, list) or len(quiz) != 10:
        raise ValueError("The quiz needs 10 questions. Please generate it again.")

    for item in quiz:
        options = item.get("options", {}) if isinstance(item, dict) else {}
        answer = str(item.get("answer", "")).upper() if isinstance(item, dict) else ""
        if not item.get("question") or set(options) != {"A", "B", "C", "D"} or answer not in options:
            raise ValueError("The quiz options were incomplete. Please generate it again.")
        item["answer"] = answer
    return quiz


def generate_quiz(context: str) -> list[dict]:
    """Generate a structured quiz for the interactive Streamlit UI."""
    response = (quiz_prompt | llm).invoke({"context": context})
    return _parse_quiz(response.content)


def quiz_to_markdown(quiz: list[dict]) -> str:
    """Format an interactive quiz for TXT, PDF, and DOCX downloads."""
    sections = []
    for number, item in enumerate(quiz, start=1):
        options = item["options"]
        sections.append(
            f"## Question {number}\n{item['question']}\n\n"
            f"A. {options['A']}\nB. {options['B']}\n"
            f"C. {options['C']}\nD. {options['D']}\n\n"
            f"Correct answer: {item['answer']}\n"
            f"Explanation: {item.get('explanation', '')}"
        )
    return "\n\n---\n\n".join(sections)
