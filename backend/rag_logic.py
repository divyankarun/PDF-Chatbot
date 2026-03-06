import os
from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser

# Load environment variables (API Key) safely
# This ensures we find .env even if running from a different directory
current_dir = os.path.dirname(os.path.abspath(__file__))
env_path = os.path.join(current_dir, ".env")
load_dotenv(env_path)

# Initialize global variables for the Vector DB and LLM
vector_store = None
retriever = None
llm = None

async def process_pdf(filepath):
    """
    Reads the PDF, splits it into chunks, and stores it in the Vector Database.
    Returns: (success: bool, message: str)
    """
    global vector_store, retriever, llm
    try:
        if not os.path.exists(filepath):
             return False, f"File not found: {filepath}"

        print(f"Processing PDF: {filepath}")
        
        # 1. Load the PDF
        loader = PyPDFLoader(filepath)
        documents = loader.load()
        if not documents:
            return False, "PDF appears to be empty or could not be read."
        
        # 2. Split the text into smaller chunks
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        chunks = text_splitter.split_documents(documents)
        print(f"Split PDF into {len(chunks)} chunks.")

        # 3. Create Embeddings
        # Check API Key first
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            return False, "OPENAI_API_KEY not found in .env file!"
            
        embeddings = OpenAIEmbeddings(openai_api_key=api_key)

        # 4. Store in Vector Database (Chroma)
        persist_directory = os.path.join(current_dir, "../chroma_db")
        vector_store = Chroma.from_documents(
            documents=chunks, 
            embedding=embeddings, 
            persist_directory=persist_directory
        )
        
        # 5. Initialize Retrieval Components
        retriever = vector_store.as_retriever(search_kwargs={"k": 3})
        llm = ChatOpenAI(model_name="gpt-3.5-turbo", temperature=0, openai_api_key=api_key)
        
        print("PDF Processed successfully!")
        return True, "PDF Processed successfully!"
        
    except Exception as e:
        print(f"Error processing PDF: {e}")
        return False, str(e)

async def ask_question(question):
    """
    Manually retrieves context and asks LLM.
    """
    global vector_store, llm
    
    if vector_store is None or llm is None:
        return "Please upload a PDF first!"
    
    try:
        # 1. Retrieve relevant docs manually
        docs = vector_store.similarity_search(question, k=3)
        context = "\n\n".join([doc.page_content for doc in docs])
        
        # 2. Prepare the prompt
        template = """Answer the question based only on the following context:
{context}

Question: {question}
"""
        prompt = ChatPromptTemplate.from_template(template)
        
        # 3. Generate answer
        chain = prompt | llm | StrOutputParser()
        answer = chain.invoke({"context": context, "question": question})
        
        return answer
        
    except Exception as e:
        print(f"Error answering question: {e}")
        return "Sorry, I had trouble answering that."
