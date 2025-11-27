# Pay Right AI Invoice Processing System

A robust, "Pay Right" compliant AI Invoice Processing System that extracts line items from medical bills, validates the math to prevent double-counting, and detects fraud.

## Architecture

- **Backend**: FastAPI (Python)
- **AI/ML**: Google Gemini 2.0 Flash (Extraction), OpenCV (Preprocessing)
- **Validation**: Deterministic Python Logic (Math Verification)
- **Deployment**: Local Execution (No Docker/Redis required for "Lite" version)

## Prerequisites

- Python 3.10+
- Google Gemini API Key

## Setup & Run

1.  **Environment Variables**:
    Create a `.env` file in the root directory:
    ```bash
    GEMINI_API_KEY=your_gemini_api_key_here
    ```

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Start Server**:
    ```bash
    # Windows
    start_server.bat
    # OR
    uvicorn app.main:app --reload
    ```

4.  **Access the API**:
    - UI: `http://127.0.0.1:8000/`
    - Docs: `http://127.0.0.1:8000/docs`

## API Specification

### Extract Bill Data
Extracts line items and totals from a bill URL.

- **Endpoint**: `POST /extract-bill-data`
- **Content-Type**: `application/json`

**Request Body**:
```json
{
    "document": "https://example.com/invoice.png"
}
```

**Response Body**:
```json
{
    "is_success": true,
    "data": {
        "pagewise_line_items": [
            {
                "page_no": "1",
                "bill_items": [
                    {
                        "item_name": "Medicine A",
                        "item_amount": 100.00,
                        "item_rate": 10.00,
                        "item_quantity": 10
                    }
                ]
            }
        ],
        "total_item_count": 1,
        "reconciled_amount": 100.00
    }
}
```

## Key Features

- **Pay Right Validation**: Automatically checks `Sum(Line Items) == Total`. detects missing tax or double-counted sub-totals.
- **Fraud Detection**: Analyzes font size consistency to flag potential tampering.
- **Neuro-Symbolic AI**: Combines the reasoning of LLMs with the precision of deterministic Python logic.
