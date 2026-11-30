"""
MongoDB database module.
Stores chat history, user sessions, and disaster reports.
Uses motor (async MongoDB driver) with MongoDB Atlas free tier.
Falls back gracefully if MongoDB is unavailable.
"""

import os
from datetime import datetime, timezone
from typing import List, Dict, Optional
from motor.motor_asyncio import AsyncIOMotorClient

# ── Connection ────────────────────────────────
_client: Optional[AsyncIOMotorClient] = None
_db = None
_connected = False


async def connect_db():
    """Initialize MongoDB connection."""
    global _client, _db, _connected
    mongo_uri = os.getenv("MONGO_URI", "mongodb://localhost:27017")
    db_name = os.getenv("MONGO_DB", "disaster_chatbot")
    try:
        _client = AsyncIOMotorClient(mongo_uri, serverSelectionTimeoutMS=5000)
        # Test the connection
        await _client.admin.command("ping")
        _db = _client[db_name]

        # Create indexes
        await _db.chat_history.create_index("session_id")
        await _db.chat_history.create_index("timestamp")
        await _db.sessions.create_index("session_id", unique=True)

        _connected = True
        print(f"[MongoDB] Connected to {db_name}")
    except Exception as e:
        _connected = False
        print(f"[MongoDB] Not available ({e}). Running without database — chat history won't persist.")


async def close_db():
    """Close MongoDB connection."""
    global _client, _connected
    if _client:
        _client.close()
        _connected = False
        print("[MongoDB] Connection closed")


def is_connected() -> bool:
    """Check if MongoDB is available."""
    return _connected


# ── Chat History ──────────────────────────────

async def save_message(session_id: str, role: str, message: str, intent: str = None, disaster_type: str = None):
    """Save a chat message to history."""
    if not _connected:
        return

    try:
        await _db.chat_history.insert_one({
            "session_id": session_id,
            "role": role,  # "user" or "bot"
            "message": message,
            "intent": intent,
            "disaster_type": disaster_type,
            "timestamp": datetime.now(timezone.utc),
        })
    except Exception as e:
        print(f"[MongoDB] Error saving message: {e}")


async def get_chat_history(session_id: str, limit: int = 50) -> List[Dict]:
    """Get chat history for a session."""
    if not _connected:
        return []

    try:
        cursor = _db.chat_history.find(
            {"session_id": session_id},
            {"_id": 0}
        ).sort("timestamp", -1).limit(limit)

        messages = await cursor.to_list(length=limit)
        messages.reverse()  # Oldest first
        return messages
    except Exception as e:
        print(f"[MongoDB] Error fetching history: {e}")
        return []


# ── Sessions ──────────────────────────────────

async def save_session(session_id: str, disaster_type: str = None):
    """Create or update a session record."""
    if not _connected:
        return

    try:
        await _db.sessions.update_one(
            {"session_id": session_id},
            {
                "$set": {
                    "disaster_type": disaster_type,
                    "last_active": datetime.now(timezone.utc),
                },
                "$setOnInsert": {
                    "created_at": datetime.now(timezone.utc),
                },
                "$inc": {"message_count": 1},
            },
            upsert=True,
        )
    except Exception as e:
        print(f"[MongoDB] Error saving session: {e}")


async def get_session_data(session_id: str) -> Optional[Dict]:
    """Get session data from MongoDB."""
    if not _connected:
        return None

    try:
        session = await _db.sessions.find_one(
            {"session_id": session_id},
            {"_id": 0}
        )
        return session
    except Exception as e:
        print(f"[MongoDB] Error fetching session: {e}")
        return None


# ── Analytics ─────────────────────────────────

async def get_stats() -> Dict:
    """Get chatbot usage statistics."""
    if not _connected:
        return {"status": "database_unavailable"}

    try:
        total_messages = await _db.chat_history.count_documents({})
        total_sessions = await _db.sessions.count_documents({})

        # Most queried disaster types
        pipeline = [
            {"$match": {"disaster_type": {"$ne": None}}},
            {"$group": {"_id": "$disaster_type", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}},
        ]
        disaster_stats = await _db.chat_history.aggregate(pipeline).to_list(length=10)

        return {
            "status": "connected",
            "total_messages": total_messages,
            "total_sessions": total_sessions,
            "disaster_type_queries": {s["_id"]: s["count"] for s in disaster_stats},
        }
    except Exception as e:
        return {"status": "error", "error": str(e)}
