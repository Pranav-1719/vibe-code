import sqlite3
import json
import logging
import os

DB_PATH = os.environ.get('DB_PATH', 'metadata.db')

def init_db():
    """Initializes the SQLite database and creates the metadata table if it doesn't exist."""
    logging.info(f"Initializing SQLite database at {DB_PATH}")
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS metadata (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            size INTEGER,
            content_type TEXT,
            word_count INTEGER,
            tags TEXT,
            ocr_text_preview TEXT,
            process_timestamp TEXT
        )
    ''')
    conn.commit()
    conn.close()

def insert_metadata(metadata):
    """Inserts a single metadata dictionary into the SQLite database."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    tags_json = json.dumps(metadata.get('tags', []))
    
    cursor.execute('''
        INSERT INTO metadata (
            filename, size, content_type, word_count, tags, ocr_text_preview, process_timestamp
        ) VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (
        metadata.get('filename'),
        metadata.get('size'),
        metadata.get('content_type'),
        metadata.get('word_count'),
        tags_json,
        metadata.get('ocr_text_preview'),
        metadata.get('process_timestamp')
    ))
    
    conn.commit()
    conn.close()
    logging.info(f"Successfully inserted metadata into SQLite for {metadata.get('filename')}.")
