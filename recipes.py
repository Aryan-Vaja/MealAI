# recipes.py
"""
Load recipes from JSON and score them against pantry items.

Each recipe is:
{
    "title": str,
    "ingredients": [str, ...],
    "instructions": str (optional)
}
"""

import json
from pathlib import Path
from typing import List, Dict


def load_recipes(path: Path) -> List[Dict]:
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    return data


def score_recipes(recipes: List[Dict], pantry_items: List[str], top_k: int = 5) -> List[Dict]:
    pantry_set = set(i.lower().strip() for i in pantry_items)
    scored = []
    for r in recipes:
        ingredients = [ing.lower().strip() for ing in r.get("ingredients", [])]
        used = [ing for ing in ingredients if ing in pantry_set]
        missing = [ing for ing in ingredients if ing not in pantry_set]
        # Simple scoring: proportion of ingredients available, penalise missing count
        if ingredients:
            score = len(used) / len(ingredients) - 0.1 * len(missing)
        else:
            score = 0
        scored.append(
            {
                "title": r.get("title", "Unknown"),
                "ingredients": ingredients,
                "used": used,
                "missing": missing,
                "score": score,
                "instructions": r.get("instructions", ""),
            }
        )
    scored_sorted = sorted(scored, key=lambda x: x["score"], reverse=True)
    return scored_sorted[:top_k]
