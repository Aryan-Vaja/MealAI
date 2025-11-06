# ml_stub.py
"""
ML stub to simulate ingredient detection.

Functions:
    detect_ingredients_from_image(image_bytes: bytes, hint: str) -> List[Dict]
"""

from typing import List, Dict
import random


def detect_ingredients_from_image(image_bytes: bytes, hint: str = None) -> List[Dict]:
    """
    Simulate detection of ingredients.

    - If `hint` maps to a known scene, return that scene's items.
    - If `image_bytes` filename-like hint contains a keyword, try to infer.
    - Otherwise return a random scene for demo purposes.

    Each detection is a dict: {"label": str, "confidence": float}
    """
    scenes = {
        "Breakfast (eggs, milk, bread)": [
            {"label": "egg", "confidence": 0.95},
            {"label": "milk", "confidence": 0.92},
            {"label": "bread", "confidence": 0.88},
        ],
        "Fruits (apple, banana, orange)": [
            {"label": "apple", "confidence": 0.96},
            {"label": "banana", "confidence": 0.93},
            {"label": "orange", "confidence": 0.90},
        ],
        "Pasta shelf (pasta, tomato sauce, parmesan)": [
            {"label": "pasta", "confidence": 0.94},
            {"label": "tomato sauce", "confidence": 0.90},
            {"label": "parmesan", "confidence": 0.85},
        ],
    }

    # Try exact hint match
    if hint in scenes:
        return scenes[hint]

    # Heuristic keyword check (hint may be filename or None)
    if hint:
        s = hint.lower()
        if "egg" in s or "breakfast" in s:
            return scenes["Breakfast (eggs, milk, bread)"]
        if "fruit" in s or "apple" in s or "banana" in s:
            return scenes["Fruits (apple, banana, orange)"]
        if "pasta" in s or "sauce" in s:
            return scenes["Pasta shelf (pasta, tomato sauce, parmesan)"]

    # Fallback: pick a random scene
    return random.choice(list(scenes.values()))
