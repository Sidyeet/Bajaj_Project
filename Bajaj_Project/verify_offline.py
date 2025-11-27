import os
import json
from dotenv import load_dotenv

load_dotenv()

from app.tasks import process_invoice, DB_FILE

# Setup
os.makedirs("uploads", exist_ok=True)
os.makedirs("data", exist_ok=True)
# Use the real image uploaded by the user
dummy_file = "C:/Users/sidma/.gemini/antigravity/brain/f2ff3b14-ccea-4058-abaf-1e9faecb9c8a/uploaded_image_1764234017904.png"

job_id = "test_offline_job"

# Run
print(f"Processing job {job_id}...")
result = process_invoice(job_id, dummy_file)
print(f"Process result: {result}")

# Verify
if os.path.exists(DB_FILE):
    with open(DB_FILE, "r") as f:
        db = json.load(f)
    
    record = db.get(job_id)
    if record:
        print("Record found:")
        print(json.dumps(record, indent=2))
        
        # Check for mock data
        if "Consultation Fee (Mock)" in json.dumps(record):
            print("SUCCESS: Mock data found in record.")
        else:
            print("FAILURE: Mock data NOT found.")
    else:
        print("FAILURE: Record not found in DB.")
else:
    print("FAILURE: DB file not created.")
