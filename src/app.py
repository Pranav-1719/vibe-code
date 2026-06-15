import os
import logging
from flask import Flask, request, jsonify
from werkzeug.utils import secure_filename

from .processor import process_file
from .sqlite_helper import init_db

# Configure basic logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

app = Flask(__name__)

# Ensure uploads directory exists
UPLOAD_FOLDER = os.path.join(os.getcwd(), 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Initialize SQLite database
init_db()

@app.route('/', methods=['GET'])
def health_check():
    """Health check endpoint for Render."""
    return jsonify({
        "status": "ok",
        "message": "Render document pipeline active"
    }), 200

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handles file uploads and triggers processing."""
    # check if the post request has the file part
    if 'file' not in request.files:
        logging.error('No file part in the request')
        return jsonify({"error": "No file part in the request"}), 400
        
    file = request.files['file']
    
    # If the user does not select a file, the browser submits an
    # empty file without a filename.
    if file.filename == '':
        logging.error('No selected file')
        return jsonify({"error": "No selected file"}), 400
        
    if file:
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        try:
            # Save file locally
            file.save(filepath)
            logging.info(f"Saved uploaded file to {filepath}")
            
            # Process the file and store metadata in SQLite
            metadata = process_file(filepath, filename)
            
            return jsonify({
                "status": "success",
                "message": "File processed and metadata stored successfully.",
                "metadata": metadata
            }), 200
            
        except Exception as e:
            logging.error(f"Error processing file {filename}: {e}")
            return jsonify({"error": f"Internal Server Error: {str(e)}"}), 500

if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=PORT, debug=True)
