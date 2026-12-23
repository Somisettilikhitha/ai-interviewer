from app.db.session import connect


WEIGHTS = {
    "Technical / role knowledge": 0.30,
    "Problem-solving": 0.20,
    "Resume / project understanding": 0.20,
    "Communication": 0.15,
    "Practical application": 0.15,
}


def evaluate_answer(answer: str, question: str) -> dict:
    length = len(answer.split())
    if length < 3:
        score = 35
        evidence = "The response is too brief to demonstrate sufficient understanding."
    elif length < 12:
        score = 55
        evidence = "The response gives a partial explanation but lacks enough detail."
    elif length < 40:
        score = 72
        evidence = "The response provides a relevant explanation and examples."
    else:
        score = 82
        evidence = "The response is detailed, relevant, and offers a developed explanation."
    return {"score": score, "evidence": evidence}
