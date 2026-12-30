import re
from functools import lru_cache

from db import search_faqs_by_embedding
from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def load_model():
    """Load the embedding model once."""
    return SentenceTransformer(MODEL_NAME)


def search_faqs(question, top_k=5):
    """Convert a question into an embedding and search FAQs."""

    model = load_model()

    embedding = model.encode(question, normalize_embeddings=True).tolist()

    return search_faqs_by_embedding(embedding, top_k)


def extract_placeholders(response):
    """Extract unique placeholders from an FAQ response."""

    return list(dict.fromkeys(re.findall(r"\{\{(.*?)\}\}", response)))


def generate_answer(response, values):
    """Replace FAQ placeholders with supplied values."""

    for placeholder, value in values.items():
        response = response.replace("{{" + placeholder + "}}", value.strip())

    return response
