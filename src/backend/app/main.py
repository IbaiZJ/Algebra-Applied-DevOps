from fastapi import FastAPI

app = FastAPI(title="Hospital Management API")


@app.get("/health")
def health() -> dict[str, str]:
    """Report that the service is running. Exposes no internal details (NFR-19)."""
    return {"status": "ok"}
