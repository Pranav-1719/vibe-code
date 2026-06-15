import logging
import datetime
from .gcs_helper import get_file_metadata, get_file_contents
from .bq_helper import insert_metadata_to_bq

def process_file(bucket_name, object_name):
    """Processes a file and streams its metadata to BigQuery."""
    logging.info(f"Processing gs://{bucket_name}/{object_name}")
    
    # 1. Get GCS Metadata
    gcs_metadata = get_file_metadata(bucket_name, object_name)
    if not gcs_metadata:
        raise ValueError(f"Could not retrieve metadata for {object_name}")
        
    size = gcs_metadata.get('size', 0)
    content_type = gcs_metadata.get('content_type', 'application/octet-stream')
    
    # 2. Simulate OCR / Data Extraction
    word_count = 0
    tags = []
    ocr_text_preview = ""
    
    if object_name.endswith('.txt') or 'text' in content_type:
        # Actually read the text
        contents = get_file_contents(bucket_name, object_name)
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
        logging.info(f"Simulating OCR for binary file: {object_name}")
        word_count = 100 + (size % 500) # Deterministic fake word count
        ocr_text_preview = f"[Simulated OCR output for {object_name} - {size} bytes]"
        tags = ["simulated", "binary", content_type.split('/')[-1]]

    # 3. Construct BigQuery Row
    now = datetime.datetime.now(datetime.timezone.utc)
    bq_row = {
        "filename": object_name,
        "bucket": bucket_name,
        "size": size,
        "content_type": content_type,
        "word_count": word_count,
        "tags": tags,
        "ocr_text_preview": ocr_text_preview,
        "process_timestamp": now.isoformat()
    }
    
    logging.info(f"Generated metadata: {bq_row}")
    
    # 4. Insert into BigQuery
    insert_metadata_to_bq(bq_row)
    
    return bq_row
