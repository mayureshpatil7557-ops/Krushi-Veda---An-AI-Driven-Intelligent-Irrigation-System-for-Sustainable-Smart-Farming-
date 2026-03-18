"""
FORCE CREATE preference files
This will definitely work!
"""
import json

print("\n" + "="*60)
print("FORCE CREATING PREFERENCE FILES")
print("="*60)

# 1. Create language_prefs.json
print("\n1. Creating language_prefs.json...")
lang_prefs = {
    "+919226963023": "mr"
}

with open('language_prefs.json', 'w', encoding='utf-8') as f:
    json.dump(lang_prefs, f, ensure_ascii=False, indent=2)

print(f"✅ Created: {lang_prefs}")

# Verify it was created
with open('language_prefs.json', 'r', encoding='utf-8') as f:
    verify = json.load(f)
print(f"✅ Verified: {verify}")

# 2. Create notification_prefs.json
print("\n2. Creating notification_prefs.json...")
notif_prefs = {
    "+919226963023": "whatsapp"  # Start with just WhatsApp first
}

with open('notification_prefs.json', 'w', encoding='utf-8') as f:
    json.dump(notif_prefs, f, ensure_ascii=False, indent=2)

print(f"✅ Created: {notif_prefs}")

# Verify it was created
with open('notification_prefs.json', 'r', encoding='utf-8') as f:
    verify = json.load(f)
print(f"✅ Verified: {verify}")

# 3. Check whatsapp.csv
print("\n3. Checking whatsapp.csv...")
with open('whatsapp.csv', 'r') as f:
    lines = f.readlines()
    for line in lines:
        print(f"   {line.strip()}")

print("\n" + "="*60)
print("✅ DONE! Files created successfully!")
print("="*60)
print("\nNow run:")
print("  python app.py")
print("\nThen test with curl command")
print("="*60 + "\n")