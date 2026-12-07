"""Flexible short-answer grading: normalizes whitespace/case/punctuation so
"O(log n)", "o(logn)" and "O (log n)" all match the same accepted answer,
without needing a model to judge free text.
"""
import re


def normalize(text: str) -> str:
    s = text.lower().strip()
    s = re.sub(r"\s+", "", s)       # "O(log n)" -> "o(logn)"
    s = s.rstrip(".")
    s = s.replace("*", "")           # "n*logn" -> "nlogn"
    s = s.replace("big-o", "o").replace("bigo", "o")
    return s


def check_answer(question, student_answer: str) -> bool:
    given = normalize(student_answer)
    if not given:
        return False
    return any(given == normalize(accepted) for accepted in question.answer_patterns)
