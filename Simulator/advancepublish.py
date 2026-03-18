"""
Advanced Smart Irrigation Simulator
For overnight training data generation with varied scenarios
Includes: multiple zones, weather patterns, seasonal changes, anomalies
"""

import requests
import time
import random
import json
from datetime import datetime, timedelta
import sys
import os
import argparse

class AdvancedSimulator:
    def __init__(self, config):
        self.config = config
        self.start_time = datetime.now()
        self.data_sent = 0
        self.errors = 0
        
        # Weather state
        self.is_raining = False
        self.rain_duration = 0
        self.weather_pattern = 'normal'
        
        # Zone states (remember last values for continuity)
        self.zone_states = {}
        for zone in config['zones']:
            self.zone_states[zone] = {
                'soil_moisture': random.uniform(40, 60),
                'last_watered': None,
                'dry_streak': 0
            }
    
    def simulate_time_progression(self):
        """Simulate realistic time-based patterns"""
        hour = datetime.now().hour
        
        # Time-based factors
        factors = {
            'temp_base': 25,
            'temp_variance': 5,
            'humidity_base': 60,
            'light_level': 0
        }
        
        if 0 <= hour < 6:  # Night
            factors['temp_base'] = 18
            factors['humidity_base'] = 75
            factors['light_level'] = 0
        elif 6 <= hour < 12:  # Morning
            factors['temp_base'] = 24
            factors['humidity_base'] = 65
            factors['light_level'] = 0.7
        elif 12 <= hour < 18:  # Afternoon
            factors['temp_base'] = 32
            factors['humidity_base'] = 50
            factors['light_level'] = 1.0
        else:  # Evening
            factors['temp_base'] = 26
            factors['humidity_base'] = 68
            factors['light_level'] = 0.3
        
        return factors
    
    def update_weather(self):
        """Update weather patterns"""
        # Rain logic
        if self.is_raining:
            self.rain_duration -= 1
            if self.rain_duration <= 0:
                self.is_raining = False
                print("  🌤️  Rain ended")
        else:
            rain_chance = 0.02  # 2% per iteration
            if self.weather_pattern == 'rainy_season':
                rain_chance = 0.15
            elif self.weather_pattern == 'drought':
                rain_chance = 0.005
            
            if random.random() < rain_chance:
                self.is_raining = True
                self.rain_duration = random.randint(4, 15)
                duration_min = self.rain_duration * self.config['interval'] / 60
                print(f"  🌧️  Rain started! (~{duration_min:.1f} min)")
        
        # Weather pattern changes
        if random.random() < 0.005:  # 0.5% chance to change pattern
            patterns = ['normal', 'heatwave', 'rainy_season', 'drought', 'cold_spell']
            old_pattern = self.weather_pattern
            self.weather_pattern = random.choice(patterns)
            if old_pattern != self.weather_pattern:
                print(f"  ⚠️  Weather pattern: {old_pattern} → {self.weather_pattern}")
    
    def generate_soil_moisture(self, zone):
        """Generate realistic soil moisture with memory"""
        state = self.zone_states[zone]
        soil = state['soil_moisture']
        
        # Natural drying
        time_factors = self.simulate_time_progression()
        
        # Base drying rate (faster in afternoon, slower at night)
        drying_rate = random.uniform(0.3, 1.5)
        if 12 <= datetime.now().hour < 18:
            drying_rate *= 1.5  # Faster drying in afternoon heat
        
        # Weather effects
        if self.is_raining:
            soil += random.uniform(5, 12)  # Rain adds moisture
        else:
            soil -= drying_rate
        
        # Pattern effects
        if self.weather_pattern == 'heatwave':
            soil -= random.uniform(0.5, 2.0)
        elif self.weather_pattern == 'drought':
            soil -= random.uniform(1.0, 2.5)
        elif self.weather_pattern == 'rainy_season':
            soil += random.uniform(0.2, 1.0)
        
        # Zone-specific factors
        zone_factors = {
            'zone1': 1.0,   # Normal
            'zone2': 1.2,   # Dries faster (sandy soil)
            'zone3': 0.85,  # Retains moisture (clay soil)
        }
        soil *= zone_factors.get(zone, 1.0)
        
        # Track dry streaks
        if soil < 25:
            state['dry_streak'] += 1
        else:
            state['dry_streak'] = 0
        
        # Bounds
        soil = max(5, min(95, soil))
        state['soil_moisture'] = soil
        
        return round(soil, 1)
    
    def generate_temperature(self):
        """Generate temperature with patterns"""
        factors = self.simulate_time_progression()
        base = factors['temp_base']
        variance = factors['temp_variance']
        
        temp = base + random.uniform(-variance, variance)
        
        # Weather modifiers
        if self.is_raining:
            temp -= random.uniform(2, 5)
        
        if self.weather_pattern == 'heatwave':
            temp += random.uniform(5, 10)
        elif self.weather_pattern == 'cold_spell':
            temp -= random.uniform(4, 8)
        elif self.weather_pattern == 'drought':
            temp += random.uniform(2, 6)
        
        return round(max(10, min(45, temp)), 1)
    
    def generate_humidity(self):
        """Generate humidity"""
        factors = self.simulate_time_progression()
        base = factors['humidity_base']
        
        humidity = base + random.uniform(-10, 10)
        
        if self.is_raining:
            humidity = random.uniform(85, 98)
        elif self.weather_pattern == 'drought':
            humidity -= random.uniform(10, 20)
        elif self.weather_pattern == 'rainy_season':
            humidity += random.uniform(5, 15)
        
        return round(max(20, min(100, humidity)), 1)
    
    def generate_light_intensity(self):
        """Generate light intensity"""
        factors = self.simulate_time_progression()
        base_light = 100000 * factors['light_level']
        
        light = base_light + random.uniform(-10000, 10000)
        
        if self.is_raining:
            light *= 0.4
        
        return max(0, round(light, 0))
    
    def generate_reading(self, zone):
        """Generate complete sensor reading"""
        return {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'zone': zone,
            'soil_moisture': self.generate_soil_moisture(zone),
            'temperature': self.generate_temperature(),
            'humidity': self.generate_humidity(),
            'light_intensity': self.generate_light_intensity(),
            'rain': 1 if self.is_raining else 0,
            'source': 'simulator'
        }
    
    def send_data(self, data):
        """Send to backend"""
        try:
            response = requests.post(
                self.config['backend_url'],
                json=data,
                timeout=5
            )
            
            if response.status_code == 200:
                self.data_sent += 1
                result = response.json()
                
                irrigation = result.get('irrigation', {})
                should_water = irrigation.get('should_water', False)
                
                # Update zone state if watered
                if should_water:
                    self.zone_states[data['zone']]['last_watered'] = datetime.now()
                    self.zone_states[data['zone']]['soil_moisture'] += 30  # Immediate moisture boost
                
                icon = "💧" if should_water else "✓"
                print(f"  {icon} [{data['zone']}] Soil:{data['soil_moisture']:5.1f}% | "
                      f"Temp:{data['temperature']:4.1f}°C | Hum:{data['humidity']:4.1f}% | "
                      f"Rain:{'Y' if data['rain'] else 'N'}")
                
                if should_water:
                    reason = irrigation.get('reason', 'N/A')
                    print(f"      └─ 🚿 {reason}")
                
                return True
            else:
                self.errors += 1
                return False
                
        except Exception as e:
            self.errors += 1
            if self.data_sent == 0:  # Only show first error
                print(f"  ❌ Connection error: {e}")
            return False
    
    def print_stats(self):
        """Print statistics"""
        runtime = datetime.now() - self.start_time
        hours = runtime.total_seconds() / 3600
        rate = self.data_sent / max(1, runtime.total_seconds())
        
        print("\n" + "="*70)
        print("📊 SIMULATOR STATISTICS")
        print("="*70)
        print(f"Runtime:        {runtime}")
        print(f"Data sent:      {self.data_sent} ({rate*60:.1f} readings/min)")
        print(f"Errors:         {self.errors}")
        print(f"Weather:        {self.weather_pattern.upper()}")
        print(f"Raining:        {'Yes ☔' if self.is_raining else 'No ☀️'}")
        print(f"\nZone Status:")
        for zone, state in self.zone_states.items():
            last_water = state['last_watered']
            since_water = "Never" if not last_water else f"{(datetime.now()-last_water).seconds//60}m ago"
            print(f"  {zone}: Soil {state['soil_moisture']:.1f}% | "
                  f"Dry streak: {state['dry_streak']} | "
                  f"Last water: {since_water}")
        print("="*70 + "\n")
    
    def run(self):
        """Main loop"""
        print("\n" + "="*70)
        print("🌱 ADVANCED IRRIGATION SIMULATOR")
        print("="*70)
        print(f"Backend:     {self.config['backend_url']}")
        print(f"Interval:    {self.config['interval']}s")
        print(f"Zones:       {', '.join(self.config['zones'])}")
        print(f"Duration:    {'Infinite' if self.config['duration'] == 0 else f'{self.config["duration"]} hours'}")
        print("="*70)
        print("\nPress Ctrl+C to stop\n")
        
        iteration = 0
        end_time = None if self.config['duration'] == 0 else datetime.now() + timedelta(hours=self.config['duration'])
        
        try:
            while True:
                iteration += 1
                
                # Check duration
                if end_time and datetime.now() >= end_time:
                    print("\n✅ Target duration reached!")
                    break
                
                now = datetime.now().strftime('%H:%M:%S')
                print(f"\n{'─'*70}")
                print(f"Iteration {iteration} | {now}")
                print(f"{'─'*70}")
                
                # Update weather
                self.update_weather()
                
                # Generate and send for each zone
                for zone in self.config['zones']:
                    reading = self.generate_reading(zone)
                    self.send_data(reading)
                    time.sleep(0.3)
                
                # Stats every 20 iterations
                if iteration % 20 == 0:
                    self.print_stats()
                
                time.sleep(self.config['interval'])
                
        except KeyboardInterrupt:
            print("\n\n🛑 Stopped by user")
        
        self.print_stats()
        print("Training data generation complete! Check data.csv 📊")
        print("Goodbye! 👋\n")

def main():
    parser = argparse.ArgumentParser(description='Smart Irrigation Simulator')
    parser.add_argument('--interval', type=int, default=30, help='Seconds between readings (default: 30)')
    parser.add_argument('--duration', type=float, default=0, help='Hours to run (0 = infinite)')
    parser.add_argument('--zones', nargs='+', default=['zone1', 'zone2', 'zone3'], help='Zone names')
    parser.add_argument('--url', default='http://localhost:5000/api/sensor-data', help='Backend URL')
    
    args = parser.parse_args()
    
    config = {
        'backend_url': args.url,
        'interval': args.interval,
        'duration': args.duration,
        'zones': args.zones
    }
    
    simulator = AdvancedSimulator(config)
    simulator.run()

if __name__ == '__main__':
    main()