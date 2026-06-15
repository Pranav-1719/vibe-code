#!/bin/bash

PORT=${PORT:-8080}
URL="http://localhost:${PORT}/"

echo "Sending mock Pub/Sub message to $URL"

# We pass bucketId and objectId in attributes to mimic GCS notification format
curl -X POST $URL \
  -H "Content-Type: application/json" \
  -d '{
    "message": {
      "attributes": {
        "bucketId": "test-bucket",
        "objectId": "test-file.txt",
        "eventType": "OBJECT_FINALIZE"
      },
      "data": "eyAidGVzdCI6ICJkYXRhIiB9",
      "messageId": "1234567890"
    },
    "subscription": "projects/my-project/subscriptions/my-sub"
  }'

echo -e "\n\nRequest completed. Check the Flask app logs above."
