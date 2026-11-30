import sys
from pathlib import Path
from starlette.requests import Request

# Add backend directory to sys.path
root_dir = Path(__file__).resolve().parent.parent
backend_dir = root_dir / "backend"
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from main import app

# Path normalization middleware:
# When Vercel rewrites /api/disasters to /api/index.py, Vercel might pass /disasters or /api/disasters.
# We ensure both work seamlessly.
@app.middleware("http")
async def normalize_api_path(request: Request, call_next):
    path = request.url.path
    if not path.startswith("/api") and path != "/":
        api_path = f"/api{path}"
        route_paths = [getattr(r, "path", "") for r in app.routes]
        if api_path in route_paths:
            request.scope["path"] = api_path
    return await call_next(request)
