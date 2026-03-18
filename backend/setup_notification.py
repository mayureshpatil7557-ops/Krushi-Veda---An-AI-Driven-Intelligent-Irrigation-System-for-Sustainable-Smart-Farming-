"""
Quick Language Switcher
Updates language for BOTH WhatsApp and SMS numbers
"""

import json
import csv
from pathlib import Path

LANG_FILE = Path("language_prefs.json")
WHATSAPP_FILE = Path("whatsapp.csv")
SMS_FILE = Path("sms.csv")

print("\n" + "=" * 60)
print("LANGUAGE SWITCHER (WhatsApp + SMS)")
print("=" * 60)

print("\nSelect Language:")
print("  1. English (en)")
print("  2. Hindi (hi)")
print("  3. Marathi (mr)")

choice = input("\nEnter choice (1/2/3): ").strip()

lang_map = {
    "1": "en",
    "2": "hi",
    "3": "mr"
}

if choice not in lang_map:
    print("\n❌ Invalid choice!")
    print("=" * 60 + "\n")
    exit()

lang = lang_map[choice]

# Load existing language prefs
if LANG_FILE.exists():
    with open(LANG_FILE, "r", encoding="utf-8") as f:
        prefs = json.load(f)
else:
    prefs = {}

updated_numbers = []

# ---- Update WhatsApp numbers ----
if WHATSAPP_FILE.exists():
    with open(WHATSAPP_FILE, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)  # skip header
        for row in reader:
            phone = row[0].strip()
            if phone:
                prefs[phone] = lang
                updated_numbers.append(phone)

# ---- Update SMS numbers ----
if SMS_FILE.exists():
    with open(SMS_FILE, newline="", encoding="utf-8") as f:
        reader = csv.reader(f)
        next(reader, None)  # skip header
        for row in reader:
            phone = row[0].strip()
            if phone:
                prefs[phone] = lang
                updated_numbers.append(phone)

# Save updated prefs
with open(LANG_FILE, "w", encoding="utf-8") as f:
    json.dump(prefs, f, ensure_ascii=False, indent=2)

print(f"\n✅ Language set to '{lang}' for the following numbers:")
for num in updated_numbers:
    print("  -", num)

print("\n🔁 Restart server for changes to take effect!")
print("=" * 60 + "\n")
