"""
Comprehensive Fertilizer Recommendation System
For Kolhapur Region, Maharashtra
Based on actual crop requirements and locally available fertilizers
"""
import json
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ==================== COMPLETE FERTILIZER DATABASE (MAHARASHTRA) ====================
FERTILIZER_DATABASE = {
    # === NITROGEN FERTILIZERS ===
    "Urea": {
        "n_content": 46, "p_content": 0, "k_content": 0,
        "price_per_kg": 6.5,
        "description": "Most common nitrogen fertilizer in Maharashtra"
    },
    "Ammonium_Sulphate": {
        "n_content": 21, "p_content": 0, "k_content": 0,
        "price_per_kg": 10,
        "description": "Nitrogen with sulphur - good for sugarcane"
    },
    "Calcium_Ammonium_Nitrate": {
        "n_content": 25, "p_content": 0, "k_content": 0,
        "price_per_kg": 12,
        "description": "CAN - provides nitrogen and calcium"
    },
    
    # === PHOSPHORUS FERTILIZERS ===
    "DAP": {
        "n_content": 18, "p_content": 46, "k_content": 0,
        "price_per_kg": 28,
        "description": "Di-Ammonium Phosphate - most popular P fertilizer"
    },
    "SSP": {
        "n_content": 0, "p_content": 16, "k_content": 0,
        "price_per_kg": 9,
        "description": "Single Super Phosphate - cheap P source with sulphur"
    },
    "Rock_Phosphate": {
        "n_content": 0, "p_content": 30, "k_content": 0,
        "price_per_kg": 7,
        "description": "Natural phosphate - slow release"
    },
    
    # === POTASSIUM FERTILIZERS ===
    "MOP": {
        "n_content": 0, "p_content": 0, "k_content": 60,
        "price_per_kg": 19,
        "description": "Muriate of Potash - most common K fertilizer"
    },
    "SOP": {
        "n_content": 0, "p_content": 0, "k_content": 50,
        "price_per_kg": 25,
        "description": "Sulphate of Potash - premium K source"
    },
    
    # === NPK COMPLEX FERTILIZERS (VERY POPULAR IN MAHARASHTRA) ===
    "NPK_10_26_26": {
        "n_content": 10, "p_content": 26, "k_content": 26,
        "price_per_kg": 25,
        "description": "Popular complex for sugarcane and cotton"
    },
    "NPK_12_32_16": {
        "n_content": 12, "p_content": 32, "k_content": 16,
        "price_per_kg": 27,
        "description": "High phosphorus complex"
    },
    "NPK_19_19_19": {
        "n_content": 19, "p_content": 19, "k_content": 19,
        "price_per_kg": 28,
        "description": "Balanced NPK for all crops"
    },
    "NPK_20_20_0_13S": {
        "n_content": 20, "p_content": 20, "k_content": 0,
        "price_per_kg": 22,
        "description": "NP fertilizer with sulphur"
    },
    "NPK_15_15_15": {
        "n_content": 15, "p_content": 15, "k_content": 15,
        "price_per_kg": 24,
        "description": "Balanced fertilizer for vegetables"
    },
    
    # === ORGANIC FERTILIZERS (POPULAR IN MAHARASHTRA) ===
    "FYM": {
        "n_content": 0.5, "p_content": 0.2, "k_content": 0.5,
        "price_per_kg": 2,
        "description": "Farm Yard Manure - organic base"
    },
    "Vermicompost": {
        "n_content": 1.5, "p_content": 1.0, "k_content": 1.5,
        "price_per_kg": 4,
        "description": "Enriched organic fertilizer"
    },
    "Neem_Cake": {
        "n_content": 5, "p_content": 1, "k_content": 1.4,
        "price_per_kg": 15,
        "description": "Organic fertilizer with pest control properties"
    },
    
    # === MICRONUTRIENT FERTILIZERS ===
    "Zinc_Sulphate": {
        "n_content": 0, "p_content": 0, "k_content": 0,
        "price_per_kg": 45,
        "description": "Zinc for deficiency correction - 10kg/ha"
    },
    "Boron": {
        "n_content": 0, "p_content": 0, "k_content": 0,
        "price_per_kg": 120,
        "description": "Boron for flowering crops - 5kg/ha"
    },
    "Ferrous_Sulphate": {
        "n_content": 0, "p_content": 0, "k_content": 0,
        "price_per_kg": 25,
        "description": "Iron for chlorosis - 25kg/ha"
    }
}

# ==================== COMPLETE CROP NUTRIENT REQUIREMENTS (kg/ha) ====================
# Based on Maharashtra Agricultural University research & ICAR guidelines
CROP_REQUIREMENTS = {
    # === MAJOR CASH CROPS ===
    "Sugarcane": {"N": 250, "P": 115, "K": 112, "organic": 25000, "zinc": 25, "season_note": "Apply in splits"},
    "Cotton": {"N": 120, "P": 60, "K": 60, "organic": 10000, "boron": 5, "season_note": "Apply at flowering"},
    
    # === CEREALS ===
    "Rice": {"N": 120, "P": 60, "K": 40, "organic": 10000, "zinc": 25, "season_note": "Split application"},
    "Wheat": {"N": 120, "P": 60, "K": 40, "organic": 10000, "zinc": 20, "season_note": "Basal + top dressing"},
    "Maize": {"N": 120, "P": 60, "K": 40, "organic": 10000, "zinc": 20, "season_note": "Split application"},
    "Jowar": {"N": 80, "P": 40, "K": 40, "organic": 8000, "season_note": "Drought tolerant"},
    "Bajra": {"N": 80, "P": 40, "K": 20, "organic": 6000, "season_note": "Low input crop"},
    
    # === PULSES ===
    "Soybean": {"N": 30, "P": 80, "K": 40, "organic": 8000, "season_note": "Fixes own nitrogen"},
    "Groundnut": {"N": 25, "P": 50, "K": 75, "organic": 10000, "season_note": "High K requirement"},
    "Chickpea": {"N": 20, "P": 40, "K": 20, "organic": 8000, "season_note": "Low fertilizer need"},
    "Pigeon Pea": {"N": 25, "P": 50, "K": 25, "organic": 8000, "season_note": "Nitrogen fixer"},
    "Green Gram": {"N": 20, "P": 40, "K": 20, "organic": 6000, "season_note": "Short duration"},
    "Black Gram": {"N": 20, "P": 40, "K": 20, "organic": 6000, "season_note": "Short duration"},
    "Cowpea": {"N": 20, "P": 40, "K": 20, "organic": 6000, "season_note": "Drought tolerant"},
    "Cluster Bean": {"N": 20, "P": 40, "K": 30, "organic": 6000, "season_note": "Arid zone crop"},
    "French Bean": {"N": 25, "P": 50, "K": 50, "organic": 8000, "season_note": "High value crop"},
    
    # === OILSEEDS ===
    "Sunflower": {"N": 60, "P": 60, "K": 40, "organic": 8000, "boron": 5, "season_note": "Boron critical"},
    "Safflower": {"N": 60, "P": 30, "K": 30, "organic": 6000, "season_note": "Drought tolerant"},
    
    # === VEGETABLES - HIGH VALUE ===
    "Onion": {"N": 100, "P": 50, "K": 100, "organic": 15000, "season_note": "Heavy feeder"},
    "Tomato": {"N": 120, "P": 80, "K": 100, "organic": 20000, "season_note": "Continuous feeding"},
    "Chilli": {"N": 150, "P": 75, "K": 75, "organic": 15000, "season_note": "Long duration"},
    "Brinjal": {"N": 120, "P": 60, "K": 80, "organic": 15000, "season_note": "Heavy feeder"},
    "Cabbage": {"N": 150, "P": 75, "K": 100, "organic": 20000, "season_note": "High N requirement"},
    "Cauliflower": {"N": 150, "P": 75, "K": 100, "organic": 20000, "boron": 5, "season_note": "Boron essential"},
    "Potato": {"N": 120, "P": 80, "K": 120, "organic": 20000, "season_note": "High K for quality"},
    "Sweet Potato": {"N": 50, "P": 50, "K": 100, "organic": 10000, "season_note": "High K essential"},
    "Carrot": {"N": 100, "P": 50, "K": 75, "organic": 15000, "season_note": "Root development"},
    "Radish": {"N": 80, "P": 50, "K": 50, "organic": 12000, "season_note": "Quick growing"},
    "Beetroot": {"N": 100, "P": 50, "K": 75, "organic": 15000, "boron": 3, "season_note": "Boron for quality"},
    "Lady Finger": {"N": 80, "P": 50, "K": 50, "organic": 10000, "season_note": "Moderate feeder"},
    
    # === CUCURBITS ===
    "Bitter Gourd": {"N": 100, "P": 50, "K": 75, "organic": 15000, "season_note": "Vine crop"},
    "Bottle Gourd": {"N": 100, "P": 50, "K": 75, "organic": 15000, "season_note": "Heavy feeder"},
    "Ridge Gourd": {"N": 100, "P": 50, "K": 75, "organic": 15000, "season_note": "Vine crop"},
    "Cucumber": {"N": 120, "P": 60, "K": 80, "organic": 15000, "season_note": "Quick growing"},
    "Pumpkin": {"N": 100, "P": 50, "K": 75, "organic": 15000, "season_note": "Long vines"},
    "Watermelon": {"N": 100, "P": 60, "K": 100, "organic": 15000, "season_note": "High K for sweetness"},
    "Muskmelon": {"N": 100, "P": 60, "K": 100, "organic": 15000, "season_note": "High K essential"},
    
    # === FRUITS ===
    "Papaya": {"N": 200, "P": 200, "K": 400, "organic": 20000, "season_note": "Heavy feeder - per year"},
    "Banana": {"N": 200, "P": 60, "K": 300, "organic": 25000, "season_note": "Very high K need"},
    "Mango": {"N": 500, "P": 250, "K": 500, "organic": 50000, "season_note": "Per tree per year"},
    "Guava": {"N": 300, "P": 150, "K": 300, "organic": 40000, "season_note": "Per tree per year"},
    "Pomegranate": {"N": 250, "P": 125, "K": 250, "organic": 30000, "season_note": "Per tree per year"},
    "Custard Apple": {"N": 200, "P": 100, "K": 200, "organic": 30000, "season_note": "Low maintenance"},
    "Sweet Orange": {"N": 400, "P": 200, "K": 400, "organic": 40000, "season_note": "Per tree per year"},
    "Lime": {"N": 300, "P": 150, "K": 300, "organic": 35000, "season_note": "Per tree per year"},
    
    # === PLANTATION CROPS ===
    "Cashew": {"N": 500, "P": 250, "K": 500, "organic": 50000, "season_note": "Per tree per year"},
    "Coconut": {"N": 600, "P": 300, "K": 1200, "organic": 50000, "season_note": "Very high K - per palm"},
    "Arecanut": {"N": 100, "P": 40, "K": 140, "organic": 40000, "season_note": "Per palm per year"},
    "Black Pepper": {"N": 50, "P": 50, "K": 100, "organic": 10000, "season_note": "Per vine per year"},
    
    # === SPICES ===
    "Turmeric": {"N": 60, "P": 50, "K": 120, "organic": 25000, "season_note": "High K for rhizome"},
    "Ginger": {"N": 75, "P": 50, "K": 50, "organic": 30000, "season_note": "Heavy organic matter"},
    "Garlic": {"N": 100, "P": 50, "K": 100, "organic": 15000, "season_note": "Moderate feeder"},
    "Coriander": {"N": 40, "P": 30, "K": 20, "organic": 10000, "season_note": "Low requirement"},
    "Fenugreek": {"N": 25, "P": 25, "K": 25, "organic": 8000, "season_note": "Nitrogen fixer"},
    
    # === LEAFY VEGETABLES ===
    "Spinach": {"N": 120, "P": 50, "K": 50, "organic": 20000, "season_note": "High N for leaves"},
    "Amaranth": {"N": 80, "P": 40, "K": 40, "organic": 15000, "season_note": "Quick growing"}
}

# ==================== SOIL LEVEL DEFINITIONS (kg/ha) ====================
SOIL_LEVELS = {
    "Low": {"N": 140, "P": 6, "K": 140},
    "Medium": {"N": 420, "P": 19, "K": 420},
    "High": {"N": 700, "P": 37, "K": 700}
}

# ==================== PH MANAGEMENT ====================
def get_ph_recommendations(ph):
    """Get pH management recommendations"""
    recs = []
    if ph < 5.5:
        lime = (6.5 - ph) * 2000
        recs.append({
            "product": "Agricultural Lime / Dolomite",
            "quantity": f"{lime:.0f} kg/ha",
            "price_estimate": f"₹{lime*3:.0f}",
            "timing": "Apply 2-3 months before sowing",
            "reason": f"Soil too acidic (pH {ph})"
        })
    elif ph > 8.0:
        gypsum = (ph - 7.0) * 1000
        recs.append({
            "product": "Gypsum",
            "quantity": f"{gypsum:.0f} kg/ha",
            "price_estimate": f"₹{gypsum*5:.0f}",
            "timing": "Apply before planting",
            "reason": f"Soil too alkaline (pH {ph})"
        })
    else:
        recs.append({
            "product": "No pH adjustment needed",
            "quantity": "-",
            "price_estimate": "₹0",
            "timing": "-",
            "reason": f"pH {ph} is optimal (5.5-8.0)"
        })
    return recs

# ==================== SMART FERTILIZER SELECTION ====================
def select_best_fertilizers(n_deficit, p_deficit, k_deficit, crop, area_ha):
    """Select most economical and practical fertilizer combination"""
    recommendations = []
    total_cost = 0
    
    # Strategy 1: Use complex fertilizer if all nutrients are deficient
    if n_deficit > 0 and p_deficit > 0 and k_deficit > 0:
        # Use NPK 19:19:19 as base
        complex_qty = min(
            n_deficit / (FERTILIZER_DATABASE["NPK_19_19_19"]["n_content"] / 100),
            p_deficit / (FERTILIZER_DATABASE["NPK_19_19_19"]["p_content"] / 100),
            k_deficit / (FERTILIZER_DATABASE["NPK_19_19_19"]["k_content"] / 100)
        ) * area_ha
        
        complex_cost = complex_qty * FERTILIZER_DATABASE["NPK_19_19_19"]["price_per_kg"]
        
        # Nutrients provided by complex
        n_from_complex = complex_qty * (FERTILIZER_DATABASE["NPK_19_19_19"]["n_content"] / 100)
        p_from_complex = complex_qty * (FERTILIZER_DATABASE["NPK_19_19_19"]["p_content"] / 100)
        k_from_complex = complex_qty * (FERTILIZER_DATABASE["NPK_19_19_19"]["k_content"] / 100)
        
        recommendations.append({
            "name": "NPK Complex (19:19:19)",
            "purpose": "Balanced Base Fertilizer",
            "nutrient_provided": f"N: {n_from_complex:.1f}kg, P: {p_from_complex:.1f}kg, K: {k_from_complex:.1f}kg",
            "quantity": f"{complex_qty:.1f}",
            "unit": "kg",
            "timing": "Apply as basal dose at sowing/planting",
            "cost": round(complex_cost),
            "application_method": "Broadcast and incorporate into soil"
        })
        total_cost += complex_cost
        
        # Update remaining deficits
        n_deficit = max(0, n_deficit - n_from_complex / area_ha)
        p_deficit = max(0, p_deficit - p_from_complex / area_ha)
        k_deficit = max(0, k_deficit - k_from_complex / area_ha)
    
    # Strategy 2: Top up remaining Nitrogen
    if n_deficit > 10:
        urea_qty = (n_deficit * area_ha / (FERTILIZER_DATABASE["Urea"]["n_content"] / 100))
        urea_cost = urea_qty * FERTILIZER_DATABASE["Urea"]["price_per_kg"]
        
        recommendations.append({
            "name": "Urea",
            "purpose": "Nitrogen Top-up",
            "nutrient_provided": f"{n_deficit * area_ha:.1f} kg N",
            "quantity": f"{urea_qty:.1f}",
            "unit": "kg",
            "timing": "Split into 2-3 doses: at 20, 40, 60 days after sowing",
            "cost": round(urea_cost),
            "application_method": "Side dressing or top dressing with irrigation"
        })
        total_cost += urea_cost
    
    # Strategy 3: Top up remaining Phosphorus
    if p_deficit > 5:
        # Choose between DAP and SSP based on cost-effectiveness
        dap_qty = (p_deficit * area_ha / (FERTILIZER_DATABASE["DAP"]["p_content"] / 100))
        dap_cost = dap_qty * FERTILIZER_DATABASE["DAP"]["price_per_kg"]
        
        ssp_qty = (p_deficit * area_ha / (FERTILIZER_DATABASE["SSP"]["p_content"] / 100))
        ssp_cost = ssp_qty * FERTILIZER_DATABASE["SSP"]["price_per_kg"]
        
        if dap_cost < ssp_cost * 1.2:  # DAP within 20% cost is preferred for quality
            recommendations.append({
                "name": "DAP (Di-Ammonium Phosphate)",
                "purpose": "Phosphorus Top-up",
                "nutrient_provided": f"{p_deficit * area_ha:.1f} kg P",
                "quantity": f"{dap_qty:.1f}",
                "unit": "kg",
                "timing": "Apply full dose at sowing time",
                "cost": round(dap_cost),
                "application_method": "Band placement 5cm below seed"
            })
            total_cost += dap_cost
        else:
            recommendations.append({
                "name": "SSP (Single Super Phosphate)",
                "purpose": "Phosphorus Top-up (with Sulphur benefit)",
                "nutrient_provided": f"{p_deficit * area_ha:.1f} kg P + Sulphur",
                "quantity": f"{ssp_qty:.1f}",
                "unit": "kg",
                "timing": "Apply full dose at sowing time",
                "cost": round(ssp_cost),
                "application_method": "Broadcast and mix with soil"
            })
            total_cost += ssp_cost
    
    # Strategy 4: Top up remaining Potassium
    if k_deficit > 10:
        mop_qty = (k_deficit * area_ha / (FERTILIZER_DATABASE["MOP"]["k_content"] / 100))
        mop_cost = mop_qty * FERTILIZER_DATABASE["MOP"]["price_per_kg"]
        
        recommendations.append({
            "name": "MOP (Muriate of Potash)",
            "purpose": "Potassium Top-up",
            "nutrient_provided": f"{k_deficit * area_ha:.1f} kg K",
            "quantity": f"{mop_qty:.1f}",
            "unit": "kg",
            "timing": "Apply 50% at sowing, 50% at flowering/fruiting",
            "cost": round(mop_cost),
            "application_method": "Broadcast or side dressing"
        })
        total_cost += mop_cost
    
    # Strategy 5: Add organic manure (always recommended)
    if crop in CROP_REQUIREMENTS and "organic" in CROP_REQUIREMENTS[crop]:
        organic_qty = CROP_REQUIREMENTS[crop]["organic"] * area_ha / 1000  # Convert to tons
        organic_cost = organic_qty * 1000 * FERTILIZER_DATABASE["FYM"]["price_per_kg"]
        
        recommendations.append({
            "name": "FYM / Vermicompost",
            "purpose": "Organic Matter & Soil Health",
            "nutrient_provided": "Improves soil structure, microbes, water holding",
            "quantity": f"{organic_qty:.1f}",
            "unit": "tons",
            "timing": "Apply 3-4 weeks before sowing",
            "cost": round(organic_cost),
            "application_method": "Broadcast and incorporate deeply"
        })
        total_cost += organic_cost
    
    # Strategy 6: Micronutrients if specified
    if crop in CROP_REQUIREMENTS:
        if "zinc" in CROP_REQUIREMENTS[crop]:
            zinc_qty = 10 * area_ha  # 10 kg/ha standard
            zinc_cost = zinc_qty * FERTILIZER_DATABASE["Zinc_Sulphate"]["price_per_kg"]
            recommendations.append({
                "name": "Zinc Sulphate",
                "purpose": "Micronutrient - Zinc",
                "nutrient_provided": "Prevents white bud, khaira disease",
                "quantity": f"{zinc_qty:.1f}",
                "unit": "kg",
                "timing": "Apply once at sowing or spray 0.5% solution",
                "cost": round(zinc_cost),
                "application_method": "Soil application or foliar spray"
            })
            total_cost += zinc_cost
        
        if "boron" in CROP_REQUIREMENTS[crop]:
            boron_qty = 5 * area_ha  # 5 kg/ha standard
            boron_cost = boron_qty * FERTILIZER_DATABASE["Boron"]["price_per_kg"]
            recommendations.append({
                "name": "Borax / Boron",
                "purpose": "Micronutrient - Boron",
                "nutrient_provided": "Essential for flowering and seed formation",
                "quantity": f"{boron_qty:.1f}",
                "unit": "kg",
                "timing": "Apply at flower initiation",
                "cost": round(boron_cost),
                "application_method": "Soil application or 0.2% foliar spray"
            })
            total_cost += boron_cost
    
    return recommendations, total_cost

# ==================== MAIN RECOMMENDATION ENGINE ====================
def calculate_fertilizer_needs(crop, soil_n, soil_p, soil_k, ph, area_acres):
    """Calculate comprehensive fertilizer recommendations"""
    
    area_ha = area_acres * 0.4047
    
    if crop not in CROP_REQUIREMENTS:
        return {"error": f"Crop '{crop}' not found. Available: {', '.join(list(CROP_REQUIREMENTS.keys())[:10])}..."}
    
    crop_needs = CROP_REQUIREMENTS[crop]
    soil_available = {
        "N": SOIL_LEVELS[soil_n]["N"],
        "P": SOIL_LEVELS[soil_p]["P"],
        "K": SOIL_LEVELS[soil_k]["K"]
    }
    
    # Calculate deficiency
    deficiency = {
        "N": max(0, crop_needs["N"] - soil_available["N"]),
        "P": max(0, crop_needs["P"] - soil_available["P"]),
        "K": max(0, crop_needs["K"] - soil_available["K"])
    }
    
    # Get best fertilizer combination
    recommendations, total_cost = select_best_fertilizers(
        deficiency["N"], deficiency["P"], deficiency["K"], crop, area_ha
    )
    
    # pH management
    ph_recs = get_ph_recommendations(ph)
    
    # Add pH adjustment cost
    for ph_rec in ph_recs:
        if "₹" in ph_rec["price_estimate"]:
            try:
                ph_cost = int(ph_rec["price_estimate"].replace("₹", ""))
                total_cost += ph_cost
            except:
                pass
    
    response = {
        "crop": crop,
        "area_acres": area_acres,
        "area_hectares": round(area_ha, 2),
        "soil_status": {
            "nitrogen": soil_n,
            "phosphorus": soil_p,
            "potassium": soil_k,
            "ph": ph
        },
        "crop_requirements": {
            "nitrogen_kg_per_ha": crop_needs["N"],
            "phosphorus_kg_per_ha": crop_needs["P"],
            "potassium_kg_per_ha": crop_needs["K"],
            "organic_kg_per_ha": crop_needs.get("organic", 0),
            "season_note": crop_needs.get("season_note", "")
        },
        "nutrient_deficiency": {
            "nitrogen_kg": round(deficiency["N"] * area_ha, 1),
            "phosphorus_kg": round(deficiency["P"] * area_ha, 1),
            "potassium_kg": round(deficiency["K"] * area_ha, 1)
        },
        "fertilizer_recommendations": recommendations,
        "ph_management": ph_recs,
        "total_cost": round(total_cost),
        "cost_per_acre": round(total_cost / area_acres),
        "notes": [
            "Prices are approximate (as of January 2026) and vary by brand/location",
            "Apply fertilizers based on crop growth stage for best results",
            "Always water immediately after fertilizer application",
            "Avoid over-fertilization - it harms crops and wastes money",
            "Do soil testing every year for accurate recommendations",
            "Consider soil moisture before fertilizer application",
            "Store fertilizers in dry place away from sunlight"
        ],
        "generated_on": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    return response

# ==================== API FUNCTION ====================
def get_fertilizer_recommendations(data):
    """Main function called from Flask API"""
    try:
        result = calculate_fertilizer_needs(
            crop=data["crop"],
            soil_n=data["nitrogen"],
            soil_p=data["phosphorus"],
            soil_k=data["potassium"],
            ph=data["ph"],
            area_acres=data["area"]
        )
        return result
    except Exception as e:
        return {"error": str(e)}

# ==================== TEST & EXECUTION ====================
if __name__ == "__main__":
    test_data = {
        "crop": "Sugarcane",
        "soil_type": "Black",   # currently informational, not used in logic
        "ph": 6.8,
        "nitrogen": "Low",
        "phosphorus": "Medium",
        "potassium": "Low",
        "area": 2.0  # acres
    }

    print("\n=== FERTILIZER RECOMMENDATION RESULT ===\n")
    result = get_fertilizer_recommendations(test_data)
    print(json.dumps(result, indent=4))
