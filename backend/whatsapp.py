"""
Twilio WhatsApp Integration
"""
import os
import logging
from twilio.rest import Client

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("whatsapp")

# Load from environment
TW_ACCOUNT = os.getenv("TWILIO_ACCOUNT_SID")
TW_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TW_FROM = os.getenv("TWILIO_WHATSAPP_FROM", "+14155238886")

# Ensure whatsapp: prefix
if TW_FROM and not TW_FROM.startswith("whatsapp:"):
    TW_FROM = f"whatsapp:{TW_FROM}"

# Create client
try:
    if TW_ACCOUNT and TW_TOKEN:
        client = Client(TW_ACCOUNT, TW_TOKEN)
        log.info("✓ Twilio client initialized")
    else:
        client = None
        log.warning("⚠️  Twilio credentials not set! WhatsApp disabled.")
except Exception as e:
    client = None
    log.error(f"✗ Failed to init Twilio client: {e}")

def send_whatsapp(to_phone_e164: str, message_text: str):
    """
    Send WhatsApp message via Twilio
    
    Args:
        to_phone_e164: Phone in E.164 format (+919226963023)
        message_text: Message to send
    
    Returns:
        dict: {'sid': '...', 'status': '...'} or {'error': '...'}
    """
    if not client:
        log.error("Twilio client not initialized - check credentials")
        return {"error": "Twilio not configured"}
    
    # Ensure whatsapp: prefix
    if not to_phone_e164.startswith("whatsapp:"):
        to_field = f"whatsapp:{to_phone_e164}"
    else:
        to_field = to_phone_e164
    
    try:
        log.info(f"📱 Sending WhatsApp: {TW_FROM} → {to_field}")
        log.info(f"📝 Message: {message_text[:50]}...")
        
        msg = client.messages.create(
            body=message_text,
            from_=TW_FROM,
            to=to_field
        )
        
        sid = getattr(msg, "sid", None)
        status = getattr(msg, "status", None)
        
        log.info(f"✓ Sent! SID={sid}, Status={status}")
        return {"sid": sid, "status": status}
        
    except Exception as e:
        log.exception(f"✗ WhatsApp send failed: {e}")
        return {"error": str(e)}

def test_send():
    """Test function"""
    result = send_whatsapp("+919226963023", "🌱 Test message from Smart Irrigation System!")
    print(f"Result: {result}")
    return result

if __name__ == "__main__":
    print("\n" + "="*60)
    print("Testing WhatsApp Integration")
    print("="*60)
    print(f"Account SID: {TW_ACCOUNT[:10]}..." if TW_ACCOUNT else "Account SID: NOT SET")
    print(f"From Number: {TW_FROM}")
    print("="*60 + "\n")
    
    test_send()