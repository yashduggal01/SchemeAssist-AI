"""SchemeAssist AI API entry point."""
from fastapi import FastAPI

app = FastAPI(title="SchemeAssist AI", version="0.1.0", description="Guidance-only scheme discovery API. Official portals make final eligibility decisions.")

@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    """Basic container health endpoint."""
    return {"status": "ok"}
