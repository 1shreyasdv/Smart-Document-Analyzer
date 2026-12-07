FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=8080

WORKDIR /app

# Install Python dependencies first for better Docker layer caching
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy application code and Streamlit config
COPY app.py .
COPY pages/ ./pages/
COPY services/ ./services/
COPY ui/ ./ui/
COPY .streamlit/ ./.streamlit/

EXPOSE 8080

# Cloud Run provides the PORT environment variable at runtime
CMD ["sh", "-c", "streamlit run app.py --server.port=$PORT --server.address=0.0.0.0 --server.headless=true"]
