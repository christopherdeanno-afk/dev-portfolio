#!/usr/bin/env python3
"""
Generate portion definitions with gram weights.
Every food gets at least 2 portions: 100g reference + household measure.
"""

import csv
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"

def generate_portions_for_food(food_id, canonical_name, category):
    """Generate 2-4 portion definitions per food"""
    portions = []
    portion_id_base = food_id * 100
    
    # ALWAYS include 100g reference (universal)
    portions.append({
        "portion_id": portion_id_base,
        "food_id": food_id,
        "portion_name": "100g",
        "portion_unit": "g",
        "grams": 100.0,
        "notes": "Standard reference"
    })
    
    name_lower = canonical_name.lower()
    
    # Beef portions
    if "beef, ground" in name_lower:
        portions.extend([
            {"portion_id": portion_id_base + 1, "food_id": food_id, "portion_name": "1 oz", "portion_unit": "oz", "grams": 28.35, "notes": ""},
            {"portion_id": portion_id_base + 2, "food_id": food_id, "portion_name": "4 oz patty", "portion_unit": "piece", "grams": 113.4, "notes": "Standard burger patty"},
        ])
    
    elif "steak" in name_lower or "ribeye" in name_lower or "sirloin" in name_lower or "loin" in name_lower:
        portions.extend([
            {"portion_id": portion_id_base + 1, "food_id": food_id, "portion_name": "6 oz steak", "portion_unit": "piece", "grams": 170.1, "notes": "Typical restaurant portion"},
            {"portion_id": portion_id_base + 2, "food_id": food_id, "portion_name": "8 oz steak", "portion_unit": "piece", "grams": 226.8, "notes": "Large portion"},
        ])
    
    # Pork portions
    elif "bacon" in name_lower:
        portions.extend([
            {"portion_id": portion_id_base + 1, "food_id": food_id, "portion_name": "1 slice", "portion_unit": "slice", "grams": 8.0, "notes": "Pan-fried slice"},
            {"portion_id": portion_id_base + 2, "food_id": food_id, "portion_name": "3 slices", "portion_unit": "slices", "grams": 24.0, "notes": "Typical serving"},
        ])
    
    elif "sausage" in name_lower and "link" in name_lower:
        portions.extend([
            {"portion_id": portion_id_base + 1, "food_id": food_id, "portion_name": "1 link", "portion_unit": "piece", "grams": 13.0, "notes": "Small breakfast link"},
            {"portion_id": portion_id_base + 2, "food_id": food_id, "portion_name": "2 links", "portion_unit": "pieces", "grams": 26.0, "notes": ""},
        ])
    
    elif "sausage" in name_lower and "patty" in name_lower:
        portions.extend([
            {"portion_id": portion_id_base + 1, "food_id": food_id, "portion_name": "1 patty", "portion_unit": "piece", "grams": 27.0, "notes": "Breakfast sausage patty"},
        ])
    
    # Chicken portions
    elif "chicken, breast" in name_lower:
        portions.extend([
            {"portion_id": portion_id_base + 1, "food_id": food_id, "portion_name": "4 oz", "portion_unit": "oz", "grams": 113.4, "notes": "Standard serving"},
            {"portion_id": portion_id_base + 2, "food_id": food_id, "portion_name": "1 breast half", "portion_unit": "piece", "grams": 174.0, "notes": "Medium boneless breast"},
        ])
    
    elif "chicken, thigh" in name_lower:
        portions.extend([
            {"portion_id": portion_id_base + 1, "food_id": food_id, "portion_name": "1 thigh", "portion_unit": "piece", "grams": 52.0, "notes": "Boneless thigh"},
        ])
    
    elif "chicken, wing" in name_lower:
        portions.extend([
            {"portion_id": portion_id_base + 1, "food_id": food_id, "portion_name": "1 wing", "portion_unit": "piece", "grams": 34.0, "notes": ""},
            {"portion_id": portion_id_base + 2, "food_id": food_id, "portion_name": "6 wings", "portion_unit": "pieces", "grams": 204.0, "notes": "Typical appetizer"},
        ])
    
    # Fish portions
    elif "salmon" in name_lower or "mackerel" in name_lower or "tuna" in name_lower:
        portions.extend([
            {"portion_id": portion_id_base + 1, "food_id": food_id, "portion_name": "3 oz", "portion_unit": "oz", "grams": 85.05, "notes": "Standard serving"},
            {"portion_id": portion_id_base + 2, "food_id": food_id, "portion_name": "6 oz fillet", "portion_unit": "piece", "grams": 170.1, "notes": "Typical dinner portion"},
        ])
    
    elif "sardines, canned" in name_lower:
        portions.extend([
            {"portion_id": portion_id_base + 1, "food_id": food_id, "portion_name": "1 can", "portion_unit": "can", "grams": 92.0, "notes": "3.75 oz can drained"},
        ])
    
    # Eggs
    elif "egg, whole" in name_lower and "large" in name_lower:
        portions.extend([
            {"portion_id": portion_id_base + 1, "food_id": food_id, "portion_name": "1 large egg", "portion_unit": "piece", "grams": 50.0, "notes": "US large grade"},
            {"portion_id": portion_id_base + 2, "food_id": food_id, "portion_name": "2 large eggs", "portion_unit": "pieces", "grams": 100.0, "notes": ""},
        ])
    
    # Dairy portions
    elif "milk" in name_lower and "fluid" not in category.lower():
        portions.extend([
            {"portion_id": portion_id_base + 1, "food_id": food_id, "portion_name": "1 cup", "portion_unit": "cup", "grams": 244.0, "notes": "8 fl oz"},
            {"portion_id": portion_id_base + 2, "food_id": food_id, "portion_name": "1 fl oz", "portion_unit": "fl oz", "grams": 30.5, "notes": ""},
        ])
    
    elif "butter" in name_lower and "peanut" not in name_lower:
        portions.extend([
            {"portion_id": portion_id_base + 1, "food_id": food_id, "portion_name": "1 tbsp", "portion_unit": "tbsp", "grams": 14.2, "notes": ""},
            {"portion_id": portion_id_base + 2, "food_id": food_id, "portion_name": "1 stick", "portion_unit": "piece", "grams": 113.0, "notes": "US standard stick"},
        ])
    
    elif "cheese" in name_lower:
        portions.extend([
            {"portion_id": portion_id_base + 1, "food_id": food_id, "portion_name": "1 oz", "portion_unit": "oz", "grams": 28.35, "notes": "Standard serving"},
            {"portion_id": portion_id_base + 2, "food_id": food_id, "portion_name": "1 slice", "portion_unit": "slice", "grams": 21.0, "notes": "Pre-sliced"},
        ])
    
    elif "yogurt" in name_lower:
        portions.extend([
            {"portion_id": portion_id_base + 1, "food_id": food_id, "portion_name": "1 cup", "portion_unit": "cup", "grams": 245.0, "notes": "8 oz container"},
            {"portion_id": portion_id_base + 2, "food_id": food_id, "portion_name": "6 oz container", "portion_unit": "container", "grams": 170.0, "notes": "Single-serve"},
        ])
    
    # Cooking fats and oils
    elif "oil" in name_lower or "tallow" in name_lower or "lard" in name_lower:
        portions.extend([
            {"portion_id": portion_id_base + 1, "food_id": food_id, "portion_name": "1 tbsp", "portion_unit": "tbsp", "grams": 13.5, "notes": "Cooking oil standard"},
            {"portion_id": portion_id_base + 2, "food_id": food_id, "portion_name": "1 tsp", "portion_unit": "tsp", "grams": 4.5, "notes": ""},
        ])
    
    # Vegetables
    elif category == "Vegetables and Vegetable Products":
        if "potato" in name_lower:
            portions.extend([
                {"portion_id": portion_id_base + 1, "food_id": food_id, "portion_name": "1 medium potato", "portion_unit": "piece", "grams": 173.0, "notes": ""},
                {"portion_id": portion_id_base + 2, "food_id": food_id, "portion_name": "1 cup diced", "portion_unit": "cup", "grams": 150.0, "notes": ""},
            ])
        elif "lettuce" in name_lower or "spinach" in name_lower or "kale" in name_lower:
            portions.extend([
                {"portion_id": portion_id_base + 1, "food_id": food_id, "portion_name": "1 cup", "portion_unit": "cup", "grams": 30.0, "notes": "Loosely packed"},
                {"portion_id": portion_id_base + 2, "food_id": food_id, "portion_name": "2 cups", "portion_unit": "cups", "grams": 60.0, "notes": "Salad serving"},
            ])
        else:
            portions.extend([
                {"portion_id": portion_id_base + 1, "food_id": food_id, "portion_name": "1 cup", "portion_unit": "cup", "grams": 125.0, "notes": "Chopped"},
                {"portion_id": portion_id_base + 2, "food_id": food_id, "portion_name": "1/2 cup", "portion_unit": "cup", "grams": 62.5, "notes": ""},
            ])
    
    # Fruits
    elif category == "Fruits and Fruit Juices":
        if "apple" in name_lower or "orange" in name_lower or "pear" in name_lower:
            portions.extend([
                {"portion_id": portion_id_base + 1, "food_id": food_id, "portion_name": "1 medium fruit", "portion_unit": "piece", "grams": 182.0, "notes": ""},
            ])
        elif "banana" in name_lower:
            portions.extend([
                {"portion_id": portion_id_base + 1, "food_id": food_id, "portion_name": "1 medium banana", "portion_unit": "piece", "grams": 118.0, "notes": ""},
            ])
        elif "berries" in name_lower or "strawberries" in name_lower or "blueberries" in name_lower:
            portions.extend([
                {"portion_id": portion_id_base + 1, "food_id": food_id, "portion_name": "1 cup", "portion_unit": "cup", "grams": 144.0, "notes": "Whole berries"},
            ])
        else:
            portions.extend([
                {"portion_id": portion_id_base + 1, "food_id": food_id, "portion_name": "1 cup", "portion_unit": "cup", "grams": 150.0, "notes": ""},
            ])
    
    # Grains
    elif category == "Cereal Grains and Pasta":
        if "rice" in name_lower and "cooked" in name_lower:
            portions.extend([
                {"portion_id": portion_id_base + 1, "food_id": food_id, "portion_name": "1 cup cooked", "portion_unit": "cup", "grams": 158.0, "notes": ""},
            ])
        elif "pasta" in name_lower and "cooked" in name_lower:
            portions.extend([
                {"portion_id": portion_id_base + 1, "food_id": food_id, "portion_name": "1 cup cooked", "portion_unit": "cup", "grams": 140.0, "notes": ""},
            ])
        elif "bread" in name_lower:
            portions.extend([
                {"portion_id": portion_id_base + 1, "food_id": food_id, "portion_name": "1 slice", "portion_unit": "slice", "grams": 28.0, "notes": "Standard sliced bread"},
                {"portion_id": portion_id_base + 2, "food_id": food_id, "portion_name": "2 slices", "portion_unit": "slices", "grams": 56.0, "notes": "Sandwich"},
            ])
    
    # Nuts
    elif category == "Nut and Seed Products":
        portions.extend([
            {"portion_id": portion_id_base + 1, "food_id": food_id, "portion_name": "1 oz", "portion_unit": "oz", "grams": 28.35, "notes": "Approx 23 almonds, 14 walnut halves"},
            {"portion_id": portion_id_base + 2, "food_id": food_id, "portion_name": "1/4 cup", "portion_unit": "cup", "grams": 36.0, "notes": ""},
        ])
    
    # Mixed dishes - generic portions
    elif category == "Mixed Dishes":
        portions.extend([
            {"portion_id": portion_id_base + 1, "food_id": food_id, "portion_name": "1 serving", "portion_unit": "serving", "grams": 250.0, "notes": "Typical mixed dish serving"},
        ])
    
    # Default portions for anything else
    else:
        portions.extend([
            {"portion_id": portion_id_base + 1, "food_id": food_id, "portion_name": "1 serving", "portion_unit": "serving", "grams": 150.0, "notes": ""},
        ])
    
    return portions

def main():
    # Read foods.csv
    foods_file = DATA_DIR / "foods.csv"
    portions_file = DATA_DIR / "food_portions.csv"
    
    all_portions = []
    
    print("📏 Generating portions from foods.csv...")
    
    with open(foods_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        foods = list(reader)
    
    for food in foods:
        food_id = int(food['food_id'])
        canonical_name = food['canonical_name']
        category = food['category']
        
        portions = generate_portions_for_food(food_id, canonical_name, category)
        all_portions.extend(portions)
    
    # Write portions.csv
    with open(portions_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['portion_id', 'food_id', 'portion_name', 'portion_unit', 'grams', 'notes'])
        writer.writeheader()
        writer.writerows(all_portions)
    
    print(f"\n✅ Generated {len(all_portions)} portions for {len(foods)} foods")
    print(f"   Average: {len(all_portions) / len(foods):.1f} portions per food")
    print(f"   Saved to: {portions_file}")

if __name__ == "__main__":
    main()
