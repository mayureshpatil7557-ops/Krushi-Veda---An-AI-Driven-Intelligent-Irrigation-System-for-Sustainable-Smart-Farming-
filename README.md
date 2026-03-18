<<<<<<< HEAD
# KRUSHI-VEDA — Smart Farm Management System

**AI-powered agriculture solutions** for real-time irrigation, crop intelligence, and multi-language farmer notifications (English, Hindi, Marathi).

---

## Overview

KRUSHI-VEDA is a full-stack **Smart Farm Management System** that combines:

- **ML-powered smart irrigation** — sensor-driven watering with rain forecast and soil moisture logic  
- **Crop Intelligence Hub** — crop recommendations, fertilizer suggestions, soil analysis, and an AI farming assistant  
- **Multi-language notifications** — WhatsApp and SMS alerts in English, Hindi, and Marathi  
- **IoT integration** — MQTT relay from AWS/hardware sensors to the backend API  

---

## Project Structure

```
KRUSHI-VEDA - /
├── backend/                 # Flask API & ML services
│   ├── app.py               # Main server (irrigation, API, notifications)
│   ├── agri_chatbot.py      # Groq-based AI farming assistant
│   ├── crop_recommender.py  # Crop recommendations from soil profile
│   ├── fertilizer_recommender_backend.py
│   ├── soil_analyzer.py     # Soil quality calculation
│   ├── weatherfetcher.py   # Weather / rain forecast
│   ├── sms.py / whatsapp.py / twiliomsg.py  # Notifications
│   ├── config.json         # Zones, rain threshold, lookahead
│   ├── crops_database.json
│   ├── soil_data.json
│   └── ...
├── Dashboard/               # Web UI (static HTML/CSS/JS)
│   ├── index.html           # Landing — Smart Farm Management System
│   ├── irrigation-dashboard.html
│   ├── crop-intelligence.html
│   ├── crop-recommendations.html
│   ├── fertilizer-recommender.html
│   ├── crop-management-guide.html
│   ├── ai-assistant.html
│   ├── soil-input.html
│   ├── logs.html
│   └── style.css, script.js, crop.js, ai-assistant.js
└── Simulator/               # MQTT → Backend relay
    ├── publish.py           # Subscribe to AWS MQTT, POST to local API
    └── advancepublish.py
```

---

## Features

| Module | Description |
|--------|-------------|
| **Irrigation Dashboard** | Real-time sensor data, auto/manual irrigation, ML-based decisions, rain forecast |
| **Crop Recommendations** | Top crop suggestions based on soil profile (pH, N/P/K, region) |
| **Fertilizer Recommender** | NPK and fertilizer advice for selected crop and soil |
| **Crop Management Guide** | Guidance and best practices for chosen crops |
| **AI Farming Assistant** | Agriculture-only chatbot (Groq) for Q&A |
| **Soil Input / Analyzer** | Soil quality scoring and inputs for recommendations |
| **Notifications** | WhatsApp & SMS in English, Hindi, Marathi (Twilio) |
| **MQTT Relay** | Subscribes to sensor topic and forwards data to `POST /api/sensor-data` |

---

## Prerequisites

- **Python 3.8+**
- **pip**

Optional (for full functionality):

- **Groq API key** — for AI Farming Assistant  
- **Twilio** — for WhatsApp/SMS (config in `twilio_config.json`, `twiliomsg.py`, etc.)  
- **MQTT broker access** — for Simulator (e.g. AWS/ESP32 sensors)

---

## Installation & Run

### 1. Backend (required)

```bash
cd backend
pip install flask flask-cors paho-mqtt joblib numpy groq requests
python app.py
```

- Dashboard: **http://localhost:5000**  
- API health: **http://localhost:5000/api/health**

### 2. Environment (AI Assistant)

Set your Groq API key so the chatbot works:

```bash
# Windows (PowerShell)
$env:GROQ_API_KEY = "your-groq-api-key"

# Linux/macOS
export GROQ_API_KEY=your-groq-api-key
```



## Environment (Twilio Messaging )
# pip install twilio
# setx TWILIO_ACCOUNT_SID "your_account_sid"
# setx TWILIO_AUTH_TOKEN "your_auth_token"

Then run `python app.py` from `backend/`.

### 3. Simulator (optional)

To relay live sensor data from MQTT to the backend:

```bash
cd Simulator
pip install paho-mqtt requests
python publish.py
```

Ensure the backend is running and `BACKEND_URL` in the script points to `http://localhost:5000/api/sensor-data` (or your server).

---

## Configuration

| Item | Location | Purpose |
|------|----------|---------|
| Zones, rain, lookahead | `backend/config.json` | Irrigation zones (lat/lon), rain threshold (mm), forecast lookahead (hours) |
| Groq | `GROQ_API_KEY` env | AI Farming Assistant |
| Twilio / WhatsApp | `backend/twilio_config.json`, `whatsapp.py`, `twiliomsg.py` | SMS & WhatsApp notifications |


---

## API Highlights

- `GET /` — Serves Dashboard (static files from `Dashboard/`)
- `GET /api/health` — Health check
- `POST /api/sensor-data` — Ingest sensor payload (used by Simulator)
- `POST /api/chat` — AI Farming Assistant (chatbot)
- Crop/fertilizer/soil endpoints used by Dashboard (see `app.py` and related backend modules)

---

## Tech Stack

- **Backend:** Flask, Flask-CORS  
- **ML/Data:** joblib, NumPy (irrigation logic, crop/fertilizer models)  
- **AI:** Groq (agriculture chatbot)  
- **IoT:** paho-mqtt (Simulator relay)  
- **Notifications:** Twilio (SMS, WhatsApp)  
- **Frontend:** Vanilla HTML, CSS, JavaScript  

---

## License & Credits

© 2026 Smart Farm • Kolhapur, Maharashtra  

Use and modify as needed for your farm or research. Keep API keys and Twilio/MQTT credentials out of version control.
=======
# Krushi-Veda---An-AI-Driven-Intelligent-Irrigation-System-for-Sustainable-Smart-Farming-
Krushi-Veda is an AI-driven smart irrigation system using IoT and ESP32 to monitor soil moisture, temperature, humidity, and rainfall. It automates irrigation using a relay-controlled pump and solar power. The system includes AI modules for crop and fertilizer recommendations, a chatbot, and a real-time monitoring dashboard.
>>>>>>> db81cd0d0625ed9d358fa79c52df262f83eb4987
