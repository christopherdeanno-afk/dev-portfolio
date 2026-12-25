#!/usr/bin/env python3
"""Create SQLite database from CSV files (full schema, deterministic rebuild)."""

from __future__ import annotations

import csv
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"


def _read_csv_rows(filename: str) -> list[dict[str, str]]:
    path = DATA_DIR / filename
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def create_database() -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    db_path = OUTPUT_DIR / "nutrition.db"

    # Rebuild from scratch so schema/data do not drift across runs.
    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(db_path)
    c = conn.cursor()

    c.execute("PRAGMA journal_mode=WAL")
    c.execute("PRAGMA synchronous=NORMAL")
    c.execute("PRAGMA foreign_keys=ON")

    # Core identity table.
    c.execute(
        """
        CREATE TABLE foods (
            food_id INTEGER PRIMARY KEY,
            canonical_name TEXT NOT NULL,
            category TEXT,
            subcategory TEXT,
            prep_state TEXT,
            brand TEXT,
            is_branded INTEGER,
            default_portion_id INTEGER
        )
        """
    )

    # Alias table for robust user text matching.
    c.execute(
        """
        CREATE TABLE food_aliases (
            alias_id INTEGER PRIMARY KEY,
            food_id INTEGER NOT NULL,
            alias TEXT NOT NULL,
            alias_type TEXT,
            FOREIGN KEY (food_id) REFERENCES foods(food_id)
        )
        """
    )

    # Household portions table for unit conversion into grams.
    c.execute(
        """
        CREATE TABLE food_portions (
            portion_id INTEGER PRIMARY KEY,
            food_id INTEGER NOT NULL,
            portion_name TEXT,
            portion_unit TEXT,
            grams REAL,
            notes TEXT,
            FOREIGN KEY (food_id) REFERENCES foods(food_id)
        )
        """
    )

    # Per-100g nutrient matrix (full 41-column source header).
    c.execute(
        """
        CREATE TABLE food_nutrients_per_100g (
            food_id INTEGER PRIMARY KEY,
            kcal REAL,
            protein_g REAL,
            fat_g REAL,
            carbs_g REAL,
            fiber_g REAL,
            sugar_g REAL,
            sodium_mg REAL,
            potassium_mg REAL,
            calcium_mg REAL,
            magnesium_mg REAL,
            phosphorus_mg REAL,
            iron_mg REAL,
            zinc_mg REAL,
            copper_mg REAL,
            manganese_mg REAL,
            selenium_mcg REAL,
            vit_a_mcg_rae REAL,
            vit_c_mg REAL,
            vit_d_mcg REAL,
            vit_e_mg REAL,
            vit_k_mcg REAL,
            thiamin_mg REAL,
            riboflavin_mg REAL,
            niacin_mg REAL,
            vit_b6_mg REAL,
            folate_mcg REAL,
            vit_b12_mcg REAL,
            choline_mg REAL,
            cholesterol_mg REAL,
            sat_fat_g REAL,
            mono_fat_g REAL,
            poly_fat_g REAL,
            omega3_g REAL,
            omega6_g REAL,
            stearic_acid_g REAL,
            butyric_acid_g REAL,
            epa_g REAL,
            dha_g REAL,
            oleic_acid_g REAL,
            linoleic_acid_g REAL,
            FOREIGN KEY (food_id) REFERENCES foods(food_id)
        )
        """
    )

    # Quality/provenance metadata.
    c.execute(
        """
        CREATE TABLE food_quality (
            food_id INTEGER PRIMARY KEY,
            confidence_0_to_1 REAL,
            completeness_0_to_1 REAL,
            conflict_flag INTEGER,
            conflict_notes TEXT,
            data_source TEXT,
            needs_usda_validation INTEGER,
            FOREIGN KEY (food_id) REFERENCES foods(food_id)
        )
        """
    )

    print("Importing foods...")
    foods = _read_csv_rows("foods.csv")
    c.executemany(
        "INSERT INTO foods VALUES (?,?,?,?,?,?,?,?)",
        [
            (
                row["food_id"],
                row["canonical_name"],
                row["category"],
                row["subcategory"],
                row["prep_state"],
                row["brand"],
                row["is_branded"],
                row["default_portion_id"],
            )
            for row in foods
        ],
    )

    print("Importing aliases...")
    aliases = _read_csv_rows("food_aliases.csv")
    c.executemany(
        "INSERT INTO food_aliases VALUES (?,?,?,?)",
        [
            (row["alias_id"], row["food_id"], row["alias"], row["alias_type"])
            for row in aliases
        ],
    )

    print("Importing portions...")
    portions = _read_csv_rows("food_portions.csv")
    c.executemany(
        "INSERT INTO food_portions VALUES (?,?,?,?,?,?)",
        [
            (
                row["portion_id"],
                row["food_id"],
                row["portion_name"],
                row["portion_unit"],
                row["grams"],
                row["notes"],
            )
            for row in portions
        ],
    )

    print("Importing nutrient profiles...")
    nutrients = _read_csv_rows("food_nutrients_per_100g.csv")
    nutrient_cols = [
        "food_id",
        "kcal",
        "protein_g",
        "fat_g",
        "carbs_g",
        "fiber_g",
        "sugar_g",
        "sodium_mg",
        "potassium_mg",
        "calcium_mg",
        "magnesium_mg",
        "phosphorus_mg",
        "iron_mg",
        "zinc_mg",
        "copper_mg",
        "manganese_mg",
        "selenium_mcg",
        "vit_a_mcg_rae",
        "vit_c_mg",
        "vit_d_mcg",
        "vit_e_mg",
        "vit_k_mcg",
        "thiamin_mg",
        "riboflavin_mg",
        "niacin_mg",
        "vit_b6_mg",
        "folate_mcg",
        "vit_b12_mcg",
        "choline_mg",
        "cholesterol_mg",
        "sat_fat_g",
        "mono_fat_g",
        "poly_fat_g",
        "omega3_g",
        "omega6_g",
        "stearic_acid_g",
        "butyric_acid_g",
        "epa_g",
        "dha_g",
        "oleic_acid_g",
        "linoleic_acid_g",
    ]
    c.executemany(
        f"INSERT INTO food_nutrients_per_100g VALUES ({','.join(['?'] * len(nutrient_cols))})",
        [tuple(row.get(col) for col in nutrient_cols) for row in nutrients],
    )

    print("Importing quality metadata...")
    quality = _read_csv_rows("food_quality.csv")
    quality_cols = [
        "food_id",
        "confidence_0_to_1",
        "completeness_0_to_1",
        "conflict_flag",
        "conflict_notes",
        "data_source",
        "needs_usda_validation",
    ]
    c.executemany(
        f"INSERT INTO food_quality VALUES ({','.join(['?'] * len(quality_cols))})",
        [tuple(row.get(col) for col in quality_cols) for row in quality],
    )

    # Lookup indexes for runtime query speed.
    c.execute("CREATE INDEX idx_aliases_food_id ON food_aliases(food_id)")
    c.execute("CREATE INDEX idx_aliases_alias ON food_aliases(alias)")
    c.execute("CREATE INDEX idx_portions_food_id ON food_portions(food_id)")
    c.execute("CREATE INDEX idx_foods_name ON foods(canonical_name)")
    c.execute("CREATE INDEX idx_foods_category ON foods(category)")

    conn.commit()
    conn.close()
    print(f"✅ Created database: {db_path}")


if __name__ == "__main__":
    create_database()
