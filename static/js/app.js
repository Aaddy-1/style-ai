// static/js/app.js

document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('uploadForm');
    const fileInput = document.getElementById('file-upload-input');
    const searchButton = document.getElementById('searchButton');
    const buttonText = document.getElementById('buttonText');
    const loadingSpinner = document.getElementById('loadingSpinner');
    const imagePreview = document.getElementById('imagePreview');
    const uploadIcon = document.getElementById('uploadIcon');
    const resultsGrid = document.getElementById('resultsGrid');
    const resultsContainer = document.getElementById('resultsContainer');
    const queryImageDisplay = document.getElementById('queryImageDisplay');
    const uploadedImage = document.getElementById('uploadedImage');
    const messageContainer = document.getElementById('messageContainer');
    const messageAlert = document.getElementById('messageAlert');
    const resultCount = document.getElementById('resultCount');

    // --- Helper Functions ---

    /** Shows an alert message (success or error). */
    const showAlert = (message, type) => {
        messageAlert.textContent = message;
        messageContainer.classList.remove('hidden');

        // Reset classes
        messageAlert.className = 'rounded-md p-3 text-sm';

        if (type === 'error') {
            messageAlert.classList.add('bg-red-100', 'text-red-700');
        } else if (type === 'success') {
            messageAlert.classList.add('bg-green-100', 'text-green-700');
        } else { // info
            messageAlert.classList.add('bg-blue-100', 'text-blue-700');
        }
    };

    /** Clears all dynamic content. */
    const clearResults = () => {
        resultsGrid.innerHTML = '';
        resultsContainer.classList.add('hidden');
        queryImageDisplay.classList.add('hidden');
        messageContainer.classList.add('hidden');
    };

    /** Toggles the loading state of the button. */
    const setLoading = (isLoading) => {
        searchButton.disabled = isLoading || !fileInput.files.length;
        if (isLoading) {
            buttonText.classList.add('hidden');
            loadingSpinner.classList.remove('hidden');
            searchButton.classList.add('opacity-60', 'cursor-not-allowed');
        } else {
            buttonText.classList.remove('hidden');
            loadingSpinner.classList.add('hidden');
            searchButton.classList.remove('opacity-60', 'cursor-not-allowed');
        }
    };

    /** Creates the HTML for a single result card. */
    const createResultCard = (result) => {
        const card = document.createElement('div');
        card.className = 'bg-white rounded-lg shadow-md overflow-hidden flex flex-col transition duration-300 hover:shadow-xl';

        // ADD DATASET ATTRIBUTES HERE to store metadata needed for feedback payload
        card.dataset.imageUrl = result.image_url;
        card.dataset.source = result.source;
        card.dataset.url = result.url;
        
        // ... rest of the card content (the innerHTML block) remains the same ...
        // Ensure the img tag uses object-contain and the feedback buttons are inside.
        card.innerHTML = `
            <div class="h-48 sm:h-56 overflow-hidden flex items-center justify-center bg-gray-100">
                <a href="${result.url}" target="_blank" class="w-full h-full flex items-center justify-center">
                    <img src="${result.image_url}" alt="Similar Product Image" class="max-w-full max-h-full object-contain transform hover:scale-105 transition duration-500 ease-in-out">
                </a>
            </div>
            <div class="p-3 flex flex-col flex-grow">
                <p class="text-xs font-semibold text-gray-500 truncate mt-auto">Source: ${result.source}</p>
                <div class="mt-3 flex space-x-2">
                    <button data-id="${result.id}" data-feedback="like" class="feedback-btn flex-1 py-1 text-sm rounded-full bg-green-50 hover:bg-green-100 text-green-700 font-medium transition duration-150">
                        <span aria-hidden="true">👍</span> Like
                    </button>
                    <button data-id="${result.id}" data-feedback="dislike" class="feedback-btn flex-1 py-1 text-sm rounded-full bg-red-50 hover:bg-red-100 text-red-700 font-medium transition duration-150">
                        <span aria-hidden="true">👎</span> Dislike
                    </button>
                </div>
            </div>
        `;
        return card;
    };

    /** Renders the results from the API. */
    const renderResults = (data) => {
        clearResults(); // Clear any previous results/messages

        if (data.results && data.results.length > 0) {
            data.results.forEach(result => {
                resultsGrid.appendChild(createResultCard(result));
            });

            // Display the uploaded image
            uploadedImage.src = data.query_image_path;
            queryImageDisplay.classList.remove('hidden');

            // Show results container
            resultsContainer.classList.remove('hidden');
            resultCount.textContent = `(${data.results.length} items)`;

            // Attach feedback listeners (Phase 1: Data Collection)
            document.querySelectorAll('.feedback-btn').forEach(button => {
                button.addEventListener('click', handleFeedback);
            });
        } else {
            showAlert('No similar items found for this image.', 'info');
        }
    };

    /** Handles the feedback loop (Like/Dislike clicks). */
    // static/js/app.js (New handleFeedback function)

    /** Handles the feedback loop (Like/Dislike clicks) and sends data to backend. */
    const handleFeedback = async (event) => {
        const button = event.currentTarget;
        const productId = button.dataset.id;
        const feedback = button.dataset.feedback;
        const card = button.closest('.shadow-md');
        
        // Disable buttons immediately to prevent double-clicks
        button.parentElement.querySelectorAll('.feedback-btn').forEach(btn => btn.disabled = true);
        
        // 1. Get metadata needed for the database from the HTML dataset
        const itemMetadata = {
            image_url: card.dataset.imageUrl,
            source: card.dataset.source,
            url: card.dataset.url,
        };

        const payload = {
            // Anchor: The image the user searched with
            query_image_path: uploadedImage.src, 
            // Result Item: The product they are giving feedback on
            item_id: productId, 
            feedback: feedback,
            item_metadata: itemMetadata,
        };

        try {
            const response = await fetch('/api/feedback', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(payload),
            });

            const data = await response.json();

            if (!response.ok) {
                // If backend returns an error (e.g., Firestore failed)
                showAlert(`Feedback failed to save: ${data.error}`, 'error');
                // Re-enable buttons if saving fails
                button.parentElement.querySelectorAll('.feedback-btn').forEach(btn => btn.disabled = false); 
                return;
            }

            // 2. Visual feedback (Success)
            if (feedback === 'like') {
                card.classList.add('border-2', 'border-green-500');
                card.classList.remove('border-red-500');
            } else {
                card.classList.add('border-2', 'border-red-500');
                card.classList.remove('border-green-500');
            }
            
            showAlert(`Thanks for the feedback! Item ID ${productId} was marked as a "${feedback}". Data saved to Firestore.`, 'success');

        } catch (error) {
            console.error('Network error during feedback submission:', error);
            showAlert('A network error occurred while saving feedback.', 'error');
            // Re-enable buttons if network fails
            button.parentElement.querySelectorAll('.feedback-btn').forEach(btn => btn.disabled = false); 
        }
    };

    // --- Event Handlers ---

    /** Handles file selection change for preview and button state. */
    fileInput.addEventListener('change', (e) => {
        const file = e.target.files[0];
        if (file) {
            imagePreview.src = URL.createObjectURL(file);
            imagePreview.classList.remove('hidden');
            uploadIcon.classList.add('hidden');
            searchButton.disabled = false;
            searchButton.classList.remove('opacity-60', 'cursor-not-allowed');
            clearResults(); // Clear old results when a new file is chosen
            messageContainer.classList.add('hidden'); // Hide messages
        } else {
            imagePreview.classList.add('hidden');
            uploadIcon.classList.remove('hidden');
            searchButton.disabled = true;
            searchButton.classList.add('opacity-60', 'cursor-not-allowed');
        }
    });

    /** Handles the main form submission for visual search. */
    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        // Ensure a file is selected before proceeding
        if (!fileInput.files.length) {
            showAlert('Please select an image file to search.', 'error');
            return;
        }

        clearResults();
        setLoading(true);
        showAlert('Searching... this may take a moment.', 'info');

        const formData = new FormData(form);

        try {
            const response = await fetch('/api/search', {
                method: 'POST',
                body: formData,
            });

            const data = await response.json();

            if (!response.ok) {
                // Handle API error messages from the backend
                const error = data.error || 'Unknown server error.';
                showAlert(`Search failed: ${error}`, 'error');
                return;
            }

            // Success
            messageContainer.classList.add('hidden'); // Clear the "Searching..." message
            renderResults(data);

        } catch (error) {
            console.error('Network error:', error);
            showAlert('A network error occurred. Please check your connection.', 'error');
        } finally {
            setLoading(false);
        }
    });

    // Initialize button state
    setLoading(false);
});