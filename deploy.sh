#!/bin/bash
set -e

# Configuration
# Modify these variables or pass them as environment variables
export PROJECT_ID=$(gcloud config get-value project)
export REGION=${REGION:-"us-central1"}
export UNIQUE_ID=${UNIQUE_ID:-$RANDOM}

export BUCKET_NAME="doc-ingest-bucket-${PROJECT_ID}-${UNIQUE_ID}"
export TOPIC_NAME="doc-upload-topic-${UNIQUE_ID}"
export SUB_NAME="doc-upload-sub-${UNIQUE_ID}"
export SERVICE_NAME="doc-processor-service-${UNIQUE_ID}"
export BQ_DATASET="document_pipeline_${UNIQUE_ID}"
export BQ_TABLE="metadata"

echo "======================================================"
echo "Deploying Serverless Pipeline with following config:"
echo "Project: $PROJECT_ID"
echo "Region: $REGION"
echo "Bucket: $BUCKET_NAME"
echo "Topic: $TOPIC_NAME"
echo "Service: $SERVICE_NAME"
echo "Dataset: $BQ_DATASET"
echo "======================================================"

# 1. Enable Required APIs
echo "Enabling necessary Google Cloud APIs..."
gcloud services enable \
    storage.googleapis.com \
    pubsub.googleapis.com \
    run.googleapis.com \
    bigquery.googleapis.com \
    cloudbuild.googleapis.com \
    --project=$PROJECT_ID

# 2. Create BigQuery Dataset and Table
echo "Creating BigQuery Dataset and Table..."
bq --project_id=$PROJECT_ID mk --dataset --location=US $BQ_DATASET || true

# Schema: filename:STRING, bucket:STRING, size:INT64, content_type:STRING, word_count:INT64, tags:STRING (REPEATED), ocr_text_preview:STRING, process_timestamp:TIMESTAMP
SCHEMA="filename:STRING,bucket:STRING,size:INT64,content_type:STRING,word_count:INT64,tags:STRING,ocr_text_preview:STRING,process_timestamp:TIMESTAMP"

# Note: bq command doesn't natively support creating REPEATED fields easily via inline schema strings, 
# so we create a JSON schema file temporarily.
cat <<EOF > /tmp/bq_schema.json
[
  {"name": "filename", "type": "STRING", "mode": "NULLABLE"},
  {"name": "bucket", "type": "STRING", "mode": "NULLABLE"},
  {"name": "size", "type": "INT64", "mode": "NULLABLE"},
  {"name": "content_type", "type": "STRING", "mode": "NULLABLE"},
  {"name": "word_count", "type": "INT64", "mode": "NULLABLE"},
  {"name": "tags", "type": "STRING", "mode": "REPEATED"},
  {"name": "ocr_text_preview", "type": "STRING", "mode": "NULLABLE"},
  {"name": "process_timestamp", "type": "TIMESTAMP", "mode": "NULLABLE"}
]
EOF

bq --project_id=$PROJECT_ID mk --table ${BQ_DATASET}.${BQ_TABLE} /tmp/bq_schema.json || echo "Table already exists"

# 3. Create Pub/Sub Topic
echo "Creating Pub/Sub Topic..."
gcloud pubsub topics create $TOPIC_NAME --project=$PROJECT_ID || true

# Give GCS permission to publish to Pub/Sub
PROJECT_NUMBER=$(gcloud projects describe $PROJECT_ID --format="value(projectNumber)")
PUBSUB_SERVICE_ACCOUNT="service-${PROJECT_NUMBER}@gs-project-accounts.iam.gserviceaccount.com"

gcloud pubsub topics add-iam-policy-binding projects/$PROJECT_ID/topics/$TOPIC_NAME \
    --member="serviceAccount:${PUBSUB_SERVICE_ACCOUNT}" \
    --role="roles/pubsub.publisher" \
    --project=$PROJECT_ID || true

# 4. Create GCS Bucket and Notification
echo "Creating GCS Bucket..."
gcloud storage buckets create gs://$BUCKET_NAME --location=$REGION --project=$PROJECT_ID || true

echo "Configuring GCS Notification to Pub/Sub..."
gcloud storage buckets notifications create gs://$BUCKET_NAME \
    --topic=$TOPIC_NAME \
    --event-types=OBJECT_FINALIZE \
    --project=$PROJECT_ID || true

# 5. Build and Deploy Cloud Run Service
echo "Deploying Cloud Run Service..."
gcloud run deploy $SERVICE_NAME \
    --source . \
    --region $REGION \
    --project $PROJECT_ID \
    --allow-unauthenticated \
    --set-env-vars=BQ_DATASET=$BQ_DATASET,BQ_TABLE=$BQ_TABLE \
    --quiet

# Get the URL of the deployed service
SERVICE_URL=$(gcloud run services describe $SERVICE_NAME --region=$REGION --project=$PROJECT_ID --format="value(status.url)")
echo "Service deployed at: $SERVICE_URL"

# 6. Create Pub/Sub Push Subscription
echo "Creating Pub/Sub Push Subscription to Cloud Run..."
gcloud pubsub subscriptions create $SUB_NAME \
    --topic=$TOPIC_NAME \
    --push-endpoint="${SERVICE_URL}/" \
    --ack-deadline=60 \
    --project=$PROJECT_ID || true

echo "======================================================"
echo "Deployment Complete!"
echo "Test the pipeline by uploading a file to gs://$BUCKET_NAME"
echo "Run ./test_cloud.sh $BUCKET_NAME $BQ_DATASET"
echo "======================================================"
