import re
from collections import Counter


def embedding(text: str) -> dict:
    terms = re.findall(r"[a-z0-9+#]+", text.lower())
    return dict(Counter(terms))
