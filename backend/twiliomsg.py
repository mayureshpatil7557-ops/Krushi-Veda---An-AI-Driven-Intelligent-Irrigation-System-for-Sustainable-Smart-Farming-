"""
WhatsApp Opt-in Management
"""
import csv
from pathlib import Path
import logging

log = logging.getLogger("twiliomsg")

OPTIN_FILE = Path("whatsapp.csv")

def read_optins():
    """
    Read opt-in phone numbers from CSV
    Returns: List of [phone, name] rows
    """
    if not OPTIN_FILE.exists():
        log.warning(f"Opt-in file {OPTIN_FILE} not found")
        # Create empty file with header
        with open(OPTIN_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["phone", "name"])
        return []
    
    try:
        with open(OPTIN_FILE, newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            next(reader, None)  # Skip header
            rows = [row for row in reader if row and len(row) >= 1]
            log.info(f"Loaded {len(rows)} opt-in numbers")
            return rows
    except Exception as e:
        log.error(f"Error reading opt-ins: {e}")
        return []

def add_optin(phone_e164: str, name: str = ""):
    """
    Add phone number to opt-in list
    
    Args:
        phone_e164: Phone in E.164 format (+919226963023)
        name: Optional name
    """
    try:
        # Ensure file exists
        if not OPTIN_FILE.exists():
            with open(OPTIN_FILE, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["phone", "name"])
        
        # Add entry
        with open(OPTIN_FILE, "a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([phone_e164, name])
        
        log.info(f"✓ Added opt-in: {phone_e164} ({name})")
        return True
    except Exception as e:
        log.error(f"Failed to add opt-in: {e}")
        return False

def remove_optin(phone_e164: str):
    """Remove phone number from opt-in list"""
    try:
        if not OPTIN_FILE.exists():
            return False
        
        # Read all
        with open(OPTIN_FILE, newline="", encoding="utf-8") as f:
            rows = list(csv.reader(f))
        
        # Filter out the phone
        filtered = [r for r in rows if not (r and r[0] == phone_e164)]
        
        # Write back
        with open(OPTIN_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerows(filtered)
        
        log.info(f"✓ Removed opt-in: {phone_e164}")
        return True
    except Exception as e:
        log.error(f"Failed to remove opt-in: {e}")
        return False

if __name__ == "__main__":
    print("\n" + "="*60)
    print("WhatsApp Opt-in Manager")
    print("="*60)
    
    # Test
    optins = read_optins()
    print(f"Current opt-ins: {len(optins)}")
    for phone, name in optins:
        print(f"  {phone}: {name}")
    
    print("="*60 + "\n")