"""
Shopping List Module
Generates shopping lists for missing ingredients
"""

from typing import List, Dict, Set


class ShoppingListGenerator:
    """
    Generates shopping lists based on recipe requirements and pantry inventory.
    """
    
    def __init__(self):
        """
        Initialize the shopping list generator.
        """
        pass
    
    def generate_shopping_list(self, 
                              recipe: Dict,
                              available_ingredients: Set[str],
                              include_optional: bool = False) -> List[Dict]:
        """
        Generate a shopping list for a specific recipe.
        
        Args:
            recipe: Recipe dictionary
            available_ingredients: Set of ingredients currently available
            include_optional: Whether to include optional ingredients
            
        Returns:
            List of items to shop for with categories
        """
        shopping_list = []
        
        # Get required ingredients
        required = set(recipe.get('ingredients', []))
        missing_required = required - available_ingredients
        
        for ingredient in missing_required:
            shopping_list.append({
                'name': ingredient,
                'type': 'required',
                'quantity': '1 unit'  # In a real app, this would be more specific
            })
        
        # Optionally include missing optional ingredients
        if include_optional:
            optional = set(recipe.get('optional_ingredients', []))
            missing_optional = optional - available_ingredients
            
            for ingredient in missing_optional:
                shopping_list.append({
                    'name': ingredient,
                    'type': 'optional',
                    'quantity': '1 unit'
                })
        
        return shopping_list
    
    def generate_bulk_shopping_list(self,
                                   recipes: List[Dict],
                                   available_ingredients: Set[str]) -> List[Dict]:
        """
        Generate a consolidated shopping list for multiple recipes.
        
        Args:
            recipes: List of recipe dictionaries
            available_ingredients: Set of ingredients currently available
            
        Returns:
            Consolidated shopping list
        """
        # Track which ingredients are needed and for which recipes
        ingredient_tracker = {}
        
        for recipe in recipes:
            required = set(recipe.get('ingredients', []))
            missing = required - available_ingredients
            
            for ingredient in missing:
                if ingredient not in ingredient_tracker:
                    ingredient_tracker[ingredient] = {
                        'name': ingredient,
                        'recipes': [],
                        'count': 0
                    }
                ingredient_tracker[ingredient]['recipes'].append(recipe['name'])
                ingredient_tracker[ingredient]['count'] += 1
        
        # Convert to list and sort by frequency
        shopping_list = list(ingredient_tracker.values())
        shopping_list.sort(key=lambda x: x['count'], reverse=True)
        
        return shopping_list
    
    def categorize_shopping_list(self, shopping_list: List[Dict]) -> Dict[str, List[str]]:
        """
        Categorize shopping list items by common grocery store sections.
        
        Args:
            shopping_list: List of shopping items
            
        Returns:
            Dictionary of categories with items
        """
        # Simple categorization (would be more sophisticated in production)
        categories = {
            'Produce': ['tomato', 'lettuce', 'cucumber', 'onion', 'carrot', 'broccoli',
                       'spinach', 'bell pepper', 'celery', 'potato', 'banana', 'apple',
                       'orange', 'strawberry', 'blueberry', 'lemon', 'lime'],
            'Dairy': ['milk', 'cheese', 'yogurt', 'butter', 'cream', 'eggs'],
            'Meat & Protein': ['chicken', 'beef', 'pork', 'fish', 'tofu'],
            'Grains & Bread': ['rice', 'pasta', 'bread', 'flour', 'oats', 'quinoa'],
            'Condiments': ['ketchup', 'mustard', 'mayonnaise', 'soy sauce', 'oil', 'vinegar'],
            'Other': []
        }
        
        categorized = {cat: [] for cat in categories.keys()}
        
        for item in shopping_list:
            name = item['name']
            placed = False
            
            for category, items in categories.items():
                if name in items:
                    categorized[category].append(name)
                    placed = True
                    break
            
            if not placed:
                categorized['Other'].append(name)
        
        # Remove empty categories
        return {k: v for k, v in categorized.items() if v}
