"""
Unit tests for MealAI modules
"""

import unittest
import os
import sys
import json
import tempfile
import shutil
from unittest.mock import Mock, patch
import numpy as np

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from mealai.pantry import PantryManager
from mealai.recipes import RecipeSuggester
from mealai.shopping import ShoppingListGenerator


class TestPantryManager(unittest.TestCase):
    """Test cases for PantryManager."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.test_dir = tempfile.mkdtemp()
        self.pantry_path = os.path.join(self.test_dir, 'test_pantry.json')
        self.manager = PantryManager(self.pantry_path)
    
    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.test_dir)
    
    def test_add_ingredient(self):
        """Test adding ingredients to pantry."""
        self.manager.add_ingredient('tomato', quantity=2, category='vegetables')
        ingredient = self.manager.get_ingredient('tomato')
        
        self.assertIsNotNone(ingredient)
        self.assertEqual(ingredient['name'], 'tomato')
        self.assertEqual(ingredient['quantity'], 2)
        self.assertEqual(ingredient['category'], 'vegetables')
    
    def test_remove_ingredient(self):
        """Test removing ingredients from pantry."""
        self.manager.add_ingredient('tomato', quantity=3)
        self.manager.remove_ingredient('tomato', quantity=1)
        
        ingredient = self.manager.get_ingredient('tomato')
        self.assertEqual(ingredient['quantity'], 2)
        
        # Remove all
        self.manager.remove_ingredient('tomato', quantity=2)
        ingredient = self.manager.get_ingredient('tomato')
        self.assertIsNone(ingredient)
    
    def test_update_from_detection(self):
        """Test updating pantry from detected ingredients."""
        detected = [
            {'name': 'tomato', 'confidence': 0.9, 'category': 'vegetables'},
            {'name': 'milk', 'confidence': 0.8, 'category': 'dairy'}
        ]
        
        self.manager.update_from_detection(detected)
        
        self.assertEqual(len(self.manager.get_all_ingredients()), 2)
        self.assertIsNotNone(self.manager.get_ingredient('tomato'))
        self.assertIsNotNone(self.manager.get_ingredient('milk'))
    
    def test_get_ingredients_by_category(self):
        """Test filtering ingredients by category."""
        self.manager.add_ingredient('tomato', category='vegetables')
        self.manager.add_ingredient('carrot', category='vegetables')
        self.manager.add_ingredient('milk', category='dairy')
        
        vegetables = self.manager.get_ingredients_by_category('vegetables')
        self.assertEqual(len(vegetables), 2)
        self.assertIn('tomato', vegetables)
        self.assertIn('carrot', vegetables)
    
    def test_persistence(self):
        """Test that pantry data persists to file."""
        self.manager.add_ingredient('tomato', quantity=2)
        
        # Create new manager with same path
        new_manager = PantryManager(self.pantry_path)
        ingredient = new_manager.get_ingredient('tomato')
        
        self.assertIsNotNone(ingredient)
        self.assertEqual(ingredient['quantity'], 2)


class TestRecipeSuggester(unittest.TestCase):
    """Test cases for RecipeSuggester."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.test_dir = tempfile.mkdtemp()
        self.recipes_path = os.path.join(self.test_dir, 'test_recipes.json')
        self.suggester = RecipeSuggester(self.recipes_path)
    
    def tearDown(self):
        """Clean up test fixtures."""
        shutil.rmtree(self.test_dir)
    
    def test_suggest_recipes_exact_match(self):
        """Test suggesting recipes with exact ingredient match."""
        available = {'eggs', 'butter', 'milk', 'cheese'}
        suggestions = self.suggester.suggest_recipes(available, max_missing=0)
        
        # Should find recipes we can make
        can_make = [s for s in suggestions if s['can_make']]
        self.assertGreater(len(can_make), 0)
    
    def test_suggest_recipes_partial_match(self):
        """Test suggesting recipes with partial ingredient match."""
        available = {'eggs', 'butter'}
        suggestions = self.suggester.suggest_recipes(available, max_missing=2)
        
        # Should find recipes with some missing ingredients
        self.assertGreater(len(suggestions), 0)
    
    def test_suggest_recipes_sorting(self):
        """Test that suggestions are sorted correctly."""
        available = {'eggs', 'butter', 'milk', 'cheese', 'tomato', 'lettuce'}
        suggestions = self.suggester.suggest_recipes(available, max_missing=3)
        
        # Can-make recipes should come first
        if len(suggestions) > 1:
            for i in range(len(suggestions) - 1):
                if suggestions[i]['can_make'] and not suggestions[i+1]['can_make']:
                    # This is correct ordering
                    self.assertTrue(True)
                elif suggestions[i]['can_make'] == suggestions[i+1]['can_make']:
                    # If same can_make status, check match percentage
                    self.assertGreaterEqual(
                        suggestions[i]['match_percentage'],
                        suggestions[i+1]['match_percentage']
                    )
    
    def test_add_recipe(self):
        """Test adding a new recipe."""
        new_recipe = {
            'name': 'Test Recipe',
            'ingredients': ['test1', 'test2'],
            'optional_ingredients': [],
            'prep_time': 10,
            'difficulty': 'easy',
            'instructions': 'Test instructions'
        }
        
        initial_count = len(self.suggester.recipes)
        self.suggester.add_recipe(new_recipe)
        
        self.assertEqual(len(self.suggester.recipes), initial_count + 1)


class TestShoppingListGenerator(unittest.TestCase):
    """Test cases for ShoppingListGenerator."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.generator = ShoppingListGenerator()
        self.test_recipe = {
            'name': 'Test Recipe',
            'ingredients': ['tomato', 'onion', 'garlic'],
            'optional_ingredients': ['cheese', 'basil']
        }
    
    def test_generate_shopping_list_missing_items(self):
        """Test generating shopping list with missing items."""
        available = {'tomato'}
        shopping_list = self.generator.generate_shopping_list(
            self.test_recipe, available, include_optional=False
        )
        
        self.assertEqual(len(shopping_list), 2)  # onion and garlic
        names = [item['name'] for item in shopping_list]
        self.assertIn('onion', names)
        self.assertIn('garlic', names)
    
    def test_generate_shopping_list_with_optional(self):
        """Test generating shopping list with optional items."""
        available = {'tomato'}
        shopping_list = self.generator.generate_shopping_list(
            self.test_recipe, available, include_optional=True
        )
        
        # Should include missing required and optional
        self.assertGreater(len(shopping_list), 2)
        names = [item['name'] for item in shopping_list]
        self.assertIn('onion', names)
        self.assertIn('cheese', names)
    
    def test_generate_shopping_list_all_available(self):
        """Test generating shopping list when all items available."""
        available = {'tomato', 'onion', 'garlic', 'cheese', 'basil'}
        shopping_list = self.generator.generate_shopping_list(
            self.test_recipe, available, include_optional=False
        )
        
        self.assertEqual(len(shopping_list), 0)
    
    def test_generate_bulk_shopping_list(self):
        """Test generating bulk shopping list for multiple recipes."""
        recipes = [
            {
                'name': 'Recipe 1',
                'ingredients': ['tomato', 'onion']
            },
            {
                'name': 'Recipe 2',
                'ingredients': ['tomato', 'garlic']
            }
        ]
        
        available = set()
        shopping_list = self.generator.generate_bulk_shopping_list(recipes, available)
        
        # Tomato should be first (needed by 2 recipes)
        self.assertEqual(shopping_list[0]['name'], 'tomato')
        self.assertEqual(shopping_list[0]['count'], 2)
    
    def test_categorize_shopping_list(self):
        """Test categorizing shopping list items."""
        shopping_list = [
            {'name': 'tomato'},
            {'name': 'milk'},
            {'name': 'chicken'}
        ]
        
        categorized = self.generator.categorize_shopping_list(shopping_list)
        
        self.assertIn('Produce', categorized)
        self.assertIn('Dairy', categorized)
        self.assertIn('Meat & Protein', categorized)
        
        self.assertIn('tomato', categorized['Produce'])
        self.assertIn('milk', categorized['Dairy'])
        self.assertIn('chicken', categorized['Meat & Protein'])


if __name__ == '__main__':
    unittest.main()
