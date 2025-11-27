import os
import json
import base64
from app.utils.preprocessing import preprocess_pipeline
from app.utils.ai_engine import extract_text_with_ocr, extract_data_with_llm
from app.utils.validator import validate_totals
from app.utils.forensics import detect_font_inconsistency

DB_FILE = "data/db.json"

def update_db(job_id, data):
    if not os.path.exists(DB_FILE):
        with open(DB_FILE, "w") as f:
            json.dump({}, f)
    
    with open(DB_FILE, "r") as f:
        db = json.load(f)
    
    if job_id not in db:
        db[job_id] = {}
        
    db[job_id].update(data)
    
    with open(DB_FILE, "w") as f:
        json.dump(db, f, indent=2)

def process_invoice_logic(file_path: str):
    """
    Core logic to process an invoice file and return the result dict.
    """
    # 1. Read File
    with open(file_path, "rb") as f:
        image_bytes = f.read()

    # 2. Preprocess
    # processed_image = preprocess_pipeline(image_bytes) 
    
    # 3. AI Extraction
    ocr_data = extract_text_with_ocr(image_bytes)
    ocr_text = ocr_data.get("text", "")
    
    # Convert image to base64 for LLM
    image_base64 = base64.b64encode(image_bytes).decode('utf-8')
    
    extracted_json = extract_data_with_llm(ocr_text, image_base64)
    
    # 4. Validation
    validated_data = validate_totals(extracted_json)
    
    # 5. Forensics
    fraud_report = detect_font_inconsistency(ocr_data)
    
    # 6. Return Result
    return {
        "status": "COMPLETED",
        "data": validated_data,
        "fraud_report": fraud_report
    }

def process_invoice(job_id: str, file_path: str):
    """
    Orchestrates the full pipeline locally (Background Task).
    """
    try:
        update_db(job_id, {"status": "PROCESSING"})

        result = process_invoice_logic(file_path)
        
        update_db(job_id, result)
        
        # Cleanup temp file
        if os.path.exists(file_path):
            os.remove(file_path)
            
        return "SUCCESS"

    except Exception as e:
        update_db(job_id, {"status": "FAILED", "error": str(e)})
        return f"FAILED: {str(e)}"
