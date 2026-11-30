"""
FastAPI application for the AI Disaster Information Chatbot.
Provides WebSocket chat, REST API endpoints, and serves the frontend.
Integrates Gemini AI for LLM responses and MongoDB for chat history.
"""

import os
import json
import uuid
from pathlib import Path
from contextlib import asynccontextmanager
from dotenv import load_dotenv

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from fastapi.middleware.cors import CORSMiddleware

from chatbot import generate_response
from disaster_data import get_contacts, get_safety, get_relief, get_first_aid, get_disaster_info
from realtime_feeds import get_all_alerts, fetch_earthquakes, fetch_weather_alerts
from database import connect_db, close_db, save_message, get_chat_history, save_session, get_stats, is_connected
from gemini_ai import init_gemini, is_gemini_available

# Load environment variables
load_dotenv()


# ── App Lifecycle ─────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown events."""
    # Startup
    print("=" * 50)
    print("  DisasterGuard AI — Starting up...")
    print("=" * 50)

    # Initialize Gemini AI
    gemini_ok = init_gemini()
    if gemini_ok:
        print("  ✅ Gemini AI: Connected")
    else:
        print("  ⚠️  Gemini AI: Not configured (using keyword chatbot)")

    # Connect to MongoDB
    await connect_db()
    if is_connected():
        print("  ✅ MongoDB: Connected")
    else:
        print("  ⚠️  MongoDB: Not available (chat history won't persist)")

    print("=" * 50)
    print("  🚀 Server ready at http://localhost:8000")
    print("=" * 50)

    yield

    # Shutdown
    await close_db()
    print("[Server] Shut down.")


# ── App Setup ─────────────────────────────────
app = FastAPI(
    title="AI Disaster Information Chatbot",
    description="Real-time disaster updates, safety guidelines, emergency contacts, and relief information",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Frontend Static Files ─────────────────────
FRONTEND_DIR = Path(__file__).parent.parent / "frontend"
if not FRONTEND_DIR.exists():
    FRONTEND_DIR = Path(__file__).parent.parent / "public"

# Mount static assets if directory exists
for candidate in [Path(__file__).parent, FRONTEND_DIR, Path(__file__).parent.parent]:
    if (candidate / "css").exists() and (candidate / "js").exists():
        app.mount("/css", StaticFiles(directory=str(candidate / "css")), name="css")
        app.mount("/js", StaticFiles(directory=str(candidate / "js")), name="js")
        break


@app.get("/")
async def serve_index():
    """Serve the main frontend page or API status."""
    candidate_paths = [
        Path(__file__).parent / "index.html",
        Path(__file__).parent.parent / "index.html",
        Path(__file__).parent.parent / "frontend" / "index.html",
        Path(__file__).parent.parent / "public" / "index.html",
    ]
    for p in candidate_paths:
        if p.exists():
            return FileResponse(str(p), media_type="text/html")
    return {"status": "ok", "service": "DisasterGuard AI API", "version": "2.0.0"}


# ── REST API Endpoints ────────────────────────

@app.get("/api/disasters")
async def get_disaster_feed():
    """Get live disaster alerts from USGS and weather APIs."""
    alerts = await get_all_alerts()
    return {"alerts": alerts, "count": len(alerts)}


@app.get("/api/contacts/{disaster_type}")
async def get_emergency_contacts(disaster_type: str):
    """Get emergency contacts for a specific disaster type."""
    valid_types = ["flood", "earthquake", "cyclone", "fire", "general"]
    if disaster_type not in valid_types:
        return JSONResponse(
            status_code=400,
            content={"error": f"Invalid disaster type. Choose from: {', '.join(valid_types)}"},
        )
    contacts = get_contacts(disaster_type)
    return {"disaster_type": disaster_type, "contacts": contacts}


@app.get("/api/safety/{disaster_type}")
async def get_safety_guidelines(disaster_type: str):
    """Get safety guidelines for a specific disaster type."""
    valid_types = ["flood", "earthquake", "cyclone", "fire"]
    if disaster_type not in valid_types:
        return JSONResponse(
            status_code=400,
            content={"error": f"Invalid disaster type. Choose from: {', '.join(valid_types)}"},
        )
    guidelines = get_safety(disaster_type)
    return {"disaster_type": disaster_type, "guidelines": guidelines}


@app.get("/api/relief/{disaster_type}")
async def get_relief_info(disaster_type: str):
    """Get relief information for a specific disaster type."""
    valid_types = ["flood", "earthquake", "cyclone", "fire"]
    if disaster_type not in valid_types:
        return JSONResponse(
            status_code=400,
            content={"error": f"Invalid disaster type. Choose from: {', '.join(valid_types)}"},
        )
    relief = get_relief(disaster_type)
    return {"disaster_type": disaster_type, "relief": relief}


@app.get("/api/first-aid/{disaster_type}")
async def get_first_aid_info(disaster_type: str):
    """Get first aid information for a specific disaster type."""
    valid_types = ["flood", "earthquake", "cyclone", "fire"]
    if disaster_type not in valid_types:
        return JSONResponse(
            status_code=400,
            content={"error": f"Invalid disaster type. Choose from: {', '.join(valid_types)}"},
        )
    first_aid = get_first_aid(disaster_type)
    return {"disaster_type": disaster_type, "first_aid": first_aid}


@app.get("/api/info/{disaster_type}")
async def get_disaster_type_info(disaster_type: str):
    """Get general information about a disaster type."""
    valid_types = ["flood", "earthquake", "cyclone", "fire"]
    if disaster_type not in valid_types:
        return JSONResponse(
            status_code=400,
            content={"error": f"Invalid disaster type. Choose from: {', '.join(valid_types)}"},
        )
    info = get_disaster_info(disaster_type)
    return {"disaster_type": disaster_type, "info": info}


@app.post("/api/chat")
async def chat_rest(message: dict):
    """REST endpoint for chat (fallback if WebSocket not available)."""
    user_message = message.get("message", "")
    session_id = message.get("session_id", str(uuid.uuid4()))
    disaster_type = message.get("disaster_type")

    # Get chat history from MongoDB for context
    history = await get_chat_history(session_id, limit=10)

    # Save user message
    await save_message(session_id, "user", user_message, disaster_type=disaster_type)

    # Generate response (tries Gemini first, falls back to keyword)
    response = await generate_response(user_message, session_id, disaster_type, chat_history=history)

    # Save bot response
    await save_message(session_id, "bot", response.get("response", ""), response.get("intent"), response.get("disaster_type"))
    await save_session(session_id, response.get("disaster_type"))

    return response


# ── WebSocket Chat ────────────────────────────

class ConnectionManager:
    """Manage active WebSocket connections."""

    def __init__(self):
        self.active_connections: dict[str, WebSocket] = {}

    async def connect(self, websocket: WebSocket, session_id: str):
        await websocket.accept()
        self.active_connections[session_id] = websocket

    def disconnect(self, session_id: str):
        self.active_connections.pop(session_id, None)

    async def send_message(self, message: dict, session_id: str):
        ws = self.active_connections.get(session_id)
        if ws:
            await ws.send_json(message)


manager = ConnectionManager()


@app.websocket("/ws/chat")
async def websocket_chat(websocket: WebSocket):
    """WebSocket endpoint for real-time chat."""
    session_id = str(uuid.uuid4())
    await manager.connect(websocket, session_id)

    try:
        # Send welcome message
        welcome = await generate_response("hello", session_id)
        await manager.send_message(welcome, session_id)

        while True:
            data = await websocket.receive_text()

            try:
                msg_data = json.loads(data)
                user_message = msg_data.get("message", "")
                disaster_type = msg_data.get("disaster_type")
            except json.JSONDecodeError:
                user_message = data
                disaster_type = None

            # Save user message to MongoDB
            await save_message(session_id, "user", user_message, disaster_type=disaster_type)

            # Get history for Gemini context
            history = await get_chat_history(session_id, limit=10)

            # Generate response (Gemini AI → keyword fallback)
            response = await generate_response(user_message, session_id, disaster_type, chat_history=history)
            await manager.send_message(response, session_id)

            # Save bot response to MongoDB
            await save_message(session_id, "bot", response.get("response", ""), response.get("intent"), response.get("disaster_type"))
            await save_session(session_id, response.get("disaster_type"))

    except WebSocketDisconnect:
        manager.disconnect(session_id)


# ── Status & Health ───────────────────────────

@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "ok",
        "service": "DisasterGuard AI",
        "version": "2.0.0",
        "gemini_ai": is_gemini_available(),
        "mongodb": is_connected(),
    }


@app.get("/api/stats")
async def get_usage_stats():
    """Get chatbot usage statistics from MongoDB."""
    stats = await get_stats()
    return stats


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
