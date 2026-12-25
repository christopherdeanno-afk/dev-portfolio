#!/usr/bin/env python3
"""
Generate nutrient profiles per 100g with PLACEHOLDERS.
Includes all 35 nutrients PLUS the 5 priority fatty acids.

NOTE: These are reasonable estimates based on food categories.
Run usda_data_fetcher.py to backfill with REAL USDA data.
"""

import csv
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"

# Nutrient column definitions
NUTRIENT_COLUMNS = [
    # Energy and macros
    'kcal', 'protein_g', 'fat_g', 'carbs_g', 'fiber_g', 'sugar_g',
    
    # Minerals
    'sodium_mg', 'potassium_mg', 'calcium_mg', 'magnesium_mg', 'phosphorus_mg',
    'iron_mg', 'zinc_mg', 'copper_mg', 'manganese_mg', 'selenium_mcg',
    
    # Vitamins
    'vit_a_mcg_rae', 'vit_c_mg', 'vit_d_mcg', 'vit_e_mg', 'vit_k_mcg',
    'thiamin_mg', 'riboflavin_mg', 'niacin_mg', 'vit_b6_mg', 'folate_mcg',
    'vit_b12_mcg', 'choline_mg',
    
    # Lipid details
    'cholesterol_mg', 'sat_fat_g', 'mono_fat_g', 'poly_fat_g', 'omega3_g', 'omega6_g',
    
    # ⭐ YOUR 5 PRIORITY FATTY ACIDS ⭐
    'stearic_acid_g',      # C18:0 - Mitochondrial fusion (beef tallow, cocoa)
    'butyric_acid_g',      # C4:0 - Gut health (butter, cheese)
    'epa_g',               # C20:5 n-3 - Anti-inflammatory (fish)
    'dha_g',               # C22:6 n-3 - Brain health (fish)
    'oleic_acid_g',        # C18:1 n-9 - Stable MUFA (olive oil, pork lard)
    'linoleic_acid_g',     # C18:2 n-6 - TRACK TO AVOID (seed oils)
]

def estimate_nutrients_for_food(food_id, canonical_name, category):
    """Generate reasonable nutrient estimates based on food category"""
    
    nutrients = {
        'food_id': food_id,
        # Initialize all nutrients to None (will set specific ones below)
        **{col: None for col in NUTRIENT_COLUMNS}
    }
    
    name_lower = canonical_name.lower()
    
    # ===== BEEF PRODUCTS =====
    if category == "Beef Products":
        if "ground" in name_lower:
            # Ground beef 80/20
            nutrients.update({
                'kcal': 254, 'protein_g': 17.2, 'fat_g': 20.0, 'carbs_g': 0.0, 'fiber_g': 0.0,
                'sugar_g': 0.0, 'sodium_mg': 66, 'potassium_mg': 270, 'calcium_mg': 18,
                'iron_mg': 2.0, 'zinc_mg': 4.8, 'selenium_mcg': 14.2, 'vit_b12_mcg': 2.1,
                'choline_mg': 67, 'cholesterol_mg': 70, 'sat_fat_g': 7.9, 'mono_fat_g': 8.8,
                'poly_fat_g': 0.8, 'omega3_g': 0.04, 'omega6_g': 0.6,
                # STEARIC ACID - HIGH in beef!
                'stearic_acid_g': 3.2,  # ~16% of total fat
                'butyric_acid_g': 0.0,
                'epa_g': 0.0, 'dha_g': 0.0,
                'oleic_acid_g': 7.5,
                'linoleic_acid_g': 0.5,  # Low - good!
            })
        elif "ribeye" in name_lower or "sirloin" in name_lower:
            nutrients.update({
                'kcal': 210, 'protein_g': 20.1, 'fat_g': 14.0, 'carbs_g': 0.0, 'fiber_g': 0.0,
                'iron_mg': 2.2, 'zinc_mg': 5.2, 'vit_b12_mcg': 2.5, 'cholesterol_mg': 65,
                'sat_fat_g': 5.5, 'stearic_acid_g': 2.4, 'oleic_acid_g': 6.2,
                'linoleic_acid_g': 0.4,
            })
    
    # ===== PORK PRODUCTS =====
    elif category == "Pork Products":
        if "bacon" in name_lower:
            nutrients.update({
                'kcal': 541, 'protein_g': 37.0, 'fat_g': 42.0, 'carbs_g': 1.4, 'sodium_mg': 1717,
                'sat_fat_g': 14.0, 'mono_fat_g': 19.0, 'cholesterol_mg': 110,
                'stearic_acid_g': 5.8, 'oleic_acid_g': 16.5, 'linoleic_acid_g': 6.2,
            })
        else:
            # Pork loin - HIGH OLEIC ACID
            nutrients.update({
                'kcal': 143, 'protein_g': 20.0, 'fat_g': 6.5, 'carbs_g': 0.0,
                'sat_fat_g': 2.3, 'mono_fat_g': 2.9, 'poly_fat_g': 0.7,
                'stearic_acid_g': 0.9, 'oleic_acid_g': 2.7,  # Pork is known for oleic acid
                'linoleic_acid_g': 0.6,
            })
    
    # ===== POULTRY PRODUCTS =====
    elif category == "Poultry Products":
        if "chicken, breast" in name_lower:
            nutrients.update({
                'kcal': 120, 'protein_g': 22.5, 'fat_g': 2.6, 'carbs_g': 0.0,
                'sat_fat_g': 0.7, 'mono_fat_g': 0.9, 'poly_fat_g': 0.6,
                'stearic_acid_g': 0.2, 'oleic_acid_g': 0.8, 'linoleic_acid_g': 0.5,
            })
        else:
            nutrients.update({
                'kcal': 172, 'protein_g': 19.0, 'fat_g': 10.0, 'carbs_g': 0.0,
                'sat_fat_g': 2.7, 'mono_fat_g': 3.8, 'poly_fat_g': 2.2,
                'oleic_acid_g': 3.5, 'linoleic_acid_g': 1.9,
            })
    
    # ===== FISH AND SEAFOOD (EPA/DHA PRIORITY!) =====
    elif category == "Finfish and Shellfish":
        if "salmon" in name_lower or "mackerel" in name_lower:
            # HIGH EPA and DHA!
            nutrients.update({
                'kcal': 142, 'protein_g': 19.8, 'fat_g': 6.3, 'carbs_g': 0.0,
                'sat_fat_g': 0.9, 'mono_fat_g': 2.1, 'poly_fat_g': 2.5,
                'omega3_g': 2.2,  # High omega-3
                'omega6_g': 0.2,
                # ⭐ EPA and DHA - MITOCHONDRIAL HEALTH
                'epa_g': 0.59,  # Salmon is excellent source
                'dha_g': 1.1,   # Even higher DHA
                'oleic_acid_g': 1.8,
                'linoleic_acid_g': 0.15,  # Low - excellent
            })
        elif "sardines" in name_lower:
            nutrients.update({
                'kcal': 208, 'protein_g': 24.6, 'fat_g': 11.5, 'omega3_g': 1.48,
                'epa_g': 0.5, 'dha_g': 0.8, 'linoleic_acid_g': 0.2,
            })
        elif "tuna" in name_lower:
            nutrients.update({
                'kcal': 144, 'protein_g': 23.3, 'fat_g': 4.9, 'omega3_g': 1.3,
                'epa_g': 0.28, 'dha_g': 0.95, 'linoleic_acid_g': 0.1,
            })
        else:
            # Generic white fish (low omega-3)
            nutrients.update({
                'kcal': 90, 'protein_g': 19.0, 'fat_g': 1.2, 'omega3_g': 0.2,
                'epa_g': 0.05, 'dha_g': 0.12,
            })
    
    # ===== DAIRY AND EGGS =====
    elif category == "Dairy and Egg Products":
        if "butter" in name_lower and "peanut" not in name_lower:
            # BUTTER - HIGH BUTYRIC ACID!
            nutrients.update({
                'kcal': 717, 'protein_g': 0.9, 'fat_g': 81.1, 'carbs_g': 0.1,
                'sodium_mg': 643 if "salted" in name_lower else 11,
                'sat_fat_g': 51.4, 'mono_fat_g': 21.0, 'poly_fat_g': 3.0,
                'cholesterol_mg': 215,
                # ⭐ BUTYRIC ACID - GUT HEALTH!
                'butyric_acid_g': 3.2,  # ~4% of butter fat
                'stearic_acid_g': 10.2,
                'oleic_acid_g': 18.5,
                'linoleic_acid_g': 2.7,
            })
        elif "cheese" in name_lower:
            # Cheese also has butyric acid
            nutrients.update({
                'kcal': 403, 'protein_g': 25.0, 'fat_g': 33.1, 'carbs_g': 1.3,
                'calcium_mg': 721, 'sodium_mg': 621,
                'sat_fat_g': 21.1, 'cholesterol_mg': 105,
                'butyric_acid_g': 1.1,  # Lower than butter but still present
                'stearic_acid_g': 6.5,
                'oleic_acid_g': 8.9,
                'linoleic_acid_g': 0.9,
            })
        elif "egg" in name_lower:
            nutrients.update({
                'kcal': 143, 'protein_g': 12.6, 'fat_g': 9.5, 'carbs_g': 0.7,
                'choline_mg': 294, 'cholesterol_mg': 373, 'vit_d_mcg': 2.0,
                'sat_fat_g': 3.1, 'oleic_acid_g': 3.8, 'linoleic_acid_g': 1.4,
            })
        elif "milk" in name_lower and "whole" in name_lower:
            nutrients.update({
                'kcal': 61, 'protein_g': 3.2, 'fat_g': 3.3, 'carbs_g': 4.8,
                'calcium_mg': 113, 'butyric_acid_g': 0.1,
            })
    
    # ===== FATS AND OILS (CRITICAL!) =====
    elif category == "Fats and Oils":
        if "beef tallow" in name_lower or "suet" in name_lower:
            # TALLOW - VERY HIGH STEARIC ACID
            nutrients.update({
                'kcal': 902, 'protein_g': 0.0, 'fat_g': 100.0, 'carbs_g': 0.0,
                'sat_fat_g': 49.8, 'mono_fat_g': 41.8, 'poly_fat_g': 4.0,
                # ⭐ STEARIC ACID - PEAK SOURCE!
                'stearic_acid_g': 19.4,  # ~20% of total fat
                'oleic_acid_g': 36.0,
                'linoleic_acid_g': 3.1,  # Relatively low
            })
        elif "lard" in name_lower:
            # LARD - HIGH OLEIC ACID (like olive oil!)
            nutrients.update({
                'kcal': 902, 'protein_g': 0.0, 'fat_g': 100.0, 'carbs_g': 0.0,
                'sat_fat_g': 39.2, 'mono_fat_g': 45.1, 'poly_fat_g': 11.2,
                'stearic_acid_g': 13.5,
                # ⭐ OLEIC ACID - HIGH like olive oil
                'oleic_acid_g': 41.2,
                'linoleic_acid_g': 10.2,
            })
        elif "olive oil" in name_lower:
            # OLIVE OIL - OLEIC ACID KING
            nutrients.update({
                'kcal': 884, 'protein_g': 0.0, 'fat_g': 100.0, 'carbs_g': 0.0,
                'sat_fat_g': 13.8, 'mono_fat_g': 73.0, 'poly_fat_g': 10.5,
                'stearic_acid_g': 2.5,
                # ⭐ OLEIC ACID - PEAK SOURCE
                'oleic_acid_g': 71.3,  # Highest natural source
                'linoleic_acid_g': 9.8,
            })
        elif "coconut oil" in name_lower:
            nutrients.update({
                'kcal': 862, 'fat_g': 100.0, 'sat_fat_g': 82.5, 'mono_fat_g': 6.3,
                'stearic_acid_g': 2.8, 'oleic_acid_g': 5.8, 'linoleic_acid_g': 1.8,
            })
        elif "soybean oil" in name_lower:
            # SEED OIL - HIGH LINOLEIC (AVOID!)
            nutrients.update({
                'kcal': 884, 'fat_g': 100.0, 'sat_fat_g': 15.7, 'poly_fat_g': 57.7,
                # ⚠️ LINOLEIC ACID - VERY HIGH
                'linoleic_acid_g': 51.0,  # 51%! Oxidation risk
                'oleic_acid_g': 23.3,
                'omega6_g': 51.0,
            })
        elif "canola oil" in name_lower:
            nutrients.update({
                'kcal': 884, 'fat_g': 100.0, 'sat_fat_g': 7.4, 'mono_fat_g': 63.3,
                'oleic_acid_g': 61.2, 'linoleic_acid_g': 18.6,  # Lower but still significant
            })
        elif "corn oil" in name_lower or "sunflower oil" in name_lower:
            nutrients.update({
                'kcal': 884, 'fat_g': 100.0, 'poly_fat_g': 54.5,
                'linoleic_acid_g': 53.2,  # VERY HIGH
                'oleic_acid_g': 27.3,
            })
    
    # ===== VEGETABLES =====
    elif category == "Vegetables and Vegetable Products":
        nutrients.update({
            'kcal': 30, 'protein_g': 2.0, 'fat_g': 0.4, 'carbs_g': 5.0,
            'fiber_g': 2.2, 'vit_c_mg': 28, 'vit_k_mcg': 145,
            'calcium_mg': 30, 'iron_mg': 0.8,
        })
    
    # ===== FRUITS =====
    elif category == "Fruits and Fruit Juices":
        nutrients.update({
            'kcal': 52, 'protein_g': 0.3, 'fat_g': 0.2, 'carbs_g': 14.0,
            'fiber_g': 2.4, 'sugar_g': 10.0, 'vit_c_mg': 5,
        })
    
    # ===== GRAINS =====
    elif category == "Cereal Grains and Pasta":
        nutrients.update({
            'kcal': 130, 'protein_g': 4.0, 'fat_g': 0.5, 'carbs_g': 28.0,
            'fiber_g': 1.0,
        })
    
    # ===== NUTS =====
    elif category == "Nut and Seed Products":
        nutrients.update({
            'kcal': 579, 'protein_g': 21.2, 'fat_g': 49.9, 'carbs_g': 21.6,
            'fiber_g': 12.5, 'mono_fat_g': 31.6, 'poly_fat_g': 12.3,
            'oleic_acid_g': 30.9, 'linoleic_acid_g': 12.1,
        })
    
    # Default for everything else
    else:
        nutrients.update({
            'kcal': 150, 'protein_g': 5.0, 'fat_g': 5.0, 'carbs_g': 20.0,
        })
    
    return nutrients

def main():
    # Read foods.csv
    foods_file = DATA_DIR / "foods.csv"
    nutrients_file = DATA_DIR / "food_nutrients_per_100g.csv"
    
    all_nutrients = []
    
    print("🧬 Generating nutrient profiles (PLACEHOLDERS)...")
    print("   Including YOUR 5 priority fatty acids:")
    print("   - Stearic acid (C18:0) - Mitochondrial fusion")
    print("   - Butyric acid (C4:0) - Gut health")
    print("   - EPA (C20:5 n-3) - Anti-inflammatory")
    print("   - DHA (C22:6 n-3) - Brain/retinal health")
    print("   - Oleic acid (C18:1 n-9) - Stable MUFA")
    print("   + Linoleic acid (C18:2 n-6) - Track to avoid!\n")
    
    with open(foods_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        foods = list(reader)
    
    for food in foods:
        food_id = int(food['food_id'])
        canonical_name = food['canonical_name']
        category = food['category']
        
        nutrients = estimate_nutrients_for_food(food_id, canonical_name, category)
        all_nutrients.append(nutrients)
    
    # Write nutrients CSV
    with open(nutrients_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['food_id'] + NUTRIENT_COLUMNS)
        writer.writeheader()
        writer.writerows(all_nutrients)
    
    print(f"\n✅ Generated nutrient profiles for {len(foods)} foods")
    print(f"   Total nutrient columns: {len(NUTRIENT_COLUMNS) + 1}")  # +1 for food_id
    print(f"   Saved to: {nutrients_file}")
    print(f"\n⚠️  NOTE: These are PLACEHOLDER estimates!")
    print(f"   Run usda_data_fetcher.py to get REAL USDA data")

if __name__ == "__main__":
    main()
