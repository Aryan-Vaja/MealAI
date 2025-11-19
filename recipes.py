# recipes.py
"""
Recipe fetching and scoring for SmartPantry.
Integrates with Spoonacular API.
"""

import os
import requests
from typing import List, Dict
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("SPOONACULAR_API_KEY")
BASE_URL = "https://api.spoonacular.com/recipes/findByIngredients"


def fetch_recipes_from_api(ingredients: List[str], max_results: int = 5) -> List[Dict]:
    """
    Query Spoonacular for recipes based on given ingredients.
    """
    if not API_KEY:
        raise ValueError("Missing Spoonacular API key. Please set SPOONACULAR_API_KEY in .env")

    ingredients_str = ",".join(ingredients)
    params = {
        "ingredients": ingredients_str,
        "number": max_results,
        "ranking": 2,  # prioritize recipes that use more ingredients
        "ignorePantry": True,
        "apiKey": API_KEY,
    }

    response = requests.get(BASE_URL, params=params, timeout=10)
    response.raise_for_status()

    data = response.json()
    recipes = []
    for item in data:
        recipes.append({
            "title": item.get("title"),
            "used": [i["name"] for i in item.get("usedIngredients", [])],
            "missing": [i["name"] for i in item.get("missedIngredients", [])],
            "image": item.get("image"),
            "id": item.get("id"),
        })
    return recipes


def fetch_recipe_details(recipe_id: int) -> Dict:
    """
    Get full recipe details (instructions, etc.) from Spoonacular.
    """
    url = f"https://api.spoonacular.com/recipes/{recipe_id}/information"
    params = {"apiKey": API_KEY}
    res = requests.get(url, params=params, timeout=10)
    res.raise_for_status()
    return res.json()
