"""ASGI entry point: the generated FastAPI app plus the hand-written implementation.

Run from the repo root: uvicorn server:app --app-dir backend
"""
import sys
from pathlib import Path

# openapitools.json writes the generated package to backend/generated/src.
GENERATED = Path(__file__).resolve().parent / "generated" / "src"
if not GENERATED.is_dir():
    raise RuntimeError("backend/generated is missing; run `npm run generate` first")
sys.path.insert(0, str(GENERATED))

import tasks_impl  # noqa: E402,F401  registers TasksApiImpl with the generated router
from tasks_api.main import app  # noqa: E402

__all__ = ["app"]
