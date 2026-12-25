#!/usr/bin/env python3
"""
Generate better nutrient estimates for expanded food categories.
Reduces placeholder count by providing realistic estimates based on food science.
"""

import csv
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"

def estimate_beverage_nutrients(name_lower):
    """Estimate nutrients for beverages"""
    
    # Coffee (black)
    if "coffee" in name_lower and "black" in name_lower:
        return {
            'kcal': 2, 'protein_g': 0.3, 'fat_g': 0.0, 'carbs_g': 0.0,
            'potassium_mg': 116
        }
    
    # Coffee with milk
    elif "latte" in name_lower or ("coffee" in name_lower and "milk" in name_lower):
        if "whole milk" in name_lower:
            return {'kcal': 150, 'protein_g': 8.0, 'fat_g': 8.0, 'carbs_g': 12.0, 'calcium_mg': 300}
        elif "2%" in name_lower:
            return {'kcal': 120, 'protein_g': 8.0, 'fat_g': 4.5, 'carbs_g': 12.0, 'calcium_mg': 300}
        else:  # nonfat
            return {'kcal': 90, 'protein_g': 8.0, 'fat_g': 0.3, 'carbs_g': 13.0, 'calcium_mg': 300}
    
    # Tea
    elif "tea" in name_lower and "brewed" in name_lower:
        return {'kcal': 2, 'protein_g': 0.0, 'fat_g': 0.0, 'carbs_g': 0.5}
    
    # Soft drinks (regular)
    elif ("cola" in name_lower or "soda" in name_lower) and "diet" not in name_lower:
        return {'kcal': 140, 'protein_g': 0.0, 'fat_g': 0.0, 'carbs_g': 39.0, 'sugar_g': 39.0, 'sodium_mg': 50}
    
    # Diet sodas
    elif "diet" in name_lower or "zero" in name_lower:
        return {'kcal': 0, 'protein_g': 0.0, 'fat_g': 0.0, 'carbs_g': 0.0, 'sodium_mg': 40}
    
    # 100% fruit juice
    elif "juice" in name_lower and "100%" in name_lower:
        if "orange" in name_lower:
            return {'kcal': 112, 'protein_g': 1.7, 'fat_g': 0.5, 'carbs_g': 26.0, 'sugar_g': 21.0, 'vit_c_mg': 124}
        elif "apple" in name_lower:
            return {'kcal': 114, 'protein_g': 0.3, 'fat_g': 0.3, 'carbs_g': 28.0, 'sugar_g': 24.0}
        else:
            return {'kcal': 110, 'protein_g': 0.5, 'fat_g': 0.2, 'carbs_g': 26.0, 'sugar_g': 22.0}
    
    # Energy drinks
    elif "energy drink" in name_lower:
        if "sugar-free" in name_lower:
            return {'kcal': 10, 'protein_g': 0.0, 'fat_g': 0.0, 'carbs_g': 3.0}
        else:
            return {'kcal': 110, 'protein_g': 0.0, 'fat_g': 0.0, 'carbs_g': 28.0, 'sugar_g': 27.0}
    
    # Sports drinks
    elif "sports drink" in name_lower:
        return {'kcal': 50, 'protein_g': 0.0, 'fat_g': 0.0, 'carbs_g': 14.0, 'sodium_mg': 110, 'potassium_mg': 30}
    
    # Beer
    elif "beer" in name_lower:
        if "light" in name_lower:
            return {'kcal': 103, 'protein_g': 0.9, 'fat_g': 0.0, 'carbs_g': 5.8}
        else:
            return {'kcal': 153, 'protein_g': 1.6, 'fat_g': 0.0, 'carbs_g': 12.6}
    
    # Wine
    elif "wine" in name_lower:
        return {'kcal': 125, 'protein_g': 0.1, 'fat_g': 0.0, 'carbs_g': 3.8}
    
    # Hard liquor
    elif any(x in name_lower for x in ["vodka", "whiskey", "rum", "tequila", "gin", "scotch"]):
        return {'kcal': 97, 'protein_g': 0.0, 'fat_g': 0.0, 'carbs_g': 0.0}
    
    # Default beverage
    return {'kcal': 50, 'protein_g': 0.0, 'fat_g': 0.0, 'carbs_g': 12.0}

def estimate_snack_nutrients(name_lower):
    """Estimate nutrients for snacks"""
    
    # Potato chips
    if "potato chips" in name_lower or "kettle chips" in name_lower:
        return {
            'kcal': 536, 'protein_g': 6.6, 'fat_g': 34.6, 'carbs_g': 52.9,
            'fiber_g': 4.4, 'sodium_mg': 525, 'sat_fat_g': 4.5, 'mono_fat_g': 10.4,
            'poly_fat_g': 18.5, 'linoleic_acid_g': 17.8  # High linoleic - seed oils!
        }
    
    # Tortilla chips
    elif "tortilla chips" in name_lower or "doritos" in name_lower:
        return {
            'kcal': 503, 'protein_g': 7.0, 'fat_g': 26.0, 'carbs_g': 62.0,
            'sodium_mg': 570, 'sat_fat_g': 3.5, 'linoleic_acid_g': 15.0
        }
    
    # Crackers
    elif "crackers" in name_lower:
        return {'kcal': 433, 'protein_g': 9.0, 'fat_g': 13.6, 'carbs_g': 71.0, 'sodium_mg': 698}
    
    # Cookies
    elif "cookies" in name_lower or "oreos" in name_lower:
        return {
            'kcal': 478, 'protein_g': 5.5, 'fat_g': 20.5, 'carbs_g': 69.0,
            'sugar_g': 40.0, 'sat_fat_g': 7.5, 'linoleic_acid_g': 8.0
        }
    
    # Candy bars (chocolate)
    elif any(x in name_lower for x in ["snickers", "milky way", "twix", "kit kat", "reese's"]):
        return {
            'kcal': 488, 'protein_g': 6.5, 'fat_g': 24.0, 'carbs_g': 64.0,
            'sugar_g': 54.0, 'sat_fat_g': 10.0
        }
    
    # M&Ms
    elif "m&ms" in name_lower:
        return {'kcal': 492, 'protein_g': 4.9, 'fat_g': 21.0, 'carbs_g': 71.0, 'sugar_g': 65.0}
    
    # Ice cream
    elif "ice cream" in name_lower:
        if "premium" in name_lower:
            return {'kcal': 270, 'protein_g': 4.5, 'fat_g': 18.0, 'carbs_g': 22.0, 'sugar_g': 20.0}
        else:
            return {'kcal': 207, 'protein_g': 3.5, 'fat_g': 11.0, 'carbs_g': 24.0, 'sugar_g': 21.0}
    
    # Frozen yogurt
    elif "frozen yogurt" in name_lower:
        return {'kcal': 127, 'protein_g': 3.4, 'fat_g': 2.5, 'carbs_g': 23.0, 'sugar_g': 20.0}
    
    # Default snack
    return {'kcal': 450, 'protein_g': 5.0, 'fat_g': 20.0, 'carbs_g': 60.0}

def estimate_restaurant_nutrients(name_lower):
    """Estimate nutrients for restaurant/fast food"""
    
    # Big Mac
    if "big mac" in name_lower:
        return {
            'kcal': 563, 'protein_g': 26.0, 'fat_g': 33.0, 'carbs_g': 46.0,
            'sodium_mg': 1040, 'sat_fat_g': 11.0, 'sugar_g': 9.0
        }
    
    # Quarter Pounder
    elif "quarter pounder" in name_lower:
        return {'kcal': 520, 'protein_g': 30.0, 'fat_g': 27.0, 'carbs_g': 41.0, 'sodium_mg': 1110}
    
    # Whopper
    elif "whopper" in name_lower:
        return {'kcal': 678, 'protein_g': 28.0, 'fat_g': 40.0, 'carbs_g': 52.0, 'sodium_mg': 980}
    
    # Chicken nuggets
    elif "nuggets" in name_lower:
        if "6 piece" in name_lower:
            return {'kcal': 270, 'protein_g': 15.0, 'fat_g': 16.0, 'carbs_g': 16.0, 'sodium_mg': 540}
        elif "10 piece" in name_lower:
            return {'kcal': 450, 'protein_g': 25.0, 'fat_g': 27.0, 'carbs_g': 27.0, 'sodium_mg': 900}
        else:
            return {'kcal': 300, 'protein_g': 17.0, 'fat_g': 18.0, 'carbs_g': 18.0, 'sodium_mg': 600}
    
    # French fries
    elif "french fries" in name_lower:
        if "small" in name_lower:
            return {'kcal': 230, 'protein_g': 3.0, 'fat_g': 11.0, 'carbs_g': 30.0, 'sodium_mg': 160}
        elif "medium" in name_lower:
            return {'kcal': 340, 'protein_g': 4.0, 'fat_g': 16.0, 'carbs_g': 44.0, 'sodium_mg': 230}
        elif "large" in name_lower:
            return {'kcal': 510, 'protein_g': 6.0, 'fat_g': 24.0, 'carbs_g': 67.0, 'sodium_mg': 350}
        else:
            return {'kcal': 312, 'protein_g': 3.7, 'fat_g': 15.0, 'carbs_g': 41.0, 'sodium_mg': 210}
    
    # Breakfast items
    elif "mcmuffin" in name_lower or "egg muffin" in name_lower:
        return {'kcal': 300, 'protein_g': 18.0, 'fat_g': 13.0, 'carbs_g': 30.0, 'sodium_mg': 820}
    
    elif "pancakes" in name_lower:
        return {'kcal': 580, 'protein_g': 9.0, 'fat_g': 16.0, 'carbs_g': 102.0, 'sugar_g': 45.0}
    
    # Donuts
    elif "donut" in name_lower:
        if "glazed" in name_lower:
            return {'kcal': 260, 'protein_g': 3.0, 'fat_g': 14.0, 'carbs_g': 31.0, 'sugar_g': 12.0}
        else:
            return {'kcal': 290, 'protein_g': 3.5, 'fat_g': 16.0, 'carbs_g': 34.0, 'sugar_g': 15.0}
    
    # Default fast food
    return {'kcal': 400, 'protein_g': 15.0, 'fat_g': 20.0, 'carbs_g': 40.0, 'sodium_mg': 800}

def estimate_international_nutrients(name_lower):
    """Estimate nutrients for international cuisine"""
    
    # Pho
    if "pho" in name_lower:
        return {'kcal': 350, 'protein_g': 20.0, 'fat_g': 5.0, 'carbs_g': 55.0, 'sodium_mg': 1500}
    
    # Pad Thai
    elif "pad thai" in name_lower:
        return {'kcal': 430, 'protein_g': 18.0, 'fat_g': 16.0, 'carbs_g': 58.0, 'sodium_mg': 980, 'sugar_g': 12.0}
    
    # Curry
    elif "curry" in name_lower:
        return {'kcal': 280, 'protein_g': 20.0, 'fat_g': 15.0, 'carbs_g': 18.0, 'sodium_mg': 750}
    
    # Ramen
    elif "ramen" in name_lower:
        return {'kcal': 436, 'protein_g': 16.0, 'fat_g': 12.0, 'carbs_g': 65.0, 'sodium_mg': 1820}
    
    # Sushi
    elif "sushi" in name_lower:
        return {'kcal': 143, 'protein_g': 6.0, 'fat_g': 1.5, 'carbs_g': 28.0, 'sodium_mg': 260}
    
    # Tacos
    elif "taco" in name_lower:
        return {'kcal': 226, 'protein_g': 12.0, 'fat_g': 12.0, 'carbs_g': 18.0, 'sodium_mg': 420}
    
    # Burrito
    elif "burrito" in name_lower:
        return {'kcal': 510, 'protein_g': 22.0, 'fat_g': 20.0, 'carbs_g': 60.0, 'sodium_mg': 1200}
    
    # Tikka masala
    elif "tikka masala" in name_lower or "butter chicken" in name_lower:
        return {'kcal': 250, 'protein_g': 18.0, 'fat_g': 14.0, 'carbs_g': 15.0, 'sodium_mg': 680}
    
    # Bibimbap
    elif "bibimbap" in name_lower:
        return {'kcal': 560, 'protein_g': 28.0, 'fat_g': 16.0, 'carbs_g': 75.0, 'sodium_mg': 950}
    
    # Default international
    return {'kcal': 350, 'protein_g': 18.0, 'fat_g': 12.0, 'carbs_g': 45.0, 'sodium_mg': 850}

def main():
    print("🧬 Expanding nutrient estimates for new foods...")
    
    # Read foods
    foods_file = DATA_DIR / "foods.csv"
    with open(foods_file, 'r') as f:
        reader = csv.DictReader(f)
        foods = list(reader)
    
    # Read existing nutrients
    nutrients_file = DATA_DIR / "food_nutrients_per_100g.csv"
    with open(nutrients_file, 'r') as f:
        reader = csv.DictReader(f)
        existing_nutrients = {int(row['food_id']): row for row in reader}
    
    # Nutrient columns
    all_columns = ['food_id', 'kcal', 'protein_g', 'fat_g', 'carbs_g', 'fiber_g', 'sugar_g',
                   'sodium_mg', 'potassium_mg', 'calcium_mg', 'magnesium_mg', 'phosphorus_mg',
                   'iron_mg', 'zinc_mg', 'copper_mg', 'manganese_mg', 'selenium_mcg',
                   'vit_a_mcg_rae', 'vit_c_mg', 'vit_d_mcg', 'vit_e_mg', 'vit_k_mcg',
                   'thiamin_mg', 'riboflavin_mg', 'niacin_mg', 'vit_b6_mg', 'folate_mcg',
                   'vit_b12_mcg', 'choline_mg', 'cholesterol_mg', 'sat_fat_g', 'mono_fat_g',
                   'poly_fat_g', 'omega3_g', 'omega6_g', 'stearic_acid_g', 'butyric_acid_g',
                   'epa_g', 'dha_g', 'oleic_acid_g', 'linoleic_acid_g']
    
    updated_count = 0
    
    for food in foods:
        food_id = int(food['food_id'])
        name_lower = food['canonical_name'].lower()
        category = food['category']
        
        # Skip if already has good data (not generic placeholder)
        if food_id in existing_nutrients:
            existing = existing_nutrients[food_id]
            # Check if it's the generic placeholder pattern
            is_placeholder = (existing.get('kcal') == '150' and 
                            existing.get('protein_g') == '5.0' and
                            existing.get('fat_g') == '5.0' and
                            existing.get('carbs_g') == '20.0')
            
            if not is_placeholder and food_id <= 632:  # Original good foods
                continue
        
        # Create nutrient record
        nutrients = {'food_id': food_id}
        for col in all_columns[1:]:  # Skip food_id
            nutrients[col] = None
        
        # Estimate based on category
        estimates = {}
        
        if category == "Beverages":
            estimates = estimate_beverage_nutrients(name_lower)
        elif category == "Snacks" or category == "Sweets":
            estimates = estimate_snack_nutrients(name_lower)
        elif "Mixed Dishes" in category:
            estimates = estimate_restaurant_nutrients(name_lower)
        elif category == "International":
            estimates = estimate_international_nutrients(name_lower)
        else:
            # Keep existing if available
            if food_id in existing_nutrients:
                nutrients = existing_nutrients[food_id]
                continue
        
        # Update with estimates
        nutrients.update(estimates)
        existing_nutrients[food_id] = nutrients
        updated_count += 1
    
    # Write updated nutrients
    with open(nutrients_file, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=all_columns)
        writer.writeheader()
        # Write in food_id order
        for food_id in sorted(existing_nutrients.keys()):
            writer.writerow(existing_nutrients[food_id])
    
    print(f"✅ Updated nutrients for {updated_count} foods")
    print(f"   Saved to: {nutrients_file}")
    
    # Check new placeholder count
    print(f"\n📊 Checking placeholder reduction...")
    placeholder_count = sum(1 for n in existing_nutrients.values() 
                          if n.get('kcal') == '150' and n.get('protein_g') == '5.0')
    
    print(f"   Placeholder foods: {placeholder_count}/2000 ({placeholder_count*100//2000}%)")
    print(f"   Improvement: {1668 - placeholder_count} foods now have estimates")

if __name__ == "__main__":
    main()
