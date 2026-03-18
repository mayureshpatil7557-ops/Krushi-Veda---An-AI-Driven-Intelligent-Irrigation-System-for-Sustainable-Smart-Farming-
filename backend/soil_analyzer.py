import json
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SOIL_DATA_PATH = os.path.join(BASE_DIR, "soil_data.json")

# ------------------ HELPERS ------------------

def load_soil_data():
    """Load soil data from soil_data.json"""
    if not os.path.exists(SOIL_DATA_PATH):
        raise FileNotFoundError("soil_data.json not found")

    with open(SOIL_DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
        return data.get("soil_profile", data)


# ------------------ SCORING FUNCTIONS ------------------

def score_ph(ph):
    """
    Ideal pH range: 6.0 – 7.5
    Returns score out of 100
    """
    ph = float(ph)
    if 6.0 <= ph <= 7.5:
        return 100
    elif 5.5 <= ph < 6.0 or 7.5 < ph <= 8.0:
        return 70
    elif 5.0 <= ph < 5.5 or 8.0 < ph <= 8.5:
        return 40
    else:
        return 20


def score_npk(value):
    """
    Score NPK levels (Low/Medium/High)
    Returns score out of 100
    """
    if isinstance(value, str):
        value = value.lower()
        if value == "high":
            return 100
        elif value == "medium":
            return 70
        elif value == "low":
            return 40
    return 0


# ------------------ MAIN ANALYZER ------------------

def calculate_soil_quality(soil_data=None, sensor_data=None):
    """
    Calculate overall soil quality score
    
    Args:
        soil_data: Optional dict with soil profile data
        sensor_data: Optional dict with sensor readings (not used here)
    
    Returns:
        dict with overall score, status, and breakdown
    """
    try:
        # Load soil data if not provided
        if soil_data is None:
            soil = load_soil_data()
        else:
            soil = soil_data.get("soil_profile", soil_data)
        
        # Score each component
        ph_score = score_ph(soil["ph"])
        n_score = score_npk(soil["nitrogen"])
        p_score = score_npk(soil["phosphorus"])
        k_score = score_npk(soil["potassium"])
        
        # Calculate weighted average
        # pH is 40%, NPK combined is 60%
        overall_score = round(
            (ph_score * 0.4) +
            ((n_score + p_score + k_score) / 3 * 0.6),
            2
        )
        
        # Determine status
        if overall_score >= 80:
            status = "Excellent"
        elif overall_score >= 60:
            status = "Good"
        elif overall_score >= 40:
            status = "Moderate"
        else:
            status = "Poor"
        
        return {
            "overall_score": overall_score,
            "status": status,
            "breakdown": {
                "ph_score": ph_score,
                "nitrogen_score": n_score,
                "phosphorus_score": p_score,
                "potassium_score": k_score
            },
            "last_tested": soil.get("last_tested"),
            "evaluated_on": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    
    except FileNotFoundError:
        return {
            "overall_score": 0,
            "status": "No Data",
            "message": "Soil test data not found. Please add soil test results.",
            "breakdown": {}
        }
    except Exception as e:
        return {
            "overall_score": 0,
            "status": "Error",
            "message": str(e),
            "breakdown": {}
        }


# ------------------ TEST (OPTIONAL) ------------------

if __name__ == "__main__":
    result = calculate_soil_quality()
    print("Soil Quality Analysis Result:")
    print(json.dumps(result, indent=2))