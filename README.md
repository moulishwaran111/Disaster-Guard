# DisasterGuard AI 🛡️

An AI-powered Disaster Information and Emergency Assistance Platform that provides real-time disaster alerts, safety guidelines, emergency contacts, relief information, and an intelligent emergency chatbot.

---

## 🌟 Key Features

- **Real-Time Disaster Feeds**: Integrates live earthquake alerts from USGS and real-time severe weather alerts from Open-Meteo.
- **Intelligent Emergency Chatbot**: AI-driven emergency response powered by Google Gemini (with fallback to an emergency keyword responder).
- **Persistent Chat History**: Session and chat persistence backed by MongoDB Atlas.
- **Clean Interactive Web UI**: Responsive dark glassmorphism frontend served directly by FastAPI.
- **Emergency Directory**: Quick access to verified emergency helplines, relief guidelines, and first aid procedures.

---

## 🛠️ Tech Stack

- **Backend**: Python 3.13 / FastAPI, Uvicorn, WebSockets, Motor (Async MongoDB), HTTPX
- **AI / LLM**: Google Gemini API (`google-generativeai`)
- **Database**: MongoDB Atlas
- **Frontend**: Modern HTML5, CSS3, Vanilla JavaScript (served via FastAPI static files)

---

## 🚀 Getting Started

### 1. Prerequisites

- Python 3.10+ (Python 3.13 recommended)
- Git

### 2. Installation

Clone the repository:
```bash
git clone https://github.com/moulishwaran111/Disaster-Guard.git
cd Disaster-Guard
```

Install backend dependencies:
```bash
cd backend
python -m pip install -r requirements.txt
```

### 3. Environment Configuration

Copy `.env.example` to `.env` in the `backend/` directory:
```bash
cp .env.example .env
```

Edit `.env` with your API credentials:
```env
GEMINI_API_KEY=your_gemini_api_key_here
MONGO_URI=your_mongodb_connection_string
MONGO_DB=disaster_chatbot
```

### 4. Running the Application

From the `backend/` directory, start the server:
```bash
python main.py
```

Then open your browser at:
**[http://localhost:8000](http://localhost:8000)**

---

## 📁 Project Structure

```text
Disaster-Guard/
├── backend/
│   ├── chatbot.py           # Chatbot logic & fallback responses
│   ├── database.py          # MongoDB async integration with Motor
│   ├── disaster_data.py     # Safety rules, relief contacts, first aid info
│   ├── gemini_ai.py         # Google Gemini AI integration
│   ├── main.py              # FastAPI server, REST API & WebSocket endpoints
│   ├── models.py            # Pydantic data schemas
│   ├── realtime_feeds.py    # USGS & Open-Meteo live disaster API client
│   ├── requirements.txt     # Python dependencies
│   ├── test_mongo.py        # MongoDB connection verification utility
│   └── .env.example         # Template for environment variables
├── frontend/
│   ├── css/                 # Modern styling & glassmorphic themes
│   ├── js/                  # Real-time WebSocket & API client logic
│   └── index.html           # Main frontend dashboard
├── .gitignore
└── README.md
```

---

## 📄 License

This project is licensed under the MIT License.
