import os
from flask import request, jsonify, send_from_directory
from werkzeug.utils import secure_filename
from app import app  # Import the app instance from __init__.py
from app import services  # <-- ADD THIS
from app import database
import requests  # <-- ADD THIS (for exception handling)


@app.route("/")
def index():
    """Serves the main index.html file."""
    # app.static_folder is already set to the root 'static' dir in __init__.py
    return send_from_directory(app.static_folder, "index.html")


@app.route("/api/search", methods=["POST"])
def api_search():
    """
    Handles image upload, uploads to GCS, and calls the search service.
    """
    if "file" not in request.files:
        return jsonify({"error": "No file part"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No selected file"}), 400

    if file:
        filename = secure_filename(file.filename)
        # 1. Save locally (temporarily)
        local_filepath = os.path.join(app.config["UPLOAD_FOLDER"], filename)
        file.save(local_filepath)

        try:
            # 2. Upload to GCS to get a permanent URL
            # We'll use the filename as the name in the bucket
            permanent_gcs_url = services.upload_to_gcs(
                local_file_path=local_filepath, destination_blob_name=filename
            )

            # 3. Call the service to get REAL results
            results = services.search_by_image(local_filepath)

            # 4. Return the PERMANENT GCS URL in the response
            return jsonify(
                {
                    "message": "File uploaded successfully",
                    # THE FIX: This is now a permanent GCS URL
                    "query_image_path": permanent_gcs_url,
                    "results": results,
                }
            )

        except requests.exceptions.RequestException as e:
            return (jsonify({"error": f"API call failed: {str(e)}"}), 502)
        except Exception as e:
            # This will catch GCS upload errors or other issues
            return (jsonify({"error": f"An error occurred: {str(e)}"}), 500)

        finally:
            # 5. (Optional but recommended) Clean up the local file
            if os.path.exists(local_filepath):
                os.remove(local_filepath)


# Optional: Add a route to serve uploaded images
# This helps the frontend display the image the user just uploaded
@app.route("/uploads/<filename>")
def uploaded_file(filename):
    """Serves a file from the uploads directory."""
    return send_from_directory(app.config["UPLOAD_FOLDER"], filename)


@app.route("/api/feedback", methods=["POST"])
def api_feedback():
    """
    Handles POST requests from the frontend to save user feedback data (like/dislike) to Firestore.
    """
    # 1. Get JSON data from the request body
    data = request.get_json()

    # 2. Check for required data fields
    required_fields = ["query_image_path", "item_id", "feedback", "item_metadata"]
    if not all(field in data for field in required_fields):
        return jsonify({"error": "Missing required feedback fields."}), 400

    # 3. Call the Firestore saving function
    success = database.save_user_feedback(
        query_image_path=data["query_image_path"],
        item_id=data["item_id"],
        feedback=data["feedback"],
        item_metadata=data["item_metadata"],
    )

    if success:
        # Success response - data saved to Firestore
        return (
            jsonify({"message": f"Feedback '{data['feedback']}' saved successfully."}),
            200,
        )
    else:
        # Failure response - returns 500 if Firestore was not initialized or save failed
        return (
            jsonify(
                {
                    "error": "Failed to save feedback data to the database. Check server logs."
                }
            ),
            500,
        )
