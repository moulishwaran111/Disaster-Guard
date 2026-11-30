"""Quick MongoDB connection test."""
import asyncio
from dotenv import load_dotenv
import os

load_dotenv()

from motor.motor_asyncio import AsyncIOMotorClient

async def test():
    uri = os.getenv("MONGO_URI", "")
    print(f"Testing connection to: {uri[:50]}...")

    try:
        client = AsyncIOMotorClient(uri, serverSelectionTimeoutMS=5000)
        result = await client.admin.command("ping")
        print(f"✅ SUCCESS: MongoDB connected! Ping result: {result}")

        # List databases
        dbs = await client.list_database_names()
        print(f"✅ Available databases: {dbs}")

        client.close()
    except Exception as e:
        print(f"❌ FAILED: {type(e).__name__}: {e}")
        print()
        print("Common fixes:")
        print("1. Check your password in .env (MONGO_URI)")
        print("2. In MongoDB Atlas → Network Access → Add 0.0.0.0/0 (allow from anywhere)")
        print("3. In MongoDB Atlas → Database Access → verify username/password")

asyncio.run(test())
