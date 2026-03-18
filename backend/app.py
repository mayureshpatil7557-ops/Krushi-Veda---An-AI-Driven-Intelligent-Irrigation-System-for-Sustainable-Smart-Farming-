"""
Smart Irrigation Backend Server - ML-Powered with Multi-Language WhatsApp Notifications
Supports: English, Hindi, Marathi
"""
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from datetime import datetime, timedelta
import csv
import os
import json
import logging
from collections import deque
import joblib
import numpy as np
import threading
import time
from pathlib import Path
from sms import send_sms
from soil_analyzer import calculate_soil_quality
from crop_recommender import get_top_crop_recommendations
from fertilizer_recommender_backend import get_fertilizer_recommendations
from agri_chatbot import chatbot_bp
import paho.mqtt.publish as mqtt_publish

# Attempt to import the WhatsApp helper modules
try:
    from whatsapp import send_whatsapp
except Exception:
    def send_whatsapp(to, text):
        return {"error": "whatsapp module unavailable"}

try:
    from twiliomsg import read_optins
except Exception:
    def read_optins():
        return []

# Attempt to import voice call module


# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PARENT_DIR = os.path.dirname(BASE_DIR)
DASHBOARD_DIR = os.path.join(PARENT_DIR, 'Dashboard')
# App
app = Flask(__name__, static_folder=DASHBOARD_DIR)
CORS(app)

# Register AI Assistant (Chatbot) Blueprint
app.register_blueprint(chatbot_bp)

# ==================== MULTI-LANGUAGE TRANSLATIONS ====================
TRANSLATIONS = {
    'en': {
        'watering_started': 'Watering Started',
        'divider': '-----------------------------------',
        'start_time': 'Start Time',
        'end_time': 'End Time',
        'duration': 'Duration',
        'seconds': 'seconds',
        'sensor_data': 'Sensor Data',
        'soil_moisture': 'Soil Moisture',
        'temperature': 'Temperature',
        'humidity': 'Humidity',
        'weather': 'Weather',
        'rain_forecast': 'Rain Forecast',
        'reason': 'Reason',
        'very_dry': 'Very Dry',
        'dry': 'Dry',
        'moderate': 'Moderate',
        'moist': 'Moist',
        'wet': 'Wet',
        'sunny': 'Sunny',
        'cloudy': 'Cloudy',
        'rainy': 'Rainy',
        'unknown': 'Unknown',
        'manual_control': 'Manual control activated'
    },
    'hi': {
        'watering_started': 'पानी देना शुरू हुआ',
        'divider': '-----------------------------------',
        'start_time': 'शुरुआत का समय',
        'end_time': 'समाप्ति का समय',
        'duration': 'अवधि',
        'seconds': 'सेकंड',
        'sensor_data': 'सेंसर डेटा',
        'soil_moisture': 'मिट्टी की नमी',
        'temperature': 'तापमान',
        'humidity': 'आर्द्रता',
        'weather': 'मौसम',
        'rain_forecast': 'बारिश का पूर्वानुमान',
        'reason': 'कारण',
        'very_dry': 'बहुत सूखी',
        'dry': 'सूखी',
        'moderate': 'सामान्य',
        'moist': 'नम',
        'wet': 'गीली',
        'sunny': 'धूप',
        'cloudy': 'बादल',
        'rainy': 'बारिश',
        'unknown': 'अज्ञात',
        'manual_control': 'मैनुअल नियंत्रण सक्रिय'
    },
    'mr': {
        'watering_started': 'पाणी देणे सुरू झाले',
        'divider': '-----------------------------------',
        'start_time': 'सुरुवातीची वेळ',
        'end_time': 'समाप्तीची वेळ',
        'duration': 'कालावधी',
        'seconds': 'सेकंद',
        'sensor_data': 'सेन्सर डेटा',
        'soil_moisture': 'मातीची ओलावा',
        'temperature': 'तापमान',
        'humidity': 'आर्द्रता',
        'weather': 'हवामान',
        'rain_forecast': 'पावसाचा अंदाज',
        'reason': 'कारण',
        'very_dry': 'खूप कोरडी',
        'dry': 'कोरडी',
        'moderate': 'सामान्य',
        'moist': 'ओलसर',
        'wet': 'ओली',
        'sunny': 'उन्हाळी',
        'cloudy': 'ढगाळ',
        'rainy': 'पाऊस',
        'unknown': 'अज्ञात',
        'manual_control': 'मॅन्युअल नियंत्रण सक्रिय'
    }
}

# ==================== CONFIGURATION ====================
CONFIG = {
    'DATA_FILE': os.path.join(BASE_DIR, 'data.csv'),
    'INVALID_LOG': os.path.join(BASE_DIR, 'logs', 'invalid_rows.log'),
    'ACTIONS_LOG': os.path.join(BASE_DIR, 'logs', 'actions.log'),
    'MAX_HISTORY': 1000,
    'LANGUAGE_PREFS': os.path.join(BASE_DIR, 'language_prefs.json'),
    'NOTIFICATION_PREFS': os.path.join(BASE_DIR, 'notification_prefs.json'),

    # ML Configuration
    'USE_ML_MODELS': True,
    'MIN_DURATION': 10,
    'MAX_DURATION': 20,
    'ML_CONFIDENCE_THRESHOLD': 0.5,

    # Fallback Rule-Based Settings
    'SOIL_THRESHOLD': 30,
    'FALLBACK_DURATION': 100,
}

# Weather-related defaults
WEATHER_DEFAULTS = {
    "RAIN_POP_THRESHOLD": 60,
    "RAIN_VOLUME_THRESHOLD_MM": 1.0,
    "HUMIDITY_HIGH": 80,
    "TEMP_HIGH": 35,
    "WEATHER_JSON": os.path.join(BASE_DIR, "weather.json"),
    "CONFIG_JSON": os.path.join(BASE_DIR, "config.json")
}

os.makedirs(os.path.join(BASE_DIR, 'logs'), exist_ok=True)

# ==================== LOGGING ====================
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

invalid_logger = logging.getLogger('invalid_data')
if not invalid_logger.handlers:
    handler = logging.FileHandler(CONFIG['INVALID_LOG'])
    handler.setFormatter(logging.Formatter('%(asctime)s - %(message)s'))
    invalid_logger.addHandler(handler)

actions_logger = logging.getLogger('actions')
if not actions_logger.handlers:
    handler = logging.FileHandler(CONFIG['ACTIONS_LOG'])
    handler.setFormatter(logging.Formatter('%(asctime)s - %(message)s'))
    actions_logger.addHandler(handler)

# ==================== IN-MEMORY CACHE ====================
sensor_cache = deque(maxlen=CONFIG['MAX_HISTORY'])

# ==================== CSV SCHEMA ====================
CANONICAL_FIELDS = [
    'timestamp',
    'soil_moisture',
    'temperature',
    'humidity',
    'light_intensity',
    'watered',
    'pump_duration',
    'rain',
    'forecast_rain_mm',
    'weather_reason'
]

# ==================== ML MODELS ====================
MODEL_DIR = os.path.join(BASE_DIR, 'model')
CLASS_MODEL_PATH = os.path.join(MODEL_DIR, 'model_classification.joblib')
REG_MODEL_PATH = os.path.join(MODEL_DIR, 'model_regression.joblib')
SCALER_PATH = os.path.join(MODEL_DIR, 'scaler.joblib')

def safe_load_model(path, name):
    try:
        if not os.path.exists(path):
            app.logger.warning(f"{name} not found at {path}")
            return None
        obj = joblib.load(path)
        app.logger.info(f"✓ Loaded {name}")
        return obj
    except Exception as e:
        app.logger.error(f"✗ Failed to load {name}: {e}")
        return None

scaler = safe_load_model(SCALER_PATH, "Scaler")
model_classification = safe_load_model(CLASS_MODEL_PATH, "Classification Model")
model_regression = safe_load_model(REG_MODEL_PATH, "Regression Model")

ml_available = (model_classification is not None and
                model_regression is not None and
                scaler is not None)

if ml_available:
    app.logger.info("🤖 ML Models Ready - Smart irrigation enabled!")
else:
    app.logger.warning("⚠️  ML Models unavailable - Using rule-based fallback")

# ==================== LANGUAGE PREFERENCE MANAGEMENT ====================
def load_language_preferences():
    """Load user language preferences from JSON file"""
    try:
        if os.path.exists(CONFIG['LANGUAGE_PREFS']):
            with open(CONFIG['LANGUAGE_PREFS'], 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception as e:
        app.logger.warning(f"Error loading language prefs: {e}")
    return {}

def save_language_preferences(prefs):
    """Save user language preferences to JSON file"""
    try:
        with open(CONFIG['LANGUAGE_PREFS'], 'w', encoding='utf-8') as f:
            json.dump(prefs, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        app.logger.error(f"Error saving language prefs: {e}")
        return False

def get_user_language(phone_number):
    """Get user's preferred language, default to English"""
    prefs = load_language_preferences()
    return prefs.get(phone_number, 'en')

def set_user_language(phone_number, language):
    """Set user's preferred language"""
    if language not in TRANSLATIONS:
        return False
    prefs = load_language_preferences()
    prefs[phone_number] = language
    return save_language_preferences(prefs)

def translate(key, lang='en'):
    """Get translation for a key in specified language"""
    return TRANSLATIONS.get(lang, TRANSLATIONS['en']).get(key, key)

# ==================== NOTIFICATION PREFERENCE MANAGEMENT ====================
def load_notification_preferences():
    """Load user notification preferences (whatsapp, voice, both)"""
    try:
        if os.path.exists(CONFIG['NOTIFICATION_PREFS']):
            with open(CONFIG['NOTIFICATION_PREFS'], 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception as e:
        app.logger.warning(f"Error loading notification prefs: {e}")
    return {}

def save_notification_preferences(prefs):
    """Save user notification preferences"""
    try:
        with open(CONFIG['NOTIFICATION_PREFS'], 'w', encoding='utf-8') as f:
            json.dump(prefs, f, ensure_ascii=False, indent=2)
        return True
    except Exception as e:
        app.logger.error(f"Error saving notification prefs: {e}")
        return False

def get_user_notification_type(phone_number):
    """Get user's preferred notification type (whatsapp, voice, both)"""
    prefs = load_notification_preferences()
    return prefs.get(phone_number, 'whatsapp')  # Default to WhatsApp

def set_user_notification_type(phone_number, notification_type):
    """Set user's preferred notification type"""
    if notification_type not in ['whatsapp']:
        return False

    prefs = load_notification_preferences()
    prefs[phone_number] = notification_type
    return save_notification_preferences(prefs)

# ==================== INITIALIZATION ====================
def initialize_system():
    if not os.path.exists(CONFIG['DATA_FILE']):
        with open(CONFIG['DATA_FILE'], 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(CANONICAL_FIELDS)
        app.logger.info("Created data.csv with headers")
    else:
        cleanup_old_csv()
        load_existing_data()
    
    # Initialize language prefs file if doesn't exist
    if not os.path.exists(CONFIG['LANGUAGE_PREFS']):
        save_language_preferences({})
        app.logger.info("Created language_prefs.json")
    
    # Initialize notification prefs file if doesn't exist
    if not os.path.exists(CONFIG['NOTIFICATION_PREFS']):
        save_notification_preferences({})
        app.logger.info("Created notification_prefs.json")
    
    app.logger.info("System initialized")

def cleanup_old_csv():
    try:
        with open(CONFIG['DATA_FILE'], 'r', newline='') as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames or []
            if list(fieldnames) == CANONICAL_FIELDS:
                return
            rows = list(reader)

        cleaned_rows = []
        for r in rows:
            cleaned = {k: r.get(k, '') for k in CANONICAL_FIELDS}
            cleaned_rows.append(cleaned)

        tmp = CONFIG['DATA_FILE'] + '.tmp'
        with open(tmp, 'w', newline='') as fw:
            writer = csv.DictWriter(fw, fieldnames=CANONICAL_FIELDS)
            writer.writeheader()
            for cr in cleaned_rows:
                writer.writerow(cr)
        os.replace(tmp, CONFIG['DATA_FILE'])
        app.logger.info("Cleaned CSV to canonical schema")
    except Exception as e:
        app.logger.error(f"CSV cleanup error: {e}")

def load_existing_data():
    try:
        with open(CONFIG['DATA_FILE'], 'r', newline='') as f:
            reader = csv.DictReader(f)
            for row in reader:
                row.pop('ml_prediction', None)
                entry = {k: row.get(k, '') for k in CANONICAL_FIELDS}
                sensor_cache.append(entry)
        app.logger.info(f"Loaded {len(sensor_cache)} existing records")
    except Exception as e:
        app.logger.error(f"Load data error: {e}")
        
def is_twilio_enabled():
    try:
        with open("notify_switch.json", "r") as f:
            return json.load(f).get("enabled", False)
    except:
        return False
        

# ==================== VALIDATION ====================
def validate_sensor_data(data):
    try:
        required = ['soil_moisture', 'temperature', 'humidity']
        for r in required:
            if r not in data:
                return False, f"Missing required field: {r}"

        soil = float(data['soil_moisture'])
        temp = float(data['temperature'])
        hum = float(data['humidity'])
        light = float(data.get('light_intensity', 0))

        if not (0 <= soil <= 100):
            return False, f"Soil moisture out of range: {soil}%"
        if not (-10 <= temp <= 60):
            return False, f"Temperature out of range: {temp}°C"
        if not (0 <= hum <= 100):
            return False, f"Humidity out of range: {hum}%"
        if not (0 <= light <= 100000):
            return False, f"Light intensity out of range: {light} lux"

        return True, None
    except Exception as e:
        return False, f"Validation error: {e}"

# ==================== WEATHER HELPERS ====================
def read_local_config_values():
    cfg_path = WEATHER_DEFAULTS.get("CONFIG_JSON")
    try:
        if os.path.exists(cfg_path):
            with open(cfg_path, "r") as f:
                j = json.load(f)
            return {
                "RAIN_POP_THRESHOLD": int(j.get("RAIN_POP_THRESHOLD", WEATHER_DEFAULTS["RAIN_POP_THRESHOLD"])),
                "RAIN_VOLUME_THRESHOLD_MM": float(j.get("RAIN_VOLUME_THRESHOLD_MM", WEATHER_DEFAULTS["RAIN_VOLUME_THRESHOLD_MM"])),
                "HUMIDITY_HIGH": int(j.get("HUMIDITY_HIGH", WEATHER_DEFAULTS["HUMIDITY_HIGH"])),
                "TEMP_HIGH": float(j.get("TEMP_HIGH", WEATHER_DEFAULTS["TEMP_HIGH"])),
                "WEATHER_JSON": j.get("WEATHER_JSON", WEATHER_DEFAULTS["WEATHER_JSON"])
            }
    except Exception as e:
        app.logger.warning(f"Failed to read config.json for weather thresholds: {e}")
    return WEATHER_DEFAULTS.copy()

def load_weather_file():
    wd = read_local_config_values()
    weather_path = wd.get("WEATHER_JSON", WEATHER_DEFAULTS["WEATHER_JSON"])
    try:
        if os.path.exists(weather_path):
            with open(weather_path, "r") as f:
                j = json.load(f)
            return j or {}
    except Exception as e:
        app.logger.warning(f"Error reading weather.json: {e}")
    return {}

def apply_weather_rules(sensor_data, should_water, reason, pump_duration):
    try:
        wd = read_local_config_values()
        weather = load_weather_file()
        if not weather:
            return should_water, reason, pump_duration

        rain_prob = int(weather.get("rain_probability", 0) or 0)
        rain_mm = float(weather.get("rain_mm", 0.0) or 0.0)
        humidity = float(weather.get("humidity", 0.0) or 0.0)
        temp = float(weather.get("temp", 0.0) or 0.0)

        if rain_prob >= int(wd["RAIN_POP_THRESHOLD"]) or rain_mm >= float(wd["RAIN_VOLUME_THRESHOLD_MM"]):
            new_reason = f"SKIPPED: rain forecast pop={rain_prob}% mm={rain_mm}"
            actions_logger.info(f"SKIP_BY_WEATHER | {new_reason} | Sensor soil={sensor_data.get('soil_moisture')}")
            return False, new_reason, 0

        if humidity >= int(wd["HUMIDITY_HIGH"]):
            reduced = max(CONFIG['MIN_DURATION'], int(pump_duration * 0.5)) if pump_duration > 0 else 0
            new_reason = f"ADJUSTED: high humidity {humidity}% -> duration {reduced}s"
            actions_logger.info(f"ADJUST_BY_WEATHER | {new_reason} | Sensor soil={sensor_data.get('soil_moisture')}")
            return (reduced > 0), new_reason, reduced

        if temp >= float(wd["TEMP_HIGH"]):
            increased = min(CONFIG['MAX_DURATION'], int(pump_duration * 1.2) if pump_duration > 0 else CONFIG['FALLBACK_DURATION'])
            new_reason = f"ADJUSTED: high temp {temp}C -> duration {increased}s"
            actions_logger.info(f"ADJUST_BY_WEATHER | {new_reason} | Sensor soil={sensor_data.get('soil_moisture')}")
            return True, new_reason, increased

    except Exception as e:
        app.logger.warning(f"Error applying weather rules: {e}")

    return should_water, reason, pump_duration

# ==================== ML PREDICTION ====================
def get_ml_predictions(sensor_data):
    if not CONFIG['USE_ML_MODELS'] or not ml_available:
        return None, None, None

    try:
        features = np.array([[
            float(sensor_data['soil_moisture']),
            float(sensor_data['temperature']),
            float(sensor_data['humidity']),
            float(sensor_data.get('light_intensity', 0)),
            float(sensor_data.get('rain', 0))
        ]])

        features_scaled = scaler.transform(features)
        class_pred = model_classification.predict(features_scaled)[0]

        try:
            proba = model_classification.predict_proba(features_scaled)[0]
            confidence = float(max(proba))
        except Exception:
            confidence = 0.8

        reg_pred = model_regression.predict(features_scaled)[0]
        reg_pred = float(reg_pred)
        reg_pred = max(CONFIG['MIN_DURATION'],
                      min(CONFIG['MAX_DURATION'], reg_pred))

        app.logger.info(f"ML Predictions → Class: {class_pred}, Duration: {reg_pred:.1f}s, Confidence: {confidence:.2%}")
        return int(class_pred), round(reg_pred), confidence

    except Exception as e:
        app.logger.error(f"ML prediction error: {e}")
        return None, None, None



CROP_MANAGEMENT_DATABASE = {
    "sugarcane": {
        "name": "Sugarcane",
        "icon": "🌾",
        "season": "Annual (Feb-Mar planting)",
        "duration": "12-18 months",
        "soil_type": "Black soil, Clay loam",
        "yield": "40-50 tons",
        "water": {
            "total": "2000-2500 mm",
            "critical_stages": "Tillering, Grand growth",
            "frequency": "7-10 days interval",
            "tip": "Drip irrigation saves 40% water. Use Smart Irrigation module for automatic control."
        },
        "fertilizer_schedule": [
            {
                "stage": "At Planting (Day 0)",
                "fertilizers": "FYM + SSP + MOP",
                "quantity": "10 tons FYM + 50kg SSP + 25kg MOP per acre",
                "method": "Mix with soil in furrows"
            },
            {
                "stage": "30 Days After Planting",
                "fertilizers": "Urea + NPK 12:32:16",
                "quantity": "25kg Urea + 30kg NPK per acre",
                "method": "Side dressing with irrigation"
            },
            {
                "stage": "60 Days (Tillering)",
                "fertilizers": "Urea + MOP",
                "quantity": "30kg Urea + 20kg MOP per acre",
                "method": "Apply after earthing up"
            },
            {
                "stage": "90 Days (Grand Growth)",
                "fertilizers": "Urea",
                "quantity": "25kg Urea per acre",
                "method": "Top dressing with irrigation"
            }
        ],
        "growth_stages": [
            {
                "stage": "Germination",
                "duration": "0-30 days",
                "description": "Shoots emerge from setts, roots develop",
                "care": "Keep soil moist, weed control critical"
            },
            {
                "stage": "Tillering",
                "duration": "30-120 days",
                "description": "Multiple shoots form, canopy develops",
                "care": "Adequate water + nitrogen, earthing up at 60 days"
            },
            {
                "stage": "Grand Growth",
                "duration": "120-270 days",
                "description": "Maximum height growth, stem thickness increases",
                "care": "High water + fertilizer, protect from pests"
            },
            {
                "stage": "Maturation",
                "duration": "270-365 days",
                "description": "Sugar accumulation in stem",
                "care": "Reduce water 2 months before harvest"
            }
        ],
        "problems": [
            {
                "name": "Red Rot",
                "symptoms": "Red discoloration inside stem, sour smell",
                "solution": "Use disease-free setts, spray Carbendazim 0.1%"
            },
            {
                "name": "Early Shoot Borer",
                "symptoms": "Dead hearts in young shoots, holes with frass",
                "solution": "Spray Chlorpyriphos 2.5ml/L at 30-45 days"
            },
            {
                "name": "Waterlogging",
                "symptoms": "Yellowing leaves, stunted growth",
                "solution": "Improve drainage, avoid over-irrigation"
            }
        ]
    },
    
    "rice": {
        "name": "Rice (Paddy)",
        "icon": "🌾",
        "season": "Kharif (June-July)",
        "duration": "120-150 days",
        "soil_type": "Clay, Clay loam",
        "yield": "25-30 quintals",
        "water": {
            "total": "1200-1500 mm",
            "critical_stages": "Tillering, Flowering, Grain filling",
            "frequency": "Standing water 5-10 cm",
            "tip": "SRI method saves 30% water with higher yield. Drain 2 weeks before harvest."
        },
        "fertilizer_schedule": [
            {
                "stage": "Before Transplanting",
                "fertilizers": "FYM + SSP",
                "quantity": "8 tons FYM + 40kg SSP per acre",
                "method": "Broadcast and puddle into soil"
            },
            {
                "stage": "At Transplanting",
                "fertilizers": "DAP + MOP",
                "quantity": "25kg DAP + 20kg MOP per acre",
                "method": "Apply after puddling"
            },
            {
                "stage": "20-25 Days (Active Tillering)",
                "fertilizers": "Urea",
                "quantity": "25kg Urea per acre",
                "method": "Top dressing in standing water"
            },
            {
                "stage": "40-45 Days (Panicle Initiation)",
                "fertilizers": "Urea + MOP",
                "quantity": "20kg Urea + 15kg MOP per acre",
                "method": "Top dressing before drainage"
            }
        ],
        "growth_stages": [
            {
                "stage": "Seedling (Nursery)",
                "duration": "0-25 days",
                "description": "Seeds germinate, seedlings develop 4-5 leaves",
                "care": "Keep nursery moist, no standing water initially"
            },
            {
                "stage": "Tillering",
                "duration": "25-55 days",
                "description": "Plants produce multiple tillers, root system expands",
                "care": "Maintain 5cm standing water, apply nitrogen"
            },
            {
                "stage": "Stem Elongation & Panicle Initiation",
                "duration": "55-75 days",
                "description": "Stem grows tall, panicle (flower) forms inside",
                "care": "Critical water need, ensure 10cm water depth"
            },
            {
                "stage": "Flowering & Grain Filling",
                "duration": "75-105 days",
                "description": "Flowers bloom, grains develop and fill",
                "care": "No water stress, protect from birds"
            },
            {
                "stage": "Maturation",
                "duration": "105-130 days",
                "description": "Grains harden, turn golden yellow",
                "care": "Drain field 2 weeks before harvest"
            }
        ],
        "problems": [
            {
                "name": "Blast Disease",
                "symptoms": "Diamond-shaped brown spots on leaves",
                "solution": "Spray Tricyclazole 75% WP @ 0.6g/L"
            },
            {
                "name": "Stem Borer",
                "symptoms": "Dead hearts in vegetative stage, white ears later",
                "solution": "Release Trichogramma cards, spray Cartap 50% SP"
            },
            {
                "name": "Iron Deficiency (Khaira)",
                "symptoms": "Yellowing of young leaves",
                "solution": "Apply Zinc Sulphate 25kg/ha or spray FeSO4 0.5%"
            }
        ]
    },
    
    "cotton": {
        "name": "Cotton",
        "icon": "☁️",
        "season": "Kharif (June-July)",
        "duration": "150-180 days",
        "soil_type": "Black soil (Regur)",
        "yield": "15-20 quintals",
        "water": {
            "total": "600-800 mm",
            "critical_stages": "Flowering, Boll formation",
            "frequency": "10-15 days interval",
            "tip": "Cotton is drought-tolerant but needs water during flowering. Drip irrigation recommended."
        },
        "fertilizer_schedule": [
            {
                "stage": "Before Sowing",
                "fertilizers": "FYM + SSP",
                "quantity": "5 tons FYM + 40kg SSP per acre",
                "method": "Broadcast and incorporate"
            },
            {
                "stage": "At Sowing",
                "fertilizers": "DAP + MOP",
                "quantity": "25kg DAP + 25kg MOP per acre",
                "method": "Apply in seed furrows"
            },
            {
                "stage": "30-35 Days (Vegetative)",
                "fertilizers": "Urea",
                "quantity": "25kg Urea per acre",
                "method": "Side dressing with irrigation"
            },
            {
                "stage": "60 Days (Flowering)",
                "fertilizers": "Urea + NPK 19:19:19",
                "quantity": "20kg Urea + 15kg NPK per acre",
                "method": "Apply before peak flowering"
            }
        ],
        "growth_stages": [
            {
                "stage": "Germination & Seedling",
                "duration": "0-30 days",
                "description": "Seeds germinate, cotyledon leaves emerge, true leaves develop",
                "care": "Protect from sucking pests, thin to 1 plant per hill"
            },
            {
                "stage": "Vegetative Growth",
                "duration": "30-60 days",
                "description": "Rapid plant growth, branching, canopy formation",
                "care": "Adequate nitrogen, weed control, earthing up"
            },
            {
                "stage": "Flowering & Boll Formation",
                "duration": "60-120 days",
                "description": "Flowers bloom, bolls (fruit) form after pollination",
                "care": "Critical water need, protect from bollworms"
            },
            {
                "stage": "Boll Development",
                "duration": "120-150 days",
                "description": "Bolls grow and mature, cotton fiber develops",
                "care": "Monitor for pink bollworm, reduce irrigation"
            },
            {
                "stage": "Boll Opening & Harvest",
                "duration": "150-180 days",
                "description": "Bolls burst open, cotton fiber ready for picking",
                "care": "Stop irrigation 3 weeks before harvest, multiple pickings"
            }
        ],
        "problems": [
            {
                "name": "Pink Bollworm",
                "symptoms": "Holes in bolls, pink larvae inside",
                "solution": "Use Bt cotton, pheromone traps, spray Thiodicarb"
            },
            {
                "name": "Whitefly",
                "symptoms": "Sticky honeydew on leaves, yellowing",
                "solution": "Spray Imidacloprid 17.8% SL @ 0.5ml/L"
            },
            {
                "name": "Wilt Disease",
                "symptoms": "Sudden wilting of plants, vascular browning",
                "solution": "Crop rotation, use resistant varieties"
            }
        ]
    },
    
    "onion": {
        "name": "Onion",
        "icon": "🧅",
        "season": "Rabi (Oct-Nov) & Kharif (Jun-Jul)",
        "duration": "120-150 days",
        "soil_type": "Loam, Sandy loam",
        "yield": "150-200 quintals",
        "water": {
            "total": "600-750 mm",
            "critical_stages": "Bulb formation, Bulb enlargement",
            "frequency": "5-7 days interval (light irrigation)",
            "tip": "Onion needs frequent light irrigation. Stop watering 2 weeks before harvest for better storage."
        },
        "fertilizer_schedule": [
            {
                "stage": "Before Transplanting",
                "fertilizers": "FYM + SSP + MOP",
                "quantity": "10 tons FYM + 30kg SSP + 40kg MOP per acre",
                "method": "Broadcast and mix well"
            },
            {
                "stage": "At Transplanting",
                "fertilizers": "DAP",
                "quantity": "25kg DAP per acre",
                "method": "Apply in furrows before planting"
            },
            {
                "stage": "30 Days After Transplanting",
                "fertilizers": "Urea + MOP",
                "quantity": "30kg Urea + 30kg MOP per acre",
                "method": "Side dressing with irrigation"
            },
            {
                "stage": "45-50 Days (Bulb Initiation)",
                "fertilizers": "Urea",
                "quantity": "20kg Urea per acre",
                "method": "Top dressing, critical for bulb size"
            }
        ],
        "growth_stages": [
            {
                "stage": "Seedling (Nursery)",
                "duration": "0-40 days",
                "description": "Seeds germinate in nursery, seedlings ready when pencil-thick",
                "care": "Keep nursery bed moist, protect from rain"
            },
            {
                "stage": "Establishment After Transplanting",
                "duration": "40-60 days",
                "description": "Seedlings establish, new roots and leaves grow",
                "care": "Light frequent irrigation, protect from thrips"
            },
            {
                "stage": "Vegetative Growth",
                "duration": "60-90 days",
                "description": "Rapid leaf growth, food storage begins",
                "care": "Adequate nitrogen and water, weed control"
            },
            {
                "stage": "Bulb Formation & Enlargement",
                "duration": "90-130 days",
                "description": "Leaves stop growing, bulb swells rapidly",
                "care": "High potassium, consistent moisture, no nitrogen"
            },
            {
                "stage": "Maturation",
                "duration": "130-150 days",
                "description": "Tops fall over, bulb skin dries",
                "care": "Stop irrigation 2 weeks before harvest"
            }
        ],
        "problems": [
            {
                "name": "Purple Blotch",
                "symptoms": "Purple spots with yellow halo on leaves",
                "solution": "Spray Mancozeb 2g/L + proper spacing"
            },
            {
                "name": "Thrips",
                "symptoms": "Silver streaks on leaves, leaf curling",
                "solution": "Spray Fipronil 5% SC @ 2ml/L"
            },
            {
                "name": "Basal Rot",
                "symptoms": "Rotting from base, foul smell",
                "solution": "Good drainage, avoid over-irrigation"
            }
        ]
    },
    
    "tomato": {
        "name": "Tomato",
        "icon": "🍅",
        "season": "All seasons (best Rabi & Summer)",
        "duration": "90-120 days",
        "soil_type": "Loam, Sandy loam",
        "yield": "200-300 quintals",
        "water": {
            "total": "600-800 mm",
            "critical_stages": "Flowering, Fruit development",
            "frequency": "5-7 days interval",
            "tip": "Drip irrigation best for tomato. Avoid wetting foliage to prevent diseases."
        },
        "fertilizer_schedule": [
            {
                "stage": "Before Transplanting",
                "fertilizers": "FYM + SSP",
                "quantity": "15 tons FYM + 50kg SSP per acre",
                "method": "Mix with soil in pits/beds"
            },
            {
                "stage": "At Transplanting",
                "fertilizers": "DAP + MOP",
                "quantity": "30kg DAP + 30kg MOP per acre",
                "method": "Apply in planting holes"
            },
            {
                "stage": "20-25 Days After Transplanting",
                "fertilizers": "Urea + NPK 19:19:19",
                "quantity": "20kg Urea + 20kg NPK per acre",
                "method": "Side dressing with drip/irrigation"
            },
            {
                "stage": "40-45 Days (Flowering)",
                "fertilizers": "Urea + MOP",
                "quantity": "25kg Urea + 25kg MOP per acre",
                "method": "Apply before peak flowering"
            },
            {
                "stage": "60 Days (Fruiting)",
                "fertilizers": "Urea + Calcium Nitrate",
                "quantity": "20kg Urea + 10kg Ca(NO3)2 per acre",
                "method": "Foliar spray for fruit quality"
            }
        ],
        "growth_stages": [
            {
                "stage": "Seedling (Nursery)",
                "duration": "0-25 days",
                "description": "Seeds germinate, 4-5 true leaves develop",
                "care": "Protect from damping off, harden before transplanting"
            },
            {
                "stage": "Vegetative Growth",
                "duration": "25-45 days",
                "description": "Rapid stem and leaf growth after transplanting",
                "care": "Staking at 20 days, remove side shoots"
            },
            {
                "stage": "Flowering",
                "duration": "45-60 days",
                "description": "Yellow flowers appear in clusters",
                "care": "Adequate water and potassium, protect from thrips"
            },
            {
                "stage": "Fruit Development",
                "duration": "60-90 days",
                "description": "Fruits form, grow, and change color",
                "care": "Consistent moisture, calcium sprays prevent blossom-end rot"
            },
            {
                "stage": "Harvesting",
                "duration": "90-120 days",
                "description": "Multiple pickings as fruits ripen",
                "care": "Pick at right maturity, handle carefully"
            }
        ],
        "problems": [
            {
                "name": "Early Blight",
                "symptoms": "Brown spots with target-like rings on lower leaves",
                "solution": "Spray Mancozeb 2.5g/L, remove infected leaves"
            },
            {
                "name": "Leaf Curl Virus",
                "symptoms": "Upward leaf curling, stunted growth",
                "solution": "Control whitefly vector, remove infected plants"
            },
            {
                "name": "Blossom End Rot",
                "symptoms": "Dark sunken spot at fruit bottom",
                "solution": "Maintain consistent moisture, spray calcium chloride 0.5%"
            }
        ]
    },
    
    "chilli": {
        "name": "Chilli",
        "icon": "🌶️",
        "season": "Kharif (Jun-Jul), best Rabi",
        "duration": "150-180 days",
        "soil_type": "Loam, Sandy loam",
        "yield": "30-40 quintals (green), 8-10 quintals (dry)",
        "water": {
            "total": "600-700 mm",
            "critical_stages": "Flowering, Fruit setting",
            "frequency": "7-10 days interval",
            "tip": "Chilli is sensitive to waterlogging. Drip irrigation recommended. Avoid water stress during flowering."
        },
        "fertilizer_schedule": [
            {
                "stage": "Before Transplanting",
                "fertilizers": "FYM + SSP + MOP",
                "quantity": "10 tons FYM + 40kg SSP + 30kg MOP per acre",
                "method": "Broadcast and incorporate"
            },
            {
                "stage": "At Transplanting",
                "fertilizers": "DAP",
                "quantity": "30kg DAP per acre",
                "method": "Apply in furrows"
            },
            {
                "stage": "30 Days After Transplanting",
                "fertilizers": "Urea",
                "quantity": "25kg Urea per acre",
                "method": "Side dressing"
            },
            {
                "stage": "60 Days (Flowering)",
                "fertilizers": "Urea + MOP + Micronutrients",
                "quantity": "30kg Urea + 25kg MOP + Borax 2kg per acre",
                "method": "Apply with irrigation"
            },
            {
                "stage": "90 Days (Fruiting)",
                "fertilizers": "Urea + NPK 13:0:45",
                "quantity": "20kg Urea + 15kg NPK per acre",
                "method": "For prolonged fruiting"
            }
        ],
        "growth_stages": [
            {
                "stage": "Seedling (Nursery)",
                "duration": "0-35 days",
                "description": "Seeds germinate, seedlings develop 4-5 leaves",
                "care": "Protect from damping off, harden before transplanting"
            },
            {
                "stage": "Vegetative Growth",
                "duration": "35-60 days",
                "description": "Plant establishes, branches form",
                "care": "Adequate nitrogen, protect from aphids and thrips"
            },
            {
                "stage": "Flowering",
                "duration": "60-90 days",
                "description": "White flowers appear at nodes",
                "care": "No water stress, apply boron for flower retention"
            },
            {
                "stage": "Fruit Setting & Development",
                "duration": "90-150 days",
                "description": "Fruits set, develop, and mature over long period",
                "care": "Multiple pickings, consistent moisture"
            },
            {
                "stage": "Maturation & Drying (for dry chilli)",
                "duration": "150-180 days",
                "description": "Fruits turn red and can be dried",
                "care": "Stop irrigation for dry chilli production"
            }
        ],
        "problems": [
            {
                "name": "Anthracnose (Fruit Rot)",
                "symptoms": "Circular sunken spots on fruits",
                "solution": "Spray Carbendazim 1g/L + Mancozeb 2g/L"
            },
            {
                "name": "Thrips & Mites",
                "symptoms": "Leaf curling, silvering, flower drop",
                "solution": "Spray Fipronil 2ml/L alternating with Abamectin"
            },
            {
                "name": "Murda Disease (Wilt)",
                "symptoms": "Sudden wilting and death of plants",
                "solution": "Soil drench with Copper oxychloride + crop rotation"
            }
        ]
    },
    
    "soybean": {
        "name": "Soybean",
        "icon": "🫘",
        "season": "Kharif (Jun-Jul)",
        "duration": "95-110 days",
        "soil_type": "Black soil, Loam",
        "yield": "12-18 quintals",
        "water": {
            "total": "450-600 mm",
            "critical_stages": "Flowering, Pod filling",
            "frequency": "Rainfed or 10-12 days",
            "tip": "Soybean is mostly rainfed. If irrigating, one irrigation at flowering and one at pod filling stage is critical."
        },
        "fertilizer_schedule": [
            {
                "stage": "Before Sowing",
                "fertilizers": "SSP + MOP",
                "quantity": "40kg SSP + 20kg MOP per acre",
                "method": "Broadcast and incorporate"
            },
            {
                "stage": "At Sowing",
                "fertilizers": "DAP (Starter dose only)",
                "quantity": "15kg DAP per acre",
                "method": "Apply in seed line"
            },
            {
                "stage": "Seed Treatment",
                "fertilizers": "Rhizobium culture",
                "quantity": "200g culture per 10kg seed",
                "method": "Mix seeds with culture before sowing"
            },
            {
                "stage": "30-35 Days (If needed)",
                "fertilizers": "Urea (only if yellowing)",
                "quantity": "10-15kg Urea per acre",
                "method": "Top dressing with rain/irrigation"
            }
        ],
        "growth_stages": [
            {
                "stage": "Germination & Emergence",
                "duration": "0-10 days",
                "description": "Seeds germinate, cotyledons emerge",
                "care": "Ensure good seed-soil contact, protect from insects"
            },
            {
                "stage": "Vegetative Growth",
                "duration": "10-40 days",
                "description": "Rapid leaf and stem growth, nodules form on roots",
                "care": "One hoeing at 20-25 days, check for leaf eaters"
            },
            {
                "stage": "Flowering",
                "duration": "40-60 days",
                "description": "Small purple/white flowers appear",
                "care": "Critical water need, protect from flower feeders"
            },
            {
                "stage": "Pod Formation & Filling",
                "duration": "60-90 days",
                "description": "Pods form and seeds develop inside",
                "care": "Ensure adequate moisture, protect from pod borers"
            },
            {
                "stage": "Maturation",
                "duration": "90-110 days",
                "description": "Pods dry, leaves fall, ready for harvest",
                "care": "Harvest when pods are dry, seeds rattle inside"
            }
        ],
        "problems": [
            {
                "name": "Yellow Mosaic Virus",
                "symptoms": "Yellow mottling on leaves, stunted growth",
                "solution": "Control whitefly, remove infected plants, use resistant varieties"
            },
            {
                "name": "Girdle Beetle",
                "symptoms": "Plants cut and dried from girdle point",
                "solution": "Collect and destroy affected plants, spray Chlorpyriphos"
            },
            {
                "name": "Pod Borer",
                "symptoms": "Holes in pods, larvae inside",
                "solution": "Spray NSKE 5% or Quinalphos 2ml/L"
            }
        ]
    },
    
    "groundnut": {
        "name": "Groundnut",
        "icon": "🥜",
        "season": "Kharif (Jun) & Summer (Feb)",
        "duration": "105-130 days",
        "soil_type": "Sandy loam, Red soil",
        "yield": "15-25 quintals",
        "water": {
            "total": "500-600 mm",
            "critical_stages": "Flowering, Pegging, Pod filling",
            "frequency": "10-12 days interval",
            "tip": "Groundnut needs well-drained soil. Light irrigation at pegging and pod filling stages increases yield by 30%."
        },
        "fertilizer_schedule": [
            {
                "stage": "Before Sowing",
                "fertilizers": "FYM + SSP + MOP + Gypsum",
                "quantity": "4 tons FYM + 30kg SSP + 30kg MOP + 200kg Gypsum per acre",
                "method": "Broadcast and mix. Gypsum is critical for pod quality."
            },
            {
                "stage": "At Sowing",
                "fertilizers": "DAP",
                "quantity": "15kg DAP per acre",
                "method": "Apply in seed furrows"
            },
            {
                "stage": "Seed Treatment",
                "fertilizers": "Rhizobium + PSB culture",
                "quantity": "200g Rhizobium + 200g PSB per 10kg seed",
                "method": "Treat seeds before sowing"
            },
            {
                "stage": "45-50 Days (Pegging stage)",
                "fertilizers": "Gypsum (additional)",
                "quantity": "100kg Gypsum per acre",
                "method": "Broadcast around plants - improves pod filling"
            }
        ],
        "growth_stages": [
            {
                "stage": "Germination & Seedling",
                "duration": "0-15 days",
                "description": "Seeds germinate, first leaves emerge",
                "care": "Protect from termites and wireworms"
            },
            {
                "stage": "Vegetative Growth",
                "duration": "15-35 days",
                "description": "Plants branch, root nodules form",
                "care": "One weeding at 20 days, check for leaf miners"
            },
            {
                "stage": "Flowering",
                "duration": "35-50 days",
                "description": "Yellow flowers appear near soil level",
                "care": "No water stress, flowers are self-pollinated"
            },
            {
                "stage": "Pegging & Pod Formation",
                "duration": "50-80 days",
                "description": "Pegs grow down into soil, pods form underground",
                "care": "Gypsum application critical, light irrigation"
            },
            {
                "stage": "Pod Filling & Maturation",
                "duration": "80-130 days",
                "description": "Pods fill with kernels, shells harden",
                "care": "Stop irrigation 2 weeks before harvest"
            }
        ],
        "problems": [
            {
                "name": "Tikka (Leaf Spot)",
                "symptoms": "Brown spots with yellow halo on leaves",
                "solution": "Spray Mancozeb 2g/L or Tebuconazole 1ml/L"
            },
            {
                "name": "Collar Rot",
                "symptoms": "Rotting at soil line, plant death",
                "solution": "Seed treatment with Trichoderma, avoid waterlogging"
            },
            {
                "name": "Aphids",
                "symptoms": "Sticky leaves, curling, stunted growth",
                "solution": "Spray Imidacloprid 0.3ml/L or NSKE 5%"
            }
        ]
    }
}

# ==================== DECISION LOGIC ====================
def make_ml_decision(sensor_data, ml_class, ml_duration, ml_confidence):
    soil = float(sensor_data['soil_moisture'])

    if ml_confidence < CONFIG['ML_CONFIDENCE_THRESHOLD']:
        app.logger.warning(f"Low ML confidence ({ml_confidence:.2%}), using fallback")
        return make_fallback_decision(sensor_data)

    if ml_class == 1:
        reason = f"ML: water {ml_duration}s (soil {soil}%, confidence {ml_confidence:.0%})"
        return True, reason, ml_duration
    else:
        reason = f"ML: no water (soil {soil}%, confidence {ml_confidence:.0%})"
        return False, reason, 0

def make_fallback_decision(sensor_data):
    try:
        soil = float(sensor_data['soil_moisture'])
        rain = int(sensor_data.get('rain', 0))

        if rain == 1:
            return False, f"Rule: raining (soil {soil}%)", 0

        if soil < CONFIG['SOIL_THRESHOLD']:
            reason = f"Rule: soil {soil}% < {CONFIG['SOIL_THRESHOLD']}%"
            return True, reason, CONFIG['FALLBACK_DURATION']
        else:
            reason = f"Rule: soil {soil}% >= {CONFIG['SOIL_THRESHOLD']}%"
            return False, reason, 0

    except Exception as e:
        app.logger.error(f"Fallback decision error: {e}")
        return False, f"Error: {e}", 0

def make_irrigation_decision(sensor_data):
    ml_class, ml_duration, ml_confidence = get_ml_predictions(sensor_data)

    if ml_class is not None and ml_duration is not None:
        return make_ml_decision(sensor_data, ml_class, ml_duration, ml_confidence)
    else:
        app.logger.info("Using rule-based fallback")
        return make_fallback_decision(sensor_data)

# ==================== DATA STORAGE ====================
def save_sensor_data(sensor_data, watered, pump_duration, forecast_rain_mm=None, weather_reason=""):
    try:
        ts = sensor_data.get('timestamp', datetime.now().strftime('%Y-%m-%d %H:%M:%S'))

        if not os.path.exists(CONFIG['DATA_FILE']):
            with open(CONFIG['DATA_FILE'], 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(CANONICAL_FIELDS)

        with open(CONFIG['DATA_FILE'], 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                ts,
                sensor_data.get('soil_moisture', ''),
                sensor_data.get('temperature', ''),
                sensor_data.get('humidity', ''),
                sensor_data.get('light_intensity', 0),
                1 if watered else 0,
                pump_duration if watered else 0,
                sensor_data.get('rain', 0),
                (forecast_rain_mm if forecast_rain_mm is not None else ""),
                weather_reason
            ])

        cache_entry = {
            'timestamp': ts,
            'soil_moisture': sensor_data.get('soil_moisture', ''),
            'temperature': sensor_data.get('temperature', ''),
            'humidity': sensor_data.get('humidity', ''),
            'light_intensity': sensor_data.get('light_intensity', 0),
            'watered': 1 if watered else 0,
            'pump_duration': pump_duration if watered else 0,
            'rain': sensor_data.get('rain', 0),
            'forecast_rain_mm': (forecast_rain_mm if forecast_rain_mm is not None else ""),
            'weather_reason': weather_reason
        }
        sensor_cache.append(cache_entry)
        return True
    except Exception as e:
        app.logger.error(f"Save error: {e}")
        return False

# ==================== HELPER FUNCTIONS ====================
def get_soil_status(soil_moisture, lang='en'):
    """Return soil moisture status description in specified language"""
    soil = float(soil_moisture)
    if soil < 20:
        status = 'very_dry'
    elif soil < 40:
        status = 'dry'
    elif soil < 60:
        status = 'moderate'
    elif soil < 80:
        status = 'moist'
    else:
        status = 'wet'
    return translate(status, lang)

def get_weather_description(weather_data, lang='en'):
    """Get simple weather description from weather data in specified language"""
    if not weather_data:
        return translate('unknown', lang)
    
    rain_mm = float(weather_data.get("rain_mm", 0) or 0)
    rain_prob = int(weather_data.get("rain_probability", 0) or 0)
    
    if rain_mm > 5 or rain_prob > 70:
        return translate('rainy', lang)
    elif rain_prob > 40:
        return translate('cloudy', lang)
    else:
        return translate('sunny', lang)
    
# ==================== NUMBER LOCALIZATION (ADDED) ====================
def localize_number(text, lang):
    """
    Convert English digits to Hindi / Marathi digits if required
    """
    if lang == 'en':
        return str(text)

    digit_map = {
        '0': '०', '1': '१', '2': '२', '3': '३', '4': '४',
        '5': '५', '6': '६', '7': '७', '8': '८', '9': '९',
        '.': '.', '%': '%', ':': ':'
    }

    return ''.join(digit_map.get(ch, ch) for ch in str(text))
    

# ==================== WhatsApp NOTIFICATION ====================

    
    # Simplified message for voice (shorter and clearer)
    
    if lang == 'en':
        message = f"Smart Irrigation Alert. Watering has started for {duration_seconds} seconds. "
        message += f"Soil moisture is {sensor_data.get('soil_moisture')} percent, {soil_status}. "
        message += f"Temperature is {sensor_data.get('temperature')} degrees celsius. "
        message += f"Current weather is {weather_desc}."
    elif lang == 'hi':
        message = f"स्मार्ट सिंचाई चेतावनी। {duration_seconds} सेकंड के लिए पानी देना शुरू हो गया है। "
        message += f"मिट्टी की नमी {sensor_data.get('soil_moisture')} प्रतिशत है, {soil_status}। "
        message += f"तापमान {sensor_data.get('temperature')} डिग्री सेल्सियस है। "
        message += f"मौसम {weather_desc} है।"
    elif lang == 'mr':
        message = f"स्मार्ट सिंचन सूचना। {duration_seconds} सेकंदांसाठी पाणी देणे सुरू झाले आहे। "
        message += f"मातीची ओलावा {sensor_data.get('soil_moisture')} टक्के आहे, {soil_status}। "
        message += f"तापमान {sensor_data.get('temperature')} डिग्री सेल्सियस आहे। "
        message += f"हवामान {weather_desc} आहे।"
    else:
        message = f"Smart Irrigation Alert. Watering started for {duration_seconds} seconds."
    
    return message

def read_sms_optins():
    numbers = []
    path = os.path.join(BASE_DIR, "sms.csv")

    if not os.path.exists(path):
        return numbers

    with open(path, encoding="utf-8") as f:
        next(f)  # skip header
        for line in f:
            phone = line.strip().split(",")[0]
            numbers.append(phone)

    return numbers

def notify_watering_event(sensor_data, duration_seconds: int, reason: str, phone_number: str):
    """
    Send WhatsApp to WhatsApp number
    Send SMS to SMS-only numbers (can be different)
    """
    try:
                # 🔕 Master switch: stop all Twilio messages
        if not is_twilio_enabled():
            app.logger.info("🔕 Twilio messaging disabled")
            return

        # ---------- WHATSAPP PART (USES phone_number) ----------
        lang = get_user_language(phone_number)
        notification_type = get_user_notification_type(phone_number)

        now = datetime.now()
        start_time = localize_number(now.strftime('%I:%M:%S %p'), lang)
        end_time = localize_number(
            (now + timedelta(seconds=duration_seconds)).strftime('%I:%M:%S %p'),
            lang
        )

        duration = localize_number(duration_seconds, lang)
        soil = localize_number(sensor_data.get('soil_moisture'), lang)
        temp = localize_number(sensor_data.get('temperature'), lang)
        hum = localize_number(sensor_data.get('humidity'), lang)

        weather = load_weather_file()
        weather_desc = get_weather_description(weather, lang)
        rain_forecast = localize_number(
            weather.get("rain_mm", 0), lang
        ) if weather else localize_number(0, lang)

        # -------- SEND WHATSAPP (ONLY TO WHATSAPP NUMBER) --------
        if notification_type in ['whatsapp', 'both']:
            message = f"""{translate('watering_started', lang)}
{translate('divider', lang)}
{translate('start_time', lang)}: {start_time}
{translate('end_time', lang)}: {end_time}
{translate('duration', lang)}: {duration} {translate('seconds', lang)}

{translate('sensor_data', lang)}
{translate('divider', lang)}
{translate('soil_moisture', lang)}: {soil}% ({get_soil_status(sensor_data.get('soil_moisture'), lang)})
{translate('temperature', lang)}: {temp}°C
{translate('humidity', lang)}: {hum}%
{translate('weather', lang)}: {weather_desc}
{translate('rain_forecast', lang)}: {rain_forecast} mm

{translate('reason', lang)}: {reason}"""

            send_whatsapp(phone_number, message)

        # ---------- SMS PART (USES sms.csv NUMBERS) ----------
        sms_numbers = read_sms_optins()   # list of SMS-only numbers

        for sms_phone in sms_numbers:
            sms_lang = get_user_language(sms_phone)

            if sms_lang == 'mr':
                sms_text = (
                    "पाणी देणे सुरू झाले आहे.\n"
                    f"कालावधी: {localize_number(duration_seconds, sms_lang)} सेकंद"
                )
            elif sms_lang == 'hi':
                sms_text = (
                    "सिंचाई शुरू हुई。\n"
                    f"अवधि: {localize_number(duration_seconds, sms_lang)} सेकंड"
                )
            else:
                sms_text = (
                    "Watering started.\n"
                    f"Duration: {duration_seconds} seconds"
                )

            send_sms(sms_phone, sms_text)

    except Exception as e:
        app.logger.warning(f"[NOTIFY] Failed: {e}")


def send_mqtt_relay_command(relay_state, duration):
    try:
        # Broker details aligned with your hardware setup
        mqtt_host = "konnect.robosap.co.in"
        mqtt_port = 1883
        auth = {'username': "robosaptwo", 'password': "337adxl2023"}
        topic = "krushiveda/control"
        
        payload = json.dumps({"relay": relay_state, "duration": duration})
        
        mqtt_publish.single(
            topic, 
            payload=payload,
            hostname=mqtt_host, 
            port=mqtt_port,
            auth=auth
        )
        app.logger.info(f"Published relay command -> State: {relay_state}, Duration: {duration}s")
    except Exception as e:
        app.logger.error(f"Failed to publish MQTT control command: {e}")

# ==================== API ROUTES ====================
@app.route('/')
def serve_dashboard():
    index_path = os.path.join(DASHBOARD_DIR, 'index.html')
    if not os.path.exists(index_path):
        return jsonify({'error': 'Dashboard not found'}), 404
    return send_from_directory(DASHBOARD_DIR, 'index.html')



@app.route('/api/sensor-data', methods=['POST'])
def receive_sensor_data():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data'}), 400

        data['timestamp'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        is_valid, err = validate_sensor_data(data)
        if not is_valid:
            invalid_logger.warning(f"Invalid: {err} | {json.dumps(data)}")
            return jsonify({'status': 'error', 'message': err}), 400


        # ================= 🔥 LIVE CACHE UPDATE (ADD) =================
        live_entry = {
            'timestamp': data['timestamp'],
            'soil_moisture': float(data['soil_moisture']),
            'temperature': float(data['temperature']),
            'humidity': float(data['humidity']),
            'light_intensity': float(data.get('light_intensity', 0)),
            'rain': int(data.get('rain', 0)),
            'watered': 0,
            'pump_duration': 0,
            'forecast_rain_mm': '',
            'weather_reason': ''
        }
        sensor_cache.append(live_entry)
        # ===============================================================

        should_water, reason, pump_duration = make_irrigation_decision(data)
        should_water, reason, pump_duration = apply_weather_rules(
            data, should_water, reason, pump_duration
        )

        # ================= 🔄 UPDATE CACHE WITH DECISION (ADD) ==========
        sensor_cache[-1]['watered'] = 1 if should_water else 0
        sensor_cache[-1]['pump_duration'] = pump_duration
        sensor_cache[-1]['weather_reason'] = reason
        # ===============================================================

        latest_weather = load_weather_file()
        forecast_rain_mm = None
        if latest_weather:
            if "rain_mm" in latest_weather:
                try:
                    forecast_rain_mm = float(latest_weather.get("rain_mm", None) or 0.0)
                except:
                    forecast_rain_mm = None
            elif "precipitation" in latest_weather:
                try:
                    forecast_rain_mm = float(latest_weather.get("precipitation", None) or 0.0)
                except:
                    forecast_rain_mm = None

        saved = save_sensor_data(data, should_water, pump_duration, forecast_rain_mm, reason)
        if not saved:
            return jsonify({'status': 'error', 'message': 'Failed to save'}), 500

        # ========== PUBLISH HARDWARE COMMAND OVER MQTT ==========
        if should_water and pump_duration > 0:
            send_mqtt_relay_command(1, pump_duration)
        else:
            send_mqtt_relay_command(0, 0)
        # ========================================================

        # ONLY send notifications if actually watering
        if should_water and pump_duration > 0:
            actions_logger.info(
                f"WATERING | Soil: {data['soil_moisture']}% | "
                f"Duration: {pump_duration}s | Reason: {reason}"
            )
            try:
                optins = read_optins()
                for row in optins:
                    if not row:
                        continue
                    to_phone = row[0]
                    notify_watering_event(data, pump_duration, reason, to_phone)
            except Exception as e:
                app.logger.warning(f"Notify failed: {e}")
        else:
            actions_logger.info(
                f"NO_WATER | Soil: {data['soil_moisture']}% | Reason: {reason}"
            )

        response = {
            'status': 'success',
            'timestamp': data['timestamp'],
            'sensor_data': {
                'soil_moisture': float(data['soil_moisture']),
                'temperature': float(data['temperature']),
                'humidity': float(data['humidity']),
                'light_intensity': float(data.get('light_intensity', 0)),
                'rain': int(data.get('rain', 0))
            },
            'irrigation': {
                'should_water': should_water,
                'reason': reason,
                'pump_duration': pump_duration,
                'ml_enabled': ml_available
            },
            'forecast': {
                'forecast_rain_mm': forecast_rain_mm,
                'weather_json': latest_weather or {}
            }
        }

        return jsonify(response), 200

    except Exception as e:
        app.logger.error(f"API error: {e}")
        return jsonify({'error': 'Internal error', 'details': str(e)}), 500

@app.route('/api/latest-data', methods=['GET'])
def get_latest_data():
    try:
        if not sensor_cache:
            return jsonify({
                'status': 'success',
                'data': {
                    'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                    'soil_moisture': '45.0',
                    'temperature': '28.0',
                    'humidity': '65.0',
                    'light_intensity': '5000',
                    'watered': '0',
                    'pump_duration': '0',
                    'rain': '0',
                    'forecast_rain_mm': '',
                    'weather_reason': ''
                }
            }), 200

        latest = dict(sensor_cache[-1])
        return jsonify({'status': 'success', 'data': latest}), 200
    except Exception as e:
        app.logger.error(f"Latest data error: {e}")
        return jsonify({'error': 'Internal error'}), 500

@app.route('/api/history', methods=['GET'])
def get_history():
    try:
        limit = int(request.args.get('limit', 100))
        limit = min(limit, len(sensor_cache))
        history = list(sensor_cache)[-limit:]
        return jsonify({'status': 'success', 'count': len(history), 'data': history}), 200
    except Exception as e:
        app.logger.error(f"History error: {e}")
        return jsonify({'error': 'Internal error'}), 500

@app.route('/api/manual-control', methods=['POST'])
def manual_control():
    try:
        data = request.get_json()
        if not data or 'action' not in data:
            return jsonify({'error': 'Action not specified'}), 400

        action = data['action'].lower()
        duration = int(data.get('duration', CONFIG['FALLBACK_DURATION']))

        if action not in ['start', 'stop']:
            return jsonify({'error': 'Invalid action'}), 400

        actions_logger.info(f"MANUAL | Action: {action.upper()} | Duration: {duration}s")

        # ========== PUBLISH HARDWARE COMMAND OVER MQTT ==========
        if action == 'start':
            send_mqtt_relay_command(1, duration)
        else:
            send_mqtt_relay_command(0, 0)
        # ========================================================

        # Send WhatsApp only for manual START with duration > 0
        if action == 'start' and duration > 0:
            try:
                # Get latest sensor data for the notification
                if sensor_cache:
                    latest_sensor = dict(sensor_cache[-1])
                else:
                    latest_sensor = {
                        'soil_moisture': '0',
                        'temperature': '0',
                        'humidity': '0',
                        'light_intensity': '0'
                    }
                optins = read_optins()
                for row in optins:
                    if not row:
                        continue
                    to_phone = row[0]
                    notify_watering_event(latest_sensor, duration, translate('manual_control', get_user_language(to_phone)), to_phone)
            except Exception as e:
                app.logger.warning(f"WhatsApp notify manual start failed: {e}")

        return jsonify({
            'status': 'success',
            'action': action,
            'duration': duration if action == 'start' else 0,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }), 200
    except Exception as e:
        app.logger.error(f"Manual control error: {e}")
        return jsonify({'error': 'Internal error'}), 500

@app.route('/api/language', methods=['GET', 'POST'])
def manage_language():
    """Get or set user's language preference"""
    try:
        if request.method == 'GET':
            # Return all language preferences
            prefs = load_language_preferences()
            return jsonify({
                'status': 'success',
                'preferences': prefs,
                'available_languages': {
                    'en': 'English',
                    'hi': 'Hindi (हिंदी)',
                    'mr': 'Marathi (मराठी)'
                }
            }), 200
        
        elif request.method == 'POST':
            data = request.get_json()
            phone = data.get('phone')
            language = data.get('language')
            
            if not phone or not language:
                return jsonify({'error': 'Phone and language required'}), 400
            
            if language not in ['en', 'hi', 'mr']:
                return jsonify({'error': 'Invalid language. Use: en, hi, or mr'}), 400
            
            success = set_user_language(phone, language)
            if success:
                return jsonify({
                    'status': 'success',
                    'phone': phone,
                    'language': language,
                    'message': f'Language set to {language}'
                }), 200
            else:
                return jsonify({'error': 'Failed to save preference'}), 500
                
    except Exception as e:
        app.logger.error(f"Language API error: {e}")
        return jsonify({'error': 'Internal error'}), 500

@app.route('/api/notification-type', methods=['GET', 'POST'])
def manage_notification_type():
    """Get or set user's notification type preference (whatsapp/voice/both)"""
    try:
        if request.method == 'GET':
            # Return all notification preferences
            prefs = load_notification_preferences()
            return jsonify({
                'status': 'success',
                'preferences': prefs,
                'available_types': {
                    'whatsapp': 'WhatsApp Text Only',
                    'voice': 'Voice Call Only',
                    'both': 'WhatsApp + Voice Call'
                }
            }), 200
        
        elif request.method == 'POST':
            data = request.get_json()
            phone = data.get('phone')
            notification_type = data.get('type')
            
            if not phone or not notification_type:
                return jsonify({'error': 'Phone and type required'}), 400
            
            if notification_type not in ['whatsapp', 'voice', 'both']:
                return jsonify({'error': 'Invalid type. Use: whatsapp, voice, or both'}), 400
            
            success = set_user_notification_type(phone, notification_type)
            if success:
                return jsonify({
                    'status': 'success',
                    'phone': phone,
                    'notification_type': notification_type,
                    'message': f'Notification type set to {notification_type}'
                }), 200
            else:
                return jsonify({'error': 'Failed to save preference'}), 500
                
    except Exception as e:
        app.logger.error(f"Notification type API error: {e}")
        return jsonify({'error': 'Internal error'}), 500

@app.route('/api/weather', methods=['GET'])
def get_weather():
    try:
        weather_path = read_local_config_values().get("WEATHER_JSON", WEATHER_DEFAULTS["WEATHER_JSON"])
        if os.path.exists(weather_path):
            with open(weather_path, "r") as f:
                data = json.load(f)
            return jsonify({'status': 'success', 'data': data}), 200
        else:
            return jsonify({'status': 'success', 'data': {}}), 200
    except Exception as e:
        app.logger.error(f"Weather endpoint error: {e}")
        return jsonify({'status': 'error', 'message': 'Unable to read weather'}), 500
# ==================== Fertilizer RECOMMENDATION ROUTES ====================

@app.route('/api/fertilizer-recommendations', methods=['POST'])
def fertilizer_recommendations():
    """Get fertilizer recommendations based on soil data and crop"""
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Validate required fields
        required_fields = ['crop', 'soil_type', 'ph', 'nitrogen', 'phosphorus', 'potassium', 'area']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Validate pH range
        ph = float(data['ph'])
        if not (3.0 <= ph <= 10.0):
            return jsonify({'error': 'pH must be between 3.0 and 10.0'}), 400
        
        # Validate area
        area = float(data['area'])
        if area <= 0:
            return jsonify({'error': 'Area must be greater than 0'}), 400
        
        # Validate NPK levels
        valid_levels = ['Low', 'Medium', 'High']
        for nutrient in ['nitrogen', 'phosphorus', 'potassium']:
            if data[nutrient] not in valid_levels:
                return jsonify({'error': f'{nutrient} must be Low, Medium, or High'}), 400
        
        # Get recommendations
        recommendations = get_fertilizer_recommendations(data)
        
        if 'error' in recommendations:
            return jsonify({'status': 'error', 'message': recommendations['error']}), 400
        
        # Log the recommendation
        app.logger.info(f"Fertilizer recommendation generated: {data['crop']}, {data['area']} acres")
        
        return jsonify({
            'status': 'success',
            'data': recommendations
        }), 200
        
    except ValueError as e:
        return jsonify({'status': 'error', 'message': f'Invalid data format: {str(e)}'}), 400
    except Exception as e:
        app.logger.error(f"Fertilizer recommendation error: {e}")
        return jsonify({'status': 'error', 'message': 'Internal server error'}), 500

# ==================== SOIL & CROP RECOMMENDATION ROUTES (FIXED) ====================

@app.route('/api/soil-quality', methods=['GET'])
def get_soil_quality():
    """Get soil quality score and analysis"""
    try:
        # Load soil data from file
        soil_data_file = os.path.join(BASE_DIR, 'soil_data.json')
        if not os.path.exists(soil_data_file):
            return jsonify({
                'status': 'success',
                'message': 'No soil test data entered yet',
                'data': {
                    'overall_score': 0,
                    'status': 'Unknown',
                    'message': 'Please enter soil test data first'
                }
            }), 200
        
        with open(soil_data_file, 'r') as f:
            soil_data = json.load(f)
        
        # Calculate soil quality using the analyzer
        try:
            from soil_analyzer import calculate_soil_quality
            quality = calculate_soil_quality()
        except Exception as e:
            app.logger.error(f"Soil quality calculation error: {e}")
            quality = {
                'overall_score': 0,
                'status': 'Error',
                'breakdown': {},
                'message': str(e)
            }
        
        return jsonify({
            'status': 'success',
            'data': quality,
            'soil_profile': soil_data.get('soil_profile', {})
        }), 200
        
    except Exception as e:
        app.logger.error(f"Soil quality API error: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500


@app.route('/api/crop-recommendations', methods=['GET'])
def get_crop_recommendations():
    """Get top 5 crop recommendations"""
    try:
        # Check if soil data exists
        soil_data_file = os.path.join(BASE_DIR, 'soil_data.json')
        if not os.path.exists(soil_data_file):
            return jsonify({
                'status': 'success',
                'message': 'No soil test data entered yet',
                'data': []
            }), 200
        
        # Get recommendations
        try:
            from crop_recommender import get_top_crop_recommendations
            recommendations = get_top_crop_recommendations(top_n=5)
        except Exception as e:
            app.logger.error(f"Crop recommendation error: {e}")
            recommendations = []
        
        return jsonify({
            'status': 'success',
            'data': recommendations,
            'total': len(recommendations)
        }), 200
        
    except Exception as e:
        app.logger.error(f"Crop recommendations API error: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500

@app.route('/api/crop-guide/list', methods=['GET'])
def list_crop_guides():
    """Get list of all available crops"""
    try:
        crops = []

        for crop_id, crop_data in CROP_MANAGEMENT_DATABASE.items():
            crops.append({
                'id': crop_id,
                'name': crop_data.get('name'),
                'icon': crop_data.get('icon'),
                'season': crop_data.get('season'),
                'duration': crop_data.get('duration')
            })

        app.logger.info("Crop guide list accessed")

        return jsonify({
            'status': 'success',
            'total_crops': len(crops),
            'crops': crops
        }), 200

    except Exception as e:
        app.logger.error(f"Crop guide list error: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': 'Failed to load crop list'
        }), 500
@app.route('/api/crop-guide/<crop_id>', methods=['GET'])
def get_crop_guide(crop_id):
    """Get detailed guide for a specific crop"""
    try:
        # Check if crop exists in database
        if crop_id not in CROP_MANAGEMENT_DATABASE:
            available_crops = list(CROP_MANAGEMENT_DATABASE.keys())
            return jsonify({
                'status': 'error',
                'message': f'Crop "{crop_id}" not found',
                'available_crops': available_crops
            }), 404

        # Get crop data
        crop_data = CROP_MANAGEMENT_DATABASE[crop_id]

        app.logger.info(f"Crop guide accessed: {crop_id} - {crop_data.get('name')}")

        return jsonify({
            'status': 'success',
            'crop_id': crop_id,
            'guide': crop_data
        }), 200

    except Exception as e:
        app.logger.error(f"Crop guide error for {crop_id}: {str(e)}")
        return jsonify({
            'status': 'error',
            'message': 'Failed to load crop guide',
            'details': str(e)
        }), 500
@app.route('/api/soil-data', methods=['GET', 'POST'])
def manage_soil_data():
    """Get or save soil test data"""
    soil_data_file = os.path.join(BASE_DIR, 'soil_data.json')
    
    try:
        if request.method == 'GET':
            if os.path.exists(soil_data_file):
                with open(soil_data_file, 'r') as f:
                    data = json.load(f)
                return jsonify({'status': 'success', 'data': data}), 200
            else:
                return jsonify({
                    'status': 'success',
                    'data': None,
                    'message': 'No soil data entered yet'
                }), 200
        
        elif request.method == 'POST':
            data = request.get_json()
            if not data:
                return jsonify({'error': 'No data provided'}), 400
            
            # Add timestamp
            data['last_updated'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
            # Save to file
            with open(soil_data_file, 'w') as f:
                json.dump(data, f, indent=2)
            
            app.logger.info(f"Soil data updated: {data}")
            
            return jsonify({
                'status': 'success',
                'message': 'Soil data saved successfully',
                'data': data
            }), 200
            
    except Exception as e:
        app.logger.error(f"Soil data API error: {e}")
        return jsonify({'status': 'error', 'message': str(e)}), 500
@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'total_records': len(sensor_cache),
        'ml_models': {
            'available': ml_available,
            'classification': model_classification is not None,
            'regression': model_regression is not None,
            'scaler': scaler is not None
        },
        'config': {
            'soil_threshold': CONFIG['SOIL_THRESHOLD'],
            'min_duration': CONFIG['MIN_DURATION'],
            'max_duration': CONFIG['MAX_DURATION'],
            'use_ml': CONFIG['USE_ML_MODELS']
        }
    }), 200

# ==================== ERROR HANDLERS ====================
@app.errorhandler(404)
def not_found(e):
    return jsonify({'error': 'Not found', 'path': request.path}), 404

@app.errorhandler(500)
def internal_error(e):
    return jsonify({'error': 'Internal error'}), 500

# ==================== START WEATHER FETCHER THREAD ===
def start_weather_thread():
    try:
        candidates = [
            os.path.join(BASE_DIR, "weatherfetcher.py"),
            os.path.join(BASE_DIR, "weather_fetcher.py")
        ]
        found = None
        for wf_path in candidates:
            if os.path.exists(wf_path):
                found = wf_path
                break

        if not found:
            app.logger.info("No weatherfetcher module found; weather thread not started.")
            return

        import importlib.util
        spec = importlib.util.spec_from_file_location("weatherfetcher_module", found)
        wf = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(wf)
        target_fn = getattr(wf, "run_loop", None) or getattr(wf, "runloop", None)
        if callable(target_fn):
            t = threading.Thread(target=target_fn, daemon=True)
            t.start()
            app.logger.info(f"Weather fetcher thread started from {found}.")
        else:
            app.logger.warning(f"{os.path.basename(found)} does not expose run_loop()/runloop(). Not starting thread.")
    except Exception as e:
        app.logger.error(f"Failed to start weather thread: {e}")
        
@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory(DASHBOARD_DIR, filename)

# ==================== MAIN ====================
if __name__ == "__main__":
    initialize_system()
    # start_weather_thread()  # removed to fix NameError

    print("\n" + "="*60)
    print("🌱 SMART IRRIGATION BACKEND - ML POWERED + MULTI-LANGUAGE")
    print("="*60)
    print(f"Dashboard: http://localhost:5000")
    print(f"API Health: http://localhost:5000/api/health")
    print(f"Data File: {CONFIG['DATA_FILE']}")
    print("-"*60)
    print("ML Status:")
    print(f"  Classification: {'✓ Loaded' if model_classification else '✗ Not found'}")
    print(f"  Regression: {'✓ Loaded' if model_regression else '✗ Not found'}")
    print(f"  Scaler: {'✓ Loaded' if scaler else '✗ Not found'}")
    print(f"  Mode: {'🤖 ML-Powered' if ml_available else '📏 Rule-Based Fallback'}")
    print("-"*60)
    print("Multi-Language Support:")
    print("  English (en), Hindi (hi), Marathi (mr)")
    print("  Set language: POST /api/language")
    print("  Set notification: POST /api/notification-type")
    print("  Options: whatsapp, voice, both")
    print("-"*60)
    print("Configuration:")
    print(f"  Duration Range: {CONFIG['MIN_DURATION']}-{CONFIG['MAX_DURATION']}s")
    print(f"  Confidence Threshold: {CONFIG['ML_CONFIDENCE_THRESHOLD']:.0%}")
    print(f"  Fallback Duration: {CONFIG['FALLBACK_DURATION']}s")
    print("="*60 + "\n")

    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)
