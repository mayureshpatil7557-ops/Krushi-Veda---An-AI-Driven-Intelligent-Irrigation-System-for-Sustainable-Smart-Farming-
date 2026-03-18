"""
Twilio SMS Sender (Multi-language Unicode)
Final stable version for project demo
"""

import os
import logging
from twilio.rest import Client

# Logger
logging.basicConfig(level=logging.INFO)
log = logging.getLogger("sms")

# Twilio credentials (already working for WhatsApp)
TW_ACCOUNT = os.getenv("TWILIO_ACCOUNT_SID")
TW_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")

# 🔴 HARD-CODED Twilio SMS number (project/demo safe)
TW_SMS_FROM = "+19472215305"
   # <-- YOUR TWILIO SMS NUMBER

# Initialize Twilio client
try:
    if not TW_ACCOUNT or not TW_TOKEN:
        raise Exception("Twilio credentials missing")

    client = Client(TW_ACCOUNT, TW_TOKEN)
    log.info(f"✓ Twilio SMS client initialized using {TW_SMS_FROM}")

except Exception as e:
    client = None
    log.error(f"✗ SMS init failed: {e}")


def send_sms(to_phone: str, message_text: str):
    """
    Send Unicode SMS (English / Marathi / Hindi)

    Args:
        to_phone (str): Destination phone number (+91XXXXXXXXXX)
        message_text (str): Plain Unicode text
    """
    if not client:
        log.error("SMS client not ready")
        return {"error": "SMS client not ready"}

    try:
        log.info(f"📩 Sending SMS: {TW_SMS_FROM} → {to_phone}")
        log.info(f"📝 Text: {message_text}")

        msg = client.messages.create(
            body=message_text,
            from_=TW_SMS_FROM,
            to=to_phone
        )

        log.info(f"✓ SMS sent | SID={msg.sid}")
        return {"sid": msg.sid, "status": msg.status}

    except Exception as e:
        log.error(f"✗ SMS send failed: {e}")
        return {"error": str(e)}
