

from langchain_core.prompts import ChatPromptTemplate
from core.llm import llm

quiz_prompt = ChatPromptTemplate.from_template("""
You are an expert teacher. Create 10 multiple-choice questions using only the
study material below.

Use this exact Markdown layout for EVERY question. Put the question first and
put each option directly below it on its own line. Do not use tables.

## Question 1
What is the question?

A. First option
B. Second option
C. Third option
D. Fourth option

**Correct answer:** A

---

Repeat this same layout for Questions 2 through 10. Make all four options
plausible, ensure exactly one is correct, and do not add an introduction or a
conclusion.

Document:
{context}
""")

def generate_quiz(context):
    chain = quiz_prompt | llm
    response = chain.invoke(
        {
            "context": context
        }
    )
    return response.content
