import os
import json
import base64
from typing import Dict, Any
import google.generativeai as genai

# Initialize Gemini Client
api_key = os.getenv("GEMINI_API_KEY")
if api_key:
    genai.configure(api_key=api_key)

def extract_text_with_ocr(image_bytes: bytes) -> Dict[str, Any]:
    """
    Placeholder for Azure/Google Vision API.
    Returns simulated OCR data for demonstration if no key is present.
    """
    azure_key = os.getenv("AZURE_VISION_KEY")
    azure_endpoint = os.getenv("AZURE_VISION_ENDPOINT")

    if azure_key and azure_endpoint:
        # Real implementation would go here
        pass
    
    # Simulated OCR Output (for testing without keys)
    return {
        "status": "success",
        "text": "Simulated OCR Text",
        "blocks": [] # Bounding box data would go here
    }

def extract_data_with_llm(ocr_text: str, image_base64: str = None) -> Dict[str, Any]:
    """
    Uses Gemini 1.5 Flash to extract structured JSON from the bill.
    """
    
    prompt = """
    You are an expert medical claims auditor. Your goal is to extract line items from this medical bill.
    
    CRITICAL RULES:
    1. **Pay Right**: Do NOT double count. If you see a "Pharmacy Subtotal" and then list of medicines, ONLY extract the medicines.
    2. **Precision**: Ensure the sum of line items equals the total.
    3. **Output Format**: Return ONLY valid JSON matching the schema below.
    
    JSON Schema:
    {
        "pagewise_line_items": [
            {
                "page_no": "1",
                "bill_items": [
                    {
                        "item_name": "Description",
                        "item_amount": 0.00,
                        "item_rate": 0.00,
                        "item_quantity": 1.00
                    }
                ]
            }
        ],
        "total_item_count": 0,
        "reconciled_amount": 0.00,
        "tax_amount": 0.00,
        "extracted_bill_total": 0.00
    }
    """

    # Check if key is present
    if not api_key:
        print("No Gemini API Key found. Returning mock data.")
        return {
            "pagewise_line_items": [
                {
                    "page_no": "1",
                    "bill_items": [
                        {
                            "item_name": "Consultation Fee (Mock)",
                            "item_amount": 500.00,
                            "item_rate": 500.00,
                            "item_quantity": 1.00
                        },
                        {
                            "item_name": "Medicine - Paracetamol (Mock)",
                            "item_amount": 100.00,
                            "item_rate": 10.00,
                            "item_quantity": 10.00
                        }
                    ]
                }
            ],
            "total_item_count": 2,
            "reconciled_amount": 600.00,
            "tax_amount": 0.00,
            "extracted_bill_total": 600.00
        }

    try:
        model = genai.GenerativeModel('gemini-2.0-flash')
        
        parts = [prompt]
        
        # Only include text if it's real OCR data, otherwise rely on image
        if "Simulated OCR Text" not in ocr_text:
            parts.append(f"Extract data from this text:\n\n{ocr_text}")
        else:
            parts.append("Extract data directly from the provided image.")
        
        if image_base64:
            image_data = base64.b64decode(image_base64)
            parts.append({
                "mime_type": "image/jpeg",
                "data": image_data
            })

        response = model.generate_content(parts, generation_config={"response_mime_type": "application/json"})
        return json.loads(response.text)
    except Exception as e:
        print(f"LLM Error: {e}")
        return {"error": str(e)}
