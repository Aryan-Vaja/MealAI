"""
Pantry Management Module
Manages the virtual pantry inventory
"""

import json
import os
from typing import List, Dict, Optional
from datetime import datetime


class PantryManager:
    """
    Manages the virtual pantry inventory with add, remove, and update operations.
    """
    
    def __init__(self, storage_path: str = "data/pantry.json"):
        """
        Initialize the pantry manager.
        
        Args:
            storage_path: Path to the pantry storage file
        """
        self.storage_path = storage_path
        self.pantry = self._load_pantry()
    
    def _load_pantry(self) -> Dict[str, Dict]:
        """
        Load the pantry from storage.
        
        Returns:
            Dictionary of ingredients in the pantry
        """
        if os.path.exists(self.storage_path):
            try:
                with open(self.storage_path, 'r') as f:
                    return json.load(f)
            except json.JSONDecodeError:
                print(f"Error loading pantry from {self.storage_path}, starting fresh")
                return {}
        return {}
    
    def _save_pantry(self):
        """
        Save the pantry to storage.
        """
        os.makedirs(os.path.dirname(self.storage_path), exist_ok=True)
        with open(self.storage_path, 'w') as f:
            json.dump(self.pantry, f, indent=2)
    
    def update_from_detection(self, detected_ingredients: List[Dict[str, any]]):
        """
        Update pantry inventory from detected ingredients.
        
        Args:
            detected_ingredients: List of detected ingredients from image analysis
        """
        timestamp = datetime.now().isoformat()
        
        for ingredient in detected_ingredients:
            name = ingredient['name']
            if name in self.pantry:
                # Update existing ingredient
                self.pantry[name]['quantity'] += 1
                self.pantry[name]['last_seen'] = timestamp
                self.pantry[name]['confidence'] = max(
                    self.pantry[name].get('confidence', 0),
                    ingredient.get('confidence', 0)
                )
            else:
                # Add new ingredient
                self.pantry[name] = {
                    'name': name,
                    'quantity': 1,
                    'category': ingredient.get('category', 'other'),
                    'confidence': ingredient.get('confidence', 0.5),
                    'added_date': timestamp,
                    'last_seen': timestamp
                }
        
        self._save_pantry()
    
    def add_ingredient(self, name: str, quantity: int = 1, category: str = "other"):
        """
        Manually add an ingredient to the pantry.
        
        Args:
            name: Ingredient name
            quantity: Quantity to add
            category: Category of the ingredient
        """
        timestamp = datetime.now().isoformat()
        
        if name in self.pantry:
            self.pantry[name]['quantity'] += quantity
            self.pantry[name]['last_seen'] = timestamp
        else:
            self.pantry[name] = {
                'name': name,
                'quantity': quantity,
                'category': category,
                'confidence': 1.0,
                'added_date': timestamp,
                'last_seen': timestamp
            }
        
        self._save_pantry()
    
    def remove_ingredient(self, name: str, quantity: int = 1):
        """
        Remove an ingredient from the pantry.
        
        Args:
            name: Ingredient name
            quantity: Quantity to remove
        """
        if name in self.pantry:
            self.pantry[name]['quantity'] -= quantity
            if self.pantry[name]['quantity'] <= 0:
                del self.pantry[name]
            self._save_pantry()
    
    def get_ingredient(self, name: str) -> Optional[Dict]:
        """
        Get information about a specific ingredient.
        
        Args:
            name: Ingredient name
            
        Returns:
            Ingredient information or None
        """
        return self.pantry.get(name)
    
    def get_all_ingredients(self) -> Dict[str, Dict]:
        """
        Get all ingredients in the pantry.
        
        Returns:
            Dictionary of all ingredients
        """
        return self.pantry.copy()
    
    def get_ingredients_by_category(self, category: str) -> Dict[str, Dict]:
        """
        Get all ingredients in a specific category.
        
        Args:
            category: Category name
            
        Returns:
            Dictionary of ingredients in the category
        """
        return {
            name: info for name, info in self.pantry.items()
            if info.get('category') == category
        }
    
    def clear_pantry(self):
        """
        Clear all ingredients from the pantry.
        """
        self.pantry = {}
        self._save_pantry()
