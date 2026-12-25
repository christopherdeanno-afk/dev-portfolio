"""Workout service - exercise generation, tracking, progression."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal


@dataclass
class Exercise:
    """Single exercise."""
    name: str
    category: str  # push, pull, legs, core
    location: str  # in_cab, catwalk, parking_lot
    equipment: str  # none, resistance_bands, bodyweight
    difficulty: str  # beginner, intermediate, advanced
    sets: int
    reps: str  # Can be "10" or "10-12" or "AMRAP"
    rest_seconds: int
    instructions: str
    form_cues: list[str]
    progression: str


# Exercise database
EXERCISES = {
    # IN-CAB EXERCISES
    "seated_core_twist": Exercise(
        name="Seated Core Twist",
        category="core",
        location="in_cab",
        equipment="none",
        difficulty="beginner",
        sets=3,
        reps="15 each side",
        rest_seconds=30,
        instructions="Sit upright in driver's seat. Twist torso left and right, touching opposite elbow to seat.",
        form_cues=["Keep hips stable", "Exhale on twist", "Control the movement"],
        progression="Add resistance band for tension"
    ),
    
    "steering_wheel_isometric": Exercise(
        name="Steering Wheel Isometric Hold",
        category="push",
        location="in_cab",
        equipment="none",
        difficulty="beginner",
        sets=4,
        reps="30 seconds",
        rest_seconds=30,
        instructions="Grip steering wheel at 3 and 9 o'clock. Push hands together as hard as possible.",
        form_cues=["Breathe normally", "Max effort", "Keep shoulders down"],
        progression="Increase hold time to 45-60 seconds"
    ),
    
    "seated_leg_raise": Exercise(
        name="Seated Leg Raise",
        category="core",
        location="in_cab",
        equipment="none",
        difficulty="beginner",
        sets=3,
        reps="12-15",
        rest_seconds=30,
        instructions="Sit on edge of seat. Lift both legs straight out, hold 2 seconds, lower slowly.",
        form_cues=["Keep back straight", "Control the descent", "Squeeze abs"],
        progression="Add ankle weights or resistance band"
    ),
    
    # CATWALK EXERCISES
    "catwalk_pushup": Exercise(
        name="Catwalk Incline Push-Up",
        category="push",
        location="catwalk",
        equipment="none",
        difficulty="beginner",
        sets=3,
        reps="10-15",
        rest_seconds=60,
        instructions="Hands on catwalk rail, feet back at 45-degree angle. Lower chest to rail, push back up.",
        form_cues=["Full range of motion", "Keep core tight", "Don't let hips sag"],
        progression="Move feet further back to increase difficulty"
    ),
    
    "catwalk_step_up": Exercise(
        name="Catwalk Step-Up",
        category="legs",
        location="catwalk",
        equipment="none",
        difficulty="intermediate",
        sets=3,
        reps="12 each leg",
        rest_seconds=60,
        instructions="Step up onto catwalk with one foot. Drive through heel to stand. Step down slowly.",
        form_cues=["Full foot contact", "Drive through heel", "Control descent"],
        progression="Add pause at top or increase speed"
    ),
    
    "catwalk_dip": Exercise(
        name="Catwalk Tricep Dip",
        category="push",
        location="catwalk",
        equipment="none",
        difficulty="intermediate",
        sets=3,
        reps="8-12",
        rest_seconds=60,
        instructions="Hands on catwalk edge behind you, feet forward. Lower body by bending elbows, push back up.",
        form_cues=["Elbows back, not out", "Shoulders down", "Control the movement"],
        progression="Elevate feet or add weight"
    ),
    
    # PARKING LOT EXERCISES
    "parking_lot_squat": Exercise(
        name="Bodyweight Squat",
        category="legs",
        location="parking_lot",
        equipment="none",
        difficulty="beginner",
        sets=4,
        reps="15-20",
        rest_seconds=60,
        instructions="Feet shoulder-width apart. Sit back like sitting in chair. Stand back up.",
        form_cues=["Chest up", "Knees track over toes", "Full depth"],
        progression="Add pause at bottom or jump squats"
    ),
    
    "parking_lot_lunge": Exercise(
        name="Walking Lunge",
        category="legs",
        location="parking_lot",
        equipment="none",
        difficulty="intermediate",
        sets=3,
        reps="10 each leg",
        rest_seconds=60,
        instructions="Step forward into lunge. Back knee nearly touches ground. Push through front heel to next lunge.",
        form_cues=["Long stride", "Vertical torso", "Control descent"],
        progression="Add weight or increase stride length"
    ),
    
    "parking_lot_pushup": Exercise(
        name="Standard Push-Up",
        category="push",
        location="parking_lot",
        equipment="none",
        difficulty="intermediate",
        sets=3,
        reps="AMRAP",
        rest_seconds=90,
        instructions="Hands shoulder-width, body straight. Lower chest to ground, push back up.",
        form_cues=["Plank position", "Full range", "Don't let hips sag"],
        progression="Diamond push-ups or decline push-ups"
    ),
    
    "parking_lot_burpee": Exercise(
        name="Burpee",
        category="full_body",
        location="parking_lot",
        equipment="none",
        difficulty="advanced",
        sets=4,
        reps="10-15",
        rest_seconds=90,
        instructions="Squat down, kick feet back to plank, do push-up, jump feet forward, jump up.",
        form_cues=["Fast transitions", "Full push-up", "Explosive jump"],
        progression="Add tuck jump or increase speed"
    ),
    
    # RESISTANCE BAND EXERCISES
    "band_row": Exercise(
        name="Resistance Band Row",
        category="pull",
        location="in_cab",
        equipment="resistance_bands",
        difficulty="beginner",
        sets=3,
        reps="12-15",
        rest_seconds=45,
        instructions="Anchor band to steering wheel. Pull handles to chest, squeeze shoulder blades together.",
        form_cues=["Retract shoulders", "Pull elbows back", "Control return"],
        progression="Use thicker band or slow tempo"
    ),
    
    "band_chest_press": Exercise(
        name="Resistance Band Chest Press",
        category="push",
        location="in_cab",
        equipment="resistance_bands",
        difficulty="beginner",
        sets=3,
        reps="12-15",
        rest_seconds=45,
        instructions="Anchor band behind seat. Press handles forward until arms extended.",
        form_cues=["Stable core", "Full extension", "Control return"],
        progression="Use thicker band or add pause"
    ),
    
    "band_pull_apart": Exercise(
        name="Band Pull-Apart",
        category="pull",
        location="in_cab",
        equipment="resistance_bands",
        difficulty="beginner",
        sets=4,
        reps="20",
        rest_seconds=30,
        instructions="Hold band at chest level. Pull apart until arms fully extended to sides.",
        form_cues=["Straight arms", "Squeeze shoulder blades", "Slow and controlled"],
        progression="Use thicker band or increase reps"
    ),
    
    "band_bicep_curl": Exercise(
        name="Resistance Band Bicep Curl",
        category="pull",
        location="in_cab",
        equipment="resistance_bands",
        difficulty="beginner",
        sets=3,
        reps="15",
        rest_seconds=45,
        instructions="Stand on band. Curl handles up to shoulders, keeping elbows at sides.",
        form_cues=["Elbows stationary", "Full contraction", "Control descent"],
        progression="Use thicker band or slow tempo"
    ),
}


def generate_workout(
    location: Literal["in_cab", "catwalk", "parking_lot", "any"],
    duration_min: int,
    equipment: Literal["none", "resistance_bands", "any"] = "none",
    difficulty: Literal["beginner", "intermediate", "advanced", "any"] = "any",
    focus: Literal["full_body", "upper", "lower", "core", "any"] = "full_body"
) -> dict:
    """
    Generate a workout based on constraints.
    
    Args:
        location: Where workout will be performed
        duration_min: Time available in minutes
        equipment: Available equipment
        difficulty: Fitness level
        focus: Body part focus
    
    Returns:
        Dict with workout plan, exercises, estimated time
    """
    # Filter exercises by constraints
    available_exercises = []
    
    for exercise in EXERCISES.values():
        # Location filter
        if location != "any" and exercise.location != location:
            continue
        
        # Equipment filter
        if equipment != "any":
            if equipment == "none" and exercise.equipment != "none":
                continue
            if equipment == "resistance_bands" and exercise.equipment not in ["none", "resistance_bands"]:
                continue
        
        # Difficulty filter
        if difficulty != "any" and exercise.difficulty != difficulty:
            continue
        
        # Focus filter
        if focus != "any" and focus != "full_body":
            if focus == "upper" and exercise.category not in ["push", "pull"]:
                continue
            if focus == "lower" and exercise.category != "legs":
                continue
            if focus == "core" and exercise.category != "core":
                continue
        
        available_exercises.append(exercise)
    
    if not available_exercises:
        return {
            "error": "No exercises match your constraints",
            "suggestion": "Try 'any' for location or equipment"
        }
    
    # Estimate time per exercise (sets * reps * rest)
    # Rough estimate: 3 sets * 30 seconds per set * 60 seconds rest = 5 minutes per exercise
    exercises_that_fit = int(duration_min / 5)
    exercises_that_fit = max(3, min(exercises_that_fit, len(available_exercises)))
    
    # Select exercises
    if focus == "full_body":
        # Try to balance push/pull/legs/core
        selected = []
        categories_needed = ["push", "pull", "legs", "core"]
        
        for category in categories_needed:
            category_exercises = [e for e in available_exercises if e.category == category]
            if category_exercises and len(selected) < exercises_that_fit:
                selected.append(category_exercises[0])
        
        # Fill remaining with any exercises
        while len(selected) < exercises_that_fit:
            for ex in available_exercises:
                if ex not in selected:
                    selected.append(ex)
                    break
            else:
                break
    else:
        # Just take first N exercises
        selected = available_exercises[:exercises_that_fit]
    
    # Calculate total time
    total_time = 0
    for ex in selected:
        # Warmup: 2 min
        # Exercise time: sets * (30 sec work + rest)
        exercise_time = ex.sets * (30 + ex.rest_seconds) / 60
        total_time += exercise_time
    
    total_time += 2  # Warmup
    total_time = int(total_time)
    
    return {
        "workout_name": f"{difficulty.title()} {focus.title()} Workout",
        "location": location,
        "duration_estimate": f"{total_time} minutes",
        "equipment_needed": equipment,
        "difficulty": difficulty,
        "warmup": "2 minutes: Arm circles, leg swings, torso twists",
        "exercises": [
            {
                "name": ex.name,
                "category": ex.category,
                "sets": ex.sets,
                "reps": ex.reps,
                "rest": f"{ex.rest_seconds}s",
                "instructions": ex.instructions,
                "form_cues": ex.form_cues,
                "progression": ex.progression,
            }
            for ex in selected
        ],
        "cooldown": "2 minutes: Static stretching, deep breathing",
        "total_exercises": len(selected),
    }


def list_exercises(
    category: Literal["push", "pull", "legs", "core", "full_body", "all"] = "all",
    location: Literal["in_cab", "catwalk", "parking_lot", "all"] = "all",
    equipment: Literal["none", "resistance_bands", "all"] = "all"
) -> dict:
    """
    List available exercises with filters.
    
    Args:
        category: Exercise category
        location: Location filter
        equipment: Equipment filter
    
    Returns:
        Dict with filtered exercise list
    """
    filtered = []
    
    for exercise in EXERCISES.values():
        # Category filter
        if category != "all" and exercise.category != category:
            continue
        
        # Location filter
        if location != "all" and exercise.location != location:
            continue
        
        # Equipment filter
        if equipment != "all" and exercise.equipment != equipment:
            continue
        
        filtered.append({
            "name": exercise.name,
            "category": exercise.category,
            "location": exercise.location,
            "equipment": exercise.equipment,
            "difficulty": exercise.difficulty,
            "sets": exercise.sets,
            "reps": exercise.reps,
        })
    
    return {
        "total_exercises": len(filtered),
        "filters": {
            "category": category,
            "location": location,
            "equipment": equipment,
        },
        "exercises": filtered,
    }


def suggest_progression(current_exercise: str, current_level: str) -> dict:
    """
    Suggest progression for an exercise.
    
    Args:
        current_exercise: Name of current exercise
        current_level: Current difficulty level
    
    Returns:
        Dict with progression suggestions
    """
    # Find exercise
    exercise = None
    for ex in EXERCISES.values():
        if ex.name.lower() == current_exercise.lower():
            exercise = ex
            break
    
    if not exercise:
        return {
            "error": f"Exercise '{current_exercise}' not found",
            "available_exercises": list(EXERCISES.keys())
        }
    
    # Progression suggestions
    progressions = {
        "beginner": {
            "next_level": "intermediate",
            "suggestions": [
                "Increase reps by 2-3",
                "Decrease rest time by 10 seconds",
                "Add 1 more set",
                exercise.progression
            ]
        },
        "intermediate": {
            "next_level": "advanced",
            "suggestions": [
                "Increase reps by 3-5",
                "Decrease rest time by 15 seconds",
                "Add tempo (3 second negative)",
                exercise.progression
            ]
        },
        "advanced": {
            "next_level": "expert",
            "suggestions": [
                "Add weight/resistance",
                "Increase volume (more sets)",
                "Decrease rest to 30 seconds",
                exercise.progression
            ]
        }
    }
    
    current_prog = progressions.get(current_level, progressions["beginner"])
    
    return {
        "exercise": exercise.name,
        "current_level": current_level,
        "next_level": current_prog["next_level"],
        "current_prescription": f"{exercise.sets} sets x {exercise.reps} reps, {exercise.rest_seconds}s rest",
        "progression_options": current_prog["suggestions"],
        "form_reminders": exercise.form_cues,
    }


def calculate_workout_volume(exercises_completed: list[dict]) -> dict:
    """
    Calculate total workout volume.
    
    Args:
        exercises_completed: List of dicts with name, sets, reps
    
    Returns:
        Dict with volume metrics
    """
    total_sets = 0
    total_reps = 0
    exercises_done = len(exercises_completed)
    
    for ex in exercises_completed:
        sets = ex.get("sets", 0)
        reps = ex.get("reps", 0)
        
        total_sets += sets
        total_reps += sets * reps
    
    return {
        "exercises_completed": exercises_done,
        "total_sets": total_sets,
        "total_reps": total_reps,
        "average_reps_per_set": round(total_reps / total_sets, 1) if total_sets > 0 else 0,
    }
