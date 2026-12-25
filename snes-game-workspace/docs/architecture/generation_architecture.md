# Procedural Generation Architecture

Generation is deterministic composition from shipped content vocabularies, not runtime AI. A master seed derives independent named streams for world, regions, towns, NPCs, narrative, dungeons, floors, layout, encounters, loot, secrets, decoration, and other domains so adding one random draw does not unpredictably reshuffle unrelated content.

Every persistent generated artifact records generator/content/schema versions and stable component IDs. Required gameplay is validated for reachability, solvability, budget, fairness, and compatibility. Invalid results are repaired or regenerated deterministically under documented fallback rules.
