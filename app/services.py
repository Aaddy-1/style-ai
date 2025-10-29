import os
import requests

LYKDAT_API_URL = "https://cloudapi.lykdat.com/v1/global/search"


def search_by_image(image_path):
    """
    Calls the Lykdat Global Search API with an image file and returns formatted results.
    """
    api_key = os.environ.get("LYKDAT_API_KEY")

    if not api_key:
        raise ValueError("LYKDAT_API_KEY must be set in .env")

    payload = {
        "api_key": api_key,
    }

    try:
        # Open the image file in binary-read mode
        with open(image_path, "rb") as f:
            # Prepare the file payload for the POST request
            files = {
                # The key 'image' and filename 'image.jpg' are based on the doc snippet
                "image": (os.path.basename(image_path), f, "image/jpeg")
            }

            # Make the API call
            response = requests.post(LYKDAT_API_URL, data=payload, files=files)

            # Raise an HTTPError for bad responses (4xx or 5xx)
            response.raise_for_status()

            # Convert the successful JSON response to a dict
            raw_results = response.json()

            # Format the raw API data into what our frontend needs
            return _format_lykdat_results(raw_results)

    # Re-raise requests-specific exceptions to be caught by the route
    except requests.exceptions.RequestException as e:
        print(f"Lykdat API request failed: {e}")
        raise e
    except Exception as e:
        print(f"An error occurred in search_by_image: {e}")
        raise


def _format_lykdat_results(raw_results):
    """
    Private helper to format the Lykdat /globalsearch response into a simple list.

    Parses the actual JSON structure:
    { "data": { "result_groups": [ { "similar_products": [ ... ] } ] } }
    """
    formatted_list = []

    # 1. Safely access the list of result groups
    groups = raw_results.get("data", {}).get("result_groups", [])

    if not groups:
        # If no groups are found, return an empty list
        return []

    # 2. Get the first (primary) group's similar products
    # For the MVP, we'll just use this first detected item
    primary_group = groups[0]
    products = primary_group.get("similar_products", [])

    # 3. Iterate and format each product
    for product in products:
        product_id = product.get("id")
        source_store = product.get(
            "vendor", "Unknown Store"
        )  # 'vendor' is a great 'source'
        image_list = product.get("images", [])
        url = product.get("url")

        image_url = None
        if image_list:  # Check if the images list is not empty
            image_url = image_list[0]  # Grab the first image

        # Only add the item if we have the critical info
        if product_id and image_url:
            formatted_list.append(
                {
                    "id": product_id,  # Use the real API ID
                    "image_url": image_url,
                    "source": source_store,  # Use the vendor as the source
                    "url": url,
                }
            )

    return formatted_list
