import os
import mimetypes
import logging

def get_file_metadata(filepath):
    """Retrieves metadata for a local file."""
    if not os.path.exists(filepath):
        logging.error(f"File {filepath} not found.")
        return None
        
    size = os.path.getsize(filepath)
    content_type, _ = mimetypes.guess_type(filepath)
    
    if not content_type:
        content_type = 'application/octet-stream'
        
    return {
        "size": size,
        "content_type": content_type
    }

def get_file_contents(filepath):
    """Retrieves the string contents of a local file."""
    if not os.path.exists(filepath):
        logging.error(f"File {filepath} not found.")
        return None
        
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        logging.error(f"Failed to read file {filepath}: {e}")
        return None
