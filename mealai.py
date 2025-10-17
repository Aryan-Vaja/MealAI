#!/usr/bin/env python3
"""
MealAI - Smart Kitchen App
Main CLI application for detecting ingredients and suggesting recipes
"""

import sys
import os
import argparse
from typing import List

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from mealai.detector import IngredientDetector
from mealai.pantry import PantryManager
from mealai.recipes import RecipeSuggester
from mealai.shopping import ShoppingListGenerator


def print_header(text: str):
    """Print a formatted header."""
    print("\n" + "=" * 60)
    print(f"  {text}")
    print("=" * 60)


def print_ingredients(ingredients: List[dict]):
    """Print detected ingredients."""
    if not ingredients:
        print("No ingredients detected.")
        return
    
    print("\nDetected Ingredients:")
    for ing in ingredients:
        confidence_bar = "█" * int(ing['confidence'] * 10)
        print(f"  • {ing['name']:20} [{ing['category']:12}] {confidence_bar} {ing['confidence']:.0%}")


def print_pantry(pantry_manager: PantryManager):
    """Print current pantry inventory."""
    pantry = pantry_manager.get_all_ingredients()
    
    if not pantry:
        print("\nYour pantry is empty. Take a photo to add ingredients!")
        return
    
    print("\nCurrent Pantry Inventory:")
    categories = {}
    
    for name, info in pantry.items():
        category = info.get('category', 'other')
        if category not in categories:
            categories[category] = []
        categories[category].append(f"{name} (x{info['quantity']})")
    
    for category, items in sorted(categories.items()):
        print(f"\n  {category.upper()}:")
        for item in sorted(items):
            print(f"    • {item}")


def print_recipes(suggestions: List[dict]):
    """Print recipe suggestions."""
    if not suggestions:
        print("\nNo recipes found. Try adding more ingredients!")
        return
    
    print("\nRecipe Suggestions:")
    
    for i, suggestion in enumerate(suggestions[:5], 1):  # Show top 5
        recipe = suggestion['recipe']
        can_make = "✓ CAN MAKE" if suggestion['can_make'] else "✗ Missing items"
        match = suggestion['match_percentage']
        
        print(f"\n{i}. {recipe['name']} - {can_make} ({match:.0f}% match)")
        print(f"   Prep time: {recipe['prep_time']} min | Difficulty: {recipe['difficulty']}")
        
        if suggestion['missing_ingredients']:
            print(f"   Missing: {', '.join(suggestion['missing_ingredients'])}")
        
        print(f"   Instructions: {recipe['instructions']}")


def print_shopping_list(shopping_list: List[dict], recipe_name: str = None):
    """Print shopping list."""
    if not shopping_list:
        print("\nNo items needed - you have everything!")
        return
    
    if recipe_name:
        print(f"\nShopping List for '{recipe_name}':")
    else:
        print("\nShopping List:")
    
    for item in shopping_list:
        item_type = " (optional)" if item.get('type') == 'optional' else ""
        print(f"  • {item['name']}{item_type}")


def scan_image(image_path: str, pantry_manager: PantryManager):
    """Scan an image and update pantry."""
    print_header("Scanning Image")
    
    if not os.path.exists(image_path):
        print(f"Error: Image file not found: {image_path}")
        return
    
    print(f"Analyzing: {image_path}")
    
    # Detect ingredients
    detector = IngredientDetector()
    detected = detector.detect_ingredients(image_path)
    
    # Display detected ingredients
    print_ingredients(detected)
    
    # Update pantry
    pantry_manager.update_from_detection(detected)
    print("\n✓ Pantry updated successfully!")


def show_pantry(pantry_manager: PantryManager):
    """Show current pantry inventory."""
    print_header("Your Pantry")
    print_pantry(pantry_manager)


def suggest_recipes_cmd(pantry_manager: PantryManager):
    """Suggest recipes based on pantry contents."""
    print_header("Recipe Suggestions")
    
    pantry = pantry_manager.get_all_ingredients()
    available = set(pantry.keys())
    
    if not available:
        print("\nYour pantry is empty! Scan a photo first.")
        return
    
    suggester = RecipeSuggester()
    suggestions = suggester.suggest_recipes(available, max_missing=3)
    
    print_recipes(suggestions)
    
    return suggestions


def generate_shopping_list_cmd(pantry_manager: PantryManager, recipe_index: int = None):
    """Generate shopping list."""
    print_header("Shopping List")
    
    pantry = pantry_manager.get_all_ingredients()
    available = set(pantry.keys())
    
    suggester = RecipeSuggester()
    suggestions = suggester.suggest_recipes(available, max_missing=10)
    
    if not suggestions:
        print("\nNo recipes available.")
        return
    
    generator = ShoppingListGenerator()
    
    if recipe_index is not None and 0 <= recipe_index < len(suggestions):
        # Generate for specific recipe
        recipe = suggestions[recipe_index]['recipe']
        shopping_list = generator.generate_shopping_list(recipe, available, include_optional=True)
        print_shopping_list(shopping_list, recipe['name'])
    else:
        # Generate bulk list for recipes we can almost make
        makeable_recipes = [s['recipe'] for s in suggestions if len(s['missing_ingredients']) <= 2]
        if makeable_recipes:
            shopping_list = generator.generate_bulk_shopping_list(makeable_recipes, available)
            print_shopping_list(shopping_list)
            
            if shopping_list:
                print("\nCategorized by section:")
                categorized = generator.categorize_shopping_list(shopping_list)
                for category, items in categorized.items():
                    print(f"\n  {category}:")
                    for item in items:
                        print(f"    • {item}")
        else:
            print("\nNo recipes close to completion.")


def interactive_mode(pantry_manager: PantryManager):
    """Run interactive mode."""
    print_header("MealAI - Smart Kitchen App")
    print("\nWelcome! MealAI helps you manage your kitchen inventory and discover recipes.")
    
    while True:
        print("\n" + "-" * 60)
        print("Commands:")
        print("  1. Scan image     - Detect ingredients from a photo")
        print("  2. Show pantry    - View your current inventory")
        print("  3. Suggest recipes - Get recipe recommendations")
        print("  4. Shopping list  - Generate shopping list")
        print("  5. Clear pantry   - Clear all inventory")
        print("  6. Exit")
        print("-" * 60)
        
        choice = input("\nEnter command (1-6): ").strip()
        
        if choice == '1':
            image_path = input("Enter image path: ").strip()
            scan_image(image_path, pantry_manager)
        elif choice == '2':
            show_pantry(pantry_manager)
        elif choice == '3':
            suggest_recipes_cmd(pantry_manager)
        elif choice == '4':
            generate_shopping_list_cmd(pantry_manager)
        elif choice == '5':
            confirm = input("Are you sure you want to clear the pantry? (yes/no): ")
            if confirm.lower() == 'yes':
                pantry_manager.clear_pantry()
                print("✓ Pantry cleared.")
        elif choice == '6':
            print("\nThank you for using MealAI!")
            break
        else:
            print("Invalid choice. Please try again.")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='MealAI - Smart Kitchen App with AI-powered ingredient detection'
    )
    
    parser.add_argument(
        '--scan', 
        metavar='IMAGE',
        help='Scan an image to detect ingredients'
    )
    parser.add_argument(
        '--pantry',
        action='store_true',
        help='Show current pantry inventory'
    )
    parser.add_argument(
        '--recipes',
        action='store_true',
        help='Suggest recipes based on pantry'
    )
    parser.add_argument(
        '--shopping',
        action='store_true',
        help='Generate shopping list'
    )
    parser.add_argument(
        '--interactive',
        action='store_true',
        help='Run in interactive mode'
    )
    parser.add_argument(
        '--clear',
        action='store_true',
        help='Clear pantry inventory'
    )
    
    args = parser.parse_args()
    
    # Initialize pantry manager
    pantry_manager = PantryManager()
    
    # Handle commands
    if args.scan:
        scan_image(args.scan, pantry_manager)
    elif args.pantry:
        show_pantry(pantry_manager)
    elif args.recipes:
        suggest_recipes_cmd(pantry_manager)
    elif args.shopping:
        generate_shopping_list_cmd(pantry_manager)
    elif args.clear:
        pantry_manager.clear_pantry()
        print("✓ Pantry cleared.")
    elif args.interactive:
        interactive_mode(pantry_manager)
    else:
        # Default to interactive mode
        interactive_mode(pantry_manager)


if __name__ == '__main__':
    main()
