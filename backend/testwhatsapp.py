"""
Test WhatsApp Integration
"""
import os
from whatsapp import send_whatsapp
from twiliomsg import read_optins

print("\n" + "="*70)
print("🧪 WHATSAPP INTEGRATION TEST")
print("="*70)

# Check environment
print("\n1. Checking Environment Variables:")
print("-" * 70)
account = os.getenv("TWILIO_ACCOUNT_SID")
token = os.getenv("TWILIO_AUTH_TOKEN")
from_num = os.getenv("TWILIO_WHATSAPP_FROM")

if account:
    print(f"✓ TWILIO_ACCOUNT_SID: {account[:10]}...{account[-4:]}")
else:
    print("✗ TWILIO_ACCOUNT_SID: NOT SET!")

if token:
    print(f"✓ TWILIO_AUTH_TOKEN: {token[:10]}...{token[-4:]}")
else:
    print("✗ TWILIO_AUTH_TOKEN: NOT SET!")

if from_num:
    print(f"✓ TWILIO_WHATSAPP_FROM: {from_num}")
else:
    print("✗ TWILIO_WHATSAPP_FROM: NOT SET (using default)")

# Check opt-ins
print("\n2. Checking Opt-in List:")
print("-" * 70)
optins = read_optins()
if optins:
    print(f"✓ Found {len(optins)} opt-in number(s):")
    for phone, name in optins:
        print(f"   {phone}: {name}")
else:
    print("✗ No opt-in numbers found in whatsapp.csv")

# Test send
print("\n3. Sending Test Message:")
print("-" * 70)

if not account or not token:
    print("✗ Cannot send - Twilio credentials not set!")
    print("\nTo fix:")
    print("  1. Get credentials from https://console.twilio.com")
    print("  2. Set environment variables:")
    print("     $env:TWILIO_ACCOUNT_SID='ACxxxxx...'")
    print("     $env:TWILIO_AUTH_TOKEN='your_token'")
    print("     $env:TWILIO_WHATSAPP_FROM='+14155238886'")
else:
    if optins:
        test_phone = optins[0][0]
        test_name = optins[0][1]
        print(f"Sending to: {test_phone} ({test_name})")
        
        result = send_whatsapp(
            test_phone,
            "🌱 Test from Smart Irrigation System!\n\nIf you received this, WhatsApp integration is working!"
        )
        
        if "error" in result:
            print(f"\n✗ Failed: {result['error']}")
            print("\nCommon issues:")
            print("  1. Haven't joined WhatsApp Sandbox (send 'join code' to Twilio number)")
            print("  2. Wrong phone number format (must be +919226963023)")
            print("  3. Invalid Twilio credentials")
        else:
            print(f"\n✓ Message sent!")
            print(f"   SID: {result.get('sid')}")
            print(f"   Status: {result.get('status')}")
            print("\nCheck your WhatsApp for the message!")
    else:
        print("✗ No phone numbers in opt-in list to test with")

print("\n" + "="*70 + "\n")