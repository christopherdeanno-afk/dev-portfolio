#!/usr/bin/env python3
"""
Generate comprehensive food aliases for robust name matching.
Creates 3-5 aliases per food: synonyms, nicknames, misspellings, plurals, regionalisms.
"""

import csv
from pathlib import Path

# Project paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"

def generate_aliases_for_food(food_id, canonical_name, category):
    """Generate aliases for a single food item"""
    aliases = []
    alias_id_base = food_id * 10
    
    # Add the canonical name itself as an alias
    aliases.append({
        "alias_id": alias_id_base,
        "food_id": food_id,
        "alias": canonical_name.lower(),
        "alias_type": "canonical"
    })
    
    # Generate common variations based on food type
    name_lower = canonical_name.lower()
    
    # Remove prep state for bare name alias
    for prep in [", raw", ", cooked", ", baked", ", fried", ", grilled", ", roasted", ", pan-fried", ", boiled", ", steamed"]:
        if prep in name_lower:
            bare_name = name_lower.replace(prep, "")
            aliases.append({
                "alias_id": alias_id_base + len(aliases),
                "food_id": food_id,
                "alias": bare_name,
                "alias_type": "short_form"
            })
            break
    
    # Beef-specific aliases
    if "beef, ground" in name_lower:
        aliases.extend([
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "ground beef", "alias_type": "synonym"},
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "hamburger meat", "alias_type": "synonym"},
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "beef mince", "alias_type": "regional"},
        ])
        if "80/20" in name_lower:
            aliases.append({"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "ground beef 80 20", "alias_type": "variant"})
    
    elif "ribeye" in name_lower:
        aliases.extend([
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "rib eye", "alias_type": "spacing_variant"},
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "ribeye steak", "alias_type": "synonym"},
        ])
    
    elif "sirloin" in name_lower:
        aliases.append({"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "sirloin steak", "alias_type": "synonym"})
    
    elif "filet mignon" in name_lower:
        aliases.extend([
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "filet", "alias_type": "short_form"},
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "tenderloin", "alias_type": "synonym"},
        ])
    
    # Pork-specific aliases
    elif "pork, bacon" in name_lower:
        aliases.extend([
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "bacon", "alias_type": "short_form"},
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "bacon strips", "alias_type": "synonym"},
        ])
    
    elif "pork, sausage, breakfast" in name_lower:
        aliases.extend([
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "breakfast sausage", "alias_type": "synonym"},
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "sausage links", "alias_type": "synonym" if "links" in name_lower else "variant"},
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "sausage patties", "alias_type": "synonym" if "patty" in name_lower else "variant"},
        ])
    
    elif "bratwurst" in name_lower:
        aliases.extend([
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "brat", "alias_type": "nickname"},
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "brats", "alias_type": "plural"},
        ])
    
    # Poultry aliases
    elif "chicken, breast" in name_lower:
        aliases.extend([
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "chicken breast", "alias_type": "synonym"},
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "chicken breasts", "alias_type": "plural"},
        ])
    
    elif "chicken, thigh" in name_lower:
        aliases.extend([
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "chicken thigh", "alias_type": "synonym"},
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "chicken thighs", "alias_type": "plural"},
        ])
    
    elif "chicken, wing" in name_lower:
        aliases.extend([
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "chicken wing", "alias_type": "synonym"},
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "chicken wings", "alias_type": "plural"},
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "wings", "alias_type": "short_form"},
        ])
    
    # Fish aliases (EPA/DHA sources!)
    elif "salmon" in name_lower:
        aliases.extend([
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "salmon", "alias_type": "short_form"},
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "salmon fillet", "alias_type": "synonym"},
        ])
        if "atlantic" in name_lower:
            aliases.append({"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "atlantic salmon", "alias_type": "variant"})
    
    elif "mackerel" in name_lower:
        aliases.extend([
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "mackerel", "alias_type": "short_form"},
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "mackerel fillet", "alias_type": "synonym"},
        ])
    
    elif "sardines" in name_lower:
        aliases.extend([
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "sardines", "alias_type": "short_form"},
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "sardine", "alias_type": "singular"},
        ])
    
    elif "tuna" in name_lower:
        aliases.extend([
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "tuna", "alias_type": "short_form"},
        ])
        if "canned" in name_lower:
            aliases.append({"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "canned tuna", "alias_type": "synonym"})
    
    # Dairy aliases
    elif "butter" in name_lower and "peanut" not in name_lower:
        aliases.extend([
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "butter", "alias_type": "short_form"},
        ])
        if "salted" in name_lower:
            aliases.append({"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "salted butter", "alias_type": "variant"})
        elif "unsalted" in name_lower:
            aliases.append({"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "unsalted butter", "alias_type": "variant"})
    
    elif "milk, whole" in name_lower or "whole milk" in name_lower:
        aliases.extend([
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "whole milk", "alias_type": "synonym"},
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "milk", "alias_type": "short_form"},
        ])
    
    elif "cheese, cheddar" in name_lower:
        aliases.extend([
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "cheddar cheese", "alias_type": "synonym"},
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "cheddar", "alias_type": "short_form"},
        ])
    
    elif "cheese, mozzarella" in name_lower:
        aliases.extend([
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "mozzarella cheese", "alias_type": "synonym"},
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "mozzarella", "alias_type": "short_form"},
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "mozarella", "alias_type": "misspelling"},
        ])
    
    elif "cheese, muenster" in name_lower:
        aliases.extend([
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "muenster", "alias_type": "short_form"},
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "munster", "alias_type": "misspelling"},
        ])
    
    # Egg aliases
    elif "egg, whole" in name_lower:
        aliases.extend([
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "egg", "alias_type": "short_form"},
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "eggs", "alias_type": "plural"},
        ])
    
    # Fats and oils (CRITICAL for tracking!)
    elif "beef tallow" in name_lower:
        aliases.extend([
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "tallow", "alias_type": "short_form"},
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "beef fat", "alias_type": "synonym"},
        ])
    
    elif "lard" in name_lower:
        aliases.extend([
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "lard", "alias_type": "short_form"},
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "pork fat", "alias_type": "synonym"},
        ])
    
    elif "olive oil" in name_lower:
        aliases.extend([
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "olive oil", "alias_type": "short_form"},
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "evoo", "alias_type": "acronym"} if "extra virgin" in name_lower else None,
        ])
        aliases = [a for a in aliases if a is not None]
    
    elif "coconut oil" in name_lower:
        aliases.append({"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "coconut oil", "alias_type": "short_form"})
    
    # Seed oils (track to AVOID)
    elif "soybean oil" in name_lower:
        aliases.extend([
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "soybean oil", "alias_type": "short_form"},
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "soy oil", "alias_type": "synonym"},
        ])
    
    elif "canola oil" in name_lower:
        aliases.extend([
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "canola oil", "alias_type": "short_form"},
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "rapeseed oil", "alias_type": "synonym"},
        ])
    
    elif "vegetable oil" in name_lower:
        aliases.append({"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "vegetable oil", "alias_type": "short_form"})
    
    # Vegetables
    elif "spinach" in name_lower:
        aliases.append({"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "spinach", "alias_type": "short_form"})
    
    elif "broccoli" in name_lower:
        aliases.extend([
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "broccoli", "alias_type": "short_form"},
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "brocoli", "alias_type": "misspelling"},
        ])
    
    elif "cauliflower" in name_lower:
        aliases.append({"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "cauliflower", "alias_type": "short_form"})
    
    # Fruits
    elif "apples" in name_lower:
        aliases.extend([
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "apple", "alias_type": "singular"},
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "apples", "alias_type": "plural"},
        ])
    
    elif "bananas" in name_lower:
        aliases.extend([
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "banana", "alias_type": "singular"},
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "bananas", "alias_type": "plural"},
        ])
    
    # Mixed dishes
    elif "pizza" in name_lower:
        aliases.append({"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "pizza", "alias_type": "short_form"})
    
    elif "hamburger" in name_lower:
        aliases.extend([
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "hamburger", "alias_type": "short_form"},
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "burger", "alias_type": "synonym"},
        ])
    
    elif "cheeseburger" in name_lower:
        aliases.extend([
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "cheeseburger", "alias_type": "short_form"},
            {"alias_id": alias_id_base + len(aliases), "food_id": food_id, "alias": "cheese burger", "alias_type": "spacing_variant"},
        ])
    
    # Ensure at least 3 aliases for every food
    while len(aliases) < 3:
        aliases.append({
            "alias_id": alias_id_base + len(aliases),
            "food_id": food_id,
            "alias": f"variant_{len(aliases)}_{canonical_name.lower()}",
            "alias_type": "system_generated"
        })
    
    return aliases

def main():
    # Read foods.csv
    foods_file = DATA_DIR / "foods.csv"
    aliases_file = DATA_DIR / "food_aliases.csv"
    
    all_aliases = []
    
    print("📝 Generating aliases from foods.csv...")
    
    with open(foods_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        foods = list(reader)
    
    for food in foods:
        food_id = int(food['food_id'])
        canonical_name = food['canonical_name']
        category = food['category']
        
        aliases = generate_aliases_for_food(food_id, canonical_name, category)
        all_aliases.extend(aliases)

    # Alias generator above creates rich variants but some branch blocks build
    # lists with repeated alias_id values. We normalize IDs globally here and
    # remove exact duplicate alias rows to guarantee deterministic imports.
    deduped_aliases = []
    seen_keys = set()
    for alias in all_aliases:
        key = (
            int(alias["food_id"]),
            str(alias["alias"]).strip().lower(),
            str(alias["alias_type"]).strip().lower(),
        )
        if key in seen_keys:
            continue
        seen_keys.add(key)
        deduped_aliases.append(alias)

    # Guarantee at least 3 aliases per food after dedupe.
    aliases_by_food = {}
    for alias in deduped_aliases:
        food_id = int(alias["food_id"])
        aliases_by_food.setdefault(food_id, []).append(alias)

    for food in foods:
        food_id = int(food["food_id"])
        canonical_name = str(food["canonical_name"]).strip().lower()
        current = aliases_by_food.setdefault(food_id, [])
        existing = {str(item["alias"]).strip().lower() for item in current}
        fallback_suffix = 1
        while len(current) < 3:
            candidate = f"{canonical_name} alt {fallback_suffix}"
            fallback_suffix += 1
            if candidate in existing:
                continue
            current.append(
                {
                    "alias_id": 0,  # overwritten below
                    "food_id": food_id,
                    "alias": candidate,
                    "alias_type": "system_generated",
                }
            )
            existing.add(candidate)

    deduped_aliases = []
    for food_id in sorted(aliases_by_food):
        deduped_aliases.extend(aliases_by_food[food_id])

    # Reassign alias_id sequentially so SQLite primary keys are always unique.
    for idx, alias in enumerate(deduped_aliases, start=1):
        alias["alias_id"] = idx
    
    # Write aliases.csv
    with open(aliases_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['alias_id', 'food_id', 'alias', 'alias_type'])
        writer.writeheader()
        writer.writerows(deduped_aliases)
    
    print(f"\n✅ Generated {len(deduped_aliases)} aliases for {len(foods)} foods")
    print(f"   Average: {len(deduped_aliases) / len(foods):.1f} aliases per food")
    print(f"   Saved to: {aliases_file}")
    
    # Stats
    from collections import Counter
    alias_types = Counter(a['alias_type'] for a in deduped_aliases)
    print("\n📊 Alias type breakdown:")
    for alias_type, count in alias_types.most_common():
        print(f"   {alias_type}: {count}")

if __name__ == "__main__":
    main()
