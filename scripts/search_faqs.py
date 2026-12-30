import psycopg2
from sentence_transformers import SentenceTransformer

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

# A sample user question
query = "How can I find out when my package will arrive?"

# Generate the query embedding
model = SentenceTransformer(MODEL_NAME)

query_embedding = model.encode(
    query,
    normalize_embeddings=True,
)

# Convert embedding to pgvector format
embedding_string = "[" + ",".join(f"{value:.8f}" for value in query_embedding) + "]"

# Connect to PostgreSQL
conn = psycopg2.connect(
    host="localhost",
    port=5433,
    dbname="faqdb",
    user="postgres",
    password="postgres",
)

try:
    with conn.cursor() as cur:
        cur.execute(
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
            LIMIT 5;
            """,
            (embedding_string, embedding_string),
        )

        results = cur.fetchall()

    print(f"\nSearch query: {query}")
    print("\nTop 5 matching FAQs:\n")

    for row in results:
        faq_id, question, category, intent, response, similarity = row

        print(f"\nFAQ ID: {faq_id}")
        print(f"Question: {question}")
        print(f"Category: {category}")
        print(f"Intent: {intent}")
        print(f"Similarity: {similarity:.4f}")
        print("\nAnswer:")
        print(response)
        print("\n" + "=" * 100)

finally:
    conn.close()
