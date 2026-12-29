CREATE EXTENSION IF NOT EXISTS vector;

CREATE SCHEMA IF NOT EXISTS faq;

SELECT extname, extversion
FROM pg_extension
WHERE extname = 'vector';
