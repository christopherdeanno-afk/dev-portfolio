"""Nutrition service - macro calculations, food tracking, meal planning."""

from __future__ import annotations

import json
import re
import sqlite3
from dataclasses import dataclass
from datetime import date
from functools import lru_cache
from pathlib import Path
from typing import Literal


@dataclass
class MacroTarget:
    """Daily macro targets."""
    protein_g: float
    fat_g: float
    carbs_g: float
    calories: int


@dataclass
class FoodItem:
    """Single food item with macros."""
    name: str
    protein_g: float
    fat_g: float
    carbs_g: float
    calories: int
    serving_size: str
    carnivore_approved: bool
    keto_approved: bool


@dataclass
class DailyLog:
    """Daily food log."""
    date: str
    foods: list[FoodItem]
    total_protein: float
    total_fat: float
    total_carbs: float
    total_calories: int


# Carnivore-approved foods database
CARNIVORE_FOODS = {
    "ribeye steak": FoodItem("Ribeye Steak", 24, 22, 0, 291, "100g", True, True),
    "ground beef": FoodItem("Ground Beef (80/20)", 20, 20, 0, 254, "100g", True, True),
    "eggs": FoodItem("Eggs", 13, 11, 1, 155, "2 large", True, True),
    "bacon": FoodItem("Bacon", 37, 42, 1, 541, "100g", True, True),
    "salmon": FoodItem("Salmon", 25, 13, 0, 206, "100g", True, True),
    "chicken thigh": FoodItem("Chicken Thigh", 26, 15, 0, 229, "100g", True, True),
    "pork chop": FoodItem("Pork Chop", 27, 14, 0, 231, "100g", True, True),
    "butter": FoodItem("Butter", 1, 81, 0, 717, "100g", True, True),
    "cheese": FoodItem("Cheddar Cheese", 25, 33, 1, 403, "100g", True, True),
    "heavy cream": FoodItem("Heavy Cream", 2, 37, 3, 345, "100ml", True, True),
    # Generic bratwurst profile. Brand formulas vary; users can refine by label.
    "bratwurst sausage": FoodItem("Bratwurst Sausage", 13.7, 29.2, 2.9, 333, "100g", True, True),
    # Distinct cheese profile for common query matching.
    "muenster cheese": FoodItem("Muenster Cheese", 23.4, 30.0, 1.1, 368, "100g", True, True),
}

# Keto-approved (transitional) foods
KETO_FOODS = {
    "avocado": FoodItem("Avocado", 2, 15, 9, 160, "100g", False, True),
    "spinach": FoodItem("Spinach", 3, 0, 4, 23, "100g", False, True),
    "broccoli": FoodItem("Broccoli", 3, 0, 7, 34, "100g", False, True),
    "olive oil": FoodItem("Olive Oil", 0, 100, 0, 884, "100ml", False, True),
    "almonds": FoodItem("Almonds", 21, 50, 22, 579, "100g", False, True),
}

# Forbidden foods (seed oils, grains, sugar)
FORBIDDEN_FOODS = {
    "bread", "pasta", "rice", "corn", "soybean oil", "canola oil",
    "vegetable oil", "margarine", "sugar", "candy", "soda", "juice",
    "cereal", "crackers", "chips", "cookies", "cake",
}


# Alias normalization maps natural phrasing to canonical food keys.
FOOD_ALIASES = {
    "bratwurst": "bratwurst sausage",
    "bratwursts": "bratwurst sausage",
    "bratwurst sausage": "bratwurst sausage",
    "bratwurst sausages": "bratwurst sausage",
    "fresh bratwurst": "bratwurst sausage",
    "fresh bratwurst sausage": "bratwurst sausage",
    "fresh bratwurst sausages": "bratwurst sausage",
    "muenster": "muenster cheese",
    "muenster cheese": "muenster cheese",
    "sliced muenster": "muenster cheese",
    "sliced muenster cheese": "muenster cheese",
}


# Unit-to-grams helpers per canonical food for more reliable conversions.
# Each value is grams per one unit.
FOOD_UNIT_GRAMS = {
    "butter": {
        "g": 1.0,
        "gram": 1.0,
        "grams": 1.0,
        "oz": 28.35,
        "ounce": 28.35,
        "ounces": 28.35,
        "stick": 113.4,
        "sticks": 113.4,
        "tbsp": 14.2,
        "tablespoon": 14.2,
        "tablespoons": 14.2,
    },
    "muenster cheese": {
        "g": 1.0,
        "gram": 1.0,
        "grams": 1.0,
        "oz": 28.35,
        "ounce": 28.35,
        "ounces": 28.35,
        # Typical deli slice is variable; this gives a practical default.
        "slice": 28.0,
        "slices": 28.0,
    },
    "bratwurst sausage": {
        "g": 1.0,
        "gram": 1.0,
        "grams": 1.0,
        "oz": 28.35,
        "ounce": 28.35,
        "ounces": 28.35,
        # Common link weight approximation.
        "link": 85.0,
        "links": 85.0,
        "sausage": 85.0,
        "sausages": 85.0,
    },
}

# Integrated nutrition dataset (copied into Fitness_Coach root).
NUTRITION_DB_CANDIDATES = [
    Path("nutrition_data_2000/output/nutrition.db"),
    Path("data/nutrition_data_2000/output/nutrition.db"),
    Path("/home/deanno/Desktop/nutrition_data_2000/output/nutrition.db"),
]


def _clean_food_text(food_name: str) -> str:
    """Normalize user food text for alias matching and quantity parsing."""
    text = (food_name or "").lower().strip()
    # Keep slashes for fraction parsing; remove other punctuation noise.
    text = re.sub(r"[^a-z0-9/\s.]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def _word_fraction_multiplier(text: str) -> float | None:
    """Extract common verbal fractions (e.g., 'half a stick')."""
    if "half" in text:
        return 0.5
    if "quarter" in text:
        return 0.25
    return None


def _numeric_multiplier(text: str) -> float | None:
    """Extract leading numeric quantity from user phrase."""
    # Support simple fractions like "1/2 stick".
    frac = re.search(r"\b(\d+)\s*/\s*(\d+)\b", text)
    if frac:
        denom = float(frac.group(2))
        if denom > 0:
            return float(frac.group(1)) / denom

    num = re.search(r"\b\d+(?:\.\d+)?\b", text)
    if num:
        try:
            return float(num.group(0))
        except ValueError:
            return None
    return None


def _detect_unit(text: str) -> str | None:
    """Detect most relevant quantity unit in free-text food phrase."""
    units = [
        "fl oz",
        "tablespoons", "tablespoon", "tbsp",
        "teaspoons", "teaspoon", "tsp",
        "ounces", "ounce", "oz",
        "grams", "gram", "g",
        "servings", "serving",
        "cups", "cup",
        "sticks", "stick",
        "slices", "slice",
        "containers", "container",
        "cans", "can",
        "pieces", "piece",
        "links", "link",
        "sausages", "sausage",
    ]
    for unit in units:
        if re.search(rf"\b{re.escape(unit)}\b", text):
            return unit
    return None


def _normalize_unit_token(unit: str | None) -> str | None:
    """Normalize unit aliases/plurals to a canonical token."""
    if not unit:
        return None
    normalized = unit.strip().lower()
    unit_map = {
        "g": "g",
        "gram": "g",
        "grams": "g",
        "oz": "oz",
        "ounce": "oz",
        "ounces": "oz",
        "tbsp": "tbsp",
        "tablespoon": "tbsp",
        "tablespoons": "tbsp",
        "tsp": "tsp",
        "teaspoon": "tsp",
        "teaspoons": "tsp",
        "cup": "cup",
        "cups": "cup",
        "slice": "slice",
        "slices": "slice",
        "piece": "piece",
        "pieces": "piece",
        "serving": "serving",
        "servings": "serving",
        "stick": "stick",
        "sticks": "stick",
        "link": "link",
        "links": "link",
        "sausage": "link",
        "sausages": "link",
        "can": "can",
        "cans": "can",
        "container": "container",
        "containers": "container",
        "fl oz": "fl oz",
    }
    return unit_map.get(normalized, normalized)


def _strip_quantity_words(text: str) -> str:
    """Remove quantity-heavy tokens to improve food alias lookup."""
    stripped = _clean_food_text(text)
    stripped = re.sub(r"\b\d+(?:\.\d+)?(?:/\d+)?\b", " ", stripped)
    stripped = re.sub(
        r"\b(half|quarter|one|two|three|four|five|six|seven|eight|nine|ten|a|an|of)\b",
        " ",
        stripped,
    )
    stripped = re.sub(
        r"\b(fl oz|tablespoons?|tbsp|teaspoons?|tsp|ounces?|oz|grams?|g|servings?|cups?|sticks?|slices?|containers?|cans?|pieces?|links?|sausages?)\b",
        " ",
        stripped,
    )
    stripped = re.sub(r"\s+", " ", stripped).strip()
    return stripped


def _to_float_or_zero(value: object) -> float:
    """Safely coerce numeric fields from dataset rows into floats."""
    if value is None:
        return 0.0
    try:
        text = str(value).strip()
        if text in {"", "None", "null", "NULL"}:
            return 0.0
        return float(text)
    except (TypeError, ValueError):
        return 0.0


@lru_cache(maxsize=1)
def _dataset_db_path() -> Path | None:
    """Return first available integrated nutrition DB path."""
    for candidate in NUTRITION_DB_CANDIDATES:
        if candidate.exists():
            return candidate
    return None


def integrated_nutrition_db_status() -> dict:
    """Expose integrated dataset presence for API status/diagnostics."""
    path = _dataset_db_path()
    return {
        "available": path is not None,
        "path": str(path) if path else None,
    }


def _dataset_find_food_record(food_phrase: str) -> dict | None:
    """
    Find food row in integrated nutrition DB using alias matching.

    Returns dict with keys:
    - food_id
    - canonical_name
    - category
    - protein_g, fat_g, carbs_g, kcal (per 100g)
    """
    db_path = _dataset_db_path()
    if not db_path:
        return None

    raw_text = _clean_food_text(food_phrase)
    stripped_text = _strip_quantity_words(food_phrase)

    sql = """
        SELECT
            f.food_id,
            f.canonical_name,
            f.category,
            n.protein_g,
            n.fat_g,
            n.carbs_g,
            n.kcal
        FROM food_aliases a
        JOIN foods f ON f.food_id = a.food_id
        LEFT JOIN food_nutrients_per_100g n ON n.food_id = f.food_id
        WHERE lower(a.alias) = ?
        LIMIT 1
    """
    contains_sql = """
        SELECT
            f.food_id,
            f.canonical_name,
            f.category,
            n.protein_g,
            n.fat_g,
            n.carbs_g,
            n.kcal
        FROM food_aliases a
        JOIN foods f ON f.food_id = a.food_id
        LEFT JOIN food_nutrients_per_100g n ON n.food_id = f.food_id
        WHERE ? LIKE '%' || lower(a.alias) || '%'
          AND length(a.alias) >= 4
        ORDER BY length(a.alias) DESC
        LIMIT 1
    """

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    try:
        for candidate in (raw_text, stripped_text):
            if not candidate:
                continue
            row = conn.execute(sql, (candidate,)).fetchone()
            if row:
                return dict(row)

        for candidate in (raw_text, stripped_text):
            if not candidate:
                continue
            row = conn.execute(contains_sql, (candidate,)).fetchone()
            if row:
                return dict(row)
    finally:
        conn.close()
    return None


def _dataset_portion_grams(food_id: int, normalized_unit: str) -> float | None:
    """Lookup grams for one unit from food_portions table."""
    db_path = _dataset_db_path()
    if not db_path:
        return None

    candidates = [normalized_unit]
    plural_map = {
        "slice": "slices",
        "piece": "pieces",
        "cup": "cups",
    }
    if normalized_unit in plural_map:
        candidates.append(plural_map[normalized_unit])

    conn = sqlite3.connect(db_path)
    try:
        for unit in candidates:
            row = conn.execute(
                """
                SELECT grams
                FROM food_portions
                WHERE food_id = ? AND lower(portion_unit) = ?
                ORDER BY grams ASC
                LIMIT 1
                """,
                (food_id, unit),
            ).fetchone()
            if row and row[0] is not None:
                try:
                    grams = float(row[0])
                except (TypeError, ValueError):
                    continue
                if grams > 0:
                    return grams
    finally:
        conn.close()

    return None


def _dataset_grams_from_phrase(
    *,
    food_id: int,
    food_phrase: str,
    explicit_serving: float | None,
) -> float:
    """Convert phrase quantity into grams for dataset-backed foods."""
    phrase = _clean_food_text(food_phrase)
    unit = _normalize_unit_token(_detect_unit(phrase))

    if explicit_serving is not None:
        amount = max(0.0, float(explicit_serving))
    else:
        amount = _numeric_multiplier(phrase)
        if amount is None:
            amount = _word_fraction_multiplier(phrase)
        if amount is None:
            amount = 1.0
        amount = max(0.0, float(amount))

    if unit is None:
        # Default fallback: treat one quantity as 100g.
        return max(1.0, amount * 100.0)

    fixed_unit_grams = {
        "g": 1.0,
        "oz": 28.35,
        "tbsp": 14.2,
        "tsp": 4.8,
        "fl oz": 29.57,
        "stick": 113.4,
    }
    if unit in fixed_unit_grams:
        return max(1.0, amount * fixed_unit_grams[unit])

    portion_grams = _dataset_portion_grams(food_id, unit)
    if portion_grams:
        return max(1.0, amount * portion_grams)

    return max(1.0, amount * 100.0)


def _resolve_food_key(food_name: str) -> str:
    """Resolve user-entered name to canonical food key where possible."""
    text = _clean_food_text(food_name)
    if text in FOOD_ALIASES:
        return FOOD_ALIASES[text]

    # Substring alias fallback for natural phrases like
    # "4 fresh bratwurst sausages" or "5 ounces of sliced muenster cheese".
    for alias, canonical in FOOD_ALIASES.items():
        if alias in text:
            return canonical

    # Canonical key substring fallback for phrases like "half a stick of butter".
    for key in CARNIVORE_FOODS:
        if re.search(rf"\b{re.escape(key)}\b", text):
            return key
    for key in KETO_FOODS:
        if re.search(rf"\b{re.escape(key)}\b", text):
            return key

    return text


def _serving_multiplier_from_phrase(
    *,
    food_key: str,
    food_phrase: str,
    explicit_serving: float | None,
    base_serving_size: str,
) -> float:
    """
    Convert phrase-level quantity (units/amounts) into serving multipliers.

    If explicit_serving is provided, we trust it first.
    """
    # Parse base serving grams from "100g"/etc where possible.
    base_match = re.search(r"(\d+(?:\.\d+)?)\s*g\b", base_serving_size.lower())
    base_grams = float(base_match.group(1)) if base_match else None
    phrase = _clean_food_text(food_phrase)
    unit = _detect_unit(phrase)

    # If caller passed a serving number but phrase includes units (e.g. "5 ounces"),
    # interpret explicit serving as the amount in that unit.
    if explicit_serving is not None:
        if base_grams and base_grams > 0 and unit:
            unit_grams = FOOD_UNIT_GRAMS.get(food_key, {}).get(unit)
            if unit_grams:
                return max(0.0, float(explicit_serving) * unit_grams / base_grams)
        return max(0.0, float(explicit_serving))

    if base_grams is None or base_grams <= 0:
        return 1.0

    amount = _numeric_multiplier(phrase)
    if amount is None:
        amount = _word_fraction_multiplier(phrase)
    if amount is None:
        amount = 1.0

    if unit is None:
        return amount

    unit_grams = FOOD_UNIT_GRAMS.get(food_key, {}).get(unit)
    if not unit_grams:
        return amount

    total_grams = amount * unit_grams
    return max(0.0, total_grams / base_grams)


def calculate_bmr(weight_kg: float, height_cm: float, age: int, sex: Literal["male", "female"]) -> float:
    """
    Calculate Basal Metabolic Rate using Mifflin-St Jeor equation.
    
    Args:
        weight_kg: Body weight in kilograms
        height_cm: Height in centimeters
        age: Age in years
        sex: Biological sex
    
    Returns:
        BMR in calories/day
    """
    if sex == "male":
        bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) + 5
    else:
        bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) - 161
    
    return round(bmr, 1)


def calculate_tdee(bmr: float, activity_level: str) -> float:
    """
    Calculate Total Daily Energy Expenditure.
    
    Args:
        bmr: Basal metabolic rate
        activity_level: sedentary, light, moderate, active, very_active
    
    Returns:
        TDEE in calories/day
    """
    multipliers = {
        "sedentary": 1.2,      # Little to no exercise
        "light": 1.375,        # Light exercise 1-3 days/week
        "moderate": 1.55,      # Moderate exercise 3-5 days/week
        "active": 1.725,       # Heavy exercise 6-7 days/week
        "very_active": 1.9,    # Very heavy exercise, physical job
    }
    
    multiplier = multipliers.get(activity_level, 1.2)
    return round(bmr * multiplier, 0)


def calculate_protein_target(weight_kg: float, activity_level: str = "moderate") -> dict:
    """
    Calculate daily protein target.
    
    Fat-first carnivore estimate:
    - Non-active: ~0.7-1.0 g/kg bodyweight
    - Active: ~0.9-1.2 g/kg bodyweight
    
    This deliberately avoids defaulting to high-protein bodybuilding ranges.
    
    Args:
        weight_kg: Body weight in kilograms
        activity_level: Activity level (affects upper range)
    
    Returns:
        Dict with min_grams, optimal_grams, max_grams
    """
    if activity_level in ["active", "very_active"]:
        min_factor = 0.9
        optimal_factor = 1.0
        max_factor = 1.2
    else:
        min_factor = 0.7
        optimal_factor = 0.85
        max_factor = 1.0

    min_protein = round(weight_kg * min_factor, 1)
    optimal_protein = round(weight_kg * optimal_factor, 1)
    max_protein = round(weight_kg * max_factor, 1)
    
    return {
        "min_grams": min_protein,
        "optimal_grams": optimal_protein,
        "max_grams": max_protein,
        "rationale": (
            "Fat-first carnivore estimate: "
            f"{min_factor:.2f}-{max_factor:.2f}g per kg "
            f"({activity_level} activity)"
        ),
    }


def calculate_macro_targets(
    weight_kg: float,
    height_cm: float,
    age: int,
    sex: Literal["male", "female"],
    activity_level: str,
    goal: Literal["maintain", "cut", "bulk"] = "maintain",
    diet_mode: Literal["strict_carnivore", "keto"] = "strict_carnivore"
) -> MacroTarget:
    """
    Calculate complete macro targets.
    
    Args:
        weight_kg: Body weight in kg
        height_cm: Height in cm
        age: Age in years
        sex: Biological sex
        activity_level: Activity level
        goal: Weight goal
        diet_mode: Diet protocol
    
    Returns:
        MacroTarget with protein, fat, carbs, calories
    """
    # Calculate energy needs
    bmr = calculate_bmr(weight_kg, height_cm, age, sex)
    tdee = calculate_tdee(bmr, activity_level)
    
    # Adjust for goal
    if goal == "cut":
        target_calories = int(tdee * 0.8)  # 20% deficit
    elif goal == "bulk":
        target_calories = int(tdee * 1.1)  # 10% surplus
    else:
        target_calories = int(tdee)
    
    # Diet-specific macro distribution.
    if diet_mode == "strict_carnivore":
        # Fat-first carnivore target:
        # ~80% calories from fat, ~20% from protein, 0% carbs.
        carbs_g = 0
        carbs_calories = 0
        protein_g = round((target_calories * 0.20) / 4, 1)

        # Keep a minimal protein floor based on activity so aggressive cuts
        # don't collapse protein too low.
        protein_floor = calculate_protein_target(weight_kg, activity_level)["min_grams"]
        if protein_g < protein_floor:
            protein_g = protein_floor

        protein_calories = protein_g * 4
        fat_calories = max(0.0, target_calories - protein_calories - carbs_calories)
        fat_g = round(fat_calories / 9, 1)
    else:  # keto
        protein_target = calculate_protein_target(weight_kg, activity_level)
        protein_g = protein_target["optimal_grams"]
        protein_calories = protein_g * 4
        carbs_g = 20  # <20g for ketosis
        carbs_calories = carbs_g * 4
        remaining_calories = target_calories - protein_calories - carbs_calories
        fat_g = round(max(0.0, remaining_calories) / 9, 1)
    
    return MacroTarget(
        protein_g=protein_g,
        fat_g=fat_g,
        carbs_g=carbs_g,
        calories=target_calories
    )


def approve_food(food_name: str, diet_mode: Literal["strict_carnivore", "keto"] = "strict_carnivore") -> dict:
    """
    Check if food is approved for diet protocol.
    
    Args:
        food_name: Name of food
        diet_mode: Diet protocol
    
    Returns:
        Dict with approved status, reason, alternatives
    """
    raw_text = _clean_food_text(food_name)
    food_lower = _resolve_food_key(food_name)
    
    # Check forbidden foods
    for forbidden in FORBIDDEN_FOODS:
        if forbidden in raw_text:
            return {
                "approved": False,
                "food": food_name,
                "diet_mode": diet_mode,
                "reason": f"Contains {forbidden} - forbidden on all protocols (seed oils, grains, or sugar)",
                "alternatives": ["ribeye steak", "ground beef", "eggs", "bacon"],
                "severity": "forbidden"
            }
    
    # Check carnivore database
    if food_lower in CARNIVORE_FOODS:
        return {
            "approved": True,
            "food": food_name,
            "diet_mode": diet_mode,
            "reason": "Approved carnivore food - animal-based, zero carbs",
            "macros": {
                "protein": CARNIVORE_FOODS[food_lower].protein_g,
                "fat": CARNIVORE_FOODS[food_lower].fat_g,
                "carbs": CARNIVORE_FOODS[food_lower].carbs_g,
            },
            "severity": "approved"
        }
    
    # Check keto database
    if food_lower in KETO_FOODS:
        if diet_mode == "strict_carnivore":
            return {
                "approved": False,
                "food": food_name,
                "diet_mode": diet_mode,
                "reason": "Plant-based food - not allowed on strict carnivore (use keto mode if transitioning)",
                "alternatives": ["ribeye steak", "salmon", "eggs"],
                "severity": "not_carnivore"
            }
        else:  # keto mode
            return {
                "approved": True,
                "food": food_name,
                "diet_mode": diet_mode,
                "reason": "Approved for keto - low carb plant food",
                "macros": {
                    "protein": KETO_FOODS[food_lower].protein_g,
                    "fat": KETO_FOODS[food_lower].fat_g,
                    "carbs": KETO_FOODS[food_lower].carbs_g,
                },
                "severity": "keto_approved"
            }

    # Fallback to integrated nutrition dataset when not found in static maps.
    dataset_row = _dataset_find_food_record(food_name)
    if dataset_row:
        canonical = str(dataset_row.get("canonical_name") or food_name)
        category = str(dataset_row.get("category") or "").strip()
        carbs_100g = _to_float_or_zero(dataset_row.get("carbs_g"))
        protein_100g = _to_float_or_zero(dataset_row.get("protein_g"))
        fat_100g = _to_float_or_zero(dataset_row.get("fat_g"))

        category_lower = category.lower()
        carnivore_categories = {
            "beef products",
            "pork products",
            "poultry products",
            "finfish and shellfish",
            "dairy and egg products",
        }
        strict_ok = category_lower in carnivore_categories and carbs_100g <= 2.0
        keto_ok = carbs_100g <= 10.0

        if diet_mode == "strict_carnivore":
            approved = strict_ok
            reason = (
                f"Matched integrated dataset: {canonical} ({category}). "
                f"{'Fits strict carnivore heuristic.' if strict_ok else 'Outside strict carnivore heuristic.'}"
            )
        else:
            approved = keto_ok
            reason = (
                f"Matched integrated dataset: {canonical} ({category}). "
                f"{'Fits keto carb threshold.' if keto_ok else 'Exceeds keto carb threshold.'}"
            )

        return {
            "approved": approved,
            "food": food_name,
            "matched_food": canonical,
            "diet_mode": diet_mode,
            "reason": reason,
            "macros_per_100g": {
                "protein": round(protein_100g, 1),
                "fat": round(fat_100g, 1),
                "carbs": round(carbs_100g, 1),
            },
            "severity": "dataset_match",
        }
    
    # Unknown food
    return {
        "approved": False,
        "food": food_name,
        "diet_mode": diet_mode,
        "reason": "Unknown food - not in database. If animal-based, likely OK. If plant-based or processed, likely forbidden.",
        "recommendation": "Stick to known carnivore foods: beef, pork, chicken, fish, eggs, butter, cheese",
        "severity": "unknown"
    }


def track_macros(food_items: list[str], servings: list[float] | None = None) -> dict:
    """
    Track macros for list of foods.
    
    Args:
        food_items: List of food names
        servings: List of serving multipliers (default 1.0 each)
    
    Returns:
        Dict with total macros and breakdown
    """
    if servings is None or len(servings) != len(food_items):
        normalized_servings: list[float | None] = [None] * len(food_items)
    else:
        normalized_servings = [float(s) for s in servings]
    
    total_protein = 0.0
    total_fat = 0.0
    total_carbs = 0.0
    total_calories = 0
    breakdown = []
    
    for food_name, explicit_serving in zip(food_items, normalized_servings):
        food_lower = _resolve_food_key(food_name)
        
        # Try carnivore database
        if food_lower in CARNIVORE_FOODS:
            food = CARNIVORE_FOODS[food_lower]
            data_source = "built_in"
        # Try keto database
        elif food_lower in KETO_FOODS:
            food = KETO_FOODS[food_lower]
            data_source = "built_in"
        else:
            # Fallback to integrated nutrition dataset.
            dataset_row = _dataset_find_food_record(food_name)
            if dataset_row:
                food_id = int(dataset_row["food_id"])
                grams = _dataset_grams_from_phrase(
                    food_id=food_id,
                    food_phrase=food_name,
                    explicit_serving=explicit_serving,
                )
                factor = grams / 100.0
                protein = round(_to_float_or_zero(dataset_row.get("protein_g")) * factor, 1)
                fat = round(_to_float_or_zero(dataset_row.get("fat_g")) * factor, 1)
                carbs = round(_to_float_or_zero(dataset_row.get("carbs_g")) * factor, 1)
                calories = int(round(_to_float_or_zero(dataset_row.get("kcal")) * factor))

                total_protein += protein
                total_fat += fat
                total_carbs += carbs
                total_calories += calories

                breakdown.append(
                    {
                        "food": food_name,
                        "resolved_key": str(dataset_row.get("canonical_name") or food_lower),
                        "serving": f"{round(grams, 1)}g",
                        "protein": protein,
                        "fat": fat,
                        "carbs": carbs,
                        "calories": calories,
                        "data_source": "nutrition_data_2000",
                    }
                )
                continue

            # Unknown food - skip
            breakdown.append(
                {
                    "food": food_name,
                    "status": "unknown",
                    "resolved_key": food_lower,
                    "protein": 0,
                    "fat": 0,
                    "carbs": 0,
                    "calories": 0,
                    "note": (
                        "Food not in built-in or integrated nutrition dataset. "
                        "Add alias/profile or provide label macros for brand-specific tracking."
                    ),
                }
            )
            continue

        serving = _serving_multiplier_from_phrase(
            food_key=food_lower,
            food_phrase=food_name,
            explicit_serving=explicit_serving,
            base_serving_size=food.serving_size,
        )
        
        # Calculate for serving size
        protein = round(food.protein_g * serving, 1)
        fat = round(food.fat_g * serving, 1)
        carbs = round(food.carbs_g * serving, 1)
        calories = int(food.calories * serving)
        
        total_protein += protein
        total_fat += fat
        total_carbs += carbs
        total_calories += calories
        
        breakdown.append({
            "food": food_name,
            "resolved_key": food_lower,
            "serving": f"{round(serving, 3)}x {food.serving_size}",
            "protein": protein,
            "fat": fat,
            "carbs": carbs,
            "calories": calories,
            "data_source": data_source,
        })
    
    return {
        "total": {
            "protein_g": round(total_protein, 1),
            "fat_g": round(total_fat, 1),
            "carbs_g": round(total_carbs, 1),
            "calories": total_calories,
        },
        "breakdown": breakdown,
        "foods_tracked": len(food_items),
        "foods_found": len([b for b in breakdown if b.get("status") != "unknown"]),
    }


def suggest_meal(
    protein_target: float,
    time_available_min: int,
    equipment: Literal["air_fryer", "slow_cooker", "hot_plate", "none"] = "none",
    diet_mode: Literal["strict_carnivore", "keto"] = "strict_carnivore"
) -> dict:
    """
    Suggest a meal based on constraints.
    
    Args:
        protein_target: Target protein in grams
        time_available_min: Time available in minutes
        equipment: Available cooking equipment
        diet_mode: Diet protocol
    
    Returns:
        Dict with meal suggestion, macros, instructions
    """
    # Quick meals (<15 min)
    if time_available_min < 15:
        if equipment == "none":
            return {
                "meal": "Quick Carnivore Snack",
                "foods": ["eggs (3 large)", "cheese (50g)"],
                "macros": {"protein": 32, "fat": 28, "carbs": 2, "calories": 383},
                "prep_time": "10 min",
                "instructions": "Hard boil eggs ahead of time. Eat with cheese.",
                "equipment": "none (pre-cooked)",
            }
        else:
            return {
                "meal": "Pan-Fried Eggs & Bacon",
                "foods": ["eggs (3 large)", "bacon (4 strips)"],
                "macros": {"protein": 35, "fat": 38, "carbs": 2, "calories": 479},
                "prep_time": "12 min",
                "instructions": "Fry bacon until crispy. Cook eggs in bacon fat.",
                "equipment": "hot_plate",
            }
    
    # Medium meals (15-30 min)
    elif time_available_min < 30:
        if equipment == "air_fryer":
            return {
                "meal": "Air Fryer Ribeye",
                "foods": ["ribeye steak (300g)", "butter (20g)"],
                "macros": {"protein": 72, "fat": 80, "carbs": 0, "calories": 1017},
                "prep_time": "20 min",
                "instructions": "Season steak with salt. Air fry at 400°F for 12 min (medium-rare). Top with butter.",
                "equipment": "air_fryer",
            }
        else:
            return {
                "meal": "Ground Beef Bowl",
                "foods": ["ground beef (300g)", "eggs (2 large)", "cheese (30g)"],
                "macros": {"protein": 86, "fat": 78, "carbs": 2, "calories": 1018},
                "prep_time": "25 min",
                "instructions": "Brown ground beef. Scramble eggs. Mix together. Top with cheese.",
                "equipment": "hot_plate",
            }
    
    # Long meals (30+ min)
    else:
        if equipment == "slow_cooker":
            return {
                "meal": "Slow Cooker Chuck Roast",
                "foods": ["chuck roast (400g)", "butter (30g)"],
                "macros": {"protein": 96, "fat": 88, "carbs": 0, "calories": 1168},
                "prep_time": "8 hours (slow cooker)",
                "instructions": "Season roast with salt. Cook on low for 8 hours. Shred and mix with butter.",
                "equipment": "slow_cooker",
            }
        elif equipment == "air_fryer":
            return {
                "meal": "Air Fryer Chicken Thighs",
                "foods": ["chicken thighs (400g)", "butter (25g)"],
                "macros": {"protein": 104, "fat": 78, "carbs": 0, "calories": 1096},
                "prep_time": "35 min",
                "instructions": "Season thighs with salt. Air fry at 380°F for 25 min. Brush with melted butter.",
                "equipment": "air_fryer",
            }
        else:
            return {
                "meal": "Pan-Seared Salmon",
                "foods": ["salmon (350g)", "butter (25g)"],
                "macros": {"protein": 88, "fat": 64, "carbs": 0, "calories": 902},
                "prep_time": "40 min",
                "instructions": "Pat salmon dry. Sear skin-side down for 6 min. Flip and cook 4 min. Finish with butter.",
                "equipment": "hot_plate",
            }
