#!/usr/bin/env python3
"""
Generate quality/confidence scores for each food.
Tracks data completeness and provenance.
"""

import csv
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"

def main():
    foods_file = DATA_DIR / "foods.csv"
    quality_file = DATA_DIR / "food_quality.csv"
    
    quality_records = []
    
    print("📊 Generating quality metadata...")
    
    with open(foods_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        foods = list(reader)
    
    for food in foods:
        food_id = int(food['food_id'])
        category = food['category']
        
        # Assign confidence based on category
        # Higher confidence for whole foods, lower for placeholders
        if category in ["Beef Products", "Pork Products", "Poultry Products", "Finfish and Shellfish"]:
            confidence = 0.85  # Good estimates for animal products
            completeness = 0.90
        elif category in ["Dairy and Egg Products", "Fats and Oils"]:
            confidence = 0.90  # Excellent for dairy/fats (butyric, stearic data)
            completeness = 0.95
        elif category in ["Vegetables and Vegetable Products", "Fruits and Fruit Juices"]:
            confidence = 0.75
            completeness = 0.80
        elif category == "Other Foods":
            confidence = 0.50  # Placeholders
            completeness = 0.40
        else:
            confidence = 0.70
            completeness = 0.75
        
        quality_records.append({
            'food_id': food_id,
            'confidence_0_to_1': confidence,
            'completeness_0_to_1': completeness,
            'conflict_flag': 0,
            'conflict_notes': '',
            'data_source': 'Generated estimates (placeholders)',
            'needs_usda_validation': 1
        })
    
    # Write quality CSV
    with open(quality_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=[
            'food_id', 'confidence_0_to_1', 'completeness_0_to_1',
            'conflict_flag', 'conflict_notes', 'data_source', 'needs_usda_validation'
        ])
        writer.writeheader()
        writer.writerows(quality_records)
    
    print(f"✅ Generated quality metadata for {len(foods)} foods")
    print(f"   Average confidence: {sum(q['confidence_0_to_1'] for q in quality_records) / len(quality_records):.2f}")
    print(f"   Saved to: {quality_file}")

if __name__ == "__main__":
    main()
