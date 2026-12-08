from fastapi import FastAPI

from app.routes.extraction import router as extraction_router
from app.routes.invoices import router as invoices_router
from app.routes.payments import router as payments_router
from app.routes.assistant import router as assistant_router

app = FastAPI(
    title="AI Invoice Assistant",
    description="AI-powered invoice processing and management",
    version="1.0.0"
)

app.include_router(extraction_router)
app.include_router(invoices_router)
app.include_router(payments_router)
app.include_router(assistant_router)


@app.get("/health")
def health_check():
    return {"status": "healthy"}