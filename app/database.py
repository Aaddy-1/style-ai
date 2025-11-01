# app/database.py
import os
import firebase_admin
from firebase_admin import credentials, firestore

# --- Initialization ---
db = None

try:
    # 1. Get the path from the standard environment variable
    creds_path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")

    if not creds_path or not os.path.exists(creds_path):
        # Fallback for local testing if GOOGLE_APPLICATION_CREDENTIALS is not set
        raise FileNotFoundError(
            "GOOGLE_APPLICATION_CREDENTIALS not set or file not found."
        )

    # 2. Initialize the Firebase app using the service account key
    cred = credentials.Certificate(creds_path)
    firebase_admin.initialize_app(cred)

    # 3. Get the Firestore client instance
    db = firestore.client()
    print("✅ Firestore initialized successfully.")

except Exception as e:
    # This will catch errors like "File not found" or "Invalid credentials"
    print(
        f"🚨 CRITICAL ERROR: Could not initialize Firestore. Data saving is disabled. Error: {e}"
    )


# --- Core Functionality ---


def save_user_feedback(
    query_image_path: str, item_id: str, feedback: str, item_metadata: dict
):
    """
    Saves a user interaction (like/dislike) to the 'feedback' collection in Firestore.

    Args:
        query_image_path: The web path of the image the user uploaded (The Anchor).
        item_id: The unique ID of the search result (The Positive/Negative ID).
        feedback: 'like' or 'dislike'.
        item_metadata: Metadata like image_url, source, and product url.

    Returns:
        bool: True if save was successful, False otherwise.
    """
    if db is None:
        return False

    try:
        data = {
            "timestamp": firestore.SERVER_TIMESTAMP,
            "query_image_path": query_image_path,
            "result_item_id": item_id,
            "feedback": feedback,
            "item_metadata": item_metadata,
        }

        # Saves to the 'feedback' collection; the collection is created if it doesn't exist.
        db.collection("feedback").add(data)

        return True

    except Exception as e:
        print(f"❌ Error saving feedback to Firestore: {e}")
        return False
