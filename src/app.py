import base64
import json
import logging
import os
from flask import Flask, request

from .processor import process_file

# Configure basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

app = Flask(__name__)

@app.route('/', methods=['POST'])
def receive_pubsub_message():
    """Receives a Pub/Sub push notification."""
    envelope = request.get_json()
    if not envelope:
        msg = 'No Pub/Sub message received'
        logging.error(f'Bad Request: {msg}')
        return f'Bad Request: {msg}', 400

    if not isinstance(envelope, dict) or 'message' not in envelope:
        msg = 'Invalid Pub/Sub message format'
        logging.error(f'Bad Request: {msg}')
        return f'Bad Request: {msg}', 400

    pubsub_message = envelope['message']

    # GCS notifications send metadata in attributes
    attributes = pubsub_message.get('attributes', {})
    event_type = attributes.get('eventType')
    bucket_id = attributes.get('bucketId')
    object_id = attributes.get('objectId')

    # If it's a test message or missing GCS attributes, try to read from data (for local testing)
    if not bucket_id or not object_id:
        if isinstance(pubsub_message.get('data'), str):
            try:
                data = base64.b64decode(pubsub_message['data']).decode('utf-8').strip()
                data_json = json.loads(data)
                bucket_id = data_json.get('bucketId')
                object_id = data_json.get('objectId')
                event_type = data_json.get('eventType', 'OBJECT_FINALIZE')
            except Exception as e:
                logging.warning(f"Could not parse data as JSON: {e}")

    if not bucket_id or not object_id:
        msg = 'Missing bucketId or objectId in message attributes'
        logging.error(msg)
        return f'Bad Request: {msg}', 400

    # Only process new or overwritten files
    if event_type and event_type != 'OBJECT_FINALIZE':
        logging.info(f"Ignoring event type {event_type} for {bucket_id}/{object_id}")
        return '', 204

    try:
        process_file(bucket_id, object_id)
        return '', 204
    except Exception as e:
        logging.error(f"Error processing file {object_id}: {e}")
        # Return 500 so Pub/Sub will automatically retry the delivery
        return f'Internal Server Error: {e}', 500

if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=PORT, debug=True)
