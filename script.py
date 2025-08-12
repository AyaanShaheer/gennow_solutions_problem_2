"""
Question Classifier Script
Author: Your Name
Description:
    Classifies a user question as 'factual', 'opinion', or 'math',
    and provides a relevant response. Includes optional LLM/API support.
"""

import re
import os

# Optional: Gemini API Support (Bonus)
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False


def classify_question_basic(question: str) -> str:
    """
    Classify question into factual, opinion, or math using simple rules.
    """
    question_lower = question.lower()

    # Detect math questions
    if re.search(r'\d', question) and any(op in question for op in ['+', '-', '*', '/', 'plus', 'minus', 'times', 'divided']):
        return 'math'

    # Detect opinion questions
    opinion_keywords = ['best', 'worst', 'should', 'recommend', 'opinion', 'prefer', 'think', 'feel']
    if any(word in question_lower for word in opinion_keywords):
        return 'opinion'

    # Default: factual
    return 'factual'


def classify_question_llm(question: str) -> str:
    """
    Classify question using Gemini API (if available and configured).
    """
    if not GEMINI_AVAILABLE:
        raise ImportError("Gemini API support not installed. Install requirements and try again.")

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise EnvironmentError("Please set GEMINI_API_KEY as an environment variable.")

    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-pro")

    prompt = f"Classify the following question as 'factual', 'opinion', or 'math':\n\n{question}"
    response = model.generate_content(prompt)

    return response.text.strip().lower()


def respond_to_question(question: str, use_llm: bool = False) -> str:
    """
    Respond to question based on classification method.
    """
    category = classify_question_llm(question) if use_llm else classify_question_basic(question)

    if category == 'math':
        try:
            expression = re.sub(r'[^0-9\+\-\*/\.]', '', question)
            answer = eval(expression)
            return f"[Math] The answer is: {answer}"
        except:
            return "Sorry, I couldn't compute that."
    elif category == 'opinion':
        return "[Opinion] That's subjective! It depends on personal preference."
    elif category == 'factual':
        return "[Factual] This seems factual — here's what I found: [Placeholder factual answer]"
    else:
        return "I couldn't classify your question."


if __name__ == "__main__":
    print("=== Question Classifier ===")
    use_llm = input("Use LLM for classification? (y/n): ").strip().lower() == 'y'
    user_input = input("Ask a question: ")
    print(respond_to_question(user_input, use_llm=use_llm))
