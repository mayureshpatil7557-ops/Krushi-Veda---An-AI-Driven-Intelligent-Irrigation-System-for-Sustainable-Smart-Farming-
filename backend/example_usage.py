"""
Example Usage of Smart Irrigation Backend
Demonstrates how to interact with the backend API
"""

import requests
import json
import time
from datetime import datetime

# ==================== CONFIGURATION ====================
BASE_URL = "http://localhost:5000"

# ==================== EXAMPLE 1: SEND SENSOR DATA ====================

def example_send_sensor_data():
    """Example: Send sensor data to backend"""
    print("\n" + "="*60)
    print("EXAMPLE 1: SENDING SENSOR DATA")
    print("="*60)
    
    # Sensor readings (simulated)
    sensor_data = {
        "soil_moisture": 25.5,      # 25.5% soil moisture
        "temperature": 28.3,         # 28.3°C
        "humidity": 65.2,            # 65.2% humidity
        "light_intensity": 45000     # 45000 lux
    }
    
    print(f"\nSending data: {json.dumps(sensor_data, indent=2)}")
    
    try:
        response = requests.post(
            f"{BASE_URL}/api/sensor-data",
            json=sensor_data,
            timeout=5
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n✅ SUCCESS!")
            print(f"Timestamp: {result['timestamp']}")
            print(f"Should Water: {result['irrigation']['should_water']}")
            print(f"Reason: {result['irrigation']['reason']}")
            print(f"Pump Duration: {result['irrigation']['pump_duration']} seconds")
        else:
            print(f"\n❌ ERROR: {response.status_code}")
            print(response.json())
    
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")

# ==================== EXAMPLE 2: GET LATEST DATA ====================

def example_get_latest_data():
    """Example: Get most recent sensor reading"""
    print("\n" + "="*60)
    print("EXAMPLE 2: GETTING LATEST DATA")
    print("="*60)
    
    try:
        response = requests.get(f"{BASE_URL}/api/latest-data", timeout=5)
        
        if response.status_code == 200:
            result = response.json()
            data = result['data']
            
            print(f"\n✅ Latest Reading:")
            print(f"   Timestamp: {data['timestamp']}")
            print(f"   Soil Moisture: {data['soil_moisture']}%")
            print(f"   Temperature: {data['temperature']}°C")
            print(f"   Humidity: {data['humidity']}%")
            print(f"   Light: {data['light_intensity']} lux")
            print(f"   Watered: {'Yes' if int(data['watered']) == 1 else 'No'}")
        else:
            print(f"\n❌ ERROR: {response.status_code}")
    
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")

# ==================== EXAMPLE 3: GET HISTORY ====================

def example_get_history():
    """Example: Get historical data"""
    print("\n" + "="*60)
    print("EXAMPLE 3: GETTING HISTORICAL DATA")
    print("="*60)
    
    try:
        # Get last 5 records
        response = requests.get(f"{BASE_URL}/api/history?limit=5", timeout=5)
        
        if response.status_code == 200:
            result = response.json()
            
            print(f"\n✅ Last {result['count']} Records:")
            print(f"\n{'Timestamp':<20} {'Soil':<8} {'Temp':<8} {'Watered':<10}")
            print("-" * 60)
            
            for record in result['data']:
                watered = "Yes" if int(record['watered']) == 1 else "No"
                print(f"{record['timestamp']:<20} {record['soil_moisture']:<8} "
                      f"{record['temperature']:<8} {watered:<10}")
        else:
            print(f"\n❌ ERROR: {response.status_code}")
    
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")

# ==================== EXAMPLE 4: GET STATISTICS ====================

def example_get_statistics():
    """Example: Get statistical analysis"""
    print("\n" + "="*60)
    print("EXAMPLE 4: GETTING STATISTICS")
    print("="*60)
    
    try:
        response = requests.get(f"{BASE_URL}/api/stats", timeout=5)
        
        if response.status_code == 200:
            stats = response.json()
            
            print(f"\n✅ System Statistics:")
            print(f"\nTotal Records: {stats['total_records']}")
            print(f"Watering Events: {stats['watering_events']}")
            
            print(f"\nSoil Moisture:")
            print(f"   Current: {stats['soil_moisture']['current']}%")
            print(f"   Average: {stats['soil_moisture']['average']}%")
            print(f"   Range: {stats['soil_moisture']['min']}% - {stats['soil_moisture']['max']}%")
            
            print(f"\nTemperature:")
            print(f"   Current: {stats['temperature']['current']}°C")
            print(f"   Average: {stats['temperature']['average']}°C")
            print(f"   Range: {stats['temperature']['min']}°C - {stats['temperature']['max']}°C")
        else:
            print(f"\n❌ ERROR: {response.status_code}")
    
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")

# ==================== EXAMPLE 5: MANUAL CONTROL ====================

def example_manual_control():
    """Example: Manual pump control"""
    print("\n" + "="*60)
    print("EXAMPLE 5: MANUAL PUMP CONTROL")
    print("="*60)
    
    try:
        # Start pump
        start_command = {
            "action": "start",
            "duration": 15
        }
        
        print(f"\nSending START command (15 seconds)...")
        response = requests.post(
            f"{BASE_URL}/api/manual-control",
            json=start_command,
            timeout=5
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ {result['message']}")
            print(f"   Action: {result['action']}")
            print(f"   Duration: {result['duration']} seconds")
        else:
            print(f"❌ ERROR: {response.status_code}")
        
        time.sleep(2)
        
        # Stop pump
        stop_command = {"action": "stop"}
        
        print(f"\nSending STOP command...")
        response = requests.post(
            f"{BASE_URL}/api/manual-control",
            json=stop_command,
            timeout=5
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ {result['message']}")
        else:
            print(f"❌ ERROR: {response.status_code}")
    
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")

# ==================== EXAMPLE 6: VIEW LOGS ====================

def example_view_logs():
    """Example: View system logs"""
    print("\n" + "="*60)
    print("EXAMPLE 6: VIEWING SYSTEM LOGS")
    print("="*60)
    
    try:
        # Get actions log
        response = requests.get(f"{BASE_URL}/api/logs?type=actions&limit=5", timeout=5)
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n✅ Last {result['count']} Action Logs:")
            for log in result['logs']:
                print(f"   {log}")
        elif response.status_code == 404:
            print("\n⚠️ No action logs available yet")
        else:
            print(f"\n❌ ERROR: {response.status_code}")
    
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")

# ==================== EXAMPLE 7: UPDATE CONFIG ====================

def example_update_config():
    """Example: Update system configuration"""
    print("\n" + "="*60)
    print("EXAMPLE 7: UPDATING CONFIGURATION")
    print("="*60)
    
    try:
        # Get current config
        response = requests.get(f"{BASE_URL}/api/config", timeout=5)
        
        if response.status_code == 200:
            current = response.json()['config']
            print(f"\n📋 Current Configuration:")
            print(f"   Soil Threshold: {current['soil_threshold']}%")
            print(f"   Pump Duration: {current['pump_duration']} seconds")
        
        # Update config
        new_config = {
            "soil_threshold": 35,
            "pump_duration": 12
        }
        
        print(f"\n🔧 Updating Configuration...")
        print(f"   New Soil Threshold: 35%")
        print(f"   New Pump Duration: 12 seconds")
        
        response = requests.put(
            f"{BASE_URL}/api/config",
            json=new_config,
            timeout=5
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n✅ Configuration Updated Successfully!")
            print(f"   Soil Threshold: {result['config']['soil_threshold']}%")
            print(f"   Pump Duration: {result['config']['pump_duration']} seconds")
        else:
            print(f"\n❌ ERROR: {response.status_code}")
    
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")

# ==================== EXAMPLE 8: CONTINUOUS MONITORING ====================

def example_continuous_monitoring():
    """Example: Continuously monitor sensor data"""
    print("\n" + "="*60)
    print("EXAMPLE 8: CONTINUOUS MONITORING (5 iterations)")
    print("="*60)
    print("\nPress Ctrl+C to stop\n")
    
    try:
        for i in range(5):
            # Simulate sensor readings
            import random
            sensor_data = {
                "soil_moisture": round(random.uniform(20, 40), 1),
                "temperature": round(random.uniform(25, 32), 1),
                "humidity": round(random.uniform(55, 75), 1),
                "light_intensity": random.randint(30000, 60000)
            }
            
            # Send data
            response = requests.post(
                f"{BASE_URL}/api/sensor-data",
                json=sensor_data,
                timeout=5
            )
            
            if response.status_code == 200:
                result = response.json()
                irrigation = result['irrigation']
                
                print(f"[{i+1}] {result['timestamp']}")
                print(f"    Soil: {sensor_data['soil_moisture']}% | "
                      f"Temp: {sensor_data['temperature']}°C | "
                      f"Water: {'YES' if irrigation['should_water'] else 'NO'}")
            
            time.sleep(3)  # Wait 3 seconds between readings
    
    except KeyboardInterrupt:
        print("\n\nMonitoring stopped by user")
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")

# ==================== EXAMPLE 9: HEALTH CHECK ====================

def example_health_check():
    """Example: Check system health"""
    print("\n" + "="*60)
    print("EXAMPLE 9: SYSTEM HEALTH CHECK")
    print("="*60)
    
    try:
        response = requests.get(f"{BASE_URL}/api/health", timeout=5)
        
        if response.status_code == 200:
            health = response.json()
            
            print(f"\n✅ System Status: {health['status'].upper()}")
            print(f"   Timestamp: {health['timestamp']}")
            print(f"   ML Model: {'Loaded ✅' if health['ml_model_loaded'] else 'Not Available ⚠️'}")
            print(f"   Total Records: {health['total_records']}")
            print(f"\n📊 Configuration:")
            print(f"   Soil Threshold: {health['config']['soil_threshold']}%")
            print(f"   Pump Duration: {health['config']['pump_duration']} seconds")
        else:
            print(f"\n❌ ERROR: System not responding")
    
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}")

# ==================== MAIN MENU ====================

def show_menu():
    """Display interactive menu"""
    print("\n" + "="*60)
    print("SMART IRRIGATION BACKEND - EXAMPLE USAGE")
    print("="*60)
    print("\nChoose an example to run:")
    print("\n1. Send Sensor Data")
    print("2. Get Latest Data")
    print("3. Get Historical Data")
    print("4. Get Statistics")
    print("5. Manual Pump Control")
    print("6. View System Logs")
    print("7. Update Configuration")
    print("8. Continuous Monitoring (5 iterations)")
    print("9. System Health Check")
    print("10. Run All Examples")
    print("0. Exit")
    print("\n" + "="*60)

def main():
    """Main function"""
    print(f"\n🌱 Smart Irrigation Backend Examples")
    print(f"Backend URL: {BASE_URL}")
    print(f"\nMake sure the backend server is running!")
    
    while True:
        show_menu()
        
        try:
            choice = input("\nEnter your choice (0-10): ").strip()
            
            if choice == '1':
                example_send_sensor_data()
            elif choice == '2':
                example_get_latest_data()
            elif choice == '3':
                example_get_history()
            elif choice == '4':
                example_get_statistics()
            elif choice == '5':
                example_manual_control()
            elif choice == '6':
                example_view_logs()
            elif choice == '7':
                example_update_config()
            elif choice == '8':
                example_continuous_monitoring()
            elif choice == '9':
                example_health_check()
            elif choice == '10':
                print("\n🚀 Running all examples...\n")
                example_health_check()
                time.sleep(1)
                example_send_sensor_data()
                time.sleep(1)
                example_get_latest_data()
                time.sleep(1)
                example_get_history()
                time.sleep(1)
                example_get_statistics()
                time.sleep(1)
                example_manual_control()
                time.sleep(1)
                example_view_logs()
                time.sleep(1)
                example_update_config()
                print("\n✅ All examples completed!")
            elif choice == '0':
                print("\n👋 Goodbye!")
                break
            else:
                print("\n❌ Invalid choice. Please try again.")
            
            input("\nPress Enter to continue...")
        
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ ERROR: {str(e)}")
            input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()