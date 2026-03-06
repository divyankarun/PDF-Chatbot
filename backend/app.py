from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import sys
import shutil

# Fix for ModuleNotFoundError when running from root
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from rag_logic import process_pdf, ask_question

# Initialize FastAPI app
app = FastAPI()

# Enable CORS (Cross-Origin Resource Sharing)
# This allows your frontend (HTML/JS) to talk to this backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

# Define where to save uploaded files (Absolute path)
current_dir = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(current_dir, '../uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Pydantic model for request body validation
class ChatRequest(BaseModel):
    question: str

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """
    Endpoint to handle PDF file uploads.
    Saves the file and processes it.
    """
    try:
        # Create a path for the file
        file_path = os.path.join(UPLOAD_FOLDER, file.filename)
        
        # Save the file to disk
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Process the PDF immediately
        success, message = await process_pdf(file_path)
        
        if success:
            return {"message": message}
        else:
            raise HTTPException(status_code=500, detail=f"Failed to process PDF: {message}")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat")
async def chat(request: ChatRequest):
    """
    Endpoint to handle user questions.
    """
    if not request.question:
        raise HTTPException(status_code=400, detail="No question provided")
    
    answer = await ask_question(request.question)
    return {"answer": answer}

if __name__ == "__main__":
    import uvicorn
    # Run the app with Uvicorn server
    uvicorn.run(app, host="0.0.0.0", port=8000)
