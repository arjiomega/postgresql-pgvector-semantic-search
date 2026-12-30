import os

import pandas as pd
import psycopg2

# Load the cleaned FAQ dataset
df = pd.read_csv("data/faqs_cleaned.csv")

# Connect to PostgreSQL
conn = psycopg2.connect(
    host=os.getenv("DB_HOST", "localhost"),
    port=int(os.getenv("DB_PORT", "5433")),
    dbname=os.getenv("DB_NAME", "faqdb"),
    user=os.getenv("DB_USER", "postgres"),
    password=os.getenv("DB_PASSWORD", "postgres"),
)


try:
    with conn, conn.cursor() as cur:
        cur.execute("TRUNCATE TABLE faq.faq_documents RESTART IDENTITY;")
        # Insert FAQ records
        insert_query = """
                INSERT INTO faq.faq_documents (
                    flags,
                    instruction,
                    category,
                    intent,
                    response
                )
                VALUES (%s, %s, %s, %s, %s)
            """

        records = [
            (
                flags,
                instruction,
                category,
                intent,
                response,
            )
            for flags, instruction, category, intent, response in df.itertuples(
                index=False, name=None
            )
        ]

        cur.executemany(insert_query, records)

    print(f"Successfully imported {len(records)} FAQ records.")

finally:
    conn.close()
