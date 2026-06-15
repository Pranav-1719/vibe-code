# Serverless Document Processing Pipeline

An event-driven serverless document processing pipeline built on Google Cloud.

## Architecture

1.  **Cloud Storage**: Users upload documents here.
2.  **Pub/Sub**: Cloud Storage publishes an `OBJECT_FINALIZE` event to a topic.
3.  **Cloud Run**: A Push Subscription calls the Python Flask application when an event is received.
4.  **Processor Engine**: The app reads the metadata and file contents from GCS. It performs simulated OCR, extracting a word count and tagging keywords.
5.  **BigQuery**: The metadata is streamed directly into a BigQuery table for analytics.

## Folder Structure

*   `src/`: Contains the Flask application (`app.py`), the simulated OCR logic (`processor.py`), and helper modules for BigQuery and GCS.
*   `deploy.sh`: Shell script to create all required infrastructure (Bucket, Topic, BigQuery, Cloud Run, Subscriptions).
*   `test_local.sh`: Sends a mock Pub/Sub request to a locally running Flask instance.
*   `test_cloud.sh`: Uploads a file to GCS and queries BigQuery to verify the end-to-end flow.

## Getting Started

### Prerequisites

Ensure you have the `gcloud` CLI installed and authenticated.

```bash
gcloud auth login
gcloud config set project YOUR_PROJECT_ID
```

### Local Testing

1.  Install dependencies: `pip install -r requirements.txt`
2.  Start the Flask app: `python -m flask --app src.app run --port 8080`
3.  In another terminal, run `./test_local.sh`

*(Note: Local testing requires `GOOGLE_APPLICATION_CREDENTIALS` to be set or `gcloud auth application-default login` to have been run if the processor attempts to reach GCS/BigQuery.)*

### Deployment

To deploy the entire pipeline to your Google Cloud project:

```bash
chmod +x deploy.sh
./deploy.sh
```

### End-to-End Test

After deployment, the script will output the created Bucket and Dataset names.

```bash
chmod +x test_cloud.sh
./test_cloud.sh <BUCKET_NAME> <DATASET_NAME>
```

### Clean Up

Once you are done testing, you can delete the resources to avoid incurring further charges. Run the following commands, replacing the placeholders with the actual names generated during deployment:

```bash
# Delete Cloud Run Service
gcloud run services delete <SERVICE_NAME> --region=us-central1 --quiet

# Delete Pub/Sub Subscription and Topic
gcloud pubsub subscriptions delete <SUB_NAME> --quiet
gcloud pubsub topics delete <TOPIC_NAME> --quiet

# Delete GCS Bucket (and its contents)
gcloud storage rm --recursive gs://<BUCKET_NAME>

# Delete BigQuery Dataset (and its tables)
bq rm -r -f -d <DATASET_NAME>
```
