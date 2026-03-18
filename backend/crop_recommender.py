import json
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CROP_DB_PATH = os.path.join(BASE_DIR, "crops_database.json")
SOIL_DATA_PATH = os.path.join(BASE_DIR, "soil_data.json")

# ------------------ LOAD DATA ------------------

def load_soil_data():
    """Load soil profile data"""
    if not os.path.exists(SOIL_DATA_PATH):
        raise FileNotFoundError("soil_data.json not found")

    with open(SOIL_DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
        return data.get("soil_profile", data)


def load_crops():
    """Load crop database"""
    if not os.path.exists(CROP_DB_PATH):
        raise FileNotFoundError("crops_database.json not found")

    with open(CROP_DB_PATH, "r", encoding="utf-8") as f:
        return json.load(f)["crops"]


# ------------------ SCORING HELPERS ------------------

def score_ph_match(soil_ph, ph_range):
    """Score how well soil pH matches crop requirements"""
    soil_ph = float(soil_ph)
    if ph_range[0] <= soil_ph <= ph_range[1]:
        return 100
    elif abs(soil_ph - ph_range[0]) <= 0.5 or abs(soil_ph - ph_range[1]) <= 0.5:
        return 60
    else:
        return 20


def score_npk_match(soil_value, crop_value):
    """Score how well soil NPK matches crop requirements"""
    soil_value = str(soil_value).lower()
    crop_value = str(crop_value).lower()
    
    if soil_value == crop_value:
        return 100
    elif soil_value == "medium":
        return 70 if crop_value in ["low", "high"] else 50
    elif soil_value == "high" and crop_value == "medium":
        return 80
    elif soil_value == "low" and crop_value == "medium":
        return 60
    else:
        return 30


def score_soil_type_match(soil_type, crop_soil_types):
    """Score soil type compatibility"""
    return 100 if soil_type in crop_soil_types else 0


def score_season_match(crop_season):
    """Score based on season (prefer all-season or annual crops)"""
    crop_season = str(crop_season).lower()
    if crop_season in ["all", "annual"]:
        return 100
    else:
        return 70


# ------------------ MAIN RECOMMENDER ------------------

def get_top_crop_recommendations(soil_data=None, sensor_data=None, top_n=5):
    """
    Get top N crop recommendations based on soil profile
    
    Args:
        soil_data: Optional dict with soil profile
        sensor_data: Optional dict with sensor readings (not used currently)
        top_n: Number of top recommendations to return
    
    Returns:
        List of dicts with crop recommendations
    """
    try:
        # Load data
        if soil_data is None:
            soil = load_soil_data()
        else:
            soil = soil_data.get("soil_profile", soil_data)
        
        crops = load_crops()
        recommendations = []
        
        # Score each crop
        for crop in crops:
            # Individual scores
            ph_score = score_ph_match(soil["ph"], crop["ph_range"])
            
            n_score = score_npk_match(soil["nitrogen"], crop["nitrogen"])
            p_score = score_npk_match(soil["phosphorus"], crop["phosphorus"])
            k_score = score_npk_match(soil["potassium"], crop["potassium"])
            npk_score = round((n_score + p_score + k_score) / 3, 2)
            
            soil_type_score = score_soil_type_match(
                soil["soil_type"], crop["soil_type"]
            )
            
            season_score = score_season_match(crop["season"])
            
            # Weighted final score
            final_score = round(
                (ph_score * 0.30) +
                (npk_score * 0.40) +
                (soil_type_score * 0.20) +
                (season_score * 0.10),
                2
            )
            
            recommendations.append({
                "crop": crop["name"],
                "match_percentage": final_score,
                "season": crop["season"],
                "water_need": crop["water_need"]
            })
        
        # Sort by match percentage (highest first)
        recommendations.sort(
            key=lambda x: x["match_percentage"], reverse=True
        )
        
        return recommendations[:top_n]
    
    except FileNotFoundError as e:
        print(f"File not found: {e}")
        return []
    except Exception as e:
        print(f"Error in recommendations: {e}")
        return []


# ------------------ TEST ------------------

if __name__ == "__main__":
    try:
        results = get_top_crop_recommendations(top_n=5)
        print("\n🌾 Top 5 Crop Recommendations:")
        print("-" * 60)
        for idx, crop in enumerate(results, start=1):
            print(f"{idx}. {crop['crop']:15} → {crop['match_percentage']:5.1f}% match")
            print(f"   Season: {crop['season']:10} | Water: {crop['water_need']}")
        print("-" * 60)
    except Exception as e:
        print(f"Error: {e}")