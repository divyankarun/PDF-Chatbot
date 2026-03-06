// The address of our Python Backend (FastAPI runs on port 8000 by default)
const API_URL = "http://localhost:8000";

/**
 * Function to handle File Upload
 * 1. Grab the file from the input
 * 2. Send it to the backend via POST request
 * 3. Alert the user of success or failure
 */
async function uploadFile() {
    // Get the file input element and status span
    const fileInput = document.getElementById('pdf-upload');
    const statusSpan = document.getElementById('upload-status');
    
    // Check if a file was selected
    const file = fileInput.files[0];
    if (!file) {
        alert("Please select a PDF file first!");
        return;
    }

    // Prepare the file to be sent (like attaching to an email)
    const formData = new FormData();
    formData.append('file', file);

    // Update status to show we are working
    statusSpan.textContent = "Uploading...";
    statusSpan.style.color = "blue";

    try {
        // Send the file to Python Backend
        // 'fetch' is the built-in way to make web requests
        const response = await fetch(`${API_URL}/upload`, {
            method: 'POST',
            body: formData
        });

        // Parse the JSON response from backend
        const data = await response.json();

        if (response.ok) {
            // Success!
            statusSpan.textContent = "Uploaded!";
            statusSpan.style.color = "green";
            addMessage("bot", "I have read your PDF. Ask me anything about it!");
        } else {
            // Server returned an error (e.g., file too big)
            statusSpan.textContent = "Error";
            statusSpan.style.color = "red";
            alert(data.error || "Upload failed");
        }
    } catch (error) {
        // Network error (e.g., server is down)
        console.error('Error:', error);
        statusSpan.textContent = "Failed";
        statusSpan.style.color = "red";
    }
}

/**
 * Function to handle Sending Messages
 * 1. Get text from input
 * 2. Add user message to screen
 * 3. Send text to backend
 * 4. Add backend response to screen
 */
async function sendMessage() {
    const userInput = document.getElementById('user-input');
    const question = userInput.value.trim();

    // If input is empty, do nothing
    if (!question) return;

    // 1. Show the USER'S message immediately
    addMessage("user", question);
    
    // Clear the input box
    userInput.value = "";

    try {
        // 2. Send the question to the Backend
        const response = await fetch(`${API_URL}/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json', // Tell server we are sending JSON
            },
            body: JSON.stringify({ question: question }), // Convert data to string
        });

        const data = await response.json();

        // 3. Show the BOT'S response
        if (data.answer) {
            addMessage("bot", data.answer);
        } else if (data.error) {
            addMessage("bot", "Error: " + data.error);
        }

    } catch (error) {
        console.error('Error:', error);
        addMessage("bot", "Sorry, I could not connect to the server.");
    }
}

/**
 * Helper function to create a chat bubble
 * @param {string} sender - 'user' or 'bot'
 * @param {string} text - The message text
 */
function addMessage(sender, text) {
    const chatBox = document.getElementById('chat-box');
    
    // Create a new div for the message
    const messageDiv = document.createElement('div');
    
    // Add classes for styling (e.g., 'message user-message')
    messageDiv.classList.add('message');
    if (sender === 'user') {
        messageDiv.classList.add('user-message');
    } else {
        messageDiv.classList.add('bot-message');
    }
    
    // Set the text
    messageDiv.textContent = text;
    
    // Add to the chat box
    chatBox.appendChild(messageDiv);
    
    // Auto-scroll to the bottom
    chatBox.scrollTop = chatBox.scrollHeight;
}

/**
 * Allow pressing "Enter" key to send
 */
function handleKeyPress(event) {
    if (event.key === 'Enter') {
        sendMessage();
    }
}
