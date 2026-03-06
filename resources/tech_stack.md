# Project Tech Stack and Components

This document explains the technologies used in the PDF ChatBot project and why each one is necessary.

## Backend (Python)

### 1. **FastAPI (`fastapi`)** - The Modern Web Framework
*   **Role**: **The Chef**.
*   **Why we use it**: It handles the logic of receiving requests (user uploads a file, asks a question) and sending back responses. It uses asynchronous programming (`async/await`) which makes it incredibly fast for waiting on tasks like reading files or waiting for AI responses.
*   **Replaces**: Flask (which is synchronous and slightly slower for high-concurrency tasks).

### 2. **Uvicorn (`uvicorn`)** - The Server
*   **Role**: **The Waiter**.
*   **Why we use it**: FastAPI is just the *application code*. It doesn't know how to talk to the internet directly efficiently. Uvicorn is a lightning-fast ASGI server implementation that runs your FastAPI app. It handles the raw HTTP connections.

### 3. **Python-Multipart (`python-multipart`)** - The File Handler
*   **Role**: **The Glue**.
*   **Why we use it**: When a browser uploads a file, it chops it up into many small pieces (multipart request). FastAPI is designed to be lightweight and doesn't include the heavy logic to reassemble these pieces by default. This library adds that capability so `UploadFile` works correctly.

### 4. **LangChain (`langchain`)** - The Orchestrator
*   **Role**: **The Manager**.
*   **Why we use it**: Building AI apps requires many steps: loading a PDF, splitting text, embedding it, searching a database, and prompting an LLM. LangChain provides pre-built tools for all of these, saving us from writing hundreds of lines of complex code.

### 5. **OpenAI (`openai`)** - The Intelligence
*   **Role**: **The Brain**.
*   **Why we use it**: We use OpenAI's API for two critical tasks:
    1.  **Embeddings**: Converting text chunks into mathematical vectors.
    2.  **Chat Completion**: Generating the final human-readable answer based on the retrieved context.

### 6. **ChromaDB (`chromadb`)** - The Vector Database
*   **Role**: **The Memory**.
*   **Why we use it**: Traditional databases (SQL) search for exact keyword matches. Vector databases like Chroma search for *meaning* (semantic search). If you ask about "money", it finds text about "finance" or "revenue" even if the word "money" isn't there. It stores the "knowledge" from your PDFs.

### 7. **PyPDF (`pypdf`)** - The Reader
*   **Role**: **The Translator**.
*   **Why we use it**: Python cannot natively read `.pdf` files because they intricate binary formats. PyPDF opens the file and extracts the raw plain text so our AI can process it.

### 8. **Python-Dotenv (`python-dotenv`)** - The Security Guard
*   **Role**: **Security**.
*   **Why we use it**: It loads sensitive configuration (like your `OPENAI_API_KEY`) from a `.env` file into environment variables. This keeps your secrets out of your main code logic.

---

## Frontend (Web Interface)

### 1. **HTML5 (`index.html`)**
*   **Role**: **Structure**.
*   **Why we use it**: Creates the skeleton of the page (The Upload button, the Inputs, the Chat containers).

### 2. **CSS3 (`style.css`)**
*   **Role**: **Presentation**.
*   **Why we use it**: Styles the application to look clean and user-friendly (colors, layout, spacing).

### 3. **JavaScript (`script.js`)**
*   **Role**: **Behavior**.
*   **Why we use it**: Handles the interactivity. It listens for clicks, sends data to the Backend API (using `fetch`), and updates the UI with the responses without reloading the page.
