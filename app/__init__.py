import os
from flask import Flask
from dotenv import load_dotenv

load_dotenv()

# Get the absolute path of the project's root directory
BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))

# Create the Flask app instance
# We explicitly point 'static_folder' to the root 'static' directory
app = Flask(__name__, static_folder=os.path.join(BASE_DIR, "static"))

# Set the upload folder path in the app's configuration
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Ensure the upload folder exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Import the routes module
# This is done at the end to avoid circular imports
from app import routes
