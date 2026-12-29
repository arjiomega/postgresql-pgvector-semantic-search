CREATE INDEX IF NOT EXISTS faq_documents_embedding_hnsw_idx
ON faq.faq_documents
USING hnsw (embedding vector_cosine_ops);

ANALYZE faq.faq_documents;
