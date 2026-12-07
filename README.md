# Smart Document Analyzer

A cloud-native document analysis web application built with **Python** and **Streamlit**, deployed on **Google Cloud Run**, and powered by **Cloud Storage**, **Cloud Vision API**, **Gemini on Vertex AI**, and **Cloud Firestore**.

---

## Project Overview

Smart Document Analyzer lets users upload an image (`PNG` or `JPG`, up to 10 MB) or a `PDF` document—such as an invoice, receipt, or ID card—and automatically:

1. Saves the original file to a **Google Cloud Storage (GCS)** bucket.
2. Extracts the text using **Cloud Vision API** (`document_text_detection`).
   - For PDFs, pages are rendered to PNG images first using PyMuPDF (`pymupdf`) and scanned cleanly page by page.
3. Sends the extracted text to **Gemini on Vertex AI** (using the `google-genai` SDK with `vertexai=True`) and forces a structured JSON response containing:
   - `document_type`
   - `name`
   - `date`
   - `invoice_or_id_number`
   - `total_amount`
   - `currency`
   - `summary` (2-line summary)
4. Displays the uploaded document preview, the raw OCR text, and a clean table of extracted fields.
5. Saves each analysis record (`file_name`, `gcs_path`, `timestamp`, `extracted_fields`, `raw_text`) to the `analyses` collection in **Cloud Firestore**.
6. Provides a **History** page to browse and inspect past analyses stored in Firestore.

---

## Architecture

See [architecture.md](architecture.md) for the full Mermaid diagram and data flow.

```text
User -> Streamlit on Cloud Run -> Cloud Storage -> Cloud Vision API -> Gemini (Vertex AI) -> Cloud Firestore
```

### Project Structure

```text
Smart-Document-Analyzer/
├── app.py                      # Streamlit UI with Analyze and History pages
├── services/
│   ├── __init__.py
│   ├── storage_service.py      # Uploads original files to Google Cloud Storage
│   ├── vision_service.py       # PDF rendering + Cloud Vision OCR
│   ├── gemini_service.py       # Vertex AI Gemini structured JSON extraction
│   └── firestore_service.py    # Saves and reads records in Firestore ("analyses")
├── .streamlit/
│   └── config.toml             # Streamlit server settings (10 MB upload limit)
├── requirements.txt            # Pinned Python dependencies
├── Dockerfile                  # Cloud Run container definition (python:3.12-slim)
├── .dockerignore
├── .gitignore
├── .env.example                # Environment variable template
├── architecture.md             # Mermaid architecture diagram
└── README.md
```

---

## Prerequisites

1. A Google Cloud project with billing enabled.
2. Google Cloud CLI (`gcloud`) installed and authenticated.
3. Required Google Cloud APIs enabled:

```bash
gcloud services enable \
  run.googleapis.com \
  cloudbuild.googleapis.com \
  artifactregistry.googleapis.com \
  storage.googleapis.com \
  vision.googleapis.com \
  aiplatform.googleapis.com \
  firestore.googleapis.com
```

4. A Cloud Storage bucket and a Cloud Firestore database (in Native mode):

```bash
# Replace with your own globally unique bucket name and project ID
export PROJECT_ID="your-gcp-project-id"
export REGION="asia-south1"
export BUCKET_NAME="smart-doc-analyzer-${PROJECT_ID}"

gcloud config set project "${PROJECT_ID}"

# Create Cloud Storage bucket
gcloud storage buckets create "gs://${BUCKET_NAME}" --location="${REGION}"

# Create Firestore database in Native mode (if not already created)
gcloud firestore databases create --location="${REGION}" --type=firestore-native
```

---

## Local Run Steps

No service account JSON keys are needed. Authentication uses **Application Default Credentials (ADC)**.

1. **Authenticate locally with ADC:**

```bash
gcloud auth application-default login
```

2. **Create and activate a virtual environment:**

On Windows (PowerShell):
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

On macOS / Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
```

3. **Install pinned dependencies:**

```bash
pip install -r requirements.txt
```

4. **Configure environment variables:**

Copy `.env.example` to `.env` and fill in your values:

```bash
cp .env.example .env
```

Example `.env`:
```env
PROJECT_ID=your-gcp-project-id
BUCKET_NAME=your-gcs-bucket-name
REGION=asia-south1
GEMINI_MODEL=gemini-3.5-flash
FIRESTORE_DATABASE=(default)
```

5. **Run the Streamlit app:**

```bash
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

---

## Sample Test (Using a Sample Invoice)

You can quickly test the end-to-end pipeline with a sample invoice image generated in Python (requires Pillow, already installed in `.venv`):

1. Generate a quick test invoice PNG (`sample_invoice.png`):

```bash
python -c "
from PIL import Image, ImageDraw
img = Image.new('RGB', (700, 420), 'white')
d = ImageDraw.Draw(img)
text = '''ACME TECH SOLUTIONS PVT LTD
TAX INVOICE

Invoice Number: INV-2026-0042
Date: 2026-12-05
Billed To: Priya Sharma

1. Cloud Architecture Consultation   INR 15000.00
2. Document AI Setup Fee             INR  5000.00

Subtotal: INR 20000.00
GST (18%): INR 3600.00
Total Amount: INR 23600.00'''
d.multiline_text((40, 30), text, fill='black', spacing=8)
img.save('sample_invoice.png')
print('Created sample_invoice.png')
"
```

2. Open the app at `http://localhost:8501` and stay on the **Analyze** page.
3. Upload `sample_invoice.png` and click **Analyze Document**.
4. Verify the expected results:
   - **Uploaded Document**: Preview of `sample_invoice.png` appears on the left.
   - **Structured Fields** table on the right shows:
     - `Document Type`: `Invoice`
     - `Name / Vendor`: `ACME TECH SOLUTIONS PVT LTD` (or `Priya Sharma` depending on extraction context)
     - `Date`: `2026-12-05`
     - `Invoice / ID Number`: `INV-2026-0042`
     - `Total Amount`: `23600.00`
     - `Currency`: `INR`
     - `2-Line Summary`: A concise 2-line summary of the invoice.
   - **Raw Extracted Text**: Contains the full OCR text from Cloud Vision.
5. Switch to **History** in the left sidebar and verify the new record appears; click it to view the saved details from Firestore.

---

## Deploy to Cloud Run

Deploy directly from source (Cloud Build builds the `Dockerfile` and pushes to Cloud Run):

```bash
gcloud run deploy smart-document-analyzer \
  --source . \
  --region asia-south1 \
  --allow-unauthenticated \
  --set-env-vars "PROJECT_ID=${PROJECT_ID},BUCKET_NAME=${BUCKET_NAME},REGION=asia-south1,GEMINI_MODEL=gemini-3.5-flash"
```

> Note: Replace `--allow-unauthenticated` with `--no-allow-unauthenticated` if you want to restrict access to authenticated Google Cloud IAM users.

---

## IAM Roles Needed

Assign these roles to the **Cloud Run runtime service account** (or your user account during local ADC testing):

| Service | IAM Role | Why It Is Needed |
| :--- | :--- | :--- |
| **Cloud Storage** | `roles/storage.objectCreator` (or `roles/storage.objectUser`) | Allows uploading original PNG/JPG/PDF files into the GCS bucket. |
| **Cloud Vision API** | Enabled API + project access (`roles/serviceusage.serviceUsageConsumer`) | Vision API uses project-level API enablement and billing quota when called via ADC. |
| **Vertex AI (Gemini)** | `roles/aiplatform.user` | Grants permission to call Gemini models (`generateContent`) on Vertex AI. |
| **Cloud Firestore** | `roles/datastore.user` | Allows reading and writing documents in the `analyses` Firestore collection. |

---

## Cost Note

- **Cloud Run**: Serverless pay-per-request pricing with a generous free tier (first 2 million requests/month and free CPU/memory seconds). Scales to zero when idle.
- **Cloud Storage**: Low per-GB monthly storage cost (a few cents per GB); standard 10 MB uploads use negligible space.
- **Cloud Vision API**: First 1,000 `DOCUMENT_TEXT_DETECTION` units (images/pages) per month are free; paid tier starts around \$1.50 per 1,000 pages afterward.
- **Vertex AI (`gemini-3.5-flash`)**: Billed per input/output token; Flash models are designed to be very inexpensive for short OCR text extraction tasks.
- **Cloud Firestore**: Includes a daily free tier (50,000 reads, 20,000 writes, 1 GiB storage/day), which easily covers student/demo usage.

> **Tip:** To avoid unexpected charges after finishing your demo, delete the Cloud Run service or empty/delete unused GCS files, and monitor usage in the Google Cloud Billing console.
