"""
Gemini AI integration for natural language understanding.
Uses Google Gemini API (free tier) to provide LLM-powered responses.
Falls back to keyword-based chatbot if Gemini API key is not configured.
"""

import os
import json
from typing import Optional, Dict

# Try to import Gemini
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
    print("[Gemini] google-generativeai not installed. Using keyword-based chatbot.")

from disaster_data import (
    get_contacts, get_safety, get_relief, get_first_aid, get_disaster_info,
    DISASTER_INFO
)

# ── Configuration ─────────────────────────────
_model = None
_is_configured = False


def init_gemini():
    """Initialize the Gemini model."""
    global _model, _is_configured

    if not GEMINI_AVAILABLE:
        return False

    api_key = os.getenv("GEMINI_API_KEY", "")
    if not api_key:
        print("[Gemini] No API key set. Set GEMINI_API_KEY environment variable.")
        print("[Gemini] Get a free key at: https://aistudio.google.com/apikey")
        return False

    try:
        genai.configure(api_key=api_key)
        _model = genai.GenerativeModel("gemini-2.0-flash")
        _is_configured = True
        print("[Gemini] Model initialized successfully (gemini-2.0-flash)")
        return True
    except Exception as e:
        print(f"[Gemini] Error initializing: {e}")
        return False


def is_gemini_available() -> bool:
    """Check if Gemini AI is configured and ready."""
    return _is_configured and _model is not None


# ── System Prompt ─────────────────────────────

SYSTEM_PROMPT = """You are DisasterGuard AI, an expert disaster information assistant. Your role is to provide accurate, life-saving information during emergencies.

IMPORTANT RULES:
1. Always prioritize safety — give actionable, clear advice
2. Use emojis for visual clarity (🚨 for urgent, 🛡️ for safety, 📞 for contacts, 🩹 for first aid)
3. Structure responses with headers (##) and bullet points (•) for readability
4. Include relevant emergency numbers when discussing any disaster
5. Be empathetic but direct — during disasters, concise information saves lives
6. If unsure, advise the user to contact official emergency services (112)
7. Cover disaster types: floods 🌊, earthquakes 🏚️, cyclones 🌀, fires 🔥
8. When discussing safety, organize by phases: Before, During, After
9. Always mention the national emergency number 112 and NDRF 1078
10. Format your response in markdown with **bold** for emphasis

You have access to a knowledge base with detailed information about:
- Safety guidelines (before/during/after) for each disaster type
- Emergency contacts and helpline numbers
- First aid procedures
- Relief and shelter information
- Evacuation procedures

DISASTER KNOWLEDGE BASE:
"""


def _build_context(disaster_type: Optional[str] = None) -> str:
    """Build context from the knowledge base for the LLM."""
    context_parts = []

    if disaster_type and disaster_type in DISASTER_INFO:
        # Add specific disaster info
        info = get_disaster_info(disaster_type)
        safety = get_safety(disaster_type)
        contacts = get_contacts(disaster_type)
        first_aid = get_first_aid(disaster_type)
        relief = get_relief(disaster_type)

        context_parts.append(f"\n--- {info.get('title', disaster_type)} Information ---")
        context_parts.append(f"Description: {info.get('description', '')}")
        context_parts.append(f"Risk Areas: {info.get('risk_areas', '')}")
        context_parts.append(f"Warning Signs: {', '.join(info.get('warning_signs', []))}")

        context_parts.append(f"\nSafety Guidelines:")
        for phase, items in safety.items():
            context_parts.append(f"  {phase.title()}: " + " | ".join(items[:5]))

        context_parts.append(f"\nEmergency Contacts:")
        for c in contacts[:5]:
            context_parts.append(f"  {c['name']}: {c['number']} ({c['available']})")

        context_parts.append(f"\nFirst Aid: " + " | ".join(first_aid[:4]))

        context_parts.append(f"\nRelief:")
        for cat, items in relief.items():
            context_parts.append(f"  {cat}: " + " | ".join(items[:3]))
    else:
        # Add general overview
        for dtype, info in DISASTER_INFO.items():
            context_parts.append(f"\n{info['icon']} {info['title']}: {info['description'][:150]}")

    return "\n".join(context_parts)


# ── Generate Response ─────────────────────────

async def generate_gemini_response(
    message: str,
    disaster_type: Optional[str] = None,
    chat_history: list = None
) -> Optional[Dict]:
    """Generate a response using Gemini AI.

    Returns None if Gemini is not available, allowing fallback to keyword chatbot.
    """
    if not is_gemini_available():
        return None

    try:
        # Build the full prompt with context
        context = _build_context(disaster_type)
        full_system = SYSTEM_PROMPT + context

        # Build conversation history for context
        history_text = ""
        if chat_history:
            recent = chat_history[-6:]  # Last 6 messages for context
            for msg in recent:
                role = "User" if msg.get("role") == "user" else "Assistant"
                history_text += f"\n{role}: {msg.get('message', '')}"

        prompt = f"{full_system}\n\nConversation history:{history_text}\n\nUser: {message}\n\nAssistant:"

        # Generate response
        response = _model.generate_content(
            prompt,
            generation_config=genai.types.GenerationConfig(
                max_output_tokens=1024,
                temperature=0.7,
            ),
        )

        if response and response.text:
            # Detect disaster type from response context
            detected_type = disaster_type
            if not detected_type:
                text_lower = response.text.lower()
                for dtype in DISASTER_INFO:
                    if dtype in text_lower:
                        detected_type = dtype
                        break

            return {
                "response": response.text,
                "disaster_type": detected_type,
                "intent": "gemini_ai",
                "suggestions": _generate_suggestions(detected_type),
                "source": "gemini"
            }

    except Exception as e:
        print(f"[Gemini] Error generating response: {e}")

    return None


def _generate_suggestions(disaster_type: Optional[str]) -> list:
    """Generate contextual suggestion chips."""
    if disaster_type:
        return [
            f"Safety tips for {disaster_type}",
            f"Emergency contacts for {disaster_type}",
            f"First aid for {disaster_type}",
            f"Relief info for {disaster_type}",
        ]
    return [
        "What disasters do you cover?",
        "Show safety tips for floods",
        "Emergency contacts",
        "Current disaster alerts",
    ]
