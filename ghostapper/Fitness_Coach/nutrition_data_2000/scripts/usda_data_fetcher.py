#!/usr/bin/env python3
"""
Fetch REAL nutrient data from USDA FoodData Central API.
Replaces placeholder estimates with verified USDA values.

API Documentation: https://fdc.nal.usda.gov/api-guide.html
No API key required for basic use (60 requests/minute rate limit)
"""

import csv
import json
import time
import requests
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"

# USDA FoodData Central API
USDA_API_BASE = "https://api.nal.usda.gov/fdc/v1"
USDA_SEARCH_ENDPOINT = f"{USDA_API_BASE}/foods/search"

# NOTE: You can get a free API key at https://fdc.nal.usda.gov/api-key-signup.html
# Without a key, you're limited to 60 requests/hour
# With a key, you get 1000 requests/hour
API_KEY = None  # Set to your API key string if you have one

# Nutrient ID mapping (USDA nutrient numbers)
USDA_NUTRIENT_MAP = {
    'kcal': 1008,
    'protein_g': 1003,
    'fat_g': 1004,
    'carbs_g': 1005,
    'fiber_g': 1079,
    'sugar_g': 2000,
    'sodium_mg': 1093,
    'potassium_mg': 1092,
    'calcium_mg': 1087,
    'magnesium_mg': 1090,
    'phosphorus_mg': 1091,
    'iron_mg': 1089,
    'zinc_mg': 1095,
    'copper_mg': 1098,
    'manganese_mg': 1101,
    'selenium_mcg': 1103,
    'vit_a_mcg_rae': 1106,
    'vit_c_mg': 1162,
    'vit_d_mcg': 1114,
    'vit_e_mg': 1109,
    'vit_k_mcg': 1185,
    'thiamin_mg': 1165,
    'riboflavin_mg': 1166,
    'niacin_mg': 1167,
    'vit_b6_mg': 1175,
    'folate_mcg': 1177,
    'vit_b12_mcg': 1178,
    'choline_mg': 1180,
    'cholesterol_mg': 1253,
    'sat_fat_g': 1258,
    'mono_fat_g': 1292,
    'poly_fat_g': 1293,
    # Specific fatty acids
    'stearic_acid_g': 1264,      # 18:0
    'butyric_acid_g': 1259,      # 4:0
    'oleic_acid_g': 1268,        # 18:1
    'linoleic_acid_g': 1269,     # 18:2
    # Omega-3s
    'epa_g': 1278,               # 20:5 n-3
    'dha_g': 1272,               # 22:6 n-3
    'omega3_g': 1404,
    'omega6_g': 1405,
}

def search_usda_food(food_name):
    """Search USDA database for a food item"""
    params = {
        'query': food_name,
        'pageSize': 5,
        'dataType': ['Foundation', 'SR Legacy'],  # High-quality databases
    }
    
    if API_KEY:
        params['api_key'] = API_KEY
    
    try:
        response = requests.get(USDA_SEARCH_ENDPOINT, params=params)
        response.raise_for_status()
        data = response.json()
        
        if data.get('foods'):
            return data['foods'][0]  # Return best match
        return None
    except Exception as e:
        print(f"   Error searching '{food_name}': {e}")
        return None

def extract_nutrients(usda_food):
    """Extract nutrient values from USDA food data"""
    nutrients = {}
    
    if not usda_food or 'foodNutrients' not in usda_food:
        return nutrients
    
    for nutrient in usda_food['foodNutrients']:
        nutrient_id = nutrient.get('nutrientId')
        value = nutrient.get('value', 0)
        
        # Map USDA nutrient ID to our column name
        for col_name, usda_id in USDA_NUTRIENT_MAP.items():
            if nutrient_id == usda_id:
                nutrients[col_name] = value
                break
    
    return nutrients

def update_nutrients_from_usda(limit=50):
    """Update nutrient data from USDA for high-priority foods"""
    
    foods_file = DATA_DIR / "foods.csv"
    nutrients_file = DATA_DIR / "food_nutrients_per_100g.csv"
    
    print("🌐 Fetching REAL nutrient data from USDA FoodData Central...")
    print(f"   (Processing up to {limit} foods to respect API rate limits)\n")
    
    # Read existing foods
    with open(foods_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        foods = list(reader)
    
    # Read existing nutrients
    with open(nutrients_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        nutrients_data = {int(row['food_id']): row for row in reader}
    
    # Priority categories for real data
    priority_categories = [
        "Beef Products",
        "Pork Products",
        "Poultry Products",
        "Finfish and Shellfish",
        "Dairy and Egg Products",
        "Fats and Oils",
    ]
    
    updated_count = 0
    
    for food in foods[:limit]:
        food_id = int(food['food_id'])
        canonical_name = food['canonical_name']
        category = food['category']
        
        # Skip non-priority categories
        if category not in priority_categories:
            continue
        
        print(f"🔍 Searching USDA for: {canonical_name}")
        
        # Search USDA
        usda_food = search_usda_food(canonical_name)
        
        if usda_food:
            print(f"   ✅ Found: {usda_food.get('description', 'Unknown')}")
            
            # Extract nutrients
            usda_nutrients = extract_nutrients(usda_food)
            
            if usda_nutrients:
                # Update our nutrient data
                nutrients_data[food_id].update(usda_nutrients)
                updated_count += 1
                print(f"   📊 Updated {len(usda_nutrients)} nutrients")
            else:
                print(f"   ⚠️  No nutrients found")
        else:
            print(f"   ❌ Not found in USDA database")
        
        # Rate limiting
        time.sleep(1.1)  # ~60 requests/minute
        
        if updated_count >= limit:
            break
    
    # Write updated nutrients back to CSV
    with open(nutrients_file, 'w', newline='', encoding='utf-8') as f:
        fieldnames = list(nutrients_data[1].keys())
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(nutrients_data.values())
    
    print(f"\n✅ Updated {updated_count} foods with USDA data!")
    print(f"   Saved to: {nutrients_file}")

def main():
    print("="*70)
    print("USDA FoodData Central Nutrient Fetcher")
    print("="*70)
    print()
    print("This script fetches REAL nutrient data from the USDA database.")
    print()
    print("⚠️  IMPORTANT:")
    print("   - Without an API key: 60 requests/hour limit")
    print("   - With a free API key: 1000 requests/hour")
    print("   - Get your key at: https://fdc.nal.usda.gov/api-key-signup.html")
    print()
    
    if API_KEY:
        print(f"✅ API Key detected: {API_KEY[:10]}...")
        default_limit = 2000
    else:
        print("⚠️  No API key set (using public endpoint)")
        default_limit = 50
    
    print()
    print(f"⚙️  Current limit: {default_limit} foods")
    print("   (Edit API_KEY variable in this script to increase)")
    print()
    print("Starting data fetch...")
    print()
    
    # Process foods based on API key availability
    # Without key: 50 foods (~50 minutes)
    # With key: 2000 foods (~2 hours)
    update_nutrients_from_usda(limit=default_limit)
    
    print()
    print("="*70)
    print("🎉 Done! Check the updated nutrient file.")
    print("="*70)

if __name__ == "__main__":
    main()
