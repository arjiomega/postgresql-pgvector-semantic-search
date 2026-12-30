import time

import psycopg2
from sentence_transformers import SentenceTransformer

# Database connection
DB_CONFIG = {
    "host": "localhost",
    "port": 5433,
    "dbname": "faqdb",
    "user": "postgres",
    "password": "postgres",
}

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
TOP_K = 5

TEST_QUERIES = [
    "How can I find out when my package will arrive?",
    "How do I get a refund for my order?",
    "How can I update my account information?",
    "Where can I find my invoice?",
    "How do I cancel my subscription?",
]


def search_faqs(cursor, embedding, use_hnsw=True):
    embedding_string = "[" + ",".join(map(str, embedding)) + "]"

    if use_hnsw:
        cursor.execute("SET LOCAL enable_indexscan = ON")
        cursor.execute("SET LOCAL enable_bitmapscan = ON")
    else:
        cursor.execute("SET LOCAL enable_indexscan = OFF")
        cursor.execute("SET LOCAL enable_bitmapscan = OFF")

    query = """
        SELECT id
        FROM faq.faq_documents
        WHERE embedding IS NOT NULL
        ORDER BY embedding <=> %s::vector
        LIMIT %s;
    """

    start = time.perf_counter()

    cursor.execute(query, (embedding_string, TOP_K))
    results = [row[0] for row in cursor.fetchall()]

    elapsed_ms = (time.perf_counter() - start) * 1000

    return results, elapsed_ms


def calculate_recall(hnsw_results, exact_results):
    exact_ids = set(exact_results)
    hnsw_ids = set(hnsw_results)

    if not exact_ids:
        return 0.0

    return len(hnsw_ids & exact_ids) / len(exact_ids)


def main():
    print("Loading embedding model...")
    model = SentenceTransformer(MODEL_NAME)

    conn = psycopg2.connect(**DB_CONFIG)

    try:
        with conn.cursor() as cursor:
            print("\nRunning benchmark...\n")

            total_hnsw_time = 0
            total_exact_time = 0
            total_recall = 0

            for query in TEST_QUERIES:
                embedding = model.encode(query, normalize_embeddings=True).tolist()

                hnsw_results, hnsw_time = search_faqs(cursor, embedding, use_hnsw=True)

                exact_results, exact_time = search_faqs(
                    cursor, embedding, use_hnsw=False
                )

                recall = calculate_recall(hnsw_results, exact_results)

                total_hnsw_time += hnsw_time
                total_exact_time += exact_time
                total_recall += recall

                print(f"Query: {query}")
                print(f"HNSW time:  {hnsw_time:.3f} ms")
                print(f"Exact time: {exact_time:.3f} ms")
                print(f"Recall@{TOP_K}: {recall:.2%}")
                print("-" * 50)

            count = len(TEST_QUERIES)

            print("\nBENCHMARK SUMMARY")
            print("=" * 50)
            print(f"Queries tested: {count}")
            print(f"Average HNSW time:  {total_hnsw_time / count:.3f} ms")
            print(f"Average exact time: {total_exact_time / count:.3f} ms")
            print(f"Average Recall@{TOP_K}: {total_recall / count:.2%}")

            if total_hnsw_time > 0:
                speedup = total_exact_time / total_hnsw_time
                print(f"Observed speedup: {speedup:.2f}x")

    finally:
        conn.close()


if __name__ == "__main__":
    main()
