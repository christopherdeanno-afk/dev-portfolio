#!/usr/bin/env python3
"""
Create clean dataset by removing placeholder foods.
Keeps only foods with realistic nutrient estimates.
"""

import csv
from pathlib import Path
from collections import Counter

BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"

def main():
    print("🧹 Removing placeholder foods...")
    print("   Target: Keep only foods with realistic estimates\n")
    
    # Read all data files
    foods_file = DATA_DIR / "foods.csv"
    nutrients_file = DATA_DIR / "food_nutrients_per_100g.csv"
    
    with open(foods_file, 'r') as f:
        foods = list(csv.DictReader(f))
    
    with open(nutrients_file, 'r') as f:
        nutrients = {int(row['food_id']): row for row in csv.DictReader(f)}
    
    # Identify placeholder foods (generic 150/5/5/20 pattern)
    placeholder_ids = set()
    real_food_ids = set()
    
    for food in foods:
        food_id = int(food['food_id'])
        
        if food_id in nutrients:
            n = nutrients[food_id]
            # Check for placeholder pattern
            is_placeholder = (
                n.get('kcal') == '150' and 
                n.get('protein_g') == '5.0' and
                n.get('fat_g') == '5.0' and
                n.get('carbs_g') == '20.0'
            )
            
            if is_placeholder or food['category'] == "Additional Foods":
                placeholder_ids.add(food_id)
            else:
                real_food_ids.add(food_id)
        else:
            placeholder_ids.add(food_id)
    
    print(f"   Found {len(real_food_ids)} real foods")
    print(f"   Found {len(placeholder_ids)} placeholder foods")
    print(f"   Removing {len(placeholder_ids)} foods...\n")
    
    # Filter to real foods only
    clean_foods = [f for f in foods if int(f['food_id']) in real_food_ids]
    
    # Reassign sequential IDs
    id_mapping = {}
    for i, food in enumerate(clean_foods, start=1):
        old_id = int(food['food_id'])
        id_mapping[old_id] = i
        food['food_id'] = i
        food['default_portion_id'] = i * 100
    
    # Write cleaned foods.csv
    with open(foods_file, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=[
            'food_id', 'canonical_name', 'category', 'subcategory',
            'prep_state', 'brand', 'is_branded', 'default_portion_id'
        ])
        writer.writeheader()
        writer.writerows(clean_foods)
    
    print(f"✅ Cleaned foods.csv: {len(clean_foods)} foods")
    
    # Update nutrients file
    clean_nutrients = []
    for food in clean_foods:
        food_id = int(food['food_id'])
        old_id = next(k for k, v in id_mapping.items() if v == food_id)
        if old_id in nutrients:
            nutrient_row = nutrients[old_id].copy()
            nutrient_row['food_id'] = food_id
            clean_nutrients.append(nutrient_row)
    
    with open(nutrients_file, 'w', newline='') as f:
        fieldnames = list(clean_nutrients[0].keys())
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(clean_nutrients)
    
    print(f"✅ Cleaned nutrients: {len(clean_nutrients)} profiles")
    
    # Stats
    categories = Counter(f['category'] for f in clean_foods)
    print(f"\n📊 Final category breakdown:")
    for cat, count in sorted(categories.items(), key=lambda x: -x[1]):
        print(f"   {cat}: {count}")
    
    print(f"\n🎯 Dataset now has ZERO placeholder foods!")
    print(f"   All {len(clean_foods)} foods have realistic estimates")
    print(f"\n⚠️  Next: Regenerate aliases, portions, and quality data")

if __name__ == "__main__":
    main()
