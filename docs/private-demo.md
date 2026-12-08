# Run and verify a private demo

The Compose stack includes a separate PostgreSQL instance for synthetic records. It binds Streamlit and FastAPI to loopback and leaves PostgreSQL on the Compose network. Docker DNS lets Streamlit call FastAPI at `http://backend:8000`.

## Smoke checks

After starting Compose, install the Python dependencies listed in the README and run from the project root:

```powershell
python scripts/smoke_demo.py --confirm-demo-db
```

The test generates an image-only synthetic PDF, uploads it, submits verified fields, checks invoice history and duplicate handling, records a partial payment, checks rejection of an overpayment, and asks the assistant for the resulting balance. Each run leaves a synthetic invoice and a payment in the demo database. A live run calls OpenAI.

## Private remote access

On a Linux host you administer with Docker Engine and Compose installed, place the project files and create the host's `.env` with demo credentials. Run `docker compose up --build -d`. Keep ports 8000, 8501, and 5432 closed to inbound traffic and use SSH forwarding from your laptop:

```powershell
ssh -N -L 8501:127.0.0.1:8501 -L 8000:127.0.0.1:8000 your-user@your-host
```

Open [Streamlit](http://127.0.0.1:8501) through the tunnel. The same smoke command can then target the forwarded API port. Use a current Docker Engine and keep access restricted to approved SSH users while the application has no login.

## Portfolio walkthrough

1. **Intake.** Upload a synthetic scan and compare the extracted fields with the source PDF.
2. **Review.** Correct a field and save the verified invoice. Open the dashboard and find the record.
3. **Payment.** Record a USD 25 payment on a USD 100 invoice. Show the USD 75 remaining balance and the overpayment rejection.
4. **Assistant.** Ask for that invoice's outstanding balance. Explain that PostgreSQL computes the balance and the assistant queries it with a predefined tool.

For an interview, end with the benchmark results and distinguish development-set extraction latency from end-to-end reviewer time.
