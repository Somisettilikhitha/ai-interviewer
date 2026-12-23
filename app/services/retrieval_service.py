import math
from app.db.session import connect
from app.services.embedding_service import embedding


def cosine(a: dict, b: dict) -> float:
    shared = set(a) & set(b)
    dot = sum(a[k] * b[k] for k in shared)
    norm_a = math.sqrt(sum(v * v for v in a.values()))
    norm_b = math.sqrt(sum(v * v for v in b.values()))
    return dot / (norm_a * norm_b) if norm_a and norm_b else 0.0


def retrieve(interview_id: str, query: str, limit: int = 4) -> list[dict]:
    with connect() as db:
        rows = db.execute(
            "SELECT chunk_text, section, page_number FROM resume_chunks "
            "WHERE interview_id = ? ORDER BY id",
            (interview_id,),
        ).fetchall()
    query_vector = embedding(query)
    ranked = [
        (cosine(query_vector, embedding(row["chunk_text"])), dict(row))
        for row in rows
    ]
    ranked.sort(key=lambda item: item[0], reverse=True)
    return [item[1] for item in ranked[:limit] if item[0] > 0]
