# System Architecture — Smart Document Analyzer

The diagram below shows how a user's uploaded document flows through Google Cloud services from upload to storage, OCR, structured AI extraction, and history persistence.

```mermaid
flowchart LR
    User["User (Browser)"] -->|"Upload PNG / JPG / PDF (<= 10 MB)"| CloudRun["Streamlit App on Cloud Run"]
    CloudRun -->|"1. Save original file"| GCS["Google Cloud Storage"]
    CloudRun -->|"2. Extract text (document_text_detection)"| Vision["Cloud Vision API"]
    Vision -->|"Raw OCR text"| CloudRun
    CloudRun -->|"3. Extract structured JSON"| Gemini["Gemini on Vertex AI (google-genai)"]
    Gemini -->|"Structured fields + 2-line summary"| CloudRun
    CloudRun -->|"4. Save record (analyses collection)"| Firestore["Cloud Firestore"]
    CloudRun -->|"5. Read past records (History page)"| Firestore
    CloudRun -->|"Display preview, raw text & table"| User
```

## Data Flow Summary

1. **Upload & Validation (`app.py`)**: Accepts PNG, JPG/JPEG, or PDF files up to 10 MB. PDF pages are rendered to PNG images locally with PyMuPDF (`pymupdf`) for preview and OCR.
2. **Original File Storage (`services/storage_service.py`)**: Saves the original file bytes to Google Cloud Storage under `uploads/<timestamp>_<uuid>_<filename>`.
3. **Text Extraction (`services/vision_service.py`)**: Calls Cloud Vision API `document_text_detection` to extract raw text from the image or rendered PDF pages.
4. **Structured Extraction (`services/gemini_service.py`)**: Sends the OCR text to `gemini-3.5-flash` on Vertex AI using the `google-genai` SDK (`vertexai=True`) with strict JSON schema output (`document_type`, `name`, `date`, `invoice_or_id_number`, `total_amount`, `currency`, `summary`).
5. **Persistence & History (`services/firestore_service.py`)**: Writes each analysis to the `analyses` collection in Cloud Firestore and queries it ordered by `timestamp` descending on the History page.
