#!/bin/bash

if [ "$#" -ne 2 ]; then
    echo "Usage: ./test_cloud.sh <BUCKET_NAME> <BQ_DATASET>"
    exit 1
fi

BUCKET_NAME=$1
BQ_DATASET=$2
PROJECT_ID=$(gcloud config get-value project)
FILENAME="sample_invoice_$(date +%s).txt"

echo "1. Creating a sample text file: $FILENAME"
cat <<EOF > $FILENAME
This is a sample document.
It is an IMPORTANT invoice that needs to be processed.
Please handle this URGENT request.
EOF

echo "2. Uploading $FILENAME to gs://$BUCKET_NAME"
gcloud storage cp $FILENAME gs://$BUCKET_NAME/

echo "3. Waiting for Cloud Run to process the file..."
sleep 15

echo "4. Querying BigQuery dataset $BQ_DATASET for the results"
bq query --use_legacy_sql=false \
"SELECT filename, word_count, tags, ocr_text_preview, process_timestamp 
 FROM \`$PROJECT_ID.$BQ_DATASET.metadata\` 
 WHERE filename = '$FILENAME'"

echo "Cleaning up local file"
rm $FILENAME
