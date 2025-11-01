# app/database.py
import os
import firebase_admin
from firebase_admin import credentials, firestore

# --- Initialization ---
db = None

try:
    # 1. Check for the local environment variable
    creds_path = os.environ.get("GOOGLE_APPLICATION_CREDENTIALS")

    if creds_path and os.path.exists(creds_path):
        # LOCAL DEVELOPMENT: Use the JSON key file
        cred = credentials.Certificate(creds_path)
        firebase_admin.initialize_app(cred)
        print("✅ Firestore initialized successfully (using local JSON key).")
    else:
        # PRODUCTION (Cloud Run): Use Application Default Credentials (ADC)
        # This automatically finds the attached service account.
        firebase_admin.initialize_app()
        print(
            "✅ Firestore initialized successfully (using Application Default Credentials)."
        )

    # 3. Get the Firestore client instance
    db = firestore.client()

except Exception as e:
    # This will catch errors if ADC fails (e.g., permissions)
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
