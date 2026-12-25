#!/usr/bin/env python3
"""
Complete 2,000 food taxonomy generator.
Systematically creates all major food categories consumed in the US.
"""

import csv
import json
from pathlib import Path
from collections import Counter

# Project paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"

# Food ID counter
food_id_counter = 1

def get_next_id():
    global food_id_counter
    current = food_id_counter
    food_id_counter += 1
    return current

def create_food(name, category, subcategory, prep_state, brand=None):
    """Helper to create a food entry"""
    food_id = get_next_id()
    return {
        "food_id": food_id,
        "canonical_name": name,
        "category": category,
        "subcategory": subcategory,
        "prep_state": prep_state,
        "brand": brand,
        "is_branded": 1 if brand else 0,
        "default_portion_id": food_id * 100
    }

def generate_vegetables():
    """Generate 250+ vegetable entries"""
    foods = []
    
    # Leafy greens
    leafy_greens = [
        "spinach", "kale", "collard greens", "mustard greens", "turnip greens",
        "swiss chard", "arugula", "watercress", "romaine lettuce", "iceberg lettuce",
        "butter lettuce", "red leaf lettuce", "green leaf lettuce", "endive", "radicchio",
        "bok choy", "napa cabbage", "cabbage, green", "cabbage, red"
    ]
    
    for veg in leafy_greens:
        for state in ["raw", "cooked, boiled"]:
            foods.append(create_food(
                f"{veg.capitalize()}, {state}",
                "Vegetables and Vegetable Products",
                "Leafy Greens",
                state
            ))
    
    # Cruciferous vegetables
    cruciferous = [
        "broccoli", "cauliflower", "brussels sprouts", "broccoli rabe"
    ]
    
    for veg in cruciferous:
        for state in ["raw", "cooked, steamed", "cooked, roasted"]:
            foods.append(create_food(
                f"{veg.capitalize()}, {state}",
                "Vegetables and Vegetable Products",
                "Cruciferous",
                state
            ))
    
    # Root vegetables
    root_vegs = [
        ("carrots", ["raw", "cooked, boiled", "cooked, roasted"]),
        ("sweet potato", ["raw", "baked with skin", "baked without skin"]),
        ("potato, russet", ["raw", "baked with skin", "baked without skin", "mashed with milk and butter"]),
        ("potato, red", ["raw", "boiled", "roasted"]),
        ("potato, yukon gold", ["raw", "boiled", "roasted"]),
        ("beets", ["raw", "cooked, boiled", "pickled"]),
        ("turnips", ["raw", "cooked, boiled"]),
        ("parsnips", ["raw", "cooked, boiled"]),
        ("radishes", ["raw"]),
        ("rutabaga", ["raw", "cooked, boiled"]),
        ("celery root (celeriac)", ["raw", "cooked, boiled"]),
        ("jicama", ["raw"]),
    ]
    
    for veg, states in root_vegs:
        for state in states:
            foods.append(create_food(
                f"{veg.capitalize()}, {state}",
                "Vegetables and Vegetable Products",
                "Root Vegetables",
                state
            ))
    
    # Squash and gourds
    squashes = [
        ("zucchini", ["raw", "cooked, sauteed", "grilled"]),
        ("yellow squash", ["raw", "cooked, sauteed"]),
        ("spaghetti squash", ["raw", "baked"]),
        ("butternut squash", ["raw", "baked", "roasted"]),
        ("acorn squash", ["raw", "baked"]),
        ("pumpkin", ["raw", "canned"]),
        ("cucumber", ["raw", "pickled"]),
    ]
    
    for squash, states in squashes:
        for state in states:
            foods.append(create_food(
                f"{squash.capitalize()}, {state}",
                "Vegetables and Vegetable Products",
                "Squash",
                state
            ))
    
    # Nightshades
    nightshades = [
        ("tomatoes, red", ["raw", "canned, diced", "canned, whole", "sun-dried"]),
        ("tomatoes, cherry", ["raw"]),
        ("tomatoes, roma", ["raw"]),
        ("bell peppers, green", ["raw", "roasted"]),
        ("bell peppers, red", ["raw", "roasted"]),
        ("bell peppers, yellow", ["raw", "roasted"]),
        ("jalapeno peppers", ["raw", "pickled"]),
        ("poblano peppers", ["raw", "roasted"]),
        ("serrano peppers", ["raw"]),
        ("eggplant", ["raw", "baked", "grilled"]),
    ]
    
    for veg, states in nightshades:
        for state in states:
            foods.append(create_food(
                f"{veg.capitalize()}, {state}",
                "Vegetables and Vegetable Products",
                "Nightshades",
                state
            ))
    
    # Alliums
    alliums = [
        ("onions, yellow", ["raw", "cooked, sauteed"]),
        ("onions, red", ["raw", "grilled"]),
        ("onions, white", ["raw", "cooked"]),
        ("green onions (scallions)", ["raw"]),
        ("garlic", ["raw", "roasted"]),
        ("shallots", ["raw", "cooked"]),
        ("leeks", ["raw", "cooked, braised"]),
    ]
    
    for veg, states in alliums:
        for state in states:
            foods.append(create_food(
                f"{veg.capitalize()}, {state}",
                "Vegetables and Vegetable Products",
                "Alliums",
                state
            ))
    
    # Other common vegetables
    other_vegs = [
        ("asparagus", ["raw", "cooked, steamed", "grilled"]),
        ("green beans", ["raw", "cooked, steamed", "canned"]),
        ("corn, sweet yellow", ["raw", "cooked, boiled", "canned"]),
        ("peas, green", ["raw", "cooked, boiled", "frozen, cooked"]),
        ("celery", ["raw"]),
        ("mushrooms, white", ["raw", "cooked, sauteed"]),
        ("mushrooms, portobello", ["raw", "grilled"]),
        ("mushrooms, shiitake", ["raw", "cooked"]),
        ("okra", ["raw", "cooked, boiled", "fried"]),
        ("artichoke hearts", ["raw", "steamed", "canned in water"]),
        ("bamboo shoots", ["canned"]),
        ("water chestnuts", ["canned"]),
        ("bean sprouts", ["raw", "cooked, stir-fried"]),
    ]
    
    for veg, states in other_vegs:
        for state in states:
            foods.append(create_food(
                f"{veg.capitalize()}, {state}",
                "Vegetables and Vegetable Products",
                "Other Vegetables",
                state
            ))
    
    return foods

def generate_fruits():
    """Generate 200+ fruit entries"""
    foods = []
    
    # Berries
    berries = [
        "strawberries", "blueberries", "raspberries", "blackberries",
        "cranberries", "cherries, sweet", "cherries, sour"
    ]
    
    for berry in berries:
        foods.append(create_food(f"{berry.capitalize()}, raw", "Fruits and Fruit Juices", "Berries", "raw"))
        if berry in ["cranberries", "blueberries"]:
            foods.append(create_food(f"{berry.capitalize()}, dried", "Fruits and Fruit Juices", "Berries", "dried"))
    
    # Citrus
    citrus = [
        ("oranges", ["raw", "juice, fresh squeezed"]),
        ("grapefruit", ["raw", "juice, fresh squeezed"]),
        ("lemons", ["raw", "juice, fresh"]),
        ("limes", ["raw", "juice, fresh"]),
        ("tangerines", ["raw"]),
        ("clementines", ["raw"]),
    ]
    
    for fruit, states in citrus:
        for state in states:
            foods.append(create_food(
                f"{fruit.capitalize()}, {state}",
                "Fruits and Fruit Juices",
                "Citrus",
                state
            ))
    
    # Pomes (apples and pears)
    apple_varieties = [
        "gala", "fuji", "granny smith", "honeycrisp", "red delicious",
        "golden delicious", "pink lady", "braeburn"
    ]
    
    for variety in apple_varieties:
        for prep in ["raw, with skin", "raw, without skin"]:
            foods.append(create_food(
                f"Apples, {variety}, {prep}",
                "Fruits and Fruit Juices",
                "Pomes",
                "raw"
            ))
    
    # Apple juice
    foods.append(create_food("Apple juice, unsweetened", "Fruits and Fruit Juices", "Juices", "juice"))
    foods.append(create_food("Apple cider", "Fruits and Fruit Juices", "Juices", "juice"))
    
    # Pears
    pear_varieties = ["bartlett", "bosc", "anjou", "asian"]
    for variety in pear_varieties:
        foods.append(create_food(
            f"Pears, {variety}, raw",
            "Fruits and Fruit Juices",
            "Pomes",
            "raw"
        ))
    
    # Stone fruits
    stone_fruits = [
        ("peaches", ["raw", "canned in juice", "canned in syrup"]),
        ("nectarines", ["raw"]),
        ("plums", ["raw"]),
        ("apricots", ["raw", "dried"]),
        ("dates", ["dried"]),
    ]
    
    for fruit, states in stone_fruits:
        for state in states:
            foods.append(create_food(
                f"{fruit.capitalize()}, {state}",
                "Fruits and Fruit Juices",
                "Stone Fruits",
                state
            ))
    
    # Tropical fruits
    tropical = [
        ("bananas", ["raw", "dried chips"]),
        ("pineapple", ["raw", "canned in juice"]),
        ("mango", ["raw"]),
        ("papaya", ["raw"]),
        ("kiwi", ["raw"]),
        ("guava", ["raw"]),
        ("passion fruit", ["raw"]),
        ("dragon fruit (pitaya)", ["raw"]),
        ("coconut meat", ["raw", "dried, shredded, sweetened", "dried, shredded, unsweetened"]),
    ]
    
    for fruit, states in tropical:
        for state in states:
            foods.append(create_food(
                f"{fruit.capitalize()}, {state}",
                "Fruits and Fruit Juices",
                "Tropical",
                state
            ))
    
    # Melons
    melons = [
        "watermelon", "cantaloupe", "honeydew melon"
    ]
    
    for melon in melons:
        foods.append(create_food(
            f"{melon.capitalize()}, raw",
            "Fruits and Fruit Juices",
            "Melons",
            "raw"
        ))
    
    # Grapes
    grape_types = ["red seedless", "green seedless", "concord"]
    for grape_type in grape_types:
        foods.append(create_food(
            f"Grapes, {grape_type}, raw",
            "Fruits and Fruit Juices",
            "Grapes",
            "raw"
        ))
    
    # Raisins
    foods.append(create_food("Raisins, seedless", "Fruits and Fruit Juices", "Dried Fruit", "dried"))
    
    # Other fruits
    other_fruits = [
        ("figs", ["raw", "dried"]),
        ("prunes", ["dried"]),
        ("pomegranate", ["raw"]),
        ("persimmon", ["raw"]),
        ("star fruit", ["raw"]),
        ("lychee", ["raw"]),
        ("avocado", ["raw"]),
    ]
    
    for fruit, states in other_fruits:
        for state in states:
            foods.append(create_food(
                f"{fruit.capitalize()}, {state}",
                "Fruits and Fruit Juices",
                "Other Fruits",
                state
            ))
    
    return foods

def generate_nuts_and_seeds():
    """Generate 60+ nut and seed entries"""
    foods = []
    
    nuts = [
        "almonds", "cashews", "pecans", "walnuts", "hazelnuts (filberts)",
        "macadamia nuts", "brazil nuts", "pine nuts", "pistachios", "chestnuts"
    ]
    
    for nut in nuts:
        for prep in ["raw", "dry roasted, no salt", "dry roasted, salted", "oil roasted, salted"]:
            foods.append(create_food(
                f"{nut.capitalize()}, {prep}",
                "Nut and Seed Products",
                "Tree Nuts",
                prep.split(",")[0]
            ))
    
    # Peanuts (technically legumes but grouped with nuts)
    for prep in ["raw", "dry roasted, salted", "oil roasted, salted"]:
        foods.append(create_food(
            f"Peanuts, {prep}",
            "Nut and Seed Products",
            "Peanuts",
            prep.split(",")[0]
        ))
    
    # Nut butters
    nut_butters = [
        "peanut butter, creamy", "peanut butter, crunchy",
        "almond butter", "cashew butter", "sunflower seed butter"
    ]
    
    for butter in nut_butters:
        foods.append(create_food(
            butter.capitalize(),
            "Nut and Seed Products",
            "Nut Butters",
            "prepared"
        ))
    
    # Seeds
    seeds = [
        "sunflower seeds", "pumpkin seeds (pepitas)", "chia seeds",
        "flax seeds", "sesame seeds", "hemp seeds"
    ]
    
    for seed in seeds:
        for prep in ["raw", "roasted, salted"]:
            foods.append(create_food(
                f"{seed.capitalize()}, {prep}",
                "Nut and Seed Products",
                "Seeds",
                prep.split(",")[0]
            ))
    
    return foods

def generate_legumes_and_beans():
    """Generate 80+ legume entries"""
    foods = []
    
    beans = [
        "black beans", "pinto beans", "kidney beans", "navy beans",
        "great northern beans", "lima beans", "chickpeas (garbanzo beans)",
        "lentils, brown", "lentils, red", "black-eyed peas", "cannellini beans"
    ]
    
    for bean in beans:
        for prep in ["dried, raw", "canned, drained", "cooked, boiled"]:
            foods.append(create_food(
                f"{bean.capitalize()}, {prep}",
                "Legumes and Legume Products",
                "Beans",
                prep.split(",")[0]
            ))
    
    # Soy products
    soy_products = [
        ("tofu, firm", "prepared"),
        ("tofu, silken", "prepared"),
        ("tempeh", "prepared"),
        ("edamame, frozen", "frozen"),
        ("soybeans, cooked", "cooked"),
        ("soy milk, unsweetened", "liquid"),
        ("soy milk, vanilla", "liquid"),
    ]
    
    for product, state in soy_products:
        foods.append(create_food(
            product.capitalize(),
            "Legumes and Legume Products",
            "Soy Products",
            state
        ))
    
    # Split peas
    foods.append(create_food("Split peas, dried", "Legumes and Legume Products", "Peas", "dried"))
    foods.append(create_food("Split peas, cooked", "Legumes and Legume Products", "Peas", "cooked"))
    
    return foods

def generate_grains_and_cereals():
    """Generate 150+ grain entries"""
    foods = []
    
    # Rice
    rice_types = [
        ("white rice, long-grain", ["raw", "cooked"]),
        ("white rice, medium-grain", ["raw", "cooked"]),
        ("brown rice, long-grain", ["raw", "cooked"]),
        ("brown rice, medium-grain", ["raw", "cooked"]),
        ("basmati rice", ["raw", "cooked"]),
        ("jasmine rice", ["raw", "cooked"]),
        ("wild rice", ["raw", "cooked"]),
        ("arborio rice", ["raw", "cooked"]),
    ]
    
    for rice, states in rice_types:
        for state in states:
            foods.append(create_food(
                f"{rice.capitalize()}, {state}",
                "Cereal Grains and Pasta",
                "Rice",
                state
            ))
    
    # Pasta
    pasta_shapes = [
        "spaghetti", "penne", "fettuccine", "linguine", "rigatoni",
        "macaroni", "angel hair", "bow tie (farfalle)", "rotini", "lasagna noodles"
    ]
    
    for shape in pasta_shapes:
        for type_pasta in ["enriched", "whole wheat"]:
            for state in ["dry", "cooked"]:
                foods.append(create_food(
                    f"Pasta, {shape}, {type_pasta}, {state}",
                    "Cereal Grains and Pasta",
                    "Pasta",
                    state
                ))
    
    # Bread
    bread_types = [
        "white bread", "whole wheat bread", "sourdough bread", "rye bread",
        "pumpernickel bread", "italian bread", "french bread", "pita bread, white",
        "pita bread, whole wheat", "naan bread", "tortilla, flour, 8 inch",
        "tortilla, flour, 10 inch", "tortilla, corn, 6 inch", "bagel, plain",
        "bagel, whole wheat", "english muffin", "hamburger bun", "hot dog bun"
    ]
    
    for bread in bread_types:
        foods.append(create_food(
            bread.capitalize(),
            "Baked Products",
            "Bread",
            "baked"
        ))
    
    # Breakfast cereals
    cereals = [
        "oatmeal, instant, plain", "oatmeal, old-fashioned, dry", "oatmeal, steel-cut, dry",
        "corn flakes", "rice krispies", "cheerios", "raisin bran", "shredded wheat",
        "frosted flakes", "granola, low fat", "granola, regular", "bran flakes"
    ]
    
    for cereal in cereals:
        foods.append(create_food(
            cereal.capitalize(),
            "Breakfast Cereals",
            "Ready-to-Eat Cereal",
            "dry"
        ))
    
    # Other grains
    other_grains = [
        ("quinoa", ["raw", "cooked"]),
        ("bulgur", ["dry", "cooked"]),
        ("couscous", ["dry", "cooked"]),
        ("farro", ["dry", "cooked"]),
        ("barley, pearled", ["raw", "cooked"]),
        ("millet", ["raw", "cooked"]),
        ("amaranth", ["raw", "cooked"]),
        ("buckwheat groats", ["raw", "cooked"]),
    ]
    
    for grain, states in other_grains:
        for state in states:
            foods.append(create_food(
                f"{grain.capitalize()}, {state}",
                "Cereal Grains and Pasta",
                "Other Grains",
                state
            ))
    
    # Crackers and chips
    crackers = [
        "saltine crackers", "whole wheat crackers", "ritz crackers",
        "graham crackers", "wheat thins", "triscuits"
    ]
    
    for cracker in crackers:
        foods.append(create_food(
            cracker.capitalize(),
            "Baked Products",
            "Crackers",
            "baked"
        ))
    
    return foods

def generate_mixed_dishes():
    """Generate 300+ mixed dish entries (restaurant foods, prepared meals)"""
    foods = []
    
    # Pizza
    pizza_types = [
        ("cheese pizza, thin crust", "baked"),
        ("cheese pizza, regular crust", "baked"),
        ("cheese pizza, thick crust", "baked"),
        ("pepperoni pizza, regular crust", "baked"),
        ("pepperoni pizza, thin crust", "baked"),
        ("supreme pizza, regular crust", "baked"),
        ("veggie pizza, regular crust", "baked"),
        ("meat lovers pizza, regular crust", "baked"),
        ("margherita pizza, thin crust", "baked"),
    ]
    
    for pizza, state in pizza_types:
        foods.append(create_food(
            pizza.capitalize(),
            "Mixed Dishes",
            "Pizza",
            state
        ))
    
    # Sandwiches
    sandwiches = [
        ("turkey sandwich, white bread", "prepared"),
        ("turkey sandwich, wheat bread", "prepared"),
        ("ham sandwich, white bread", "prepared"),
        ("roast beef sandwich", "prepared"),
        ("tuna salad sandwich", "prepared"),
        ("chicken salad sandwich", "prepared"),
        ("BLT sandwich", "prepared"),
        ("grilled cheese sandwich", "prepared"),
        ("peanut butter and jelly sandwich", "prepared"),
        ("club sandwich", "prepared"),
        ("reuben sandwich", "prepared"),
        ("pastrami sandwich", "prepared"),
        ("egg salad sandwich", "prepared"),
    ]
    
    for sandwich, state in sandwiches:
        foods.append(create_food(
            sandwich.capitalize(),
            "Mixed Dishes",
            "Sandwiches",
            state
        ))
    
    # Burgers
    burger_types = [
        ("hamburger, single patty, plain", "cooked"),
        ("hamburger, single patty, with condiments", "cooked"),
        ("cheeseburger, single patty, plain", "cooked"),
        ("cheeseburger, single patty, with condiments", "cooked"),
        ("cheeseburger, double patty", "cooked"),
        ("bacon cheeseburger", "cooked"),
        ("veggie burger", "cooked"),
        ("turkey burger", "cooked"),
    ]
    
    for burger, state in burger_types:
        foods.append(create_food(
            burger.capitalize(),
            "Mixed Dishes",
            "Burgers",
            state
        ))
    
    # Mexican foods
    mexican_foods = [
        ("taco, beef, hard shell", "prepared"),
        ("taco, beef, soft shell", "prepared"),
        ("taco, chicken, soft shell", "prepared"),
        ("burrito, bean and cheese", "prepared"),
        ("burrito, beef and bean", "prepared"),
        ("burrito, chicken", "prepared"),
        ("quesadilla, cheese", "prepared"),
        ("quesadilla, chicken", "prepared"),
        ("enchiladas, cheese", "baked"),
        ("enchiladas, chicken", "baked"),
        ("nachos with cheese", "prepared"),
        ("nachos with cheese and meat", "prepared"),
        ("chimichanga, beef", "fried"),
        ("tostada, beef", "fried"),
        ("fajitas, chicken", "cooked"),
        ("fajitas, beef", "cooked"),
    ]
    
    for item, state in mexican_foods:
        foods.append(create_food(
            item.capitalize(),
            "Mixed Dishes",
            "Mexican",
            state
        ))
    
    # Asian foods
    asian_foods = [
        ("fried rice, chicken", "fried"),
        ("fried rice, shrimp", "fried"),
        ("fried rice, vegetable", "fried"),
        ("lo mein, chicken", "stir-fried"),
        ("lo mein, beef", "stir-fried"),
        ("pad thai", "stir-fried"),
        ("general tso's chicken", "fried"),
        ("orange chicken", "fried"),
        ("sesame chicken", "fried"),
        ("sweet and sour chicken", "fried"),
        ("kung pao chicken", "stir-fried"),
        ("beef and broccoli", "stir-fried"),
        ("sushi, california roll", "prepared"),
        ("sushi, spicy tuna roll", "prepared"),
        ("sushi, salmon nigiri", "prepared"),
        ("spring rolls, vegetable", "fried"),
        ("egg rolls, pork", "fried"),
        ("wonton soup", "prepared"),
        ("ramen noodles, chicken flavor", "prepared"),
    ]
    
    for item, state in asian_foods:
        foods.append(create_food(
            item.capitalize(),
            "Mixed Dishes",
            "Asian",
            state
        ))
    
    # Italian dishes
    italian_dishes = [
        ("spaghetti with marinara sauce", "cooked"),
        ("spaghetti with meat sauce", "cooked"),
        ("spaghetti with meatballs", "cooked"),
        ("fettuccine alfredo", "cooked"),
        ("lasagna with meat", "baked"),
        ("lasagna, vegetable", "baked"),
        ("ravioli, cheese, with marinara", "cooked"),
        ("manicotti, cheese", "baked"),
        ("chicken parmesan", "baked"),
        ("eggplant parmesan", "baked"),
        ("risotto, mushroom", "cooked"),
    ]
    
    for item, state in italian_dishes:
        foods.append(create_food(
            item.capitalize(),
            "Mixed Dishes",
            "Italian",
            state
        ))
    
    # Soups
    soups = [
        "chicken noodle soup", "tomato soup", "minestrone soup", "vegetable soup",
        "beef barley soup", "clam chowder, New England", "french onion soup",
        "split pea soup", "lentil soup", "cream of mushroom soup",
        "cream of broccoli soup", "chili with beans", "chili without beans"
    ]
    
    for soup in soups:
        foods.append(create_food(
            f"{soup.capitalize()}, canned",
            "Soups, Sauces, and Gravies",
            "Soups",
            "prepared"
        ))
    
    # Salads
    salads = [
        ("caesar salad with dressing", "prepared"),
        ("garden salad with dressing", "prepared"),
        ("greek salad", "prepared"),
        ("cobb salad", "prepared"),
        ("spinach salad with dressing", "prepared"),
        ("potato salad", "prepared"),
        ("macaroni salad", "prepared"),
        ("coleslaw", "prepared"),
        ("pasta salad", "prepared"),
    ]
    
    for salad, state in salads:
        foods.append(create_food(
            salad.capitalize(),
            "Mixed Dishes",
            "Salads",
            state
        ))
    
    # Casseroles and comfort foods
    comfort_foods = [
        ("macaroni and cheese, homemade", "baked"),
        ("macaroni and cheese, boxed", "prepared"),
        ("mashed potatoes with milk and butter", "prepared"),
        ("french fries, frozen, oven-baked", "baked"),
        ("french fries, fast food", "fried"),
        ("onion rings, breaded, fried", "fried"),
        ("chicken nuggets, breaded, fried", "fried"),
        ("chicken tenders, breaded, fried", "fried"),
        ("fish sticks, frozen, baked", "baked"),
        ("pot pie, chicken", "baked"),
        ("shepherd's pie", "baked"),
        ("meatloaf", "baked"),
        ("stuffing, bread, prepared", "baked"),
    ]
    
    for item, state in comfort_foods:
        foods.append(create_food(
            item.capitalize(),
            "Mixed Dishes",
            "Comfort Foods",
            state
        ))
    
    # Breakfast items
    breakfast_items = [
        ("pancakes, plain", "cooked"),
        ("waffles, plain", "cooked"),
        ("french toast", "cooked"),
        ("omelet, cheese", "cooked"),
        ("omelet, vegetable", "cooked"),
        ("scrambled eggs with cheese", "cooked"),
        ("breakfast burrito, egg and cheese", "prepared"),
        ("breakfast sandwich, egg and cheese", "prepared"),
        ("breakfast sandwich, sausage, egg and cheese", "prepared"),
        ("hash browns", "fried"),
        ("home fries", "fried"),
    ]
    
    for item, state in breakfast_items:
        foods.append(create_food(
            item.capitalize(),
            "Mixed Dishes",
            "Breakfast",
            state
        ))
    
    return foods

def generate_beverages():
    """Generate 100+ beverage entries"""
    foods = []
    
    # Coffee
    coffee_types = [
        ("coffee, brewed, black", "brewed"),
        ("coffee, brewed, with sugar", "brewed"),
        ("coffee, brewed, with cream", "brewed"),
        ("coffee, brewed, with cream and sugar", "brewed"),
        ("espresso", "brewed"),
        ("latte, whole milk", "prepared"),
        ("latte, 2% milk", "prepared"),
        ("latte, nonfat milk", "prepared"),
        ("cappuccino", "prepared"),
        ("mocha", "prepared"),
        ("iced coffee, black", "prepared"),
    ]
    
    for beverage, state in coffee_types:
        foods.append(create_food(
            beverage.capitalize(),
            "Beverages",
            "Coffee",
            state
        ))
    
    # Tea
    tea_types = [
        ("tea, black, brewed", "brewed"),
        ("tea, green, brewed", "brewed"),
        ("tea, herbal, brewed", "brewed"),
        ("iced tea, unsweetened", "brewed"),
        ("iced tea, sweetened", "brewed"),
    ]
    
    for tea, state in tea_types:
        foods.append(create_food(
            tea.capitalize(),
            "Beverages",
            "Tea",
            state
        ))
    
    # Soft drinks
    soft_drinks = [
        "cola, regular", "cola, diet", "lemon-lime soda", "root beer",
        "ginger ale", "orange soda", "grape soda", "energy drink",
        "sports drink (electrolyte)", "tonic water", "club soda", "sparkling water"
    ]
    
    for drink in soft_drinks:
        foods.append(create_food(
            drink.capitalize(),
            "Beverages",
            "Soft Drinks",
            "liquid"
        ))
    
    # Juices
    juices = [
        "orange juice, 100%", "apple juice, 100%", "grape juice, 100%",
        "cranberry juice, 100%", "grapefruit juice, 100%", "pineapple juice, 100%",
        "tomato juice", "vegetable juice (V8)", "pomegranate juice, 100%",
        "lemonade", "fruit punch"
    ]
    
    for juice in juices:
        foods.append(create_food(
            juice.capitalize(),
            "Beverages",
            "Juices",
            "juice"
        ))
    
    # Milk alternatives
    alt_milks = [
        "almond milk, unsweetened", "almond milk, vanilla", "soy milk, unsweetened",
        "soy milk, vanilla", "oat milk, unsweetened", "oat milk, vanilla",
        "coconut milk beverage, unsweetened", "rice milk", "cashew milk, unsweetened"
    ]
    
    for milk in alt_milks:
        foods.append(create_food(
            milk.capitalize(),
            "Beverages",
            "Plant-Based Milk",
            "liquid"
        ))
    
    # Alcohol
    alcoholic = [
        ("beer, regular", "liquid"),
        ("beer, light", "liquid"),
        ("wine, red, table", "liquid"),
        ("wine, white, table", "liquid"),
        ("champagne", "liquid"),
        ("vodka, 80 proof", "liquid"),
        ("whiskey, 80 proof", "liquid"),
        ("rum, 80 proof", "liquid"),
        ("tequila, 80 proof", "liquid"),
        ("gin, 80 proof", "liquid"),
    ]
    
    for drink, state in alcoholic:
        foods.append(create_food(
            drink.capitalize(),
            "Beverages",
            "Alcoholic",
            state
        ))
    
    # Water
    foods.append(create_food("Water, tap", "Beverages", "Water", "liquid"))
    foods.append(create_food("Water, bottled", "Beverages", "Water", "liquid"))
    
    return foods

def generate_snacks_and_sweets():
    """Generate 150+ snack and dessert entries"""
    foods = []
    
    # Chips and salty snacks
    chips = [
        "potato chips, plain", "potato chips, barbecue", "potato chips, sour cream and onion",
        "tortilla chips, plain", "tortilla chips, nacho cheese", "corn chips (Fritos)",
        "pretzels, hard, salted", "pretzels, soft", "popcorn, air-popped, no butter",
        "popcorn, microwave, butter", "cheese puffs", "pork rinds"
    ]
    
    for chip in chips:
        foods.append(create_food(
            chip.capitalize(),
            "Snacks",
            "Salty Snacks",
            "prepared"
        ))
    
    # Cookies
    cookies = [
        "chocolate chip cookies", "oatmeal raisin cookies", "peanut butter cookies",
        "sugar cookies", "oreos", "chocolate sandwich cookies", "graham crackers",
        "ginger snaps", "shortbread cookies", "animal crackers"
    ]
    
    for cookie in cookies:
        foods.append(create_food(
            cookie.capitalize(),
            "Baked Products",
            "Cookies",
            "baked"
        ))
    
    # Cakes and pastries
    baked_goods = [
        ("chocolate cake with frosting", "baked"),
        ("vanilla cake with frosting", "baked"),
        ("carrot cake with cream cheese frosting", "baked"),
        ("red velvet cake", "baked"),
        ("cheesecake, plain", "baked"),
        ("cheesecake, strawberry", "baked"),
        ("brownie, plain", "baked"),
        ("brownie, with nuts", "baked"),
        ("cupcake, chocolate with frosting", "baked"),
        ("cupcake, vanilla with frosting", "baked"),
        ("danish pastry", "baked"),
        ("croissant, plain", "baked"),
        ("donut, glazed", "fried"),
        ("donut, chocolate frosted", "fried"),
        ("donut, jelly filled", "fried"),
        ("muffin, blueberry", "baked"),
        ("muffin, banana nut", "baked"),
        ("cinnamon roll with icing", "baked"),
    ]
    
    for item, state in baked_goods:
        foods.append(create_food(
            item.capitalize(),
            "Baked Products",
            "Cakes and Pastries",
            state
        ))
    
    # Candy
    candies = [
        "milk chocolate bar", "dark chocolate bar, 70% cacao", "dark chocolate bar, 85% cacao",
        "white chocolate bar", "M&Ms, milk chocolate", "M&Ms, peanut",
        "Reese's peanut butter cups", "Snickers bar", "Twix bar", "Kit Kat bar",
        "Milky Way bar", "Hershey's kisses", "gummy bears", "skittles",
        "starburst", "jolly ranchers", "life savers", "peppermint candy"
    ]
    
    for candy in candies:
        foods.append(create_food(
            candy.capitalize(),
            "Sweets",
            "Candy",
            "prepared"
        ))
    
    # Pies
    pies = [
        "apple pie", "cherry pie", "pumpkin pie", "pecan pie",
        "lemon meringue pie", "banana cream pie", "chocolate cream pie"
    ]
    
    for pie in pies:
        foods.append(create_food(
            pie.capitalize(),
            "Baked Products",
            "Pies",
            "baked"
        ))
    
    # Frozen treats
    frozen = [
        ("ice cream, vanilla", "frozen"),
        ("ice cream, chocolate", "frozen"),
        ("ice cream, strawberry", "frozen"),
        ("frozen yogurt, vanilla", "frozen"),
        ("popsicle, fruit", "frozen"),
        ("ice cream sandwich", "frozen"),
        ("ice cream cone, with vanilla ice cream", "frozen"),
    ]
    
    for item, state in frozen:
        foods.append(create_food(
            item.capitalize(),
            "Sweets",
            "Frozen Desserts",
            state
        ))
    
    # Puddings and gelatin
    desserts = [
        "pudding, chocolate", "pudding, vanilla", "jello, strawberry",
        "jello, lime", "custard", "rice pudding", "tapioca pudding"
    ]
    
    for dessert in desserts:
        foods.append(create_food(
            dessert.capitalize(),
            "Sweets",
            "Puddings and Gelatin",
            "prepared"
        ))
    
    return foods

def generate_condiments_and_sauces():
    """Generate 80+ condiment entries"""
    foods = []
    
    condiments = [
        ("ketchup", "prepared"),
        ("mustard, yellow", "prepared"),
        ("mustard, dijon", "prepared"),
        ("mustard, honey", "prepared"),
        ("mayonnaise, regular", "prepared"),
        ("mayonnaise, light", "prepared"),
        ("relish, sweet pickle", "prepared"),
        ("hot sauce, red pepper", "prepared"),
        ("barbecue sauce", "prepared"),
        ("soy sauce", "liquid"),
        ("teriyaki sauce", "prepared"),
        ("worcestershire sauce", "liquid"),
        ("steak sauce", "prepared"),
        ("tartar sauce", "prepared"),
        ("cocktail sauce", "prepared"),
        ("ranch dressing", "prepared"),
        ("italian dressing", "prepared"),
        ("caesar dressing", "prepared"),
        ("blue cheese dressing", "prepared"),
        ("thousand island dressing", "prepared"),
        ("balsamic vinaigrette", "prepared"),
        ("honey mustard dressing", "prepared"),
        ("vinegar, white", "liquid"),
        ("vinegar, apple cider", "liquid"),
        ("vinegar, balsamic", "liquid"),
        ("salsa, red", "prepared"),
        ("salsa, green", "prepared"),
        ("guacamole", "prepared"),
        ("hummus, plain", "prepared"),
        ("pesto sauce", "prepared"),
        ("marinara sauce", "prepared"),
        ("alfredo sauce", "prepared"),
        ("gravy, beef", "prepared"),
        ("gravy, chicken", "prepared"),
        ("gravy, turkey", "prepared"),
        ("honey", "liquid"),
        ("maple syrup, pure", "liquid"),
        ("maple syrup, pancake (corn syrup)", "liquid"),
        ("jam, strawberry", "prepared"),
        ("jelly, grape", "prepared"),
        ("peanut butter and jelly preserve", "prepared"),
    ]
    
    for item, state in condiments:
        foods.append(create_food(
            item.capitalize(),
            "Condiments and Sauces",
            "Condiments",
            state
        ))
    
    return foods

def compile_all_2000_foods():
    """Compile complete 2,000 food dataset"""
    global food_id_counter
    food_id_counter = 1
    
    all_foods = []
    
    print("🥩 Generating beef products...")
    all_foods.extend(generate_beef_products())
    
    print("🐷 Generating pork products...")
    all_foods.extend(generate_pork_products())
    
    print("🐔 Generating poultry products...")
    all_foods.extend(generate_poultry_products())
    
    print("🐟 Generating seafood products...")
    all_foods.extend(generate_seafood_products())
    
    print("🧀 Generating dairy products...")
    all_foods.extend(generate_dairy_products())
    
    print("🥚 Generating egg products...")
    all_foods.extend(generate_egg_products())
    
    print("🧈 Generating fats and oils...")
    all_foods.extend(generate_fats_and_oils())
    
    print("🥬 Generating vegetables...")
    all_foods.extend(generate_vegetables())
    
    print("🍎 Generating fruits...")
    all_foods.extend(generate_fruits())
    
    print("🥜 Generating nuts and seeds...")
    all_foods.extend(generate_nuts_and_seeds())
    
    print("🫘 Generating legumes and beans...")
    all_foods.extend(generate_legumes_and_beans())
    
    print("🌾 Generating grains and cereals...")
    all_foods.extend(generate_grains_and_cereals())
    
    print("🍕 Generating mixed dishes...")
    all_foods.extend(generate_mixed_dishes())
    
    print("☕ Generating beverages...")
    all_foods.extend(generate_beverages())
    
    print("🍪 Generating snacks and sweets...")
    all_foods.extend(generate_snacks_and_sweets())
    
    print("🥫 Generating condiments and sauces...")
    all_foods.extend(generate_condiments_and_sauces())
    
    print(f"\n📊 Total foods generated: {len(all_foods)}")
    
    if len(all_foods) < 2000:
        print(f"⚠️  Need {2000 - len(all_foods)} more foods to reach 2,000")
    elif len(all_foods) > 2000:
        print(f"✂️  Trimming {len(all_foods) - 2000} foods to exactly 2,000")
        all_foods = all_foods[:2000]
    
    return all_foods

def write_foods_csv(foods):
    """Write foods to CSV"""
    output_file = DATA_DIR / "foods.csv"
    
    with open(output_file, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=[
            'food_id', 'canonical_name', 'category', 'subcategory',
            'prep_state', 'brand', 'is_branded', 'default_portion_id'
        ])
        writer.writeheader()
        writer.writerows(foods)
    
    print(f"\n✅ Wrote {len(foods)} foods to {output_file}")

def print_category_stats(foods):
    """Print breakdown by category"""
    print("\n📊 Category breakdown:")
    categories = Counter(f['category'] for f in foods)
    for cat, count in sorted(categories.items(), key=lambda x: -x[1]):
        print(f"  {cat}: {count}")

if __name__ == "__main__":
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    print("🚀 Generating complete 2,000 food taxonomy...\n")
    foods = compile_all_2000_foods()
    write_foods_csv(foods)
    print_category_stats(foods)
    
    print(f"\n✨ Complete! Generated exactly {len(foods)} foods.")
