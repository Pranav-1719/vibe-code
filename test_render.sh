#!/bin/bash

PORT=${PORT:-8080}
URL="http://localhost:${PORT}"

echo "1. Checking Health Endpoint (GET /)"
curl -s $URL/ | jq . || curl -s $URL/

echo -e "\n\n2. Creating a sample file for upload..."
FILENAME="sample_render_$(date +%s).txt"
cat <<EOF > $FILENAME
This is a sample document for testing the Render deployment.
It contains some text and IMPORTANT keywords like URGENT and INVOICE.
EOF

echo -e "\n3. Uploading file to POST /upload"
curl -X POST -F "file=@$FILENAME" $URL/upload | jq . || curl -X POST -F "file=@$FILENAME" $URL/upload

echo -e "\n\n4. Cleaning up local sample file..."
rm $FILENAME

echo -e "\nDone! Check metadata.db using 'sqlite3 metadata.db' to verify database persistence."
