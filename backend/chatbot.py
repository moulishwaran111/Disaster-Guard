"""
Chatbot NLP engine.
Intent classification, entity extraction, and adaptive response generation.
Uses Gemini AI when available, falls back to keyword-based responses.
"""

import re
import asyncio
from typing import Dict, List, Optional, Tuple
from disaster_data import (
    get_contacts, get_safety, get_relief, get_first_aid, get_disaster_info,
    DISASTER_INFO, SAFETY_GUIDELINES
)
from gemini_ai import generate_gemini_response, is_gemini_available


# ── Intent Keywords ────────────────────────────
INTENT_KEYWORDS = {
    "greeting": [
        "hello", "hi", "hey", "good morning", "good evening", "good afternoon",
        "greetings", "namaste", "howdy", "what's up", "sup",
    ],
    "disaster_info": [
        "what is", "tell me about", "information", "info", "explain", "details",
        "describe", "what are", "overview", "about",
    ],
    "safety": [
        "safety", "safe", "precaution", "prepare", "preparation", "guideline",
        "protect", "protection", "what to do", "what should i do", "how to stay safe",
        "before", "during", "after", "tips", "advice", "do's and don'ts",
    ],
    "emergency_contacts": [
        "contact", "number", "phone", "call", "helpline", "emergency number",
        "who to call", "reach out", "hotline", "dial", "telephone",
    ],
    "relief": [
        "relief", "shelter", "aid", "help", "rescue", "support", "donation",
        "donate", "camp", "supplies", "assistance", "resource", "volunteer",
    ],
    "first_aid": [
        "first aid", "medical", "injury", "injured", "wound", "burn", "bleeding",
        "cpr", "treatment", "medicine", "doctor", "hospital", "fracture",
        "drowning", "snake bite",
    ],
    "evacuation": [
        "evacuate", "evacuation", "escape", "leave", "flee", "route",
        "exit", "where to go", "get out", "move",
    ],
    "weather": [
        "weather", "forecast", "rain", "wind", "temperature", "climate",
        "storm", "cloud", "humidity", "current weather",
    ],
    "farewell": [
        "bye", "goodbye", "see you", "thanks", "thank you", "quit", "exit",
        "take care", "later",
    ],
}

DISASTER_KEYWORDS = {
    "flood": ["flood", "flooding", "deluge", "inundation", "waterlog", "submerge", "overflow", "rain", "monsoon"],
    "earthquake": ["earthquake", "quake", "seismic", "tremor", "shaking", "richter", "aftershock", "tectonic"],
    "cyclone": ["cyclone", "hurricane", "typhoon", "storm", "gale", "wind", "tempest", "twister", "tornado"],
    "fire": ["fire", "blaze", "flame", "burn", "wildfire", "arson", "inferno", "smoke", "combustion"],
}


# ── Session Context ────────────────────────────
class ChatSession:
    def __init__(self):
        self.disaster_type: Optional[str] = None
        self.last_intent: Optional[str] = None
        self.message_count: int = 0

    def update(self, disaster_type: Optional[str], intent: str):
        if disaster_type:
            self.disaster_type = disaster_type
        self.last_intent = intent
        self.message_count += 1


_sessions: Dict[str, ChatSession] = {}


def get_session(session_id: str) -> ChatSession:
    if session_id not in _sessions:
        _sessions[session_id] = ChatSession()
    return _sessions[session_id]


# ── Intent Classification ─────────────────────
def classify_intent(message: str) -> str:
    """Classify the user's intent from their message."""
    msg_lower = message.lower().strip()

    # Score each intent
    scores = {}
    for intent, keywords in INTENT_KEYWORDS.items():
        score = 0
        for keyword in keywords:
            if keyword in msg_lower:
                # Longer keyword matches are more specific
                score += len(keyword.split())
        scores[intent] = score

    # Return highest scoring intent, or "unknown"
    best_intent = max(scores, key=scores.get)
    if scores[best_intent] > 0:
        return best_intent
    return "unknown"


def extract_disaster_type(message: str) -> Optional[str]:
    """Extract disaster type from the message."""
    msg_lower = message.lower()
    scores = {}
    for dtype, keywords in DISASTER_KEYWORDS.items():
        score = sum(1 for kw in keywords if kw in msg_lower)
        if score > 0:
            scores[dtype] = score

    if scores:
        return max(scores, key=scores.get)
    return None


# ── Response Generation ───────────────────────
async def generate_response(message: str, session_id: str = "default", disaster_type_override: str = None, chat_history: list = None) -> Dict:
    """Generate a chatbot response. Tries Gemini AI first, falls back to keyword-based."""
    session = get_session(session_id)
    intent = classify_intent(message)
    disaster_type = disaster_type_override or extract_disaster_type(message) or session.disaster_type

    session.update(disaster_type, intent)

    # Try Gemini AI first for natural language understanding
    if is_gemini_available() and intent not in ("greeting", "farewell"):
        gemini_response = await generate_gemini_response(message, disaster_type, chat_history)
        if gemini_response:
            gemini_response["intent"] = intent if intent != "unknown" else "gemini_ai"
            gemini_response["disaster_type"] = gemini_response.get("disaster_type") or disaster_type
            return gemini_response

    response_text = ""
    suggestions = []

    if intent == "greeting":
        response_text = _greeting_response(session)
        suggestions = ["What disasters do you cover?", "Show safety tips for floods", "Emergency contacts", "Current disaster alerts"]

    elif intent == "disaster_info":
        response_text = _disaster_info_response(disaster_type)
        if disaster_type:
            suggestions = [f"Safety tips for {disaster_type}", f"Emergency contacts for {disaster_type}", f"First aid for {disaster_type}", f"Relief info for {disaster_type}"]
        else:
            suggestions = ["Tell me about floods", "Tell me about earthquakes", "Tell me about cyclones", "Tell me about fires"]

    elif intent == "safety":
        response_text = _safety_response(message, disaster_type)
        if disaster_type:
            suggestions = [f"First aid for {disaster_type}", f"Emergency contacts for {disaster_type}", f"Evacuation during {disaster_type}", f"Relief info for {disaster_type}"]
        else:
            suggestions = ["Flood safety", "Earthquake safety", "Cyclone safety", "Fire safety"]

    elif intent == "emergency_contacts":
        response_text = _contacts_response(disaster_type)
        if disaster_type:
            suggestions = [f"Safety tips for {disaster_type}", f"Relief info for {disaster_type}", f"First aid for {disaster_type}"]
        else:
            suggestions = ["Flood contacts", "Earthquake contacts", "Cyclone contacts", "Fire contacts"]

    elif intent == "relief":
        response_text = _relief_response(disaster_type)
        if disaster_type:
            suggestions = [f"Safety tips for {disaster_type}", f"Emergency contacts for {disaster_type}", f"First aid for {disaster_type}"]
        else:
            suggestions = ["Flood relief", "Earthquake relief", "Cyclone relief", "Fire relief"]

    elif intent == "first_aid":
        response_text = _first_aid_response(disaster_type)
        if disaster_type:
            suggestions = [f"Emergency contacts for {disaster_type}", f"Relief info for {disaster_type}", f"Safety tips for {disaster_type}"]
        else:
            suggestions = ["Flood first aid", "Earthquake first aid", "Fire first aid", "Cyclone first aid"]

    elif intent == "evacuation":
        response_text = _evacuation_response(disaster_type)
        if disaster_type:
            suggestions = [f"Emergency contacts for {disaster_type}", f"Safety during {disaster_type}", f"Relief shelters for {disaster_type}"]
        else:
            suggestions = ["Flood evacuation", "Earthquake evacuation", "Cyclone evacuation", "Fire evacuation"]

    elif intent == "weather":
        response_text = "🌤️ **Current Weather & Alerts**\n\nYou can view the real-time disaster feed in the sidebar for live weather conditions and earthquake alerts.\n\nThe feed pulls data from:\n• **USGS** — Live earthquake monitoring worldwide\n• **Open-Meteo** — Current weather conditions and forecasts\n\nIf you see any weather-related alerts, I can help you prepare!"
        suggestions = ["Flood safety tips", "Cyclone preparedness", "What to do during a storm", "Emergency contacts"]

    elif intent == "farewell":
        response_text = "Stay safe! 🛡️ Remember:\n\n• Keep emergency numbers saved: **112** (National Emergency), **1078** (NDRF)\n• Always have an emergency kit ready\n• Monitor official weather warnings from IMD\n\nI'm here 24/7 if you need disaster information. Take care! 👋"
        suggestions = []

    else:
        response_text = _unknown_response(disaster_type)
        suggestions = ["Safety guidelines", "Emergency contacts", "First aid help", "Tell me about floods"]

    return {
        "response": response_text,
        "disaster_type": disaster_type,
        "intent": intent,
        "suggestions": suggestions,
    }


# ── Response Builders ─────────────────────────

def _greeting_response(session: ChatSession) -> str:
    if session.message_count <= 1:
        return (
            "👋 **Hello! I'm your Disaster Information Assistant.**\n\n"
            "I can help you with:\n"
            "• 🛡️ **Safety guidelines** — What to do before, during, and after disasters\n"
            "• 📞 **Emergency contacts** — Helpline numbers for immediate help\n"
            "• 🩹 **First aid** — Medical emergency procedures\n"
            "• 🏕️ **Relief & shelters** — Where to find help and resources\n"
            "• 🌍 **Real-time alerts** — Live earthquake and weather data\n\n"
            "I cover **floods 🌊, earthquakes 🏚️, cyclones 🌀, and fires 🔥**.\n\n"
            "How can I help you today?"
        )
    return "👋 Welcome back! What would you like to know? Ask me about safety tips, emergency contacts, first aid, or relief information for any disaster type."


def _disaster_info_response(disaster_type: Optional[str]) -> str:
    if not disaster_type:
        lines = ["📋 **Disaster Types I Can Help With:**\n"]
        for dtype, info in DISASTER_INFO.items():
            lines.append(f"**{info['icon']} {info['title']}** — {info['description'][:100]}...")
            lines.append("")
        lines.append("Ask me about any specific disaster for detailed information!")
        return "\n".join(lines)

    info = get_disaster_info(disaster_type)
    if not info:
        return "I don't have information about that specific disaster type. I can help with: floods, earthquakes, cyclones, and fires."

    return (
        f"## {info['icon']} {info['title']}\n\n"
        f"{info['description']}\n\n"
        f"**High-Risk Areas:** {info['risk_areas']}\n\n"
        f"**Warning Signs:**\n" +
        "\n".join(f"• {sign}" for sign in info['warning_signs'])
    )


def _safety_response(message: str, disaster_type: Optional[str]) -> str:
    if not disaster_type:
        return (
            "🛡️ **Safety Guidelines**\n\n"
            "Please specify the disaster type for targeted safety information:\n\n"
            "• 🌊 **Flood** safety\n"
            "• 🏚️ **Earthquake** safety\n"
            "• 🌀 **Cyclone** safety\n"
            "• 🔥 **Fire** safety\n\n"
            "Or ask something like: *\"What should I do during an earthquake?\"*"
        )

    guidelines = get_safety(disaster_type)
    info = get_disaster_info(disaster_type)
    icon = info.get("icon", "⚠️") if info else "⚠️"
    title = info.get("title", disaster_type.title()) if info else disaster_type.title()

    # Determine phase from message
    msg_lower = message.lower()
    phases_to_show = []
    if "before" in msg_lower or "prepare" in msg_lower or "preparation" in msg_lower:
        phases_to_show = ["before"]
    elif "during" in msg_lower:
        phases_to_show = ["during"]
    elif "after" in msg_lower:
        phases_to_show = ["after"]
    else:
        phases_to_show = ["before", "during", "after"]

    lines = [f"## {icon} {title} Safety Guidelines\n"]
    phase_icons = {"before": "📋 Before", "during": "🚨 During", "after": "✅ After"}

    for phase in phases_to_show:
        items = guidelines.get(phase, [])
        if items:
            lines.append(f"\n### {phase_icons.get(phase, phase.title())}\n")
            for item in items:
                lines.append(f"• {item}")

    return "\n".join(lines)


def _contacts_response(disaster_type: Optional[str]) -> str:
    if not disaster_type:
        disaster_type = "general"

    contacts = get_contacts(disaster_type if disaster_type != "general" else "flood")  # Get general + any specific
    info = get_disaster_info(disaster_type) if disaster_type != "general" else None
    icon = info.get("icon", "📞") if info else "📞"
    title = info.get("title", "General") if info else "General"

    lines = [f"## {icon} Emergency Contacts — {title}\n"]
    lines.append("| Service | Number | Availability |")
    lines.append("|---------|--------|-------------|")

    for contact in contacts:
        lines.append(f"| **{contact['name']}** | 📞 **{contact['number']}** | {contact['available']} |")

    lines.append("\n> ⚡ **In immediate danger, always call 112 first!**")
    return "\n".join(lines)


def _relief_response(disaster_type: Optional[str]) -> str:
    if not disaster_type:
        return (
            "🏕️ **Relief Information**\n\n"
            "Please specify the disaster type:\n"
            "• Flood relief\n• Earthquake relief\n• Cyclone relief\n• Fire relief\n\n"
            "I'll provide shelter locations, aid resources, and available support."
        )

    relief = get_relief(disaster_type)
    info = get_disaster_info(disaster_type)
    icon = info.get("icon", "🏕️") if info else "🏕️"
    title = info.get("title", disaster_type.title()) if info else disaster_type.title()

    lines = [f"## {icon} {title} — Relief & Resources\n"]

    category_icons = {"shelters": "🏕️ Shelters", "aid": "🤝 Aid & Rescue", "resources": "📦 Resources"}
    for category, items in relief.items():
        lines.append(f"\n### {category_icons.get(category, category.title())}\n")
        for item in items:
            lines.append(f"• {item}")

    return "\n".join(lines)


def _first_aid_response(disaster_type: Optional[str]) -> str:
    if not disaster_type:
        return (
            "🩹 **First Aid Information**\n\n"
            "Specify the disaster type for targeted first aid:\n"
            "• Flood first aid (drowning, infections, snake bites)\n"
            "• Earthquake first aid (crush injuries, fractures)\n"
            "• Cyclone first aid (debris injuries, drowning)\n"
            "• Fire first aid (burns, smoke inhalation)\n\n"
            "**In any medical emergency, call 102 (Ambulance) immediately!**"
        )

    first_aid = get_first_aid(disaster_type)
    info = get_disaster_info(disaster_type)
    icon = info.get("icon", "🩹") if info else "🩹"
    title = info.get("title", disaster_type.title()) if info else disaster_type.title()

    lines = [f"## {icon} {title} — First Aid Guide\n"]
    for item in first_aid:
        lines.append(f"• {item}")

    lines.append("\n> 🏥 **For serious injuries, call 102 (Ambulance) immediately!**")
    return "\n".join(lines)


def _evacuation_response(disaster_type: Optional[str]) -> str:
    if not disaster_type:
        return (
            "🚨 **Evacuation Guidelines**\n\n"
            "General evacuation rules:\n"
            "1. **Stay calm** — panic causes more harm\n"
            "2. **Follow official evacuation orders** — don't delay\n"
            "3. **Grab your emergency kit** — water, documents, medicines\n"
            "4. **Use designated evacuation routes** — avoid shortcuts\n"
            "5. **Help others** — especially elderly, children, and disabled\n"
            "6. **Don't return until all-clear** — aftershocks, re-flooding, re-ignition\n\n"
            "Specify a disaster type for specific evacuation procedures."
        )

    info = get_disaster_info(disaster_type)
    icon = info.get("icon", "🚨") if info else "🚨"
    guidelines = get_safety(disaster_type)
    during = guidelines.get("during", [])

    lines = [f"## {icon} Evacuation — {info.get('title', disaster_type.title()) if info else disaster_type.title()}\n"]
    lines.append("### Key Evacuation Steps\n")

    evac_tips = {
        "flood": [
            "1. Move to **higher ground** immediately — don't wait",
            "2. **Do NOT walk** through moving water — 6 inches can sweep you off",
            "3. **Do NOT drive** through flooded roads — cars can be carried away in 2 feet of water",
            "4. If trapped, go to the **roof** (not a closed attic) and signal rescuers",
            "5. Follow NDRF/local authority evacuation routes",
        ],
        "earthquake": [
            "1. **After shaking stops**, calmly exit the building if safe",
            "2. Use **stairs, never elevators**",
            "3. Move to an **open area** away from buildings",
            "4. Watch for fallen power lines and broken glass",
            "5. If near coast, **move inland/uphill** (tsunami risk)",
        ],
        "cyclone": [
            "1. **Evacuate BEFORE the cyclone arrives** — don't wait for landfall",
            "2. Move to the nearest **cyclone shelter** or sturdy building",
            "3. Stay **away from the coast** — storm surge is the #1 killer",
            "4. Don't go outside during the **eye** — the storm will return",
            "5. Wait for **official all-clear** before returning",
        ],
        "fire": [
            "1. **Get out immediately** — don't try to save belongings",
            "2. **Crawl low** under smoke — cleaner air is near the floor",
            "3. **Feel doors** before opening — use alternate route if hot",
            "4. **Close doors** behind you to slow the fire",
            "5. Go to the **meeting point** and call 101 (Fire Brigade)",
        ],
    }

    for tip in evac_tips.get(disaster_type, []):
        lines.append(tip)

    lines.append("\n### During the Disaster\n")
    for item in during[:5]:
        lines.append(f"• {item}")

    return "\n".join(lines)


def _unknown_response(disaster_type: Optional[str]) -> str:
    context = ""
    if disaster_type:
        info = get_disaster_info(disaster_type)
        if info:
            context = f"\n\nI see you're asking about **{info['icon']} {info['title']}**. "

    return (
        f"I'm not sure I understood that fully.{context}\n\n"
        "Here's what I can help you with:\n"
        "• **\"Safety tips for [disaster]\"** — What to do before, during, after\n"
        "• **\"Emergency contacts for [disaster]\"** — Helpline numbers\n"
        "• **\"First aid for [disaster]\"** — Medical emergency steps\n"
        "• **\"Relief info for [disaster]\"** — Shelters and aid resources\n"
        "• **\"What is a [disaster]?\"** — General information\n"
        "• **\"Evacuation during [disaster]\"** — How to evacuate safely\n\n"
        "Replace [disaster] with: **flood, earthquake, cyclone, or fire**"
    )
