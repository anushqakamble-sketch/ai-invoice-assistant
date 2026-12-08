# AI Invoice Assistant

An accounts payable prototype that turns supplier invoices into reviewed, searchable records. Upload a PDF, verify the extracted fields, save the invoice, and track its outstanding balance from a Streamlit dashboard.

The project grew out of a common intake problem: invoices arrive in inconsistent formats, and staff have to find and retype the same fields. The app prepares those fields for human review before they enter the database.

## What works today

- **Invoice extraction.** pdfplumber preserves PDF layout. Pages without readable text fall back to Tesseract OCR. OpenAI extracts the vendor, invoice number, amount due, and due date into a Pydantic schema.
- **Review and persistence.** Reviewers can correct extracted fields before saving to PostgreSQL. The database blocks duplicate invoice numbers for the same vendor. Verified records can be exported as JSON or CSV.
- **Payment tracking.** The app records payments made elsewhere. A database trigger updates the paid amount and status and rejects overpayments. The dashboard shows invoice status, overdue invoices, and outstanding balances by currency.
- **Financial Q&A.** The assistant uses OpenAI tool calling to query verified invoices through predefined, parameterized, read-only SQL. It can answer questions such as “How much do we owe this month?” and “Have we paid Union Stores?”

## Architecture

```mermaid
flowchart TD
    UI["Streamlit dashboard and review"] --> API["FastAPI"]
    API --> OCR["PDF parsing and OCR fallback"]
    OCR --> LLM["OpenAI extraction and Pydantic validation"]
    API --> DB["Supabase PostgreSQL"]
    API --> QA["Financial assistant"]
    QA -->|"Predefined read-only queries"| DB
```

| Path | Responsibility |
| --- | --- |
| `main.py`, `app/routes/` | FastAPI entry point and HTTP endpoints |
| `app/pdf_parser.py`, `app/invoice_extractor.py`, `app/llm_client.py` | Document parsing, extraction prompt, and OpenAI integration |
| `models.py` | Pydantic schemas for extraction, verified invoices, payments, and chat |
| `app/database.py`, `app/*_repository.py` | SQLAlchemy connection and invoice/payment transactions |
| `app/financial_assistant.py`, `app/financial_tools.py` | Tool calling and read-only invoice queries |
| `frontend/` | Streamlit pages and API client |
| `evaluate.py`, `evaluation/` | Evaluation runner, ground truth, and saved results |

## Extraction evaluation

The development benchmark contains five invoices and four labeled fields per invoice. A fully correct invoice requires all four fields to match.

| Configuration | Correct fields | Fully correct invoices |
| --- | ---: | ---: |
| Llama 3.2, refined configuration | 14/20 (70%) | 1/5 |
| Qwen 2.5 7B | 18/20 (90%) | 3/5 |
| OpenAI, refined configuration | **20/20 (100%)** | **5/5** |

The [final OpenAI run](evaluation/openai_results.json) averaged **1.57 seconds per invoice** for extraction. The same five invoices informed development, and model and prompt changes both contributed to the result. Human review time was outside the measured workflow.

One useful failure case contained both a **Total** and a **Total Due**. The model originally picked a real number from the invoice with the wrong meaning. The prompt was refined to prioritize the amount payable, and the review screen still lets users correct it.

## Run the private demo with Docker

Docker Compose starts Streamlit, FastAPI with Tesseract, and a fresh PostgreSQL database with its own named volume. The demo uses OpenAI for extraction and chat. The database has no published port, and the web ports bind to localhost.

From the repository root, copy the example settings:

```powershell
Copy-Item .env.example .env
python -c "import secrets; print(secrets.token_hex(24))"
```

Set `DEMO_DB_PASSWORD` in `.env` to the generated value, and set `OPENAI_API_KEY` to your key. Start the stack:

```powershell
docker compose up --build -d
docker compose ps
```

Open [Streamlit](http://127.0.0.1:8501) and [FastAPI docs](http://127.0.0.1:8000/docs). Stop the stack with `docker compose down`. Demo records persist in the named volume. The bootstrap schema is applied when the volume is first initialized.

See [private hosting and smoke checks](docs/private-demo.md) for the remote access steps and a synthetic demo walkthrough.

## Run without Docker

Prerequisites include Python 3.10+, an OpenAI API key with access to the configured model, and a PostgreSQL database with the app schema. Use [the bootstrap SQL](db/schema.sql) on an empty demo database. Existing installations can use their current schema.

From the repository root, in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-backend.txt -r requirements-frontend.txt
```

Create a local `.env` file with placeholder values replaced:

```dotenv
OPENAI_API_KEY=your_openai_api_key
DATABASE_URL=postgresql://user:password@host:5432/postgres
```

Install Tesseract to process scanned PDFs. The parser discovers it on PATH and also checks the default Windows install location. Set `TESSERACT_CMD` for a custom executable path. Set `DATABASE_SSLMODE=disable` only for a trusted local database that lacks TLS. Hosted PostgreSQL defaults to `require`. Streamlit uses `API_BASE_URL` when set and localhost otherwise.

Start the backend and frontend in separate terminals with the virtual environment activated:

```powershell
python -m uvicorn main:app --reload
```

```powershell
python -m streamlit run frontend/streamlit_app.py
```

Open the [Streamlit app](http://127.0.0.1:8501) or [FastAPI docs](http://127.0.0.1:8000/docs). Use synthetic invoices when testing with the OpenAI API.

### Try the workflow

1. Upload a sample PDF and compare the extracted fields with the source.
2. Correct a field if needed, save the verified invoice, and find it in Invoice History.
3. Record a partial payment and confirm the remaining balance changes.
4. Ask the assistant which invoices are overdue or how much is outstanding.

### Reproduce the benchmark

Run from the repository root. The evaluator reads `evaluation/ground_truth.json` and writes `evaluation/latest_results.json`. The saved benchmark reports stay available for comparison.

```powershell
python evaluate.py
```

## Project status

The current version is a portfolio MVP with a Docker Compose setup for local or private hosting. Access control within the application, persistent chat context, and document retrieval are planned. The current assistant answers structured invoice questions through SQL tool calls.
