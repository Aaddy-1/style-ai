import os
from flask import request, jsonify, send_from_directory
from werkzeug.utils import secure_filename
from app import app  # Import the app instance from __init__.py


@app.route("/")
def index():
    """Serves the main index.html file."""
    # app.static_folder is already set to the root 'static' dir in __init__.py
    return send_from_directory(app.static_folder, "index.html")


@app.route("/api/search", methods=["POST"])
def api_search():
    """
    Handles the image upload and calls the search service.
    """
    if "file" not in request.files:
        return jsonify({"error": "No file part"}), 400

    file = request.files["file"]

    if file.filename == "":
        return jsonify({"error": "No selected file"}), 400

    if file:
        # Secure the filename (e.g., "my_shirt.jpg")
        filename = secure_filename(file.filename)

        # Save the file to the 'uploads' folder
        filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(filepath)

        # --- MVP Placeholder ---
        # In the next step, we will replace this placeholder
        # with a call to services.py to get real API results.

        # For now, just return a success message with the file path
        return jsonify(
            {
                "message": "File uploaded successfully",
                "query_image_path": filepath,
                "results": [
                    # Placeholder data
                    {
                        "id": 1,
                        "image_url": "https://via.placeholder.com/300x400?text=Result+1",
                        "source": "Placeholder Store",
                    },
                    {
                        "id": 2,
                        "image_url": "https://via.placeholder.com/300x400?text=Result+2",
                        "source": "Placeholder Store",
                    },
                    {
                        "id": 3,
                        "image_url": "https://via.placeholder.com/300x400?text=Result+3",
                        "source": "Placeholder Store",
                    },
                ],
            }
        )

    return jsonify({"error": "An unknown error occurred"}), 500


# Optional: Add a route to serve uploaded images
# This helps the frontend display the image the user just uploaded
@app.route("/uploads/<filename>")
def uploaded_file(filename):
    """Serves a file from the uploads directory."""
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)
