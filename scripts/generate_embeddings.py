import os

import psycopg2
from psycopg2.extras import execute_values
from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
BATCH_SIZE = 128

# Connect to PostgreSQL

conn = psycopg2.connect(
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "5433")),
    dbname=os.getenv("DB_NAME", "faqdb"),
    user=os.getenv("DB_USER", "postgres"),
    password=os.getenv("DB_PASSWORD", "postgres"),
)

try:
    with conn.cursor() as cur:
        # Only select FAQs that don't have embeddings yet
        cur.execute("""
            SELECT id, instruction
            FROM faq.faq_documents
            WHERE embedding IS NULL
            ORDER BY id;
        """)

        records = cur.fetchall()

    print(f"FAQs waiting for embeddings: {len(records)}")

    if not records:
        print("All FAQ records already have embeddings.")
    else:
        # Load the embedding model
        print(f"Loading model: {MODEL_NAME}")
        model = SentenceTransformer(MODEL_NAME)

        # Process records in batches
        for start in range(0, len(records), BATCH_SIZE):
            batch = records[start : start + BATCH_SIZE]

            ids = [record[0] for record in batch]
            questions = [record[1] for record in batch]

            embeddings = model.encode(
                questions,
                batch_size=64,
                show_progress_bar=False,
                normalize_embeddings=True,
            )

            # Convert vectors to pgvector-compatible strings
            updates = [
                (
                    faq_id,
                    "[" + ",".join(f"{value:.8f}" for value in embedding) + "]",
                )
                for faq_id, embedding in zip(ids, embeddings)
            ]

            with conn.cursor() as cur:
                execute_values(
                    cur,
                    """
                    UPDATE faq.faq_documents AS faq
                    SET embedding = data.embedding::vector
                    FROM (VALUES %s) AS data(id, embedding)
                    WHERE faq.id = data.id;
                    """,
                    updates,
                    template="(%s, %s)",
                )

            conn.commit()

            completed = min(start + BATCH_SIZE, len(records))
            print(f"Processed {completed}/{len(records)} FAQs")

    print("Embedding generation completed.")

finally:
    conn.close()
