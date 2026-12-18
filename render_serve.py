"""Render entry point: serve the DocuTrace API and built React frontend on one port."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BACKEND = ROOT / "backend"
FRONTEND_DIST = ROOT / "frontend" / "dist"
sys.path.insert(0, str(BACKEND))

os.environ.setdefault("DATABASE_URL", f"sqlite:///{(BACKEND / 'docutrace.db').as_posix()}")
os.environ.setdefault("UPLOAD_DIR", str(BACKEND / "storage" / "documents"))
os.environ.setdefault("REPORT_DIR", str(BACKEND / "storage" / "reports"))
os.environ.setdefault("OCR_ENABLED", "false")

from app.main import app  # noqa: E402
from fastapi.responses import FileResponse, JSONResponse  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402

# Drop the API-info root route so the React SPA owns "/".
app.router.routes = [r for r in app.router.routes if getattr(r, "path", None) != "/"]


@app.get("/{full_path:path}", include_in_schema=False)
def spa_fallback(full_path: str):
    if full_path.startswith(("api/", "docs", "openapi.json", "redoc")):
        return JSONResponse(status_code=404, content={"detail": "Not Found"})
    candidate = (FRONTEND_DIST / full_path).resolve()
    if candidate.is_file() and FRONTEND_DIST.resolve() in candidate.parents:
        return FileResponse(candidate)
    index = FRONTEND_DIST / "index.html"
    if index.exists():
        return FileResponse(index)
    return JSONResponse(status_code=404, content={"detail": "Not Found"})


app.mount("/", StaticFiles(directory=str(FRONTEND_DIST), html=True), name="frontend")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", "8000")))
