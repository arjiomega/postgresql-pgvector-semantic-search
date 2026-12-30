# FAQ Semantic Search with PostgreSQL and pgvector

I built this project to explore how PostgreSQL can be used for semantic search with vector embeddings. Using pgvector and Sentence Transformers, I stored FAQ embeddings directly in PostgreSQL and used vector similarity search to find relevant answers based on the meaning of a user's question.

I also built a Streamlit dashboard where users can enter questions, view the most relevant FAQ results, and personalize answer templates by providing missing information.

## Project Overview

One of the main differences between semantic search and traditional keyword search is that semantic search looks for similar meanings rather than relying only on matching words.

I used the [Bitext Customer Support Dataset](https://huggingface.co/datasets/bitext/Bitext-customer-support-llm-chatbot-training-dataset), which contains 26,872 customer support question-and-answer pairs.

The main things I worked on were:

- Downloading and exploring the FAQ dataset.
- Importing FAQ records into PostgreSQL.
- Generating text embeddings using Sentence Transformers.
- Storing 384-dimensional embeddings using pgvector.
- Creating an HNSW index for approximate nearest-neighbor search.
- Implementing cosine similarity search to retrieve relevant FAQs.
- Comparing HNSW search with exact vector search.
- Building a Streamlit dashboard to search and personalize FAQ responses.

The main idea was to keep the FAQ data and vector embeddings in PostgreSQL and use the database to handle similarity searches instead of relying on a separate vector database.

## System Architecture

PostgreSQL is at the center of the project. It stores the FAQ records and their embeddings, while pgvector handles similarity searches. Python is used to generate embeddings and communicate with the database, and Streamlit provides the search interface.

```mermaid
flowchart TB
    subgraph DATA["FAQ Dataset"]
        CSV["Bitext Customer Support CSV"]
    end

    subgraph DB["PostgreSQL + pgvector"]
        TABLE["FAQ Documents"]
        VECTOR["Vector Embeddings"]
        INDEX["HNSW Index"]
        SEARCH["Cosine Similarity Search"]
    end

    subgraph PYTHON["Python Application"]
        IMPORT["FAQ Importer"]
        MODEL["Sentence Transformers"]
        GENERATE["Embedding Generator"]
        QUERY["Search Service"]
    end

    subgraph APP["Streamlit Dashboard"]
        UI["Search Interface"]
        RESULTS["FAQ Results"]
        PERSONALIZE["Answer Personalization"]
    end

    CSV --> IMPORT
    IMPORT --> TABLE
    TABLE --> GENERATE
    MODEL --> GENERATE
    GENERATE --> VECTOR
    VECTOR --> INDEX

    UI --> QUERY
    QUERY --> MODEL
    MODEL --> QUERY
    QUERY --> SEARCH
    INDEX --> SEARCH
    SEARCH --> RESULTS
    RESULTS --> PERSONALIZE
    PERSONALIZE --> UI
```

## Semantic Search Workflow

I use the `all-MiniLM-L6-v2` Sentence Transformers model to convert FAQ questions into 384-dimensional embeddings.

The same model is used when a user submits a search query. PostgreSQL compares the query embedding against the stored FAQ embeddings using cosine distance and returns the closest matches.

```mermaid
flowchart TD
    A["FAQ Dataset"] --> B["Import FAQs into PostgreSQL"]
    B --> C["Generate FAQ Embeddings"]
    C --> D["Store Embeddings using pgvector"]
    D --> E["Create HNSW Index"]

    F["User Search Question"] --> G["Generate Query Embedding"]
    G --> H["Cosine Similarity Search"]
    E --> H
    H --> I["Retrieve Top 5 FAQs"]
    I --> J["Display Search Results"]
    J --> K["Select FAQ"]
    K --> L["Extract Response Placeholders"]
    L --> M["Collect User Information"]
    M --> N["Generate Personalized Answer"]
```

### Embedding Model

| Setting | Value |
|---|---|
| Model | `sentence-transformers/all-MiniLM-L6-v2` |
| Embedding dimension | 384 |
| Similarity metric | Cosine distance |
| Vector index | HNSW |
| Results returned | Top 5 |

### Vector Search Query

I use the pgvector cosine distance operator (`<=>`) to retrieve the nearest FAQ embeddings.

```sql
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
```

## Search Performance

I also created a benchmark to compare HNSW approximate nearest-neighbor search against exact vector search.

The initial benchmark produced the following results using five test queries:

| Metric | HNSW Search | Exact Search |
|---|---:|---:|
| Average query time | 4.189 ms | 59.723 ms |
| Recall@5 | 100% | 100% (reference) |

The HNSW search was approximately **14.26x faster** in this benchmark.

These results are from an initial local test and may vary depending on hardware and database configuration.

## Technology Stack

| Technology | How I used it |
|---|---|
| PostgreSQL 17 | Stores FAQ records and embeddings |
| pgvector | Stores and searches vector embeddings |
| Sentence Transformers | Generates text embeddings |
| all-MiniLM-L6-v2 | Embedding model |
| Python | Data processing and search logic |
| Pandas | Reads and processes the FAQ dataset |
| Streamlit | Search dashboard |
| Docker Compose | Runs the database, workers, and dashboard |
| uv | Manages Python dependencies |
| SQL | Creates tables, indexes, and vector search queries |
