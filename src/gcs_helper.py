from google.cloud import storage
import logging

def get_file_metadata(bucket_name, object_name):
    """Retrieves metadata for a file in GCS."""
    client = storage.Client()
    bucket = client.bucket(bucket_name)
    blob = bucket.get_blob(object_name)
    
    if not blob:
        logging.error(f"Blob {object_name} not found in bucket {bucket_name}.")
        return None
        
    return {
        "size": blob.size,
        "content_type": blob.content_type,
        "time_created": blob.time_created
    }

def get_file_contents(bucket_name, object_name):
    """Retrieves the string contents of a file in GCS."""
    client = storage.Client()
    bucket = client.bucket(bucket_name)
    blob = bucket.blob(object_name)
    
    if not blob.exists():
        logging.error(f"Blob {object_name} not found in bucket {bucket_name}.")
        return None
        
    # Download as bytes and decode to string
    try:
        contents = blob.download_as_bytes().decode('utf-8')
        return contents
    except Exception as e:
        logging.error(f"Failed to read or decode file {object_name}: {e}")
        return None
