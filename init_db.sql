CREATE DATABASE IF NOT EXISTS text_summarizer_db;
USE text_summarizer_db;

CREATE TABLE IF NOT EXISTS summaries (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    source_text LONGTEXT NOT NULL,
    summary_text LONGTEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
