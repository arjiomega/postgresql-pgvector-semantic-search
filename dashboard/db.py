import os

import psycopg2

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": int(os.getenv("DB_PORT", "5434")),
    "dbname": os.getenv("DB_NAME", "faqdb"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", "postgres"),
}


def search_faqs_by_embedding(embedding, top_k=5):
    """Retrieve FAQs using a precomputed query embedding."""

    embedding_string = "[" + ",".join(map(str, embedding)) + "]"

    conn = psycopg2.connect(**DB_CONFIG)

    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    id,
                    instruction,
                    category,
                    intent,
                    response,
                    1 - (embedding <=> %s::vector) AS similarity
                FROM faq.faq_documents
                WHERE embedding IS NOT NULL
                ORDER BY embedding <=> %s::vector
                LIMIT %s;
                """,
                (embedding_string, embedding_string, top_k),
            )

            rows = cursor.fetchall()

            return [
                {
                    "id": row[0],
                    "question": row[1],
                    "category": row[2],
                    "intent": row[3],
                    "response": row[4],
                    "similarity": float(row[5]),
                }
                for row in rows
            ]

    finally:
        conn.close()
