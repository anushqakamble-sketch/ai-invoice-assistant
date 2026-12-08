FROM python:3.12-slim-bookworm AS base
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
RUN useradd --create-home --uid 10001 invoice

FROM base AS backend
RUN apt-get update \
    && apt-get install -y --no-install-recommends tesseract-ocr tesseract-ocr-eng \
    && rm -rf /var/lib/apt/lists/*
COPY requirements-backend.txt .
RUN python -m pip install --no-cache-dir -r requirements-backend.txt
COPY app/ app/
COPY main.py models.py ./
USER invoice
EXPOSE 8000
CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]

FROM base AS frontend
COPY requirements-frontend.txt .
RUN python -m pip install --no-cache-dir -r requirements-frontend.txt
COPY frontend/ frontend/
USER invoice
EXPOSE 8501
CMD ["python", "-m", "streamlit", "run", "frontend/streamlit_app.py", "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true"]
