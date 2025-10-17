"""
Recipe Suggestion Module
Suggests recipes based on available ingredients
"""

import json
import os
from typing import List, Dict, Set


class RecipeSuggester:
    """
    Suggests recipes based on ingredients available in the pantry.
    """
    
    def __init__(self, recipes_path: str = "data/recipes.json"):
        """
        Initialize the recipe suggester.
        
        Args:
            recipes_path: Path to the recipes database
        """
        self.recipes_path = recipes_path
        self.recipes = self._load_recipes()
    
    def _load_recipes(self) -> List[Dict]:
        """
        Load recipes from storage.
        
        Returns:
            List of recipe dictionaries
        """
        if os.path.exists(self.recipes_path):
            try:
                with open(self.recipes_path, 'r') as f:
                    return json.load(f)
            except json.JSONDecodeError:
                print(f"Error loading recipes from {self.recipes_path}, using default recipes")
                return self._get_default_recipes()
        return self._get_default_recipes()
    
    def _get_default_recipes(self) -> List[Dict]:
        """
        Get a default set of recipes.
        
        Returns:
            List of default recipes
        """
        return [
            {
                "name": "Tomato Salad",
                "ingredients": ["tomato", "lettuce", "cucumber", "onion", "oil", "vinegar"],
                "optional_ingredients": ["cheese"],
                "prep_time": 10,
                "difficulty": "easy",
                "instructions": "Chop vegetables and mix with oil and vinegar."
            },
            {
                "name": "Scrambled Eggs",
                "ingredients": ["eggs", "butter", "milk"],
                "optional_ingredients": ["cheese", "onion"],
                "prep_time": 10,
                "difficulty": "easy",
                "instructions": "Beat eggs with milk, cook in butter over medium heat."
            },
            {
                "name": "Grilled Chicken Salad",
                "ingredients": ["chicken", "lettuce", "tomato", "cucumber"],
                "optional_ingredients": ["cheese", "onion", "oil", "vinegar"],
                "prep_time": 25,
                "difficulty": "medium",
                "instructions": "Grill chicken, chop vegetables, combine and dress."
            },
            {
                "name": "Vegetable Stir Fry",
                "ingredients": ["broccoli", "carrot", "onion", "soy sauce", "oil"],
                "optional_ingredients": ["chicken", "tofu", "bell pepper"],
                "prep_time": 20,
                "difficulty": "easy",
                "instructions": "Stir fry vegetables in hot oil, add soy sauce."
            },
            {
                "name": "Pasta with Tomato Sauce",
                "ingredients": ["pasta", "tomato", "onion", "oil"],
                "optional_ingredients": ["cheese", "chicken", "bell pepper"],
                "prep_time": 30,
                "difficulty": "easy",
                "instructions": "Cook pasta, make sauce with tomatoes and onions, combine."
            },
            {
                "name": "Banana Smoothie",
                "ingredients": ["banana", "milk", "yogurt"],
                "optional_ingredients": ["strawberry", "blueberry"],
                "prep_time": 5,
                "difficulty": "easy",
                "instructions": "Blend all ingredients until smooth."
            },
            {
                "name": "Rice Bowl",
                "ingredients": ["rice", "chicken", "soy sauce"],
                "optional_ingredients": ["carrot", "broccoli", "eggs"],
                "prep_time": 25,
                "difficulty": "easy",
                "instructions": "Cook rice, prepare protein and vegetables, combine in bowl."
            },
            {
                "name": "Toast with Toppings",
                "ingredients": ["bread", "butter"],
                "optional_ingredients": ["eggs", "cheese", "tomato"],
                "prep_time": 5,
                "difficulty": "easy",
                "instructions": "Toast bread, add butter and desired toppings."
            }
        ]
    
    def suggest_recipes(self, available_ingredients: Set[str], 
                       max_missing: int = 3) -> List[Dict]:
        """
        Suggest recipes based on available ingredients.
        
        Args:
            available_ingredients: Set of ingredient names available
            max_missing: Maximum number of missing ingredients to allow
            
        Returns:
            List of suggested recipes with match information
        """
        suggestions = []
        
        for recipe in self.recipes:
            required = set(recipe['ingredients'])
            optional = set(recipe.get('optional_ingredients', []))
            all_ingredients = required.union(optional)
            
            # Calculate matches
            matching_required = required.intersection(available_ingredients)
            missing_required = required - available_ingredients
            matching_optional = optional.intersection(available_ingredients)
            
            # Only suggest if we have all required ingredients or missing is within limit
            if len(missing_required) <= max_missing:
                match_percentage = (len(matching_required) / len(required)) * 100 if required else 0
                
                suggestions.append({
                    'recipe': recipe,
                    'match_percentage': match_percentage,
                    'matching_ingredients': list(matching_required.union(matching_optional)),
                    'missing_ingredients': list(missing_required),
                    'can_make': len(missing_required) == 0
                })
        
        # Sort by match percentage and whether recipe can be made
        suggestions.sort(key=lambda x: (x['can_make'], x['match_percentage']), reverse=True)
        
        return suggestions
    
    def add_recipe(self, recipe: Dict):
        """
        Add a new recipe to the database.
        
        Args:
            recipe: Recipe dictionary
        """
        self.recipes.append(recipe)
        self._save_recipes()
    
    def _save_recipes(self):
        """
        Save recipes to storage.
        """
        os.makedirs(os.path.dirname(self.recipes_path), exist_ok=True)
        with open(self.recipes_path, 'w') as f:
            json.dump(self.recipes, f, indent=2)
