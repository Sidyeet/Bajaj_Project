import os
import uuid
import shutil
import json
from dotenv import load_dotenv

load_dotenv()

from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from app.tasks import process_invoice, update_db, DB_FILE

app = FastAPI(
    title="Pay Right AI Invoice System",
    description="Automated medical bill extraction with fraud detection and math validation.",
    version="1.0.0"
)

# Ensure directories exist
UPLOAD_DIR = "uploads"
DATA_DIR = "data"
os.makedirs(UPLOAD_DIR, exist_ok=True)
os.makedirs(DATA_DIR, exist_ok=True)

# Initialize DB file
if not os.path.exists(DB_FILE):
    with open(DB_FILE, "w") as f:
        json.dump({}, f)

@app.post("/upload", status_code=202)
async def upload_invoice(background_tasks: BackgroundTasks, file: UploadFile = File(...)):
    """
    Accepts a medical bill (PDF/Image), saves it, and queues it for processing.
    """
    job_id = str(uuid.uuid4())
    file_extension = file.filename.split(".")[-1]
    file_path = f"{UPLOAD_DIR}/{job_id}.{file_extension}"
    
    # Save file to disk
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    # Create initial DB record
    update_db(job_id, {
        "job_id": job_id,
        "status": "QUEUED",
        "filename": file.filename
    })
    
    # Run in background
    background_tasks.add_task(process_invoice, job_id, file_path)
    
    return {
        "job_id": job_id,
        "message": "File accepted for processing",
        "status_url": f"/status/{job_id}"
    }

@app.get("/status/{job_id}")
async def get_status(job_id: str):
    """
    Checks the status of a processing job.
    """
    with open(DB_FILE, "r") as f:
        db = json.load(f)
        
    record = db.get(job_id)
    
    if not record:
        raise HTTPException(status_code=404, detail="Job ID not found")
        
    return record

from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

# ... (existing code) ...

# Mount static directory
app.mount("/static", StaticFiles(directory="app/static"), name="static")

@app.get("/")
async def root():
    return FileResponse("app/static/index.html")

# --- New API Endpoint for URL Extraction ---
import requests
from pydantic import BaseModel
from app.tasks import process_invoice_logic

class ExtractRequest(BaseModel):
    document: str

@app.post("/extract-bill-data")
async def extract_bill_data(request: ExtractRequest):
    """
    Downloads a bill from a URL, processes it synchronously, and returns the result.
    """
    try:
        # 1. Download the file
        response = requests.get(request.document)
        response.raise_for_status()
        
        # Save to a temp file
        temp_filename = f"{uuid.uuid4()}.pdf" # Assuming PDF or image, logic handles bytes anyway
        temp_path = f"{UPLOAD_DIR}/{temp_filename}"
        
        with open(temp_path, "wb") as f:
            f.write(response.content)
            
        # 2. Process synchronously
        result = process_invoice_logic(temp_path)
        
        # 3. Cleanup
        if os.path.exists(temp_path):
            os.remove(temp_path)
            
        # 4. Format Response
        return {
            "is_success": True,
            "data": result["data"]
        }

    except Exception as e:
        return {
            "is_success": False,
            "error": str(e)
        }


