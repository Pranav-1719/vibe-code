import logging
import datetime
from .local_helper import get_file_metadata, get_file_contents
from .sqlite_helper import insert_metadata

def process_file(filepath, filename):
    """Processes a local file and saves its metadata to SQLite."""
    logging.info(f"Processing local file: {filepath}")
    
    # 1. Get File Metadata
    file_metadata = get_file_metadata(filepath)
    if not file_metadata:
        raise ValueError(f"Could not retrieve metadata for {filepath}")
        
    size = file_metadata.get('size', 0)
    content_type = file_metadata.get('content_type', 'application/octet-stream')
    
    # 2. Simulate OCR / Data Extraction
    word_count = 0
    tags = []
    ocr_text_preview = ""
    
    if filename.endswith('.txt') or 'text' in content_type:
        # Actually read the text
        contents = get_file_contents(filepath)
        if contents:
            words = contents.split()
            word_count = len(words)
            ocr_text_preview = contents[:200] + "..." if len(contents) > 200 else contents
            
            # Simple keyword extraction for simulation
            keywords = ["important", "urgent", "invoice", "receipt", "confidential"]
            tags = [kw for kw in keywords if kw in contents.lower()]
            if not tags:
                tags = ["processed"]
    else:
        # Mock the extraction for binary files (e.g. PDFs, images)
        logging.info(f"Simulating OCR for binary file: {filename}")
        word_count = 100 + (size % 500) # Deterministic fake word count
        ocr_text_preview = f"[Simulated OCR output for {filename} - {size} bytes]"
        tags = ["simulated", "binary", content_type.split('/')[-1]]

    # 3. Construct Metadata Row
    now = datetime.datetime.now(datetime.timezone.utc)
    metadata_row = {
        "filename": filename,
        "size": size,
        "content_type": content_type,
        "word_count": word_count,
        "tags": tags,
        "ocr_text_preview": ocr_text_preview,
        "process_timestamp": now.isoformat()
    }
    
    logging.info(f"Generated metadata: {metadata_row}")
    
    # 4. Insert into SQLite
    insert_metadata(metadata_row)
    
    return metadata_row
