"""
Smart Irrigation System - AWS Server to API Relay
Subscribes to real hardware sensor data via AWS Server
and forwards it to the local backend API.
"""

import requests
import json
import time
from datetime import datetime
import paho.mqtt.client as mqtt

# donot disclose these
CONFIG = {
    'BACKEND_URL': 'http://localhost:5000/api/sensor-data',
    
    # AWS Server Configuration 
    'MQTT_BROKER': 'konnect.robosap.co.in',
    'MQTT_PORT': 1883,
    'MQTT_USER': 'robosaptwo',
    'MQTT_PASS': '337adxl2023',
    'MQTT_TOPIC': 'krushiveda'
}

class AWSRelay:
    def __init__(self):
        self.start_time = datetime.now()
        self.data_received_count = 0
        self.data_sent_count = 0
        self.errors_count = 0
        
        # Setup Client
        self.client = mqtt.Client(client_id="Python-Backend-Relay")
        self.client.username_pw_set(CONFIG['MQTT_USER'], CONFIG['MQTT_PASS'])
        self.client.on_connect = self.on_connect
        self.client.on_message = self.on_message
        self.client.on_disconnect = self.on_disconnect

    def on_connect(self, client, userdata, flags, rc):
        if rc == 0:
            print("Connected to AWS Server successfully!")
            print(f"Subscribing to topic: {CONFIG['MQTT_TOPIC']}")
            self.client.subscribe(CONFIG['MQTT_TOPIC'])
        else:
            print(f"Failed to connect to AWS Server, return code {rc}")

    def on_disconnect(self, client, userdata, rc):
        print("Disconnected from AWS Server. Attempting to reconnect...")

    def on_message(self, client, userdata, msg):
        """Callback when a message is received from the ESP32"""
        self.data_received_count += 1
        
        try:
            # Decode the JSON payload
            payload_str = msg.payload.decode('utf-8')
            sensor_data = json.loads(payload_str)
            
            print(f"\n--- Reading {self.data_received_count} [{datetime.now().strftime('%H:%M:%S')}] ---")
            print(f"Received Data from AWS Server: {sensor_data['device_id']}")
            
            # Forward to local backend
            self.send_to_backend(sensor_data)
            
        except json.JSONDecodeError:
            self.errors_count += 1
            print("Error: Received invalid JSON from AWS Server")
            print(f"Raw payload: {msg.payload}")
        except Exception as e:
            self.errors_count += 1
            print(f"Error processing message: {str(e)}")

    def send_to_backend(self, data):
        """Send sensor data to backend and print result"""
        try:
            response = requests.post(
                CONFIG['BACKEND_URL'],
                json=data,
                headers={'Content-Type': 'application/json'},
                timeout=5
            )
            
            if response.status_code == 200:
                result = response.json()
                self.data_sent_count += 1
                
                # Parse the response logic from the backend
                irrigation = result.get('irrigation', {})
                should_water = irrigation.get('should_water', False)
                reason = irrigation.get('reason', 'N/A')
                
                # Plain text status
                status_text = "WATERING" if should_water else "OK"
                
                print(f"[{status_text}] Device: {data.get('device_id')} | Soil: {data.get('soil_moisture')}% | "
                      f"Temp: {data.get('temperature')} C | Hum: {data.get('humidity')}% | Rain: {'Yes' if data.get('rain') else 'No'}")
                
                if should_water:
                    print(f"   Action: Watering Started - Reason: {reason}")
                return True
            else:
                self.errors_count += 1
                print(f"API Error: Backend returned status {response.status_code} | Body: {response.text}")
                return False
                
        except requests.exceptions.ConnectionError:
            self.errors_count += 1
            print("API Error: Cannot connect to backend. Is it running on port 5000?")
            return False
        except requests.exceptions.Timeout:
            self.errors_count += 1
            print("API Error: Request timeout")
            return False
        except Exception as e:
            self.errors_count += 1
            print(f"API Error: {str(e)}")
            return False

    def print_statistics(self):
        """Print current statistics"""
        print("\n" + "="*60)
        print("RELAY STATISTICS")
        print("="*60)
        print(f"Runtime: {datetime.now() - self.start_time}")
        print(f"AWS Server Messages Received: {self.data_received_count}")
        print(f"API Data Sent: {self.data_sent_count}")
        print(f"Errors: {self.errors_count}")
        print("="*60 + "\n")

    def run(self):
        """Main execution loop"""
        print("\n" + "="*60)
        print("SMART IRRIGATION - AWS SERVER RELAY")
        print("="*60)
        print(f"Server: {CONFIG['MQTT_BROKER']}:{CONFIG['MQTT_PORT']}")
        print(f"Backend URL: {CONFIG['BACKEND_URL']}")
        print("="*60)
        print("\nPress Ctrl+C to stop\n")

        # Test backend connection first
        try:
            test_response = requests.get(CONFIG['BACKEND_URL'].replace('/api/sensor-data', '/api/health'), timeout=3)
            if test_response.status_code == 200:
                print("Backend connection successful!")
            else:
                print("Backend responded but may have issues")
        except Exception:
            print("WARNING: Cannot connect to local backend API!")
            print("   Make sure your Flask backend is running on port 5000")
            response = input("Start listening to AWS Server anyway? (y/n): ")
            if response.lower() != 'y':
                print("Exiting...")
                return

        try:
            # Connect and loop forever
            print("\nConnecting to AWS Server...")
            self.client.connect(CONFIG['MQTT_BROKER'], CONFIG['MQTT_PORT'], 60)
            self.client.loop_forever()
            
        except KeyboardInterrupt:
            print("\n\nRelay stopped by user")
            self.client.disconnect()
            self.print_statistics()
            print("Goodbye!\n")
        except Exception as e:
            print(f"Fatal Error: {str(e)}")

def main():
    relay = AWSRelay()
    relay.run()

if __name__ == '__main__':
    main()
