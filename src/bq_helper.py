from google.cloud import bigquery
import logging
import os

def insert_metadata_to_bq(metadata):
    """Streams a single metadata dictionary into BigQuery."""
    client = bigquery.Client()
    
    # We expect these as environment variables, falling back if not set
    project_id = os.environ.get('GOOGLE_CLOUD_PROJECT') or client.project
    dataset_id = os.environ.get('BQ_DATASET', 'document_pipeline')
    table_id = os.environ.get('BQ_TABLE', 'metadata')
    
    table_ref = f"{project_id}.{dataset_id}.{table_id}"
    
    logging.info(f"Inserting row into {table_ref}")
    
    # insert_rows_json expects a list of dictionaries
    errors = client.insert_rows_json(table_ref, [metadata])
    
    if errors:
        logging.error(f"Encountered errors while inserting rows: {errors}")
        raise RuntimeError(f"BigQuery insertion failed: {errors}")
        
    logging.info("Successfully inserted metadata into BigQuery.")
