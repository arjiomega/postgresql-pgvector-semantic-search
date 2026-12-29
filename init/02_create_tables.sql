CREATE TABLE IF NOT EXISTS faq.faq_documents (
    id BIGSERIAL PRIMARY KEY,
    flags TEXT,
    instruction TEXT NOT NULL,
    category TEXT,
    intent TEXT,
    response TEXT NOT NULL,
    embedding VECTOR(384),
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);
